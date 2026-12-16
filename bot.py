
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 8574038586

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! پیامت رو بفرست، به دست مدیر می‌رسونم.")

async def receive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    keyboard = [[
        InlineKeyboardButton("پاسخ دادن", callback_data=f"reply:{chat_id}"),
        InlineKeyboardButton("بی‌پاسخ", callback_data="ignore")
    ]]

    await context.bot.send_message(
        OWNER_ID,
        f"📩 پیام جدید\nنام: {user.full_name}\nآیدی: {user.id}\nیوزرنیم: @{user.username or 'ندارد'}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    await update.message.copy(chat_id=OWNER_ID)

    await update.message.reply_text("پیامت دریافت شد ❤️")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != OWNER_ID:
        return

    if query.data == "ignore":
        await query.edit_message_text("پیام بدون پاسخ باقی ماند.")
        return

    chat_id = int(query.data.split(":")[1])
    context.user_data["reply_to"] = chat_id
    await query.message.reply_text("پاسخت رو ارسال کن:")

async def owner_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    chat_id = context.user_data.get("reply_to")
    if not chat_id:
        return

    await update.message.copy(chat_id=chat_id)
    context.user_data.pop("reply_to", None)
    await update.message.reply_text("✅ پاسخ ارسال شد.")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND & filters.User(OWNER_ID), owner_reply))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, receive))
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
