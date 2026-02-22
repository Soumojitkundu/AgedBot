# pricepic.py

import sqlite3
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.constants import ParseMode
from telegram.ext import (
    ContextTypes,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

DB_PATH   = "partner.db"   # shared DB with selling bot
OWNER_ID  = 6434893178   # your Telegram user ID for purchase alerts

# ——— per‑package custom descriptions ———
DESCRIPTIONS = {
    'aged_2013':    "High‑quality 2013 Instagram accounts with genuine activity",
    'aged_2012':    "Premium 2012 Instagram accounts, aged & proven safe",
    'aged_mixed':   "Mixed‑year (2014–2023) Instagram accounts, random selection",
    'aged_all':     "All‑year (2012–2023) Instagram accounts, with posts",
    'f_500':        "500‑follower Instagram profiles, real engagement",
    'f_1k':         "1,000‑follower Instagram profiles, real engagement",
    'f_5k':         "5,000‑follower Instagram profiles, real engagement",
    'f_10k':        "10,000‑follower Instagram profiles, real engagement",
    'insta_brutes': "Brute‑force‑warmed Instagram accounts, aged 2012–24",
    'insta_warmed': "Warmed‑up Instagram accounts (50–1500 followers)",
    'snap_1':       "1‑year‑old Snapchat accounts, genuine sign‑ups",
    'snap_2':       "2‑year‑old Snapchat accounts, aged & safe",
    'snap_3':       "3‑year‑old Snapchat accounts, aged & safe",
    'snap_mix':     "Random‑age Snapchat accounts (1–3 years)",
    'red_1':        "1‑year‑old Reddit accounts, active posting history",
    'red_2':        "2‑year‑old Reddit accounts, active posting history",
    'red_3':        "3‑year‑old Reddit accounts, active posting history",
    'red_mix':      "Random‑age Reddit accounts (1–3 years)",
}

# ——— INSTAGRAM PACKAGE CALLBACKS ———

async def aged_2013_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'aged_2013',
        'name':       '2013 Accounts',
        'unit_price': 1.80,
    }
    await update.callback_query.edit_message_text(
        "📦 *Instagram Aged Accounts: 2013 Batch*\n\n"
        f"• {DESCRIPTIONS['aged_2013']}\n"
        "• *Price per account:* `$1.80`\n\n"
        "*Enter the number of 2013 accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def aged_2012_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'aged_2012',
        'name':       '2012 Accounts',
        'unit_price': 2.00,
    }
    await update.callback_query.edit_message_text(
        "📦 *Instagram Aged Accounts: 2012 Batch*\n\n"
        f"• {DESCRIPTIONS['aged_2012']}\n"
        "• *Price per account:* `$2.00`\n\n"
        "*Enter the number of 2012 accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def aged_mixed_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'aged_mixed',
        'name':       '2014–2023 Mix',
        'unit_price': 1.50,
    }
    await update.callback_query.edit_message_text(
        "📦 *Instagram Aged Accounts: 2014–2023 Mix*\n\n"
        f"• {DESCRIPTIONS['aged_mixed']}\n"
        "• *Price per account:* `$1.50`\n\n"
        "*Enter the number of mixed‑year accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def aged_all_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'aged_all',
        'name':       '2012–2023 All Types',
        'unit_price': 2.00,
    }
    await update.callback_query.edit_message_text(
        "📦 *Instagram Aged Accounts: 2012–2023 All Types*\n\n"
        f"• {DESCRIPTIONS['aged_all']}\n"
        "• *Price per account:* `$2.00`\n\n"
        "*Enter the number of all‑types accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def f_500_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'f_500',
        'name':       '500 Followers',
        'unit_price': 1.50,
    }
    await update.callback_query.edit_message_text(
        "👥 *500 Followers Package*\n\n"
        f"• {DESCRIPTIONS['f_500']}\n"
        "• *Price per account:* `$1.50`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def f_1k_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'f_1k',
        'name':       '1K Followers',
        'unit_price': 3.00,
    }
    await update.callback_query.edit_message_text(
        "👥 *1K Followers Package*\n\n"
        f"• {DESCRIPTIONS['f_1k']}\n"
        "• *Price per account:* `$3.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def f_5k_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'f_5k',
        'name':       '5K Followers',
        'unit_price': 13.00,
    }
    await update.callback_query.edit_message_text(
        "👥 *5K Followers Package*\n\n"
        f"• {DESCRIPTIONS['f_5k']}\n"
        "• *Price per account:* `$13.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def f_10k_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'f_10k',
        'name':       '10K Followers',
        'unit_price': 111.00,
    }
    await update.callback_query.edit_message_text(
        "👥 *10K Followers Package*\n\n"
        f"• {DESCRIPTIONS['f_10k']}\n"
        "• *Price per account:* `$111.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def brutes_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'insta_brutes',
        'name':       'Brutes Batch (2012–24)',
        'unit_price': 2.50,
    }
    await update.callback_query.edit_message_text(
        "⭐ *Brutes Batch (2012–24)*\n\n"
        f"• {DESCRIPTIONS['insta_brutes']}\n"
        "• *Price per account:* `$2.50`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def warmed_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'insta_warmed',
        'name':       'Warmed Up Accounts',
        'unit_price': None,
    }
    await update.callback_query.edit_message_text(
        "⚡ *Warmed Up Accounts*\n\n"
        f"• {DESCRIPTIONS['insta_warmed']}\n"
        "• *Price per account:* Variable tiers\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

# ——— SNAPCHAT MENU & BATCHES ———

async def snapchat_entry_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("① 1 year old — $8",         callback_data="snap_1")],
        [InlineKeyboardButton("② 2 year old — $15",        callback_data="snap_2")],
        [InlineKeyboardButton("③ 3 year old — $25",        callback_data="snap_3")],
        [InlineKeyboardButton("🔀 Mixed random age — $15", callback_data="snap_mix")],
        [InlineKeyboardButton("🔙 Back",                    callback_data="back_to_instagram")],
    ])
    await update.callback_query.edit_message_text(
        "👻 *Snapchat Accounts*\n\nChoose a batch:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )

async def snap_1_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'snap_1',
        'name':       'Snapchat 1 Year Old',
        'unit_price': 8.00,
    }
    await update.callback_query.edit_message_text(
        "👻 *Snapchat 1 Year Old*\n\n"
        f"• {DESCRIPTIONS['snap_1']}\n"
        "• *Price per account:* `$8.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def snap_2_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'snap_2',
        'name':       'Snapchat 2 Years Old',
        'unit_price': 15.00,
    }
    await update.callback_query.edit_message_text(
        "👻 *Snapchat 2 Years Old*\n\n"
        f"• {DESCRIPTIONS['snap_2']}\n"
        "• *Price per account:* `$15.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def snap_3_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'snap_3',
        'name':       'Snapchat 3 Years Old',
        'unit_price': 25.00,
    }
    await update.callback_query.edit_message_text(
        "👻 *Snapchat 3 Years Old*\n\n"
        f"• {DESCRIPTIONS['snap_3']}\n"
        "• *Price per account:* `$25.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def snap_mix_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'snap_mix',
        'name':       'Snapchat Mixed Ages',
        'unit_price': 15.00,
    }
    await update.callback_query.edit_message_text(
        "👻 *Snapchat Mixed Ages*\n\n"
        f"• {DESCRIPTIONS['snap_mix']}\n"
        "• *Price per account:* `$15.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

# ——— REDDIT MENU & BATCHES ———

async def reddit_entry_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    ikb = InlineKeyboardMarkup([
        [InlineKeyboardButton("① 1 year old — $8",         callback_data="red_1")],
        [InlineKeyboardButton("② 2 year old — $15",        callback_data="red_2")],
        [InlineKeyboardButton("③ 3 year old — $25",        callback_data="red_3")],
        [InlineKeyboardButton("🔀 Mixed random age — $15", callback_data="red_mix")],
        [InlineKeyboardButton("🔙 Back",                    callback_data="back_to_instagram")],
    ])
    await update.callback_query.edit_message_text(
        "👽 *Reddit Accounts*\n\nChoose a batch:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ikb
    )

async def red_1_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'red_1',
        'name':       'Reddit 1 Year Old',
        'unit_price': 8.00,
    }
    await update.callback_query.edit_message_text(
        "👽 *Reddit 1 Year Old*\n\n"
        f"• {DESCRIPTIONS['red_1']}\n"
        "• *Price per account:* `$8.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def red_2_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'red_2',
        'name':       'Reddit 2 Years Old',
        'unit_price': 15.00,
    }
    await update.callback_query.edit_message_text(
        "👽 *Reddit 2 Years Old*\n\n"
        f"• {DESCRIPTIONS['red_2']}\n"
        "• *Price per account:* `$15.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def red_3_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'red_3',
        'name':       'Reddit 3 Years Old',
        'unit_price': 25.00,
    }
    await update.callback_query.edit_message_text(
        "👽 *Reddit 3 Years Old*\n\n"
        f"• {DESCRIPTIONS['red_3']}\n"
        "• *Price per account:* `$25.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

async def red_mix_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data['package'] = {
        'key':        'red_mix',
        'name':       'Reddit Mixed Ages',
        'unit_price': 15.00,
    }
    await update.callback_query.edit_message_text(
        "👽 *Reddit Mixed Ages*\n\n"
        f"• {DESCRIPTIONS['red_mix']}\n"
        "• *Price per account:* `$15.00`\n\n"
        "*Enter the number of accounts you want to purchase:*",
        parse_mode=ParseMode.MARKDOWN
    )

# ——— QUANTITY → SUMMARY → CONFIRM/CANCEL ———

async def handle_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    pkg  = context.user_data.get('package')
    if not pkg or not text.isdigit():
        return

    qty   = int(text)
    unit  = pkg['unit_price'] or 0.0
    total = unit * qty

    # fetch user balance
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute("SELECT balance FROM users WHERE user_id = ?", (update.effective_user.id,))
    row  = c.fetchone()
    conn.close()
    bal  = row[0] if row else 0.0

    receipt = (
        f"*Order Summary*\n\n"
        f"• Package: {pkg['name']}\n"
        f"• Quantity: {qty}\n"
        f"• Unit Price: `${unit:.2f}`\n"
        f"• Total Cost: `${total:.2f}`"
    )

    if total > bal:
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("💵 Deposit", callback_data="deposit")]])
        await update.message.reply_text(
            receipt + "\n\n❌ You have insufficient balance.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb
        )
        context.user_data.clear()
        return

    context.user_data['quantity'] = qty
    context.user_data['total']    = total

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Confirm", callback_data="confirm_purchase"),
        InlineKeyboardButton("❌ Cancel",  callback_data="cancel_purchase")
    ]])
    await update.message.reply_text(
        receipt,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb
    )

