import sqlite3
import datetime
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler
from telegram.error import BadRequest

# ===== [CONFIG] =====
TOKEN = "7998993574:AAH4JRZHAJCnjfiMuBjf8M-eoGxNoBx0C-8"
ADMIN_ID = 5827323599  
SUPPORT_LINK = "https://t.me/Endroooooooooo"
LOG_GROUP_ID = -1003557722132 
CHANNEL_ID = "@justlogfordata" # আপনার নতুন জয়েন লিংক ইউজারনেম
JOIN_LINK = "https://t.me/justlogfordata"

# ===== [DATABASE SETUP] =====
conn = sqlite3.connect("bot_db.sqlite", check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS users(user_id INTEGER PRIMARY KEY, balance REAL DEFAULT 0.0)")
c.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price REAL)")
c.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, item_name TEXT, status TEXT, deliv_info TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
conn.commit()

c.execute("INSERT OR IGNORE INTO settings VALUES ('bkash', '017XXXXXXXX')")
c.execute("INSERT OR IGNORE INTO settings VALUES ('nagad', '018XXXXXXXX')")
c.execute("INSERT OR IGNORE INTO settings VALUES ('bot_status', 'ON')")
conn.commit()

# ===== [FORCED JOIN CHECK FUNCTION] =====
async def is_joined(uid, context):
    if uid == ADMIN_ID: return True
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_ID, user_id=uid)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except:
        return False

def get_settings():
    c.execute("SELECT key, value FROM settings")
    return dict(c.fetchall())

def hide_data(data):
    d_str = str(data)
    if len(d_str) > 6:
        return f"{d_str[:3]}xxxx{d_str[-3:]}"
    return "xxxx" + d_str[-2:]

# ===== [KEYBOARDS] =====
def main_menu(uid):
    keyboard = [["🛒 Buy", "💰 Balance"], ["📥 Deposit", "👤 Account"], ["📦 Track Order", "☎️ Support"]]
    if uid == ADMIN_ID: keyboard.append(["🛠 Admin Panel"])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def admin_menu():
    sets = get_settings()
    status_icon = "🟢" if sets['bot_status'] == 'ON' else "🔴"
    return ReplyKeyboardMarkup([
        ["➕ Add Item", "❌ Remove Item"], 
        ["📋 User List", "📢 Broadcast"], 
        ["⚙️ Payment Method", f"{status_icon} Bot: {sets['bot_status']}"],
        ["💰 Reset All Balance", "🏠 Home"]
    ], resize_keyboard=True)

# ===== [HANDLERS] =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    
    if not await is_joined(uid, context):
        btn = InlineKeyboardMarkup([[InlineKeyboardButton("Join Group 📢", url=JOIN_LINK)]])
        return await update.message.reply_text("❌ আমাদের গ্রুপে জয়েন না করলে আপনি বটটি ব্যবহার করতে পারবেন না।", reply_markup=btn)

    c.execute("INSERT OR IGNORE INTO users(user_id) VALUES(?)", (uid,))
    conn.commit()
    await update.message.reply_text("🤖 Welcome to Shop Bot", reply_markup=main_menu(uid))

