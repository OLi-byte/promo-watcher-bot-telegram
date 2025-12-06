from telethon import TelegramClient, events
from notify_email import notify_email
from dotenv import load_dotenv
import asyncio
import logging
import os

# === LOGGING ===
logging.basicConfig(
    filename="bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

load_dotenv()

api_id = os.getenv("API_ID")
api_hash = os.getenv("API_HASH")
groups_id = [
    int(g.strip()) if g.strip().lstrip("-").isdigit() else g.strip()
    for g in os.getenv("GROUP_ID").split(",")
]
keywords = [k.strip().lower() for k in os.getenv("KEYWORD").split(",")]

async def main(): 
    client = TelegramClient('session_data/anon', api_id, api_hash)
    await client.start()

    @client.on(events.NewMessage(chats=groups_id))
    async def handler(event):
        message_text = event.message.text.lower()
        sender = event.chat.title

        for keyword in keywords:
            if keyword in message_text:
                response_message = f"Promoção encontrada no grupo {sender}:\n\n{message_text}"
                await client.send_message("me", response_message)

                notify_email(subject=f"Promoção no grupo {sender}", message=message_text)

                print("Promoção encontrada 🔥")

    print("Bot aguardando mensagens...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logging.error(f"Erro crítico: {e}")
        raise

