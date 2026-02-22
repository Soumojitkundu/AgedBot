import sqlite3
import json
import requests
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import CallbackContext

# ——— CONFIG ———
merchant_key  = "MOZOOJ-DNJLDM-QMNGYC-JB39BK"
database_dice = "deposit.db"

# ——— DATABASE SETUP ———
def init_deposit_db():
    """Ensure the wallet table exists."""
    conn = sqlite3.connect(database_dice, check_same_thread=False)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS wallet (
            ID      INTEGER PRIMARY KEY,
            balance REAL    DEFAULT 0,
            code    TEXT    DEFAULT '0'
        )
    ''')
    conn.commit()
    conn.close()

# ——— /depo COMMAND ———
async def deposit_command(update: Update, context: CallbackContext) -> None:
    """Handles the /depo command."""
    bot_username = context.bot.username

    if update.message.chat.type in ["group", "supergroup"]:
        keyboard = [
            [InlineKeyboardButton("💳 Deposit", url=f"https://t.me/{bot_username}?start=deposit")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "To deposit funds, click below and follow instructions in my DMs.",
            reply_markup=reply_markup
        )
    else:
        keyboard = [
            [InlineKeyboardButton("Ethereum",   callback_data="ETH")],
            [InlineKeyboardButton("Litecoin",   callback_data="LTC"),
             InlineKeyboardButton("Tron TRC20", callback_data="TRX")],
            [InlineKeyboardButton("USDT BEP20", callback_data="USDT"),
             InlineKeyboardButton("BNB BEP20",  callback_data="BNB")],
            [InlineKeyboardButton("USDC ERC20", callback_data="USDC")],
            [InlineKeyboardButton("Toncoin",    callback_data="TON"),
             InlineKeyboardButton("🔙 Back",     callback_data="main_menu")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "Please choose the coin you'd like to deposit.",
            reply_markup=reply_markup
        )

# ——— CALLBACK HANDLER ———
async def deposit_callback_handler(update: Update, context: CallbackContext) -> None:
    """Handles all callback_data for deposit / currency selection."""
    query = update.callback_query
    a = query.data
    msg_id = query.message.message_id
    user_id = update.effective_user.id

    # MAIN MENU: clear buttons
    if a == "main_menu":
        disable_buttons(query.message.chat_id, msg_id, context)
        return

    # SHOW CURRENCY OPTIONS
    if a == "deposit":
        keyboard = [
            [InlineKeyboardButton("Litecoin",   callback_data="LTC")],
            [InlineKeyboardButton("Ethereum",   callback_data="ETH"),
             InlineKeyboardButton("Tron TRC20", callback_data="TRX")],
            [InlineKeyboardButton("USDT BEP20", callback_data="USDT"),
             InlineKeyboardButton("BNB BEP20",  callback_data="BNB")],
            [InlineKeyboardButton("USDC ERC20", callback_data="USDC")],
            [InlineKeyboardButton("Toncoin",    callback_data="TON"),
             InlineKeyboardButton("🔙 Back",     callback_data="main_menu")],
        ]
        await query.answer()
        await context.bot.send_message(
            chat_id=user_id,
            text="Select the coin you'd like to deposit:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    # HANDLE COIN SELECTION
    if a in ("LTC","ETH","TRX","USDT","BNB","USDC","TON"):
        await query.answer()
        await context.bot.delete_message(chat_id=user_id, message_id=msg_id)

        # request a new static deposit address
        url = 'https://api.oxapay.com/merchants/request/staticaddress'
        data = {'merchant': merchant_key, 'currency': a}
        try:
            resp   = requests.post(url, data=json.dumps(data), timeout=10)
            result = resp.json()
            addr   = result['address']
        except Exception as e:
            logging.error(f"Deposit address request failed: {e}")
            await context.bot.send_message(chat_id=user_id, text="❌ Failed to get deposit address; try again later.")
            return

        # upsert into wallet table
        conn   = sqlite3.connect(database_dice)
        cursor = conn.cursor()
        cursor.execute("SELECT ID FROM wallet WHERE ID = ?", (user_id,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO wallet (ID, balance, code) VALUES (?, 0, ?)",
                (user_id, addr)
            )
        else:
            cursor.execute(
                "UPDATE wallet SET code = ? WHERE ID = ?",
                (addr, user_id)
            )
        conn.commit()
        conn.close()

        # schedule auto-revoke in 1h
        context.job_queue.run_once(
            revoke,
            when=3600,
            name=f"{addr}-{user_id}"
        )

        # send the user their address
        crypto_names = {
            "ETH": "Ethereum (ERC20)",
            "LTC": "Litecoin",
            "TRX": "Tron TRC20",
            "TON": "Toncoin (TON)",
            "USDT":"USDT BEP20",
            "BNB": "BNB BEP20",
            "USDC":"USDC ERC20",
        }
        text = (
            f"💳 *{crypto_names[a]} Deposit*\n\n"
            f"Transfer to this address (expires in 1 hour):\n\n"
            f"`{addr}`\n\n"
            "We'll credit your balance automatically upon receipt."
        )
        kb = [[InlineKeyboardButton("🔙 Back", callback_data="main_menu")]]
        await context.bot.send_message(
            chat_id=user_id,
            text=text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(kb)
        )

# ——— UTILITY TO DISABLE BUTTONS ———
def disable_buttons(chat_id: int, message_id: int, context: CallbackContext) -> None:
    try:
        context.bot.edit_message_reply_markup(chat_id=chat_id, message_id=message_id, reply_markup=None)
    except Exception as e:
        logging.error(f"Could not disable buttons: {e}")

# ——— AUTO-REVOKE UNUSED ADDRESS ———
async def revoke(context: CallbackContext) -> None:
    job = context.job
    addr, uid = job.name.split("-", 1)
    conn = sqlite3.connect(database_dice)
    conn.execute("UPDATE wallet SET code = '0' WHERE ID = ?", (int(uid),))
    conn.commit()
    conn.close()
    try:
        requests.post(
            'https://api.oxapay.com/merchants/revoke/staticaddress',
            data=json.dumps({'merchant': merchant_key, 'address': addr}),
            timeout=10
        )
    except Exception:
        pass
    try:
        await context.bot.send_message(chat_id=int(uid), text="❗️ Deposit address expired.")
    except Exception:
        pass

# ——— BACKGROUND DEPOSIT CHECKER ———
async def send_message(context: CallbackContext) -> None:
    """Job that runs every minute to pull in new deposits."""
    logger = logging.getLogger(__name__)
    conn   = sqlite3.connect(database_dice)
    cursor = conn.cursor()
    cursor.execute("SELECT code, ID FROM wallet")
    wallets = cursor.fetchall()

    for addr, user_id in wallets:
        if addr and addr != "0":
            try:
                url  = 'https://api.oxapay.com/merchants/list'
                data = {'merchant': merchant_key, 'address': addr}
                r    = requests.post(url, data=json.dumps(data), timeout=10)
                r.raise_for_status()
                res  = r.json().get("data", [])
                if res:
                    tx = res[0]
                    amt = float(tx.get("payAmount", 0))
                    cur = tx.get("payCurrency")
                    if cur != "USDT":
                        conv = requests.post(
                            'https://api.oxapay.com/merchants/exchange/calculate',
                            data=json.dumps({
                                'amount':      amt,
                                'fromCurrency': cur,
                                'toCurrency':  'USDT'
                            }),
                            timeout=10
                        ).json()
                        toam = float(conv.get("toAmount", 0))
                    else:
                        toam = amt

                    cursor.execute("SELECT balance FROM wallet WHERE ID = ?", (user_id,))
                    row = cursor.fetchone()
                    if row:
                        new_bal = row[0] + toam
                        cursor.execute(
                            "UPDATE wallet SET balance = ?, code = '0' WHERE ID = ?",
                            (new_bal, user_id)
                        )
                        conn.commit()
                        await context.bot.send_message(
                            chat_id=user_id,
                            text=(
                                f"✅ *Deposit Confirmed!*\n\n"
                                f"You've deposited `${toam:.2f}` and your new balance is `${new_bal:.2f}`."
                            ),
                            parse_mode=ParseMode.MARKDOWN
                        )
            except Exception as e:
                logger.error(f"Error checking deposit for {addr}: {e}")
    conn.close()
