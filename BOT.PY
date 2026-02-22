# bot.py

import functools
import sqlite3

from telegram import (
    Update,
    KeyboardButton,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
# bot.py

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)




from addstock import LABELS
from history import register_history_handlers
from redeem import register_redeem_handlers
from pricepic import register_pricepic_handlers
from adminpannel import register_admin_handlers
from redeem import redeem_text_handler
from deposit import (
    init_deposit_db,
    deposit_command,
    deposit_callback_handler,
    send_message as deposit_checker_job,
)
from telegram.ext import CommandHandler, CallbackQueryHandler, MessageHandler, filters



TOKEN   = "8466477526:AAGJduKhT-ZaGTz2oODK2q0Yjx95li664x4"
DB_PATH = "partner.db"
OWNER_CHAT = "@A"


# ——— UTILITY: require_bot_on decorator ———
def require_bot_on(fn):
    @functools.wraps(fn)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT value FROM config WHERE key='bot_enabled'")
        row = c.fetchone()
        conn.close()
        if not row or row[0] != "true":
            return  # bot is off, ignore
        return await fn(update, context)
    return wrapped


# ——— DB INITIALIZERS ———
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    # 1) core users table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id          INTEGER UNIQUE,
        username         TEXT,
        coupon           TEXT,
        referral_code    TEXT UNIQUE,
        balance          REAL   DEFAULT 0,
        usernames_count  INTEGER DEFAULT 0,
        numbers_count    INTEGER DEFAULT 0
    )""")

    # 2) referrals table
    c.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        referrer_user_id INTEGER,
        referred_user_id INTEGER,
        bonus_amount     REAL,
        timestamp        DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")

    # 3) orders table
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id   INTEGER NOT NULL,
        item      TEXT    NOT NULL,
        amount    REAL    NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")

    # 4) add partner_balance & total_withdrawn if missing
    c.execute("PRAGMA table_info(users)")
    existing_cols = [row[1] for row in c.fetchall()]

    if "partner_balance" not in existing_cols:
        c.execute("ALTER TABLE users ADD COLUMN partner_balance REAL DEFAULT 0")

    if "total_withdrawn" not in existing_cols:
        c.execute("ALTER TABLE users ADD COLUMN total_withdrawn REAL DEFAULT 0")

    conn.commit()
    conn.close()


def get_or_create_user(user):
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    # fetch all the columns we need
    c.execute("""
        SELECT balance, partner_balance, total_withdrawn,
               usernames_count, numbers_count,
               referral_code, coupon
          FROM users
         WHERE user_id = ?
    """, (user.id,))
    row = c.fetchone()

    if row:
        bal, part_bal, total_wd, names_ct, nums_ct, code, coupon = row
    else:
        # not yet in users → create with defaults
        base   = user.username or user.first_name or "USER"
        coupon = base.upper().replace(" ", "_")
        code   = f"r_{user.id}"
        c.execute(
            "INSERT INTO users "
            "(user_id, username, coupon, referral_code) "
            "VALUES (?,?,?,?)",
            (user.id, user.username or "", coupon, code)
        )
        conn.commit()
        bal, part_bal, total_wd, names_ct, nums_ct = 0.0, 0.0, 0.0, 0, 0

    conn.close()
    # return: balance, partner_balance, total_withdrawn, usernames_count, numbers_count, referral_code, coupon
    return bal, part_bal, total_wd, names_ct, nums_ct, code, coupon


# ——— CORE HANDLERS ———

@require_bot_on
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = (
        "🎉 Welcome to `@aged_robot`!\n\n"
        "— Purchase top-quality Instagram and Telegram Accounts instantly for business,\n"
        "  personal branding, or fun.\n"
        "— Instant Purchase Automation — no waiting, no hassle.\n\n"
        "🔑 Use the menu below to get started."
    )
    kb = [
        [KeyboardButton("💎 Instagram"), KeyboardButton("💎 Telegram")],
        [KeyboardButton("👻 Snapchat"),  KeyboardButton("👽 Reddit")],
        [KeyboardButton("🤝 Partner"),   KeyboardButton("💵 Deposit"), KeyboardButton("👤 Profile")],
        
    ]

        
    
    await update.message.reply_text(
        welcome,
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True),
        parse_mode=ParseMode.MARKDOWN
    )


@require_bot_on
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📋 *Available Commands*\n\n"
        "➤ `/start`    — Show the welcome menu\n"
        "➤ `/partner`  — Your referral dashboard\n"
        "➤ `/profile`  — View your balance & stats\n"
        "➤ `/depo`     — Deposit funds\n"
        "➤ `/history`  — View your order history\n"
        "➤ `/redeem`   — Redeem a coupon\n"
        "➤ `/menu`     — Show this list"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


@require_bot_on
async def partner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute(
        "SELECT balance, partner_balance, total_withdrawn, referral_code, coupon "
        "FROM users WHERE user_id=?",
        (user.id,)
    )
    row = c.fetchone()
    conn.close()

    if row:
        bal, bonus, withdrawn, code, coupon = row
    else:
        bal, bonus, withdrawn, _, _, code, coupon = get_or_create_user(user)

        # Instead of fetching me.username, just bake in your real @aged_robot:
    link = f"https://t.me/aged_robot?start={code}"

    text = (
        "👤 *My Profile*\n\n"
        f"💰 *Balance:* `${bal:.2f}`\n"
        f"🤝 *Available Bonus:* `${bonus:.2f}`\n"
        f"🏦 *Total Withdrawn:* `${withdrawn:.2f}`\n\n"
        f"🎁 *Referral coupon:* `{coupon}`\n"
        f"🔗 *Referral link:* {link}\n\n"
        "Earn bonuses for referring friends!"
    )
    ikb = InlineKeyboardMarkup([[InlineKeyboardButton("💸 Withdraw Partner Balance", callback_data="withdraw_balance")]])
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=ikb)





@require_bot_on
async def withdraw_balance_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    user_id = update.effective_user.id

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute("SELECT partner_balance FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if not row:
        await update.callback_query.edit_message_text("❌ No bonus record found.")
        conn.close()
        return

    bonus = row[0]
    if bonus < 1.0:
        await update.callback_query.edit_message_text("⚠️ Minimum withdraw is $1.00.")
        conn.close()
        return

    # deduct and log
    c.execute("UPDATE users SET partner_balance = 0 WHERE user_id=?", (user_id,))
    # you’ll want to track total withdrawn somewhere; either add another column
    # `total_withdrawn` or log a withdrawal table. For simplicity, let's store
    # it in a new column `total_withdrawn`:
    c.execute("PRAGMA table_info(users)")
    cols = [r[1] for r in c.fetchall()]
    if "total_withdrawn" not in cols:
        c.execute("ALTER TABLE users ADD COLUMN total_withdrawn REAL DEFAULT 0")
    # now bump it:
    c.execute("UPDATE users SET total_withdrawn = total_withdrawn + ? WHERE user_id=?", (bonus, user_id))

    conn.commit()
    conn.close()

    await update.callback_query.edit_message_text(
        f"✅ Successfully withdrew ${bonus:.2f} to your main balance.\n"
        "Available Bonus is now $0.00."
    )


@require_bot_on
async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # balance, partner_balance, total_withdrawn, usernames_count, numbers_count, referral_code, coupon
    bal, _, _, insta_ct, tg_ct, _, _ = get_or_create_user(user)

    text = (
        "👤 *My Profile*\n\n"
        f"| 💰 Balance: `${bal:.2f}`\n"
        f"| 🏷️ Instagram IDs: `{insta_ct}`\n"
        f"| 📱 Telegram IDs: `{tg_ct}`"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📦 Stocks",        callback_data="show_stock"),
            InlineKeyboardButton("▶ Order History", callback_data="order_history"),
        ],
        [
            InlineKeyboardButton("💵 Deposit",        callback_data="deposit"),
            
        ],
        [
            InlineKeyboardButton("🔗 Support",        url="https://t.me/AgedGuru"),
            InlineKeyboardButton("🎟️ Redeem Coupon", callback_data="redeem_coupon"),
        ],
    ])
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=kb)



@require_bot_on
async def show_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # acknowledge the button press
    await update.callback_query.answer()

    # build the stock list
    conn = sqlite3.connect("partner.db")
    c    = conn.cursor()
    c.execute(
        "SELECT category, COUNT(*) FROM stock_entries WHERE sold=0 GROUP BY category"
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        # reply back on the same message thread
        return await update.callback_query.message.reply_text(
            "⚠️ No stock available right now."
        )

    text = "📊 *Available Stock:*\n\n"
    for cat, cnt in rows:
        label = LABELS.get(cat, cat)
        text += f"• {label}: `{cnt}`\n"

    # send it as a new message
    await update.callback_query.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)



# ——— INSTAGRAM MENU & SUBMENUS ———

@require_bot_on
async def instagram_menu(update_or_cb, context: ContextTypes.DEFAULT_TYPE):
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("⭐ Instagram Aged Accounts", callback_data="insta_aged")],
        [InlineKeyboardButton("⚡ Instagram Followers",    callback_data="insta_followers")],
        [InlineKeyboardButton("⭐ Brutes",                  callback_data="insta_brutes")],
        [InlineKeyboardButton("⚡ Warmed up",               callback_data="insta_warmed")],
    ])
    text = "🏆 *Instagram*\n\nChoose a category:"
    if getattr(update_or_cb, "callback_query", None):
        await update_or_cb.callback_query.answer()
        await update_or_cb.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=ikb)
    else:
        await update_or_cb.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=ikb)


@require_bot_on
async def instagram_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await instagram_menu(update, context)


@require_bot_on
async def aged_accounts_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("▪ 2013 Accounts",        callback_data="aged_2013")],
        [InlineKeyboardButton("▪ 2012 Accounts",        callback_data="aged_2012")],
        [InlineKeyboardButton("▪ 2014–2023 Mix",        callback_data="aged_mixed")],
        [InlineKeyboardButton("▪ 2012–2023 All Types",  callback_data="aged_all")],
        [InlineKeyboardButton("🔙 Back",                 callback_data="back_to_instagram")],
    ])
    await update.callback_query.edit_message_text(
        "📦 *Instagram Aged Accounts*\n\nChoose a batch:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )


@require_bot_on
async def follower_accounts_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("▪ 500 Followers", callback_data="f_500")],
        [InlineKeyboardButton("▪ 1K Followers",  callback_data="f_1k")],
        [InlineKeyboardButton("▪ 5K Followers",  callback_data="f_5k")],
        [InlineKeyboardButton("▪ 10K Followers", callback_data="f_10k")],
        [InlineKeyboardButton("🔙 Back",          callback_data="back_to_instagram")],
    ])
    await update.callback_query.edit_message_text(
        "👥 *Instagram Follower Packages*\n\nChoose a follower range:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )


@require_bot_on
async def brutes_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text("⭐ *Brutes*\n\n— Coming Soon!", parse_mode=ParseMode.MARKDOWN)

# ——— just below your existing imports, add:
from telegram import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import MessageHandler, filters

# ——— then, *somewhere above* your main() function, add these two handlers:

@require_bot_on
async def snapchat_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👻 *Snapchat*\n\nChoose a batch:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("1 year old",      callback_data="snap_1")],
            [InlineKeyboardButton("2 year old",      callback_data="snap_2")],
            [InlineKeyboardButton("3 year old",      callback_data="snap_3")],
            [InlineKeyboardButton("Mixed random age",callback_data="snap_mix")],
            [InlineKeyboardButton("🔙 Back",         callback_data="back_to_instagram")],
        ])
    )

@require_bot_on
async def reddit_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👽 *Reddit Accounts*\n\nChoose a batch:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("① 1 year old ",         callback_data="red_1")],
            [InlineKeyboardButton("② 2 year old ",        callback_data="red_2")],
            [InlineKeyboardButton("③ 3 year old ",        callback_data="red_3")],
            [InlineKeyboardButton("🔀 Mixed random age ", callback_data="red_mix")],
            [InlineKeyboardButton("🔙 Back",                    callback_data="back_to_instagram")],
        ])
    )




@require_bot_on
async def warmed_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("▪ 50–200 Followers — $2",   callback_data="warm_50_200")],
        [InlineKeyboardButton("▪ 200–500 Followers — $5",  callback_data="warm_200_500")],
        [InlineKeyboardButton("▪ 500–1500 Followers — $7", callback_data="warm_500_1500")],
        [InlineKeyboardButton("🔙 Back",                   callback_data="back_to_instagram")],
    ])
    await update.callback_query.edit_message_text(
        "⚡ *Warmed Up Accounts*\n\nChoose a follower range:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )


# ——— TELEGRAM SUBSCRIPTION FLOWS ———

@require_bot_on
async def telegram_accounta_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇮🇳 Indian", callback_data="tc_indian")],
        [InlineKeyboardButton("🇺🇸 USA",    callback_data="tc_usa")],
        [InlineKeyboardButton("🔙 Back",    callback_data="back_to_instagram")],
    ])
    text = "🔗 *Manage your Telegram Account*\n\nChoose your region:"
    if getattr(update, "callback_query", None):
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=ikb)
    else:
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=ikb)


@require_bot_on
async def duration_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("1–8 Months", callback_data="dur_1_8")],
        [InlineKeyboardButton("1 Year",     callback_data="dur_1_year")],
        [InlineKeyboardButton("🔙 Back",    callback_data="telegram_accounta")],
    ])
    await update.callback_query.edit_message_text(
        "⏳ *Subscription Duration*\n\nChoose duration:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )


@require_bot_on
async def telegram_tc_indian_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['telegram_region'] = 'Indian'
    await duration_menu_cb(update, context)


@require_bot_on
async def telegram_tc_usa_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['telegram_region'] = 'USA'
    await duration_menu_cb(update, context)


# ——— CUSTOM BUTTON HANDLERS ———

@require_bot_on
async def order_history_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        "📜 *Your Order History*\n\nUse /history to view all your past orders.",
        parse_mode=ParseMode.MARKDOWN
    )


@require_bot_on
async def redeem_coupon_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    # set a flag so the next text message is treated as a coupon code
    context.user_data["awaiting_redeem"] = True

    await update.callback_query.edit_message_text(
        "🎟️ *Redeem Coupon*\n\nPlease enter the coupon code you want to redeem:",
        parse_mode=ParseMode.MARKDOWN
    )

@require_bot_on
async def telegram_accounts_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        "🔗 *Telegram Accounts Support*\n\nFor help with Telegram accounts, message: @AgedGuru",
        parse_mode=ParseMode.MARKDOWN
    )


@require_bot_on
async def default_response(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text("📦 Coming soon...")


# ——— STARTUP: set bot commands so Telegram shows them in the “/” menu ———

async def on_startup(app):
    await app.bot.set_my_commands([
        BotCommand("start",   "Show the welcome menu"),
        BotCommand("menu",    "List all user commands"),
        BotCommand("partner", "Your referral dashboard"),
        BotCommand("profile", "View your balance & stats"),
        BotCommand("depo",    "Deposit funds"),
        BotCommand("history", "View your order history"),
        BotCommand("redeem",  "Redeem a coupon"),
    ])


def main():
    init_db()
    init_deposit_db()
    
    # hook our on_startup to properly await set_my_commands
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .post_init(on_startup)
        .build()
    )

    # Core menu
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu",  menu))
    app.add_handler(MessageHandler(filters.Regex("^Menu$"),      menu))
    app.add_handler(MessageHandler(filters.Regex("^🤝 Partner$"), partner))
    app.add_handler(MessageHandler(filters.Regex("^👤 Profile$"),  profile))
    app.add_handler(MessageHandler(filters.Regex("^💎 Instagram$"), instagram_handler))
    app.add_handler(MessageHandler(filters.Regex("^💎 Telegram$"),  telegram_accounta_cb))
    app.add_handler(MessageHandler(filters.Regex("^💎 Telegram$"),  telegram_accounta_cb))
    app.add_handler(MessageHandler(filters.Regex("^👻 Snapchat$"), require_bot_on(snapchat_cb)))
    app.add_handler(MessageHandler(filters.Regex("^👽 Reddit$"),   require_bot_on(reddit_cb)))

    # Deposit
    app.add_handler(CommandHandler("depo", require_bot_on(deposit_command)))
    app.add_handler(MessageHandler(filters.Regex(r"^💵 Deposit$"), require_bot_on(deposit_command)))
    app.add_handler(
        CallbackQueryHandler(require_bot_on(deposit_callback_handler),
                             pattern="^(deposit|LTC|ETH|TRX|USDT|BNB|USDC|TON|main_menu)$")
    )

    # History & Redeem
    register_history_handlers(app)
    register_redeem_handlers(app)

    # Admin commands
    register_admin_handlers(app)

    # Instagram submenu
    app.add_handler(CallbackQueryHandler(instagram_menu,          pattern="^back_to_instagram$"))
    app.add_handler(CallbackQueryHandler(aged_accounts_entry,     pattern="^insta_aged$"))
    app.add_handler(CallbackQueryHandler(follower_accounts_entry, pattern="^insta_followers$"))
    app.add_handler(CallbackQueryHandler(brutes_entry,            pattern="^insta_brutes$"))
    app.add_handler(CallbackQueryHandler(warmed_entry,            pattern="^insta_warmed$"))

    # Purchase flows
    register_pricepic_handlers(app)



    
    # Telegram subscription flows
    app.add_handler(CallbackQueryHandler(telegram_tc_indian_cb, pattern="^tc_indian$"))
    app.add_handler(CallbackQueryHandler(telegram_tc_usa_cb,    pattern="^tc_usa$"))
    app.add_handler(CallbackQueryHandler(duration_menu_cb,      pattern="^(tc_indian|tc_usa)$"))

    # Custom handlers
    app.add_handler(CallbackQueryHandler(order_history_cb,    pattern="^order_history$"))
    app.add_handler(CallbackQueryHandler(redeem_coupon_cb,    pattern="^redeem_coupon$"))
    app.add_handler(CallbackQueryHandler(telegram_accounts_cb,pattern="^telegram_accounta$"))
    app.add_handler(CallbackQueryHandler(withdraw_balance_cb, pattern="^withdraw_balance$"))
        # … other handlers …
    app.add_handler(CallbackQueryHandler(show_stock, pattern="^show_stock$"))

    # Background deposit checker
    app.job_queue.run_repeating(deposit_checker_job, interval=60, first=10)

    app.run_polling()


if __name__ == "__main__":
    main()
