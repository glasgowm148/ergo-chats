# -----------------------------------------------------------------------------
# Discord Announcement Translator Bot
# -----------------------------------------------------------------------------
# This bot monitors a specified Discord announcement channel and also specific
# emoji reactions. When a new message is posted in the announcement channel
# (not by a bot), or when a user with a specific role adds a designated emoji
# to any message, the bot translates the message into multiple pre-configured
# languages using the OpenAI API (GPT-4o). The translated messages are then
# posted to corresponding regional Discord channels via webhooks.
# A test mode is available to redirect all translations to a single test channel.
# Includes rate limit handling for Discord webhooks.
#
# Required Environment Variables (in .env file):
#   OPENAI_API_KEY: Your OpenAI API key.
#   DISCORD_BOT_TOKEN: Your Discord bot token.
#   ANNOUNCEMENT_CHANNEL_ID: The ID of the channel to monitor for new messages.
#   LOG_LEVEL: (Optional) Logging level, e.g., DEBUG, INFO, WARNING (defaults to INFO).
#   TEST_MODE: (Optional) "True" to enable test mode, "False" or unset to disable.
#   TEST_CHANNEL_WEBHOOK_URL: (Required if TEST_MODE is "True") Webhook URL for the test channel.
#
#   Webhook URLs for each language, e.g.:
#   DISCORD_WEBHOOK_URL_RUSSIAN: Webhook URL for the Russian channel.
#   DISCORD_WEBHOOK_URL_SPANISH: Webhook URL for the Spanish channel.
#   ... and so on for other configured languages.
#
# In-Script Configuration:
#   INTER_LANGUAGE_PROCESSING_DELAY_CONFIG: Seconds to wait between processing each language.
#                                         Set directly in the script below.
#   REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL: Role ID that can trigger translation with an emoji.
#                                         Set directly in the script below.
#
# Setup:
# 1. Install dependencies: pip install discord.py python-dotenv openai requests
# 2. Create a .env file in the same directory as this script with the required
#    environment variables listed above (REGIONAL_ANNOUNCER_ROLE_ID is now in-script).
# 3. Adjust INTER_LANGUAGE_PROCESSING_DELAY_CONFIG and REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL
#    in the script if needed.
# 4. Ensure your Discord bot has the "Message Content Intent" and "Server Members Intent"
#    (for role checks on reactions) enabled in the Discord Developer Portal.
# 5. Ensure the bot has permissions to read messages, add reactions (if desired),
#    and that webhooks are correctly configured.
#
# -----------------------------------------------------------------------------
# How to Run in Test Mode, Manage Service, and Tail Logs:
#
# 1. Stop the Existing Service (if it's running via systemd):
#    --------------------------------------------------------
#    sudo systemctl stop discord-regional-announcement.service
#    # Check status:
#    sudo systemctl status discord-regional-announcement.service
#    sudo systemctl start discord-regional-announcement.service
# 2. Configure .env File for Test Mode:
#    ----------------------------------
#    Edit the .env file in the bot's directory (e.g., /opt/discord-bot/announcement_to_regional/.env).
#    Ensure these lines are present and correctly set:
#
#    TEST_MODE=True
#    TEST_CHANNEL_WEBHOOK_URL="YOUR_TEST_CHANNEL_WEBHOOK_URL_HERE"
#    LOG_LEVEL=DEBUG  # Recommended for testing
#
#    Replace "YOUR_TEST_CHANNEL_WEBHOOK_URL_HERE" with the actual webhook URL
#    of your designated test Discord channel.
#    You can adjust INTER_LANGUAGE_PROCESSING_DELAY_CONFIG and REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL
#    directly in this script if needed for testing.
#
# 3. Navigate to Bot's Directory:
#    -----------------------------
#    cd /opt/discord-bot/announcement_to_regional/  # Or your bot's actual path
#
# 4. Run the Bot Script Manually:
#    ---------------------------
#    python3 regional_announcement.py
#    # The bot will start using the .env settings and in-script configurations.
#
# 5. Tail the Log File (in a new terminal window/tab):
#    -------------------------------------------------
#    # In the new terminal, navigate to the bot's directory:
#    cd /opt/discord-bot/announcement_to_regional/
#    tail -f discord_announcement_bot.log
#    # Press Ctrl+C in this terminal to stop tailing.
#
# How to Stop the Manually Run Bot:
# ---------------------------------
# In the terminal where you ran `python3 regional_announcement.py`, press Ctrl+C.
#
# When Done Testing:
# ------------------
# 1. Stop the manually run bot (Ctrl+C).
# 2. Edit your .env file:
#    - Set `TEST_MODE=False` (or remove/comment out the line).
#    - Set `LOG_LEVEL` back to `INFO` or your preferred production level.
# 3. Adjust INTER_LANGUAGE_PROCESSING_DELAY_CONFIG and REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL
#    in this script if needed for production.
# 4. Restart the systemd service (if you use systemd):
#    sudo systemctl start discord-regional-announcement.service
#    # Check status:
#    sudo systemctl status discord-regional-announcement.service
# -----------------------------------------------------------------------------

