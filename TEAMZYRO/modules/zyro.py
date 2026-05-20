# from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# from telegram.ext import CommandHandler, CallbackQueryHandler, CallbackContext
# from itertools import groupby
# import math
# import random
# from html import escape
# from TEAMZYRO import collection, user_collection, application
# from telegram.error import BadRequest

# MAX_CAPTION_LENGTH = 1024

# RARITY_MAPPING = {
#     '⚪️ Common': '⚪️',
#     '🟣 Rare': '🟣',
#     '🟡 Legendary': '🟡',
#     '🟢 Medium': '🟢',
#     '💮 Special Edition': '💮',
#     '🔮 Limited Edition': '🔮',
#     '❄️ Winter': '❄️',
#     '🎐 Celestial': '🎐',
#     '💝 Valentine': '💝',
#     '🎃 Halloween': '🎃',
#     '💸 Premium Edition': '💸',
#     '🧧 𝗘𝗩𝗘𝗡𝗧𝗦': '🧧',
#     '🏖️ Summer': '🏖️'
# }

# async def get_user_rarity_mode(user_id: int) -> str:
#     user = await user_collection.find_one({'id': user_id})
#     return user.get('rarity_mode', 'All') if user else 'All'

# async def update_user_rarity_mode(user_id: int, rarity_mode: str) -> None:
#     await user_collection.update_one(
#         {'id': user_id},
#         {'$set': {'rarity_mode': rarity_mode}},
#         upsert=True
#     )


# # /hmode command
# async def haremmode(update: Update, context: CallbackContext):
#     user_id = update.effective_user.id
#     rarity_mode = await get_user_rarity_mode(user_id)

#     keyboard = [
#         [
#             InlineKeyboardButton("🔁 Raritys", callback_data="select_raritys"),
#             InlineKeyboardButton("✅ Default", callback_data="set_default_rarity")
#         ],
#         [
#         InlineKeyboardButton("🗑️ Close", callback_data="delete_rarity_msg"),
#         ]
#     ]

#     reply_markup = InlineKeyboardMarkup(keyboard)
#     caption = (
#     "🧬 *ᴴᴬᴿᴱᴹ ᴹᴼᴰᴱ ᶜᴼᴺᵀᴿᴼᴸ*\n\n"
#     f"🎯 *Current Rarity Mode:* `{rarity_mode}`\n\n"
#     "🌸 Use the options below to filter characters in your collection by their rarity.\n\n"
#     "🔧 You can switch modes anytime to customize your experience.\n\n"
#     "⬇️ *Choose an option below:*"
# )

#     if update.message:
#         await update.message.reply_photo(
#             "https://files.catbox.moe/2c16m0.jpg",
#             caption=caption,
#             reply_markup=reply_markup,
#             parse_mode='Markdown'
#         )
#     else:
#         await update.callback_query.message.reply_photo(
#             "https://files.catbox.moe/2c16m0.jpg",
#             caption=caption,
#             reply_markup=reply_markup,
#             parse_mode='Markdown'
#         )


# async def send_rarity_selection(update: Update, context: CallbackContext):
#     rarities_buttons = [
#         [
#             InlineKeyboardButton("⚪️ Common", callback_data="rarity:⚪️ Common"),
#             InlineKeyboardButton("🟣 Rare", callback_data="rarity:🟣 Rare"),
#             InlineKeyboardButton("🟡 Legendary", callback_data="rarity:🟡 Legendary")
#         ],
#         [
#             InlineKeyboardButton("🟢 Medium", callback_data="rarity:🟢 Medium"),
#             InlineKeyboardButton("💮 Special Edition", callback_data="rarity:💮 Special Edition"),
#             InlineKeyboardButton("🔮 Limited Edition", callback_data="rarity:🔮 Limited Edition")
#         ],
#         [
#             InlineKeyboardButton("🎐 Celestial", callback_data="rarity:🎐 Celestial"),
#             InlineKeyboardButton("🏖️ Summer", callback_data="rarity:🏖️ Summer"),
#             InlineKeyboardButton("🧧 𝗘𝗩𝗘𝗡𝗧𝗦", callback_data="rarity:🧧 𝗘𝗩𝗘𝗡𝗧𝗦")
#         ],
#         [
#             InlineKeyboardButton("❄️ Winter", callback_data="rarity:❄️ Winter"),
#             InlineKeyboardButton("💝 Valentine", callback_data="rarity:💝 Valentine"),
#             InlineKeyboardButton("🎃 Halloween", callback_data="rarity:🎃 Halloween")
#         ],
#         [
#             InlineKeyboardButton("💸 Premium Edition", callback_data="rarity:💸 Premium Edition")
#         ],
#         [
#             InlineKeyboardButton("🗑️ Close", callback_data="delete_rarity_msg")
#         ]
#     ]

#     await update.callback_query.message.edit_caption(
#         caption="🎯 *Select a rarity mode:*",
#         reply_markup=InlineKeyboardMarkup(rarities_buttons),
#         parse_mode="Markdown"
#     )


# # Callback handler for rarity set
# async def haremmode_callback(update: Update, context: CallbackContext):
#     query = update.callback_query
#     data = query.data
#     user_id = update.effective_user.id

#     if data.startswith("rarity:"):
#         rarity_mode = data.split(":", 1)[1]
#         await update_user_rarity_mode(user_id, rarity_mode)
#         await query.answer("✅ Mode Updated!")

#         keyboard = [
#             [InlineKeyboardButton(f"✅ Set Rarity: {rarity_mode}", callback_data="noop")],
#             [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]
#         ]

#         await query.message.edit_caption(
#             caption=f"🎉 **Rarity Updated Successfully!**\n\nYour current rarity filter is now set to:\n`{rarity_mode}`",
#             reply_markup=InlineKeyboardMarkup(keyboard),
#             parse_mode="Markdown"
#         )

#     elif data == "select_raritys":
#         await send_rarity_selection(update, context)

#     elif data == "set_default_rarity":
#         await update_user_rarity_mode(user_id, "All")
#         await query.answer("✅ Default set to All.")
#         await query.message.delete()
#         await haremmode(update, context)

#     elif data == "check_rarity":
#         rarity_mode = await get_user_rarity_mode(user_id)
#         await query.answer(f"👀 Current Mode: {rarity_mode}", show_alert=True)

#     elif data == "back_to_menu":
#         await query.message.delete()
#         await haremmode(update, context)

#     elif data == "delete_rarity_msg":
#         try:
#             await query.message.delete()
#         except Exception:
#             await query.answer("❌ Can't delete message.")

#     elif data == "noop":
#         await query.answer()

#     else:
#         await query.answer("❌ Invalid option.")

# # DB Functions


# # Add Handlers
# application.add_handler(CommandHandler("hmode", haremmode))
# application.add_handler(CallbackQueryHandler(haremmode_callback, pattern=r"^(rarity:.+|select_raritys|set_default_rarity|check_rarity|delete_rarity_msg|back_to_menu|noop)$"))