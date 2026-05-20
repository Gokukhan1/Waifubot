import logging
import os
import subprocess
from datetime import datetime
import pytz
from pymongo import MongoClient
from html import escape
from urllib.parse import quote_plus
from telegram import Update
from telegram.ext import CommandHandler, CallbackContext
from apscheduler.schedulers.background import BackgroundScheduler
from TEAMZYRO import application, user_collection
import asyncio

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log", mode='a')
    ]
)

# MongoDB configuration
MONGO_URI = "mongodb+srv://harshmanjhi1801:webapp@cluster0.xxwc4.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
DATABASE_NAME = "gaming_create"
COLLECTION_NAME = "gamimg_user_collection"
mongo_client = MongoClient(MONGO_URI)

# Ensure the static directory exists
if not os.path.exists('static'):
    os.makedirs('static')

# Helper function to fetch leaderboard data
def fetch_leaderboard():
    db = mongo_client[DATABASE_NAME]
    collection = db[COLLECTION_NAME]
    users = collection.find({})
    leaderboard = sorted(
        [
            {
                "username": user.get("username", "Unknown"),
                "first_name": user.get("first_name", "Unknown"),
                "score": len(user.get("characters", []))
            }
            for user in users
        ],
        key=lambda x: x["score"],
        reverse=True,
    )
    return leaderboard[:10]  

def generate_leaderboard_image():
    leaderboard_data = fetch_leaderboard()

    if not leaderboard_data:
        logging.warning("No leaderboard data available.")
        return None

    local_time = datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%Y-%m-%d %H:%M:%S")

    # Create HTML content for the leaderboard
    leaderboard_items = ""
    for idx, user in enumerate(leaderboard_data, start=1):
        name = escape(user['first_name'][:15] + '...' if len(user['first_name']) > 15 else user['first_name'])
        score = user['score']
        progress_width = int((score / max(2000, max([u['score'] for u in leaderboard_data] or [1]))) * 100)

        leaderboard_items += f"""
        <div class="leaderboard-item">
            <div class="user-name">{idx}. {name}</div>
            <div class="progress-bar-container">
                <div class="progress-bar" style="width: {progress_width}%;"></div>
            </div>
            <div class="user-score">Score: {score}</div>
        </div>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Leaderboard</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #2a0101;
                color: #fff;
                margin: 0;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
            }}
            .leaderboard {{
                width: 600px;
                background: #3e0a0a;
                border-radius: 15px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.8);
                padding: 20px;
            }}
            .leaderboard-header {{
                font-size: 2rem;
                font-weight: bold;
                text-align: center;
                margin-bottom: 20px;
                border-bottom: 2px solid #b71c1c;
                padding-bottom: 10px;
            }}
            .leaderboard-item {{
                display: flex;
                align-items: center;
                margin-bottom: 15px;
            }}
            .user-name {{
                width: 150px;
                font-weight: bold;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
            }}
            .progress-bar-container {{
                flex: 1;
                background: #4a1414;
                border-radius: 20px;
                overflow: hidden;
                margin: 0 15px;
                height: 15px;
                position: relative;
            }}
            .progress-bar {{
                height: 100%;
                background: #ff5e57;
                transition: width 0.3s ease-in-out;
            }}
            .user-score {{
                min-width: 50px;
                text-align: right;
            }}
            .footer {{
                text-align: center;
                margin-top: 15px;
                font-size: 0.8rem;
                color: #ccc;
            }}
        </style>
    </head>
    <body>
        <div class="leaderboard">
            <div class="leaderboard-header">LEADERBOARD</div>
            {leaderboard_items}
            <div class="footer">{local_time}</div>
        </div>
    </body>
    </html>
    """

    image_path = os.path.join('static', 'leaderboard.png')

    # Cleanup previous image if it exists
    if os.path.exists(image_path):
        os.remove(image_path)

    try:
        # Use imgkit instead of wkhtmltoimage
        import imgkit
        options = {
            'format': 'png',  # Desired output format
            'width': 670,
            'height': 490,
        }
        imgkit.from_string(html_content, image_path, options=options)

        logging.info(f"Image generated successfully: {image_path}")
        return image_path
    except Exception as e:
        logging.error(f"Error generating image: {e}")
        return None

# Command to display the leaderboard
async def top(update: Update, context: CallbackContext):
    try:
        logging.info("Fetching leaderboard...")
        loop = asyncio.get_running_loop()
        image_path = await loop.run_in_executor(None, generate_leaderboard_image)

        if image_path:
            users = await user_collection.find().to_list(length=None)
            logging.info(f"Fetched {len(users)} users from the database.")

            top_users = sorted(
                users,
                key=lambda user: len(user.get('characters', [])) if isinstance(user.get('characters'), list) else 0,
                reverse=True
            )[:10]

            if top_users:
                message = "<b>Top 10 Users by Number of Characters:</b>\n\n"
                for idx, user in enumerate(top_users, start=1):
                    character_count = len(user.get('characters', [])) if isinstance(user.get('characters'), list) else 0
                    first_name = user.get('first_name', 'Unknown')
                    userid = user.get('id')

                    if userid:
                        user_link = f'<a href="tg://openmessage?user_id={userid}">{first_name}</a>'
                    else:
                        user_link = first_name

                    message += f"{idx}. {user_link}: {character_count}\n"

                logging.info(f"Leaderboard message prepared:\n{message}")

                if os.path.exists(image_path):
                    with open(image_path, 'rb') as img:
                        await update.message.reply_photo(photo=img, caption=message, parse_mode='HTML')
                else:
                    logging.error("No image found.")
                    await update.message.reply_text("Leaderboard image not found.")
            else:
                logging.info("No users found.")
                await update.message.reply_text("No users found.")
        else:
            logging.error("Failed to generate leaderboard image.")
            await update.message.reply_text("Failed to generate the leaderboard image.")
    except Exception as e:
        logging.error(f"Error in /top command: {e}")
        await update.message.reply_text("An error occurred while fetching the leaderboard.")

# Define the command handler for /top
top_handler = CommandHandler('top', top)
application.add_handler(top_handler)