import os
import discord
from discord.ext import commands
import openai # Official OpenAI library
import requests
import asyncio
import logging # For logging
import json # For parsing rate limit response

# --- Load Environment Variables ---
from dotenv import load_dotenv
load_dotenv() # Loads variables from .env file into environment

# --- Logging Configuration ---
LOG_LEVEL_STR = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_LEVEL_ACTUAL = getattr(logging, LOG_LEVEL_STR, logging.INFO)

logger = logging.getLogger("discord_announcement_bot")
logger.setLevel(LOG_LEVEL_ACTUAL)

if not logger.handlers: # Setup handlers only if they haven't been added (e.g. multiple imports/runs)
    fh = logging.FileHandler("discord_announcement_bot.log", encoding='utf-8')
    fh.setLevel(LOG_LEVEL_ACTUAL)
    ch = logging.StreamHandler()
    ch.setLevel(LOG_LEVEL_ACTUAL)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    logger.addHandler(fh)
    logger.addHandler(ch)

logger.info(f"Logging initialized. Current working directory: {os.getcwd()}")
logger.debug(f"Current LOG_LEVEL: {LOG_LEVEL_STR}")


# --- Configuration from Environment Variables ---
OPENAI_API_KEY_ENV = os.getenv("OPENAI_API_KEY")
DISCORD_BOT_TOKEN_ENV = os.getenv("DISCORD_BOT_TOKEN")
ANNOUNCEMENT_CHANNEL_ID_STR_ENV = os.getenv("ANNOUNCEMENT_CHANNEL_ID")
# REGIONAL_ANNOUNCER_ROLE_ID is now hardcoded below

TEST_MODE_CONFIG = os.getenv("TEST_MODE", "False").lower() == "true"
TEST_CHANNEL_WEBHOOK_URL_CONFIG = os.getenv("TEST_CHANNEL_WEBHOOK_URL")

# --- In-Script Configuration ---
# Default delay in seconds between processing each language.
# Adjust this value directly if needed.
INTER_LANGUAGE_PROCESSING_DELAY_CONFIG = 1.0

# Hardcoded Role ID for Regional Announcer.
# Replace None with the actual integer ID if you want to use this feature,
# or leave as None to disable the emoji reaction trigger by role.
REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL = 1369638293410545745 # Hardcoded as requested


GLOBE_EMOJI_UNICODE_CONST = "\U0001F310" # 🌍 globe_with_meridians

# --- Validate Required Environment Variables ---
required_vars_map = {
    "OPENAI_API_KEY": OPENAI_API_KEY_ENV,
    "DISCORD_BOT_TOKEN": DISCORD_BOT_TOKEN_ENV,
    "ANNOUNCEMENT_CHANNEL_ID": ANNOUNCEMENT_CHANNEL_ID_STR_ENV
}
missing_vars_list = [var_name for var_name, val in required_vars_map.items() if not val]
if missing_vars_list:
    logger.critical(f"Missing required environment variables from .env: {', '.join(missing_vars_list)}")
    exit(1)

if TEST_MODE_CONFIG and not TEST_CHANNEL_WEBHOOK_URL_CONFIG:
    logger.critical("TEST_MODE is enabled in .env, but TEST_CHANNEL_WEBHOOK_URL is not set in .env.")
    exit(1)

try:
    ANNOUNCEMENT_CHANNEL_ID_CONFIG_VAL = int(ANNOUNCEMENT_CHANNEL_ID_STR_ENV)
    # REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL is now set directly above
except ValueError as e: # This will only catch ANNOUNCEMENT_CHANNEL_ID conversion error now
    logger.critical(f"ANNOUNCEMENT_CHANNEL_ID ('{ANNOUNCEMENT_CHANNEL_ID_STR_ENV}') from .env is not a valid integer: {e}", exc_info=True)
    exit(1)

if REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL is not None and not isinstance(REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL, int):
    logger.critical(f"Hardcoded REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL is not a valid integer or is None. Value: {REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL}")
    # Decide if this should be an exit condition or just a warning if role functionality is optional
    # For now, let's make it critical if it's set but not an int, as it implies intent to use it.
    exit(1)


# --- Bot Intents Configuration ---
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True
intents.reactions = True
intents.members = True

bot = commands.Bot(command_prefix="!not_used_", intents=intents)

# --- OpenAI API Client Initialization ---
try:
    openai_client_instance = openai.OpenAI(api_key=OPENAI_API_KEY_ENV)
    logger.info("OpenAI client initialized successfully.")
except Exception as e:
    logger.critical(f"Failed to initialize OpenAI client: {e}", exc_info=True)
    exit(1)

# --- Webhook Configuration ---
webhook_urls_config = {
    'Russian': os.getenv('DISCORD_WEBHOOK_URL_RUSSIAN'),
    'Spanish': os.getenv('DISCORD_WEBHOOK_URL_SPANISH'),
    'Turkish': os.getenv('DISCORD_WEBHOOK_URL_TURKISH'),
    'Indonesian': os.getenv('DISCORD_WEBHOOK_URL_INDONESIAN'),
    'Italian': os.getenv('DISCORD_WEBHOOK_URL_ITALIAN'),
    'German': os.getenv('DISCORD_WEBHOOK_URL_GERMAN'),
    'Portuguese': os.getenv('DISCORD_WEBHOOK_URL_PORTUGUESE'),
    'Japanese': os.getenv('DISCORD_WEBHOOK_URL_JAPANESE'),
    'Korean': os.getenv('DISCORD_WEBHOOK_URL_KOREAN'),
    'Arabic': os.getenv('DISCORD_WEBHOOK_URL_ARABIC'),
    'French': os.getenv('DISCORD_WEBHOOK_URL_FRENCH'),
    'Chinese': os.getenv('DISCORD_WEBHOOK_URL_CHINESE'),
    'Vietnamese': os.getenv('DISCORD_WEBHOOK_URL_VIETNAMESE'),
    'Serbian': os.getenv('DISCORD_WEBHOOK_URL_BALKANS')
}
configured_webhooks_dict = {lang: url for lang, url in webhook_urls_config.items() if url}

if not configured_webhooks_dict and not TEST_MODE_CONFIG:
    logger.warning("No regional webhook URLs are configured in .env. Bot may not post translations unless in TEST_MODE.")
elif configured_webhooks_dict:
     logger.info(f"Configured regional webhooks from .env for: {', '.join(configured_webhooks_dict.keys())}")

if TEST_MODE_CONFIG:
    logger.warning(f"TEST_MODE is ENABLED. All translations will be sent to: {TEST_CHANNEL_WEBHOOK_URL_CONFIG}")
logger.info(f"Inter-language processing delay set to: {INTER_LANGUAGE_PROCESSING_DELAY_CONFIG} seconds (in-script).")
if REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL:
    logger.info(f"Regional Announcer Role ID for emoji trigger: {REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL} (in-script).")
else:
    logger.info("Regional Announcer Role ID for emoji trigger is not set (or set to None). Reaction trigger by role is disabled.")


