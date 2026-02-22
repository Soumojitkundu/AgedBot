import sqlite3
import logging
from telegram import Update
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)
from functools import wraps

DB_PATH   = "partner.db"
# Replace with your actual Telegram user IDs who are allowed to run admin commands
ADMIN_IDS = [6434893178]


def init_admin_db():
    """Create config table and default bot_enabled flag."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS config (
        key   TEXT PRIMARY KEY,
        value TEXT
    )""")
    c.execute("INSERT OR IGNORE INTO config (key, value) VALUES ('bot_enabled', 'true')")
    conn.commit()
    conn.close()


def require_admin(fn):
    """Decorator to restrict access to ADMIN_IDS."""
    @wraps(fn)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user.id not in ADMIN_IDS:
            await update.message.reply_text("❌ You are not authorized to use this command.")
            return
        return await fn(update, context)
    return wrapped


@require_admin
async def boton(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enable the bot (allow orders)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE config SET value='true' WHERE key='bot_enabled'")
    conn.commit()
    conn.close()
    await update.message.reply_text("✅ Bot is now *ON*.", parse_mode="Markdown")


@require_admin
async def botoff(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Disable the bot instantly."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE config SET value='false' WHERE key='bot_enabled'")
    conn.commit()
    conn.close()
    await update.message.reply_text("⛔️ Bot is now *OFF*.", parse_mode="Markdown")


@require_admin
async def addbalance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Usage: /addbalance <user_id> <amount>"""
    if len(context.args) != 2:
        return await update.message.reply_text("Usage: /addbalance <user_id> <amount>")

    try:
        user_id = int(context.args[0])
        amt     = float(context.args[1])
    except ValueError:
        return await update.message.reply_text("❌ <user_id> must be an integer and <amount> a number.")

    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    # ensure the user exists
    c.execute("""
      INSERT OR IGNORE INTO users (user_id, username, coupon, referral_code)
      VALUES (?, '', '', ?)
    """, (user_id, f"r_{user_id}"))

    # now add the balance
    c.execute(
        "UPDATE users SET balance = balance + ? WHERE user_id = ?",
        (amt, user_id)
    )

    if c.rowcount:
        conn.commit()
        await update.message.reply_text(f"✅ Added `${amt:.2f}` to user `{user_id}`.")
    else:
        await update.message.reply_text("❌ User ID not found—this should never happen now.")
    conn.close()


# ——— New Broadcast Feature ———

@require_admin
async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin-only: start a broadcast session."""
    context.user_data['awaiting_broadcast'] = True
    await update.message.reply_text(
        "📢 *Broadcast Mode*\n\n"
        "Send me the message you want to broadcast to _all_ users.",
        parse_mode="Markdown"
    )


async def broadcast_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """If awaiting_broadcast, forward the incoming text to all users."""
    if not context.user_data.get('awaiting_broadcast'):
        return

    text = update.message.text
    context.user_data.pop('awaiting_broadcast', None)

    # fetch all user_ids
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    c.execute("SELECT user_id FROM users")
    rows = c.fetchall()
    conn.close()

    sent = 0
    for (user_id,) in rows:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=text,
                parse_mode="Markdown"
            )
            sent += 1
        except Exception:
            continue

    # let admin know how many got it
    await update.message.reply_text(f"✅ Broadcast delivered to {sent} users.")


def register_admin_handlers(app):
    """Call this once, after building your `app`."""
    init_admin_db()

    app.add_handler(CommandHandler("boton",      boton))
    app.add_handler(CommandHandler("botoff",     botoff))
    app.add_handler(CommandHandler("addbalance", addbalance))

    # broadcast handlers
    app.add_handler(CommandHandler("broadcast", broadcast_command))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast_message_handler),
        group=1
    )
