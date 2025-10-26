import logging
from telegram import Update, InlineQueryResultArticle, InputTextMessageContent
from telegram.ext import filters, MessageHandler, ApplicationBuilder, CommandHandler, ContextTypes, InlineQueryHandler
import re
import os

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

start_text = """Bem\-vindo ao meu primeiro robô do Telegram 😁  
Por enquanto, tenho os seguintes comandos:  

\- /start: Mostra esta mensagem  
\- /send: Manda uma mensagem para um canal. Ex: "/send teste". O canal enviado atualmente é o canal de testes. 
Você também pode enviar uma mensagem pra mim e depois encaminhá-la para o grupo. Para isso, basta responder a mensagem com "/send" (somente)

Isso é tudo por enquanto, mas estou em constante evolução e logo vou estar ~dominando o mundo~ fazendo coisas incríveis\!"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text=start_text, parse_mode="MarkdownV2")

allowed_users = [566156418, 1843046822]
chat_id = -4810904342

async def send_to_chat(message, context: ContextTypes.DEFAULT_TYPE, custom_message=None):
    if message.from_user.id in allowed_users:
        if "/send" in message.text or "/bdmessage" in message.text:
            message = message.reply_to_message
        if message.text is not None:
            if custom_message is None:
                text = message.text.replace("/send ", "")
            else:
                text = custom_message
            await context.bot.send_message(chat_id=chat_id, text=text)
        if message.photo is not None:
            if custom_message is not None:
                caption = custom_message
            elif message.caption is None:
                caption = ""
            else:
                caption = message.caption

            file_id = message.photo[0].file_id

            await context.bot.send_photo(chat_id=chat_id, photo=file_id, caption=caption, parse_mode="MarkdownV2")

async def send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_to_chat(update.message, context)

async def bdmessage(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if "@" in update.message.text:
        user = re.search("@.*", update.message.text).group(0)
    elif ":" in update.message.text:
        name = re.search("\s.*:", update.message.text).group(0).replace(":", "").strip()
        user_id = re.search(":[0-9]*", update.message.text).group(0).replace(":", "")
        user = f"[{name}](tg://user?id={user_id})"
    else:
        user = "Botequeiro"

    std_message = f"🤖 Alerta de aniversário detectado no Boteco\! 🎂 {user}, parabéns\! Hora de levantar o copo e celebrar\! 🍻"

    await send_to_chat(update.message, context, std_message)

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Não entendi esse comando")

def read_token(file_name):
    """
    Reads the content of a file containing the bot token.
    """
    base_path = os.path.dirname(__file__)
    secret_path = os.path.join(base_path, file_name)
    try:
        with open(secret_path, 'r') as f:
            secret_value = f.read().strip()
        return secret_value
    except FileNotFoundError:
        print(f"File not found at {secret_path}")
        return None
    except Exception as e:
        print(f"Error reading secret file: {e}")
        return None

if __name__ == '__main__':
    application = ApplicationBuilder().token(read_token("bot_token.txt")).build()

    start_handler = CommandHandler('start', start)
    send_handler = CommandHandler('send', send)
    bdmessage_handler = CommandHandler('bdmessage', bdmessage)
    unknown_handler = MessageHandler(filters.COMMAND, unknown)

    application.add_handler(start_handler)
    application.add_handler(send_handler)
    application.add_handler(bdmessage_handler)
    application.add_handler(unknown_handler)

    application.run_polling()