# --- Translator Class ---
class Translator:
    def __init__(self):
        logger.info("Initializing Translator class...")
        self.language_map = {
            'Chinese': 'Chinese (Simplified)', 'Spanish': 'Spanish', 'French': 'French',
            'Turkish': 'Turkish', 'Russian': 'Russian', 'Indonesian': 'Indonesian',
            'Italian': 'Italian', 'German': 'German', 'Portuguese': 'Portuguese',
            'Japanese': 'Japanese', 'Korean': 'Korean', 'Arabic': 'Arabic',
            'Vietnamese': 'Vietnamese', 'Serbian': 'Serbian'
        }
        self.max_retries = 3
        self.retry_delay = 5

    async def translate_content(self, content: str, target_language_name: str) -> str:
        prompt_language = self.language_map.get(target_language_name, target_language_name)
        logger.info(f"Attempting to translate to {target_language_name} (using '{prompt_language}' in prompt).")
        retries = 0
        while retries < self.max_retries:
            try:
                system_message = f"You are a highly proficient translator. Translate the following text accurately and naturally into {prompt_language}."
                messages = [{"role": "system", "content": system_message}, {"role": "user", "content": content}]
                response = await asyncio.to_thread(
                    openai_client_instance.chat.completions.create,
                    model="gpt-5-chat", messages=messages, temperature=0.3, max_tokens=3000
                )
                if response and response.choices and response.choices[0].message and response.choices[0].message.content:
                    translated_text = response.choices[0].message.content.strip()
                    logger.info(f"Successfully translated to {target_language_name}.")
                    return translated_text
                else:
                    logger.error(f"Invalid or empty response from OpenAI for {target_language_name}. Response: {response}")
                    return content
            except openai.APIConnectionError as e:
                logger.error(f"OpenAI APIConnectionError for {target_language_name} (Attempt {retries + 1}/{self.max_retries}): {e}", exc_info=True)
            except openai.RateLimitError as e:
                logger.error(f"OpenAI RateLimitError for {target_language_name} (Attempt {retries + 1}/{self.max_retries}): {e}. Consider increasing quota or slowing requests.", exc_info=True)
            except openai.APIStatusError as e:
                 logger.error(f"OpenAI APIStatusError for {target_language_name} (Attempt {retries + 1}/{self.max_retries}): Status {e.status_code}, Response: {e.response}", exc_info=True)
            except Exception as e:
                logger.error(f"Unexpected error translating to {target_language_name} (Attempt {retries + 1}/{self.max_retries}): {e}", exc_info=True)
            
            retries += 1
            if retries < self.max_retries:
                logger.info(f"Retrying translation for {target_language_name} in {self.retry_delay} seconds...")
                await asyncio.sleep(self.retry_delay)
        logger.error(f"Failed to translate to {target_language_name} after {self.max_retries} attempts. Returning original.")
        return content

translator_main_instance = Translator()

# --- Webhook Sending Function ---
async def send_webhook(webhook_url: str, content_to_send: str, log_identifier: str, max_retries: int = 3):
    MAX_MESSAGE_LENGTH = 2000
    all_chunks_sent_successfully = True

    if not content_to_send.strip():
        logger.warning(f"Content for {log_identifier} is empty. Skipping webhook send.")
        return False

    chunks = [content_to_send[i:i + MAX_MESSAGE_LENGTH] for i in range(0, len(content_to_send), MAX_MESSAGE_LENGTH)] if len(content_to_send) > MAX_MESSAGE_LENGTH else [content_to_send]
    if len(chunks) > 1:
        logger.info(f"Content for {log_identifier} ({len(content_to_send)} chars) split into {len(chunks)} chunks.")

    for i, chunk_data in enumerate(chunks):
        chunk_sent_flag = False
        current_retries_count = 0
        default_retry_for_other_errors = 5.0

        while current_retries_count < max_retries:
            actual_wait_time = default_retry_for_other_errors
            try:
                data_payload = {"content": chunk_data}
                response_obj = await asyncio.to_thread(requests.post, webhook_url, json=data_payload, timeout=15)
                
                if 200 <= response_obj.status_code < 300:
                    logger.info(f"Successfully posted chunk {i+1}/{len(chunks)} for {log_identifier} (Status: {response_obj.status_code}).")
                    chunk_sent_flag = True
                    break
                
                elif response_obj.status_code == 429:
                    logger.warning(f"Rate limited by Discord for {log_identifier} chunk {i+1}/{len(chunks)} (Attempt {current_retries_count+1}/{max_retries}). Status: {response_obj.status_code}")
                    try:
                        error_data = response_obj.json()
                        retry_after_seconds = float(error_data.get("retry_after", default_retry_for_other_errors))
                        actual_wait_time = max(0.5, retry_after_seconds + 0.2)
                        logger.info(f"Discord API retry_after: {retry_after_seconds}s. Waiting for {actual_wait_time:.2f}s.")
                    except (json.JSONDecodeError, ValueError, TypeError, KeyError) as json_e:
                        logger.error(f"Could not parse retry_after from Discord 429 response for {log_identifier}: {json_e}. Using default wait: {actual_wait_time}s.")
                else:
                    logger.error(f"Failed to post chunk {i+1}/{len(chunks)} for {log_identifier} (Attempt {current_retries_count+1}/{max_retries}). Status: {response_obj.status_code}, Response: {response_obj.text}")
            
            except requests.exceptions.Timeout:
                logger.error(f"Request timed out for {log_identifier} webhook chunk {i+1}/{len(chunks)} (Attempt {current_retries_count+1}/{max_retries}).")
            except requests.exceptions.RequestException as e:
                logger.error(f"Request exception for {log_identifier} webhook chunk {i+1}/{len(chunks)} (Attempt {current_retries_count+1}/{max_retries}): {e}", exc_info=True)
            
            current_retries_count += 1
            if current_retries_count < max_retries and not chunk_sent_flag:
                logger.info(f"Retrying webhook for {log_identifier} chunk {i+1}/{len(chunks)} in {actual_wait_time:.2f} seconds...")
                await asyncio.sleep(actual_wait_time)

        if not chunk_sent_flag:
            logger.error(f"Failed to send chunk {i+1}/{len(chunks)} for {log_identifier} after {max_retries} attempts. Message for this language might be incomplete or dropped.")
            all_chunks_sent_successfully = False
            break
            
    return all_chunks_sent_successfully

