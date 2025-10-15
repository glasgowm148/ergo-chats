import discord
import re
import os
from dotenv import load_dotenv

# --- Configuration ---
# Load token from a .env file (recommended for security)
# Create a file named .env in the same directory with the line:
# DISCORD_TOKEN=YOUR_BOT_TOKEN_HERE
load_dotenv()
BOT_TOKEN = os.getenv('DISCORD_TOKEN')

if not BOT_TOKEN:
    print("ERROR: DISCORD_TOKEN not found in environment variables or .env file.")
    print("Please create a .env file with DISCORD_TOKEN=YOUR_BOT_TOKEN")
    exit()

# --- Bot Setup ---
# Define the necessary intents
intents = discord.Intents.default()
intents.messages = True        # Needed for on_message event
intents.message_content = True # NEEDED TO READ MESSAGE CONTENT! (Enable in Dev Portal)

client = discord.Client(intents=intents)

# Regex to find x.com URLs (http or https)
# It captures the full URL including the path/query string
# Uses re.IGNORECASE to match x.com regardless of capitalization
X_URL_REGEX = re.compile(r"(https?://(?:www\.)?x\.com/[\w.,@?^=%&:/~+#-]+)", re.IGNORECASE)

# --- Event Handlers ---

@client.event
async def on_ready():
    """Event handler for when the bot logs in successfully."""
    print(f'Logged in as {client.user.name} (ID: {client.user.id})')
    print('------')
    print('Bot is ready and listening for x.com links...')

@client.event
async def on_message(message):
    """Event handler for when a message is sent."""
    # 1. Ignore messages from the bot itself or other bots
    if message.author == client.user or message.author.bot:
        return

    # 2. Find all x.com links in the message content
    found_links = X_URL_REGEX.findall(message.content)

    if found_links:
        mirrored_links = []
        print(f"Found x.com link(s) in message by {message.author}: {', '.join(found_links)}")

        for link in found_links:
            # 3. Create the mirrored link by replacing x.com with xcancel.com
            # Use lower() before replace to handle potential X.com cases if regex didn't use IGNORECASE
            # But since we use IGNORECASE, we can replace directly (case-insensitively if needed, but domains are usually lowercase)
            # Let's specifically target 'x.com' case-insensitively within the matched link
            # Find the position of 'x.com' (case-insensitive)
            match = re.search(r'x\.com', link, re.IGNORECASE)
            if match:
                 # Replace only the found instance to avoid accidental replacements in path
                 start, end = match.span()
                 mirrored_link = link[:start] + "xcancel.com" + link[end:]
                 mirrored_links.append(mirrored_link)
            else:
                 # Should not happen with the main regex, but as a fallback
                 print(f"Warning: Could not find 'x.com' in supposedly matched link: {link}")


        if mirrored_links:
            # 4. Construct the reply message
            reply_message = f"Found X link(s)! Here's the mirror using xcancel.com:\n" + "\n".join(mirrored_links)

            # 5. Send the reply
            try:
                # Reply directly to the original message without pinging the author
                await message.reply(reply_message, mention_author=False)
                print(f"Replied with mirror(s): {', '.join(mirrored_links)}")
            except discord.Forbidden:
                print(f"Error: No permission to send messages in channel {message.channel.name} (ID: {message.channel.id})")
            except discord.HTTPException as e:
                print(f"Error sending message: {e}")

# --- Run the Bot ---
try:
    client.run(BOT_TOKEN)
except discord.PrivilegedIntentsRequired:
    print("--------------------------------------------------------------------")
    print("ERROR: PrivilegedIntentsRequired")
    print("The 'Message Content Intent' is required but not enabled for this bot.")
    print("Go to your bot's settings in the Discord Developer Portal:")
    print("Application -> Bot -> Privileged Gateway Intents -> Enable 'Message Content Intent'")
    print("--------------------------------------------------------------------")
except discord.LoginFailure:
    print("--------------------------------------------------------------------")
    print("ERROR: Improper token has been passed.")
    print("Make sure the DISCORD_TOKEN in your .env file is correct.")
    print("--------------------------------------------------------------------")
except Exception as e:
    print(f"An unexpected error occurred: {e}")