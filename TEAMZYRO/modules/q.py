from io import BytesIO
from pyrogram import Client, filters
from pyrogram.types import Message
from TEAMZYRO import app, require_power
from httpx import AsyncClient, Timeout

fetch = AsyncClient(
    http2=True,
    verify=False,
    headers={
        "Accept-Language": "id-ID",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36 Edge/107.0.1418.42",
    },
    timeout=Timeout(20),
)

@app.on_message(filters.command("fakeq") & filters.reply)
@require_power("VIP")
async def fake_quote_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("Usage: /fakeq {new text}")

    new_text = message.text.split(None, 1)[1]  # User ka diya gaya fake text
    replied_msg = message.reply_to_message

    if not replied_msg:
        return await message.reply_text("Reply to a message to fake it.")

    fake_msg_data = {
        "type": "quote",
        "format": "png",
        "backgroundColor": "#1b1429",
        "messages": [
            {
                "chatId": replied_msg.chat.id,
                "text": new_text,  # Fake text yaha set ho raha hai
                "avatar": True,
                "from": {
                    "id": replied_msg.from_user.id if replied_msg.from_user else 1,
                    "name": replied_msg.from_user.first_name if replied_msg.from_user else "Unknown",
                    "username": replied_msg.from_user.username if replied_msg.from_user and replied_msg.from_user.username else "",
                    "type": replied_msg.chat.type.name.lower(),
                },
                "replyMessage": {}  # Reply ka data blank rakha, agar fake reply nahi chahiye
            }
        ],
    }

    try:
        response = await fetch.post("https://bot.lyo.su/quote/generate.png", json=fake_msg_data)
        if response.is_error:
            return await message.reply_text("Failed to generate quote.")
        
        fake_quote = BytesIO(response.read())
        fake_quote.name = "fake_quote.webp"
        await message.reply_sticker(fake_quote)

    except Exception as e:
        await message.reply_text(f"ERROR: {e}")


from io import BytesIO
from pyrogram import Client, filters
from pyrogram.types import Message
from TEAMZYRO import app, require_power
from httpx import AsyncClient, Timeout

fetch = AsyncClient(
    http2=True,
    verify=False,
    headers={
        "Accept-Language": "id-ID",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36 Edge/107.0.1418.42",
    },
    timeout=Timeout(20),
)

@app.on_message(filters.command("fakeq2") & filters.reply)
@require_power("VIP")
async def fake_quote_cmd_username(client: Client, message: Message):
    if len(message.command) < 3:
        return await message.reply_text("Usage: /fakeq2 {username} {text}")

    # Extract username and text from the command
    username = message.command[1]  # Username
    new_text = message.text.split(None, 2)[2]  # Fake text
    replied_msg = message.reply_to_message

    if not replied_msg:
        return await message.reply_text("Reply to a message to fake it.")

    try:
        # Fetch user details by username
        user = await client.get_users(username)
        user_id = user.id
        user_first_name = user.first_name
        user_username = user.username if user.username else username  # Agar username nahi hai, to input username use karein
    except Exception as e:
        return await message.reply_text(f"User not found or error: {e}")

    fake_msg_data = {
        "type": "quote",
        "format": "png",
        "backgroundColor": "#1b1429",
        "messages": [
            {
                "chatId": replied_msg.chat.id,
                "text": new_text,  # Fake text yaha set ho raha hai
                "avatar": True,
                "from": {
                    "id": user_id,  # Fetched user ID
                    "name": user_first_name,  # Fetched user first name
                    "username": user_username,  # Fetched username
                    "type": replied_msg.chat.type.name.lower(),
                },
                "replyMessage": {}  # Reply ka data blank rakha, agar fake reply nahi chahiye
            }
        ],
    }

    try:
        response = await fetch.post("https://bot.lyo.su/quote/generate.png", json=fake_msg_data)
        if response.is_error:
            return await message.reply_text("Failed to generate quote.")
        
        fake_quote = BytesIO(response.read())
        fake_quote.name = "fake_quote.webp"
        await message.reply_sticker(fake_quote)

    except Exception as e:
        await message.reply_text(f"ERROR: {e}")