# --- Core Translation and Dispatch Logic ---
async def translate_and_dispatch_for_language_v2(original_text: str, lang_name: str, regional_webhook_url: str, source_description: str):
    logger.info(f"Processing for language: {lang_name} (Source: {source_description})")
    translated_text = await translator_main_instance.translate_content(original_text, lang_name)

    content_to_send_final = translated_text
    actual_webhook_to_use_final = regional_webhook_url
    log_identifier_final = f"{lang_name} (Source: {source_description})"

    if TEST_MODE_CONFIG:
        if not TEST_CHANNEL_WEBHOOK_URL_CONFIG:
            logger.error(f"TEST_MODE enabled but TEST_CHANNEL_WEBHOOK_URL is not available for {lang_name}. Cannot send.")
            return
        actual_webhook_to_use_final = TEST_CHANNEL_WEBHOOK_URL_CONFIG
        content_to_send_final = f"--- TEST MODE (Original Target: {lang_name}) ---\n{translated_text}"
        log_identifier_final = f"TEST - {lang_name} (Source: {source_description})"
        logger.info(f"TEST_MODE: Redirecting {lang_name} translation to test webhook.")

    if not actual_webhook_to_use_final:
        logger.warning(f"No webhook URL available for {log_identifier_final}. Cannot send message.")
        return

    if translated_text and original_text and translated_text.strip().lower() != original_text.strip().lower():
        logger.info(f"Attempting to send translated message for {log_identifier_final} to webhook: {actual_webhook_to_use_final}")
        await send_webhook(actual_webhook_to_use_final, content_to_send_final, log_identifier_final)
    elif not translated_text or not translated_text.strip():
        logger.warning(f"Translation to {lang_name} resulted in empty text. Original not sent. (Source: {source_description})")
    else:
        logger.info(f"Translation to {lang_name} was same as original or very similar. Not sending. (Source: {source_description})")


async def handle_announcement_content_v2(original_text: str, source_description: str):
    logger.info(f"Handling announcement content. Source: {source_description}")
    
    target_languages_for_translation = list(webhook_urls_config.keys())

    if not target_languages_for_translation:
         logger.warning("No target languages defined (no DISCORD_WEBHOOK_URL_X variables found in .env). Cannot process announcement.")
         return
    
    if not TEST_MODE_CONFIG and not configured_webhooks_dict:
        logger.warning("Not in TEST_MODE and no regional webhooks actually configured with URLs in .env. Cannot process announcement.")
        return

    logger.info(f"Preparing to process for {len(target_languages_for_translation)} potential target languages.")

    for i, lang_name in enumerate(target_languages_for_translation):
        regional_webhook_url = configured_webhooks_dict.get(lang_name)

        if not TEST_MODE_CONFIG and not regional_webhook_url:
            logger.debug(f"Skipping {lang_name} as it has no configured webhook URL and not in TEST_MODE.")
            continue
            
        logger.info(f"Initiating processing for language: {lang_name}")
        await translate_and_dispatch_for_language_v2(original_text, lang_name, regional_webhook_url, source_description)
        
        if i < len(target_languages_for_translation) - 1:
            logger.debug(f"Waiting {INTER_LANGUAGE_PROCESSING_DELAY_CONFIG}s before processing next language.")
            await asyncio.sleep(INTER_LANGUAGE_PROCESSING_DELAY_CONFIG)
        else:
            logger.debug(f"Finished processing for {lang_name}, no more languages in this batch.")

    logger.info("All language processing for this announcement finished.")