async def confirm_purchase_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer("Purchase confirmed")

    pkg   = context.user_data['package']
    qty   = context.user_data['quantity']
    total = context.user_data['total']
    key   = pkg['key']

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute(
        "INSERT INTO orders (user_id, item, amount) VALUES (?, ?, ?)",
        (update.effective_user.id, pkg['name'], total)
    )
    c.execute(
        "UPDATE users SET balance = balance - ? WHERE user_id = ?",
        (total, update.effective_user.id)
    )
    conn.commit()
    conn.close()

    await update.callback_query.edit_message_text(
        f"✅ Your purchase of *{qty}× {pkg['name']}* for *${total:.2f}* is confirmed.",
        parse_mode=ParseMode.MARKDOWN
    )

    user   = update.effective_user
    handle = f"@{user.username}" if user.username else str(user.id)
    await context.bot.send_message(
        OWNER_ID,
        f"🔔 *New Purchase*\n\n"
        f"User `{handle}` bought {qty}× *{pkg['name']}* for `${total:.2f}`.",
        parse_mode=ParseMode.MARKDOWN
    )

    context.job_queue.run_once(
        send_stock_entries,
        when=15,
        chat_id=update.effective_chat.id,
        data={'category': key, 'qty': qty, 'total': total}
    )
    context.user_data.clear()

