import sqlite3
from telegram import Update
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)

DB_PATH  = "partner.db"
ADMIN_ID = 6434893178  # your Telegram user ID for admin commands

def init_redeem_db():
    """Ensure coupons and coupon_redemptions exist and coupons has the right columns."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # 0) Create coupons table if it doesn't exist
    c.execute("""
    CREATE TABLE IF NOT EXISTS coupons (
        code         TEXT    PRIMARY KEY,
        amount       REAL    NOT NULL DEFAULT 0,
        uses_allowed INTEGER NOT NULL DEFAULT -1,
        is_active    INTEGER NOT NULL DEFAULT 1
    )""")

    # 1) Track which users have claimed which codes
    c.execute("""
    CREATE TABLE IF NOT EXISTS coupon_redemptions (
        code      TEXT,
        user_id   INTEGER,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (code, user_id)
    )""")

    # (If you ever need to ALTER in the future, you can still check PRAGMA here)
    conn.commit()
    conn.close()


async def create_redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin only: /createredeem CODE AMOUNT MAX_USERS"""
    if update.effective_user.id != ADMIN_ID:
        return await update.message.reply_text("❌ You’re not allowed to do that.")

    if len(context.args) != 3:
        return await update.message.reply_text("Usage: /createredeem <code> <amount> <max_users>")

    code = context.args[0].strip()
    try:
        amount = float(context.args[1])
        max_users = int(context.args[2])
    except ValueError:
        return await update.message.reply_text("❌ Amount must be a number and max_users an integer.")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO coupons
           (code, amount, uses_allowed, is_active)
        VALUES (?,    ?,      ?,           1)
    """, (code, amount, max_users))
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"✅ Created `{code}`:\n"
        f"• Amount: `${amount:.2f}`\n"
        f"• Max users: {max_users}",
        parse_mode="Markdown"
    )


async def _process_claim(update: Update, context: ContextTypes.DEFAULT_TYPE, code: str):
    """
    Shared claim logic: takes a raw code and either credits the user
    or explains why it can't be claimed.
    """
    user_id = update.effective_user.id
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # 1) Lookup coupon
    c.execute("SELECT amount, uses_allowed, is_active FROM coupons WHERE code = ?", (code,))
    row = c.fetchone()
    if not row:
        await update.message.reply_text("❌ Invalid redeem code.")
        conn.close()
        return
    amount, uses_allowed, is_active = row

    if not is_active:
        await update.message.reply_text("❌ This code is no longer active.")
        conn.close()
        return

    # 2) Has this user already claimed?
    c.execute("SELECT 1 FROM coupon_redemptions WHERE code = ? AND user_id = ?", (code, user_id))
    if c.fetchone():
        await update.message.reply_text("❌ You have already claimed this code.")
        conn.close()
        return

    # 3) Total‐use limit?
    if uses_allowed >= 0:
        c.execute("SELECT COUNT(*) FROM coupon_redemptions WHERE code = ?", (code,))
        used = c.fetchone()[0]
        if used >= uses_allowed:
            c.execute("UPDATE coupons SET is_active = 0 WHERE code = ?", (code,))
            conn.commit()
            await update.message.reply_text("❌ This code has already been fully claimed.")
            conn.close()
            return

    # 4) All good: credit & record
    c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    c.execute("INSERT INTO coupon_redemptions (code, user_id) VALUES (?, ?)", (code, user_id))

    # 5) Deactivate if that was last claim
    if uses_allowed >= 0:
        c.execute("SELECT COUNT(*) FROM coupon_redemptions WHERE code = ?", (code,))
        if c.fetchone()[0] >= uses_allowed:
            c.execute("UPDATE coupons SET is_active = 0 WHERE code = ?", (code,))

    conn.commit()
    conn.close()

    await update.message.reply_text(f"✅ Redeem code claimed! `${amount:.2f}` added to your balance.")


async def claim_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User runs `/claim <code>`"""
    if len(context.args) != 1:
        return await update.message.reply_text("Usage: /claim <redeem_code>")
    code = context.args[0].strip()
    await _process_claim(update, context, code)


async def redeem_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    If the user has tapped "Redeem Coupon" (we'll set a flag),
    treat their next free‐text as a coupon code.
    """
    if not context.user_data.get("awaiting_redeem"):
        return  # ignore other texts

    code = update.message.text.strip()
    context.user_data.pop("awaiting_redeem", None)
    await _process_claim(update, context, code)


def register_redeem_handlers(app):
    """Call me once during startup."""
    init_redeem_db()
    # admin
    app.add_handler(CommandHandler("createredeem", create_redeem))
    # slash‐claim
    app.add_handler(CommandHandler("claim", claim_command))
    # free‐text after "Redeem Coupon"
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, redeem_text_handler), group=1)