async def handle_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text
    state = context.user_data.get('state')
    sets = get_settings()

    # Join Check
    if not await is_joined(uid, context):
        btn = InlineKeyboardMarkup([[InlineKeyboardButton("Join Group 📢", url=JOIN_LINK)]])
        return await update.message.reply_text("⚠️ বট ব্যবহার করতে হলে জয়েন করা বাধ্যতামূলক!", reply_markup=btn)

    all_buttons = ["🛒 Buy", "💰 Balance", "📥 Deposit", "👤 Account", "📦 Track Order", "☎️ Support", "🛠 Admin Panel", "➕ Add Item", "❌ Remove Item", "📋 User List", "📢 Broadcast", "⚙️ Payment Method", "💰 Reset All Balance", "🏠 Home"]
    
    if text in all_buttons or (text and "Bot:" in text):
        context.user_data.clear()
        
        if text == "💰 Balance":
            c.execute("SELECT balance FROM users WHERE user_id=?", (uid,))
            bal = c.fetchone()[0]
            return await update.message.reply_text(f"💰 **Current Balance:** {bal} TK")

        if text == "👤 Account":
            c.execute("SELECT balance FROM users WHERE user_id=?", (uid,))
            bal = c.fetchone()[0]
            return await update.message.reply_text(f"👤 **Account Info**\n\n🆔 User ID: `{uid}`\n💰 Balance: {bal} TK", parse_mode="Markdown")

        if text == "🛒 Buy":
            c.execute("SELECT name, price, id FROM items"); items = c.fetchall()
            if not items: return await update.message.reply_text("Shop Empty.")
            btn = [[InlineKeyboardButton(f"{i[0]} - {i[1]} Tk", callback_data=f"buy_{i[2]}")] for i in items]
            return await update.message.reply_text("Select Product:", reply_markup=InlineKeyboardMarkup(btn))

        if text == "📥 Deposit":
            context.user_data['state'] = 'WAIT_DEP_AMT'
            return await update.message.reply_text(f"📥 **Payment Numbers:**\nBkash: `{sets['bkash']}`\nNagad: `{sets['nagad']}`\n\nEnter Amount:")

        if text == "📦 Track Order":
            c.execute("SELECT id, item_name, status, deliv_info FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 5", (uid,))
            rows = c.fetchall()
            if not rows: return await update.message.reply_text("No orders.")
            msg = "📦 **History:**\n\n"
            for r in rows:
                msg += f"🆔 Order: #{r[0]} | {r[1]}\n🚦 Status: {r[2]}\n"
                if r[3]: msg += f"🔑 Data: `{r[3]}`\n"
                msg += "------------------\n"
            return await update.message.reply_text(msg, parse_mode="Markdown")

        if text == "☎️ Support":
            btn = InlineKeyboardMarkup([[InlineKeyboardButton("Contact Admin 💬", url=SUPPORT_LINK)]])
            return await update.message.reply_text("Support-er jonno click korun:", reply_markup=btn)

        if text == "🏠 Home":
            return await update.message.reply_text("🏠 Main Menu", reply_markup=main_menu(uid))

        if uid == ADMIN_ID:
            if text == "🛠 Admin Panel": return await update.message.reply_text("🛠 Admin Panel", reply_markup=admin_menu())
            if text == "➕ Add Item":
                context.user_data['state'] = 'WAIT_ADD_ITEM'
                return await update.message.reply_text("Format: `Name/Price` (Ex: Netflix/500)")
            if text == "❌ Remove Item":
                c.execute("SELECT name, price, id FROM items"); items = c.fetchall()
                if not items: return await update.message.reply_text("No items found.")
                btn = [[InlineKeyboardButton(f"❌ {i[0]} ({i[1]} Tk)", callback_data=f"rem_{i[2]}")] for i in items]
                return await update.message.reply_text("Select an item to remove:", reply_markup=InlineKeyboardMarkup(btn))
            if text == "📋 User List":
                c.execute("SELECT user_id, balance FROM users"); usrs = c.fetchall()
                msg = "📋 Users:\n" + "\n".join([f"`{u[0]}` | {u[1]} Tk" for u in usrs])
                return await update.message.reply_text(msg, parse_mode="Markdown")
            if text == "📢 Broadcast":
                context.user_data['state'] = 'WAIT_BC'
                return await update.message.reply_text("Enter message for all users:")
            if text == "⚙️ Payment Method":
                btn = InlineKeyboardMarkup([[InlineKeyboardButton("Edit Bkash", callback_data="set_bk"), InlineKeyboardButton("Edit Nagad", callback_data="set_ng")]])
                return await update.message.reply_text(f"Bkash: {sets['bkash']}\nNagad: {sets['nagad']}", reply_markup=btn)
            if "Bot:" in text:
                new_st = "OFF" if sets['bot_status'] == "ON" else "ON"
                c.execute("UPDATE settings SET value=? WHERE key='bot_status'", (new_st,)); conn.commit()
                return await update.message.reply_text(f"✅ Bot is now {new_st}", reply_markup=admin_menu())
            if text == "💰 Reset All Balance":
                c.execute("UPDATE users SET balance = 0.0"); conn.commit()
                return await update.message.reply_text("✅ All balances reset.")

    # State Handling
    if state:
        if state == 'WAIT_ADD_ITEM' and uid == ADMIN_ID:
            try:
                n, p = text.split("/")
                c.execute("INSERT INTO items(name, price) VALUES(?,?)", (n.strip(), float(p.strip())))
                conn.commit(); context.user_data.clear()
                return await update.message.reply_text(f"✅ {n} Added Successfully.")
            except: return await update.message.reply_text("❌ Error! Use: Name/Price")

        elif state == 'WAIT_BC' and uid == ADMIN_ID:
            c.execute("SELECT user_id FROM users"); all_u = c.fetchall()
            for u in all_u:
                try: await context.bot.send_message(u[0], f"📢 **Notice:**\n\n{text}")
                except: pass
            context.user_data.clear()
            return await update.message.reply_text("✅ Broadcast Finished.")

        elif state == 'WAIT_DEP_AMT':
            context.user_data.update({'amt': text, 'state': 'WAIT_DEP_NUM'})
            return await update.message.reply_text("আপনার পেমেন্ট নম্বর দিন:")
        
        elif state == 'WAIT_DEP_NUM':
            context.user_data.update({'sender': text, 'state': 'WAIT_TRX'})
            return await update.message.reply_text("আপনার TrxID দিন:")
        
        elif state == 'WAIT_TRX':
            context.user_data.update({'trx': text, 'state': 'WAIT_PROOF'})
            return await update.message.reply_text("পেমেন্ট স্ক্রিনশট পাঠান:")

        elif state.startswith('DELIV_'):
            _, target_id, oid = state.split('_')
            c.execute("UPDATE orders SET status='Delivered', deliv_info=? WHERE id=?", (text, oid))
            conn.commit()
            try: await context.bot.send_message(target_id, f"🎁 **Item Delivered!**\nOrder: #{oid}\nData: `{text}`", parse_mode="Markdown")
            except: pass
            context.user_data.clear()
            return await update.message.reply_text(f"✅ Order #{oid} Delivered.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not await is_joined(uid, context): return
    if context.user_data.get('state') == 'WAIT_PROOF':
        u_data = context.user_data
        img = update.message.photo[-1].file_id
        btn = InlineKeyboardMarkup([[InlineKeyboardButton("Approve ✅", callback_data=f"ap_{uid}_{u_data['amt']}_{u_data['trx']}"), InlineKeyboardButton("Reject ❌", callback_data=f"rj_{uid}")]])
        await context.bot.send_photo(ADMIN_ID, img, caption=f"Deposit Request\nUser: {uid}\nAmt: {u_data['amt']}\nTrx: {u_data['trx']}", reply_markup=btn)
        await update.message.reply_text("✅ এডমিনের কাছে পাঠানো হয়েছে।")
        context.user_data.clear()

async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query; d = query.data; await query.answer()
    now = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")

    if d == "set_bk":
        context.user_data['state'] = 'WAIT_BK_NUM'
        await query.message.reply_text("Enter New Bkash Number:")
    elif d == "set_ng":
        context.user_data['state'] = 'WAIT_NG_NUM'
        await query.message.reply_text("Enter New Nagad Number:")
    
    elif d.startswith("ap_"):
        _, uid, amt, trx = d.split("_")
        c.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (float(amt), int(uid)))
        conn.commit()
        try: await query.edit_message_caption("Approved ✅")
        except: pass
        log = (f"✅ **New Deposit Approved!**\n\n👤 **User:** {hide_data(uid)}\n🔑 **TrxID:** {hide_data(trx)}\n💰 **Amount:** {amt} TK\n📅 **Date:** {now}\n✅ **Status:** Completed")
        await context.bot.send_message(LOG_GROUP_ID, log, parse_mode="Markdown")
        await context.bot.send_message(uid, f"✅ Deposit Approved! {amt} TK added.")

    elif d.startswith("rj_"):
        uid = d.split("_")[1]
        try: await query.edit_message_caption("Rejected ❌")
        except: pass
        await context.bot.send_message(uid, "❌ Deposit rejected.")

    elif d.startswith("buy_"):
        iid = d.split("_")[1]
        c.execute("SELECT name, price FROM items WHERE id=?", (iid,)); item = c.fetchone()
        c.execute("SELECT balance FROM users WHERE user_id=?", (query.from_user.id,)); bal = c.fetchone()[0]
        if bal < item[1]: return await query.answer("No Balance!", show_alert=True)
        c.execute("UPDATE users SET balance = balance - ? WHERE user_id=?", (item[1], query.from_user.id))
        c.execute("INSERT INTO orders(user_id, item_name, status) VALUES(?,?,?)", (query.from_user.id, item[0], 'Pending'))
        conn.commit(); oid = c.lastrowid
        p_log = (f"🎉 **New Purchase**\n\n📦 **Product:** {item[0]}\n📊 **Quantity:** 1\n💵 **Price:** {item[1]} TK\n💰 **Total:** {item[1]} TK\n👤 **User ID:** {hide_data(query.from_user.id)}\n📋 **Order ID:** xxxxx{oid}d1e6\n📅 **Date:** {now}")
        await context.bot.send_message(LOG_GROUP_ID, p_log, parse_mode="Markdown")
        btn = InlineKeyboardMarkup([[InlineKeyboardButton("🚚 Deliver", callback_data=f"dv_{query.from_user.id}_{oid}")]])
        await context.bot.send_message(ADMIN_ID, f"🛒 New Order: #{oid}\nItem: {item[0]}", reply_markup=btn)
        await query.edit_message_text(f"✅ Ordered! ID: #{oid}")

    elif d.startswith("dv_"):
        _, uid, oid = d.split("_")
        context.user_data['state'] = f"DELIV_{uid}_{oid}"
        await context.bot.send_message(ADMIN_ID, f"Enter Delivery Data for #{oid}:")

    elif d.startswith("rem_"):
        c.execute("DELETE FROM items WHERE id=?", (d.split("_")[1],)); conn.commit()
        await query.message.edit_text("✅ Deleted.")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_messages))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(CallbackQueryHandler(callback))
app.run_polling()