async def cancel_purchase_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer("Purchase cancelled")
    await update.callback_query.edit_message_text(
        "❌ Your purchase has been cancelled.",
        parse_mode=ParseMode.MARKDOWN
    )
    context.user_data.clear()

# ——— POST‑PURCHASE STOCK DELIVERY ———

async def send_stock_entries(context: ContextTypes.DEFAULT_TYPE):
    job      = context.job
    category = job.data['category']
    qty      = job.data['qty']
    total    = job.data.get('total', 0.0)
    chat_id  = job.chat_id

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute(
        "SELECT id, entry_text FROM stock_entries "
        "WHERE category = ? LIMIT ?",
        (category, qty)
    )
    rows = c.fetchall()
    ids  = [r[0] for r in rows]

    if ids:
        placeholder = ",".join("?" for _ in ids)
        c.execute(
            f"DELETE FROM stock_entries WHERE id IN ({placeholder})",
            ids
        )
        conn.commit()

    for _, entry in rows:
        u, p, e, ep = entry.splitlines()
        await context.bot.send_message(
            chat_id,
            "✅ *Purchase Complete!*\n\n"
            f"👤 Username: `{u}`\n"
            f"🔑 Password: `{p}`\n"
            f"✉️ Email: `{e}`\n"
            f"🔐 Email Pass: `{ep}`\n\n"
            f"💰 Deducted: `${total:.2f}`",
            parse_mode=ParseMode.MARKDOWN
        )

    delivered = len(rows)
    if delivered < qty:
        missing = qty - delivered
        unit_price = total / qty if qty else 0
        refund_amt = missing * unit_price
        c.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (refund_amt, chat_id)
        )
        conn.commit()
        await context.bot.send_message(
            chat_id,
            f"⚠️ Only {delivered} entries were available out of {qty}.\n"
            f"💸 Refunded `${refund_amt:.2f}` for the {missing} missing entries.",
            parse_mode=ParseMode.MARKDOWN
        )
    conn.close()

