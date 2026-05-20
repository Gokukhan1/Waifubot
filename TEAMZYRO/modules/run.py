import asyncio
import logging
import subprocess
from pyrogram import Client, filters
import os
from TEAMZYRO import app as bot, require_power
from pyrogram import enums

LOG_FILE = "bot_output.log"
RUNNING_FILE = ""
PROCESS = None

logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format="%(asctime)s - %(message)s")

def tail_log(file, lines=40):
    try:
        with open(file, "r") as f:
            return "".join(f.readlines()[-lines:])
    except FileNotFoundError:
        return "Log file not found."

@bot.on_message(filters.command("running") & filters.reply)
@require_power("VIP")
async def run_file(client, message):
    global RUNNING_FILE, PROCESS
    if not message.reply_to_message.document:
        await message.reply("Please reply to a .py file.")
        return
    
    file_path = await message.reply_to_message.download()
    if not file_path.endswith(".py"):
        await message.reply("Only .py files are allowed.")
        return
    
    RUNNING_FILE = file_path
    await message.reply(f"Running `{file_path}`...")
    
    with open(LOG_FILE, "w") as log_file:
        PROCESS = subprocess.Popen(["python", file_path], stdout=log_file, stderr=log_file)
        await asyncio.sleep(2)  # Thoda wait karte hain taake output aaye
        await message.reply("Script execution started.")

@bot.on_message(filters.command("getlog"))
@require_power("VIP")
async def get_log(client, message):
    if not os.path.exists(LOG_FILE):
        await message.reply("No logs found.")
        return
    
    logs = tail_log(LOG_FILE)
    await message.reply(f"Logs from `{RUNNING_FILE}`:\n```\n{logs}\n```", parse_mode=enums.ParseMode.MARKDOWN)

@bot.on_message(filters.command("kill"))
@require_power("VIP")
async def kill_process(client, message):
    global PROCESS
    if PROCESS is None:
        await message.reply("No script is running.")
        return
    
    PROCESS.terminate()
    PROCESS = None
    await message.reply("Script execution stopped.")

