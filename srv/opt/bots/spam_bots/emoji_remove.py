#!/usr/bin/env python3

import discord
from discord.ext import commands
import re

# Define Intents
intents = discord.Intents.default()
intents.messages = True  # To read message content
intents.message_content = True  # Enable the message content intent explicitly
intents.reactions = True  # To track reactions

# Initialize Bot with Intents
bot = commands.Bot(command_prefix='!', intents=intents)

# Spam patterns to detect specific spam messages
SPAM_PATTERNS = [
    r'^\d+$',  # Only numbers
    r'💊',  # Common spam emoji
    r'🔥',  # Common spam emoji
    r'🤕',  # Common spam emoji
    r'😊',  # Common spam emoji
    r'🦊',  # Common spam emoji
    r'🟣',  # Common spam emoji
    r'💶',  # Common spam emoji
    r'🪐',
    r'🐩',
    r'🦴',
    r'👇',
    r'go fast',
    r'Send me a message',
    r'Hurry up fast',
    r'Quickly take one now',
    r'token is launched today 🚀',
    r'Good evening',
    r'listing invitation',
    r'send me a direct message',
    r'Dm me'
    r'Good day',
    r'check dm',
    r'EIGAN',
    r'EIGEN',
    r'claim free',
    r'Who should I contact to discuss',
    r'receive assistance',
    r'We are looking for:',
    r'please message me directly!',
    r'Send me a Pm',
    r'initiate a DM',
    r'🎦',  # Common spam emoji
    r'🔵',  # Common spam emoji
    r'⬇️',  # Common spam emoji
    r'🎁',  # Common spam emoji
    r'🔑',  # Common spam emoji
    r'✅',  # Common spam emoji
    r'💹',  # Common spam emoji
    r'^hi$', r'^hello$', r'^salam$', r'^assalamu alaikum$', r'^السلام عليكم$',  # Messages that are just "Hi", "Hello", or variations
    r'加入',  # "Join" in Chinese (common in spam)
    r'无风险',  # "No risk" in Chinese
    r'盈利',  # "Profit" in Chinese
    r'快来',  # "Hurry" in Chinese (common in spam)
    r'赠品',  # "Free gift" in Chinese
]

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')

@bot.event
async def on_message(message):
    # Ignore bot messages unless they are from a webhook
    if message.author.bot and not message.webhook_id:
        return

    content = message.content.strip()
    print(f"Received message: '{content}' from {message.author}")

    # Check if message is from a webhook
    if message.webhook_id:
        print("Message received from a webhook")
        # Check for spam patterns
        if any(re.search(pattern, content, re.IGNORECASE) for pattern in SPAM_PATTERNS):
            print("Spam pattern detected. Deleting...")
            await message.delete()
        else:
            print("No spam pattern detected.")
    else:
        print("Regular Discord message received, no action taken.")
        await bot.process_commands(message)

@bot.event
async def on_reaction_add(reaction, user):
    # Delete message if the specific "ban" reaction is added
    if str(reaction.emoji) == '<:ban:953705932993466418>' and reaction.count >= 3:
        await reaction.message.delete()

import os
from dotenv import load_dotenv
load_dotenv()
bot_token = os.getenv('DISCORD_BOT_TOKEN')
if not bot_token:
    raise RuntimeError('DISCORD_BOT_TOKEN not set in environment or .env file')
bot.run(bot_token)