# ——— REGISTER ALL HANDLERS ———

def register_pricepic_handlers(app):
    mapping = {
        "aged_2013":        aged_2013_cb,
        "aged_2012":        aged_2012_cb,
        "aged_mixed":       aged_mixed_cb,
        "aged_all":         aged_all_cb,
        "f_500":            f_500_cb,
        "f_1k":             f_1k_cb,
        "f_5k":             f_5k_cb,
        "f_10k":            f_10k_cb,
        "insta_brutes":     brutes_cb,
        "insta_warmed":     warmed_cb,
        "snapchat":         snapchat_entry_cb,
        "snap_1":           snap_1_cb,
        "snap_2":           snap_2_cb,
        "snap_3":           snap_3_cb,
        "snap_mix":         snap_mix_cb,
        "reddit":           reddit_entry_cb,
        "red_1":            red_1_cb,
        "red_2":            red_2_cb,
        "red_3":            red_3_cb,
        "red_mix":          red_mix_cb,
        "confirm_purchase": confirm_purchase_cb,
        "cancel_purchase":  cancel_purchase_cb,
    }

    for pattern, handler in mapping.items():
        app.add_handler(CallbackQueryHandler(handler, pattern=f"^{pattern}$"))

    app.add_handler(
        MessageHandler(filters.Regex(r"^\d+$"), handle_quantity)
    )
