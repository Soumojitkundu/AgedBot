# addstock_solo.py

import sqlite3
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

# ——— Configuration ———
BOT_TOKEN = "8186033818:AAFzGzCV8ZAMk6QEYRfD6tzHYSg3lJKttFM"
OWNER_ID  = 6434893178
DB_PATH   = "partner.db"   # shared DB with selling bot

# All your categories: Instagram, Snapchat, Reddit
LABELS = {
    # Instagram Aged
    "aged_2013":    "2013 Accounts",
    "aged_2012":    "2012 Accounts",
    "aged_mixed":   "2014–2023 Mix",
    "aged_all":     "2012–2023 All Types",
    # Instagram Followers
    "f_500":        "500 Followers",
    "f_1k":         "1K Followers",
    "f_5k":         "5K Followers",
    "f_10k":        "10K Followers",
    # Instagram Brutes & Warmed
    "insta_brutes": "Brutes Batch (2012–24)",
    "insta_warmed": "Warmed Up Accounts",
    # Snapchat
    "snap_1":       "Snapchat 1 Year Old",
    "snap_2":       "Snapchat 2 Years Old",
    "snap_3":       "Snapchat 3 Years Old",
    "snap_mix":     "Snapchat Mixed Ages",
    # Reddit
    "red_1":        "Reddit 1 Year Old",
    "red_2":        "Reddit 2 Years Old",
    "red_3":        "Reddit 3 Years Old",
    "red_mix":      "Reddit Mixed Ages",
}
CATEGORIES = list(LABELS.keys())

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s",
    level=logging.INFO
)

# ——— Database Initialization ———
def init_stock_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS stock_entries (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            category    TEXT,
            entry_text  TEXT,
            sold        INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

# Run on import
init_stock_db()

# ——— Handlers ———

async def addstock_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 1: Show all categories in a 2‑column inline grid."""
    if update.effective_user.id != OWNER_ID:
        return
    buttons = [
        InlineKeyboardButton(LABELS[k], callback_data=f"stock:{k}")
        for k in CATEGORIES
    ]
    rows = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    kb = InlineKeyboardMarkup(rows)
    await update.message.reply_text(
        "🛠 *Add Stock*\n\nSelect a category to add entries:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb
    )

async def stock_select_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Step 2: Ask how many entries after category selection."""
    if update.effective_user.id != OWNER_ID:
        return
    await update.callback_query.answer()
    key = update.callback_query.data.split(":", 1)[1]
    label = LABELS.get(key, key)

    # reset any previous state
    context.user_data.clear()
    context.user_data["stock_category"] = key
    context.user_data["awaiting_count"] = True

    await update.callback_query.edit_message_text(
        f"*{label}* selected.\n\nHow many entries will you send?",
        parse_mode=ParseMode.MARKDOWN
    )

async def addstock_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Step 3: 
      • If awaiting count → capture N and prompt for N entries.
      • Else if awaiting entries → for each 4‑line block, save and report progress.
    """
    if update.effective_user.id != OWNER_ID:
        return

    ud = context.user_data
    text = update.message.text.strip()

    # STEP 1: capture count
    if ud.get("awaiting_count"):
        if not text.isdigit() or int(text) < 1:
            return await update.message.reply_text("❗ Send a positive whole number.")
        ud["entries_needed"]   = int(text)
        ud.pop("awaiting_count")
        ud["awaiting_entries"] = True
        ud["entries_received"] = 0
        return await update.message.reply_text(
            f"✅ Got it—please send {ud['entries_needed']} entries, each on 4 lines:\n"
            "username\n"
            "password\n"
            "email\n"
            "email\\_password",
            parse_mode=ParseMode.MARKDOWN
        )

    # STEP 2: collect each 4‑line block
    if ud.get("awaiting_entries"):
        lines = text.splitlines()
        if len(lines) != 4:
            return await update.message.reply_text(
                "❗ Invalid format. Exactly 4 lines required:\n"
                "username\n"
                "password\n"
                "email\n"
                "email\\_password",
                parse_mode=ParseMode.MARKDOWN
            )

        # Save to DB
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO stock_entries (category, entry_text) VALUES (?, ?)",
            (ud["stock_category"], text)
        )
        conn.commit()
        conn.close()

        # Update progress
        ud["entries_received"] += 1
        i, n = ud["entries_received"], ud["entries_needed"]
        label = LABELS.get(ud["stock_category"], ud["stock_category"])

        if i < n:
            return await update.message.reply_text(
                f"✅ {i}/{n} saved for *{label}*. Send the next entry (4 lines).",
                parse_mode=ParseMode.MARKDOWN
            )
        else:
            ud.clear()
            return await update.message.reply_text(
                f"🎉 All {n} entries saved for *{label}*!",
                parse_mode=ParseMode.MARKDOWN
            )

async def showstock_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show counts of available (unsold) entries for each category."""
    if update.effective_user.id != OWNER_ID:
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    lines = ["📦 *Available Stock:*"]
    for idx, key in enumerate(CATEGORIES, start=1):
        c.execute(
            "SELECT COUNT(*) FROM stock_entries WHERE category = ? AND sold = 0",
            (key,)
        )
        count = c.fetchone()[0]
        label = LABELS.get(key, key)
        lines.append(f"{idx}. *{label}* — `{count}`")

    conn.close()

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode=ParseMode.MARKDOWN
    )

# ——— Startup Commands ———

async def on_startup(app):
    await app.bot.set_my_commands([
        BotCommand("addstock",    "Start adding stock entries"),
        BotCommand("showstock",   "Show available stock counts"),
    ])

# ——— Main ———

def main():
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(on_startup)
        .build()
    )

    app.add_handler(CommandHandler("addstock", addstock_command))
    app.add_handler(CallbackQueryHandler(stock_select_cb, pattern="^stock:"))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, addstock_message_handler),
        group=1
    )
    app.add_handler(CommandHandler("showstock", showstock_command))

    logging.info("🟢 AddStock solo bot is running.")
    app.run_polling()

if __name__ == "__main__":
    main()
