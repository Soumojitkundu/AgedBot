# history.py

import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler

DB_PATH = "partner.db"
ADMIN_ID = 6434893178  # ← replace with your admin’s Telegram user ID

async def send_history(chat_id, bot, user_id: int, page: int):
    offset = (page - 1) * 5
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT id, item, amount, timestamp
          FROM orders
         WHERE user_id = ?
         ORDER BY timestamp DESC
         LIMIT 5 OFFSET ?
    """, (user_id, offset))
    rows = c.fetchall()
    conn.close()

    if not rows:
        await bot.send_message(chat_id=chat_id, text="ℹ️ No orders found.")
        return

    lines = [f"✅ #{oid} • {item} • ${amt:.2f} • {ts}"
             for (oid, item, amt, ts) in rows]
    text = "📜 *Your Order History*\n\n" + "\n".join(lines)

    # pagination buttons
    buttons = []
    if page > 1:
        buttons.append(InlineKeyboardButton("◀️ Prev", callback_data=f"hist_prev_{page-1}"))
    buttons.append(InlineKeyboardButton(f"Page {page}", callback_data="noop"))
    if len(rows) == 5:
        buttons.append(InlineKeyboardButton("Next ▶️", callback_data=f"hist_next_{page+1}"))

    markup = InlineKeyboardMarkup([buttons])
    await bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode="Markdown",
        reply_markup=markup
    )

async def history_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_history(update.effective_chat.id, context.bot, update.effective_user.id, page=1)

async def history_page_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    data = update.callback_query.data
    if data == "noop":
        return

    _, direction, page_str = data.split("_")
    new_page = int(page_str)
    # delete the old message and resend
    await context.bot.delete_message(
        chat_id=update.effective_chat.id,
        message_id=update.callback_query.message.message_id
    )
    await send_history(update.effective_chat.id, context.bot,
                       update.effective_user.id, page=new_page)

async def notify_admin_of_order(context, user_id: int, item: str, amount: float, ts: str):
    text = (
        f"🛒 *New Order*\n"
        f"• User: `{user_id}`\n"
        f"• Item: {item}\n"
        f"• Amount: ${amount:.2f}\n"
        f"• Time: {ts}"
    )
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=text,
        parse_mode="Markdown"
    )

def register_history_handlers(app):
    """Call this in your main after creating `app`."""
    app.add_handler(CommandHandler("history", history_cmd))
    app.add_handler(
        CallbackQueryHandler(history_page_cb, pattern=r"^hist_(prev|next)_\d+$")
    )
