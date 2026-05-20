import random
import asyncio
from TEAMZYRO import *
from pyrogram import Client, filters
from pyrogram.types import Message
import time

games = {}
cooldowns = {}

anime_characters = [
    "Naruto", "Sasuke", "Goku", "Luffy", "Zoro", "Ichigo", "Tanjiro", "Nezuko", "Levi", "Eren",
    "Mikasa", "Gojo", "Itadori", "Kakashi", "Hinata", "Killua", "Gon", "Shinobu", "Asuka", "Edward",
    "Bakugo", "Deku", "Todoroki", "All Might", "Asta", "Yami", "Noelle", "Julius", "Escanor", "Meliodas",
    "Elizabeth", "Diane", "King", "Ban", "Merlin", "Hawk", "Saitama", "Genos", "Tatsumaki", "Boruto",
    "Sarada", "Mitsuki", "Madara", "Obito", "Minato", "Shikamaru", "Ino", "Kiba", "Rock Lee", "Gaara",
    "Temari", "Kankuro", "Orochimaru", "Jiraiya", "Tsunade", "Erza", "Natsu", "Lucy", "Gray", "Juvia",
    "Gajeel", "Makarov", "Laxus", "Mirajane", "Elfman", "Lisanna", "Haruhi", "Tamaki", "Kyoya", "Hikaru",
    "Kaoru", "Mori", "Honey", "Zero", "Kaname", "Yuki", "Sebastian", "Ciel", "Alois", "Claude", "Shoto",
    "Rukia", "Renji", "Uryu", "Byakuya", "Kenpachi", "Toshiro", "Mayuri", "Aizen", "Grimmjow", "Ulquiorra",
    "Vegeta", "Gohan", "Trunks", "Raditz", "Frieza", "Cell", "Broly", "Beerus", "Whis", "Jiren",
    "Yusuke", "Hiei", "Kurama", "Kuwabara", "Raizen", "Toguro", "Keiko", "Botan", "Mukuro", "Shizuru",
    "Shinichi", "Kaito", "Heiji", "Ran", "Ai Haibara", "Kogoro", "Eisuke", "Subaru", "Amuro", "Vermouth",
    "Armin", "Hange", "Connie", "Sasha", "Zeke", "Reiner", "Gabi", "Pieck", "Falco", "Jean",
    "Megumin", "Aqua", "Kazuma", "Darkness", "Emilia", "Subaru", "Rem", "Ram", "Beatrice", "Roswaal",
    "Ryuk", "Misa", "Near", "Mello", "Teru", "Soichiro", "Watari", "Naomi", "Lelouch", "Suzaku",
    "C.C.", "Kallen", "Shirley", "Rolo", "Milly", "Rangiku", "Gin", "Komamura", "Hitsugaya", "Urahara"
]


# Function to shuffle word
def shuffle_word(word):
    word = list(word)
    random.shuffle(word)
    return "".join(word)

@app.on_message(filters.command("scramble") & filters.group)
async def scramble_word(client: Client, message: Message):
    user_id = message.from_user.id
    
    # Check if user is in cooldown
    current_time = time.time()
    if user_id in cooldowns and cooldowns[user_id] > current_time:
        remaining_time = int(cooldowns[user_id] - current_time)
        minutes, seconds = divmod(remaining_time, 60)
        await message.reply(f"⏳ You need to wait {minutes}m {seconds}s before playing again!")
        return
    
    original_word = random.choice(anime_characters)  # Pick a random anime character name
    scrambled_word = shuffle_word(original_word)
    
    games[user_id] = {
        "original": original_word,
        "attempts": 3
    }
    
    cooldowns[user_id] = current_time + 180  # Set cooldown for 180s
    
    response = (
        "🎲 Welcome to Word Resemble Game! 🎲\n\n"
        "🔠 Unshuffle this word:\n\n"
        f"✨ {scrambled_word} ✨\n\n"
        "⏳ You have *3 attempts* to guess the word.\n"
        "❌ Use /xshuffle to end the game."
    )
    
    await message.reply(response)

@app.on_message(filters.text & ~filters.command(["scramble", "xshuffle"]) & filters.group, group=1)
async def check_answer(client: Client, message: Message):
    user_id = message.from_user.id
    if user_id in games:
        game = games[user_id]
        if message.text.lower() == game["original"].lower():
            # Grant 60 coins
            await user_collection.update_one({'id': user_id}, {'$inc': {'balance': 60}}, upsert=True)
            del games[user_id]
            await message.reply("✅ Correct! You earned 60 coins.")
        else:
            game["attempts"] -= 1
            if game["attempts"] == 0:
                del games[user_id]
                await message.reply(f"❌ Game Over! The correct word was: {game['original']}")
            else:
                await message.reply(f"❌ Wrong! You have {game['attempts']} attempts left.")

@app.on_message(filters.command("xshuffle") & filters.group)
async def end_game(client: Client, message: Message):
    user_id = message.from_user.id
    if user_id in games:
        del games[user_id]
        await message.reply("🚫 Game cancelled.")
    else:
        await message.reply("You have no active game.")