# --- Bot Event: On Ready ---
@bot.event
async def on_ready():
    logger.info(f"Bot logged in as {bot.user.name} (ID: {bot.user.id})")
    logger.info(f"Monitoring announcement channel ID: {ANNOUNCEMENT_CHANNEL_ID_CONFIG_VAL}")
    if TEST_MODE_CONFIG:
        logger.warning(f"BOT IS RUNNING IN TEST MODE. All output will go to: {TEST_CHANNEL_WEBHOOK_URL_CONFIG}")
    logger.info(f"Inter-language processing delay: {INTER_LANGUAGE_PROCESSING_DELAY_CONFIG} seconds (in-script).")
    if REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL:
        logger.info(f"Regional Announcer Role ID for emoji trigger: {REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL} (in-script).")
    else:
        logger.info("Regional Announcer Role ID for emoji trigger is not set. Reaction trigger by role is disabled.")
    logger.info("-" * 30)

# --- Bot Event: On Message ---
@bot.event
async def on_message(message: discord.Message):
    if message.channel.id != ANNOUNCEMENT_CHANNEL_ID_CONFIG_VAL:
        return
    if message.author.bot:
        return
    if not message.content.strip():
        logger.info("Empty message in announcement channel, skipping.")
        return

    source_desc = f"message in announcement channel #{message.channel.name} by {message.author.name}"
    logger.info(f"New announcement detected: {source_desc}")
    await handle_announcement_content_v2(message.content, source_desc)


# --- Bot Event: On Raw Reaction Add ---
@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    if payload.event_type != 'REACTION_ADD':
        return
    
    logger.debug(f"Raw reaction add event: User {payload.user_id}, Emoji {payload.emoji}, Message {payload.message_id}")

    if str(payload.emoji) != GLOBE_EMOJI_UNICODE_CONST:
        return

    guild = bot.get_guild(payload.guild_id)
    if not guild:
        logger.warning(f"Could not find guild with ID {payload.guild_id} for reaction event.")
        return

    try:
        member = guild.get_member(payload.user_id) or await guild.fetch_member(payload.user_id)
    except discord.NotFound:
        logger.warning(f"Could not find member with ID {payload.user_id} in guild {guild.name} for reaction.")
        return
    except discord.Forbidden:
        logger.error(f"Lacking permissions to fetch member {payload.user_id} in guild {guild.name}.")
        return
        
    if not member or member.bot:
        logger.debug(f"Reaction from bot or member not found (User ID: {payload.user_id}). Ignoring.")
        return

    if not REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL:
        logger.debug("REGIONAL_ANNOUNCER_ROLE_ID not configured (or set to None in script). Skipping reaction role check for globe emoji.")
        return 

    has_role = any(role.id == REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL for role in member.roles)
    if not has_role:
        logger.debug(f"User {member.name} (ID: {member.id}) reacted with globe but lacks role ID {REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL}.")
        return

    channel = guild.get_channel(payload.channel_id)
    if not channel or not isinstance(channel, discord.TextChannel):
        logger.warning(f"Could not find text channel with ID {payload.channel_id} for reaction.")
        return

    try:
        message_reacted = await channel.fetch_message(payload.message_id)
    except discord.NotFound:
        logger.warning(f"Could not fetch message ID {payload.message_id} for reaction.")
        return
    except discord.Forbidden:
        logger.error(f"Bot lacks permissions to fetch message ID {payload.message_id} in channel {channel.name}.")
        return
    
    if not message_reacted.content.strip():
        logger.info(f"Globe reaction on empty message (ID: {message_reacted.id}), skipping.")
        return

    source_desc_reaction = f"globe reaction by {member.name} on msg ID {message_reacted.id} in #{channel.name}"
    logger.info(f"Globe reaction trigger by authorized user detected: {source_desc_reaction}")
    await handle_announcement_content_v2(message_reacted.content, source_desc_reaction)


# --- Run the Bot ---
if __name__ == "__main__":
    logger.info("Attempting to start the Discord announcement bot...")
    if not DISCORD_BOT_TOKEN_ENV:
        logger.critical("CRITICAL: DISCORD_BOT_TOKEN is not set (from .env). Bot cannot start.")
    else:
        try:
            bot.run(DISCORD_BOT_TOKEN_ENV)
        except discord.LoginFailure:
            logger.critical("CRITICAL: Failed to log in to Discord. Check if DISCORD_BOT_TOKEN (from .env) is correct.", exc_info=True)
        except Exception as e:
            logger.critical(f"CRITICAL: An error occurred while trying to run the bot: {e}", exc_info=True)
