# Discord Announcement Translator Bot

This bot monitors a specified Discord announcement channel and specific emoji reactions. When a new message is posted in the announcement channel (not by a bot), or when a user with a specific role adds a designated emoji to any message, the bot translates the message into multiple pre-configured languages using the OpenAI API (GPT-4o). The translated messages are then posted to corresponding regional Discord channels via webhooks.

A test mode is available to redirect all translations to a single test channel. The bot includes rate limit handling for Discord webhooks.

---

## Features

- Monitors a Discord announcement channel for new messages.
- Translates messages into multiple languages using OpenAI GPT-4o.
- Posts translations to regional Discord channels via webhooks.
- Supports emoji reaction triggers by users with a specific role.
- Test mode to redirect all translations to a test channel.
- Handles Discord webhook rate limits gracefully.
- Configurable inter-language processing delay.

---

## Prerequisites

- Python 3.10 or higher
- Discord bot with the following intents enabled:
  - Message Content Intent
  - Server Members Intent (for role checks on reactions)
- Discord bot token and OpenAI API key
- Webhook URLs for each target language channel

---

## Setup

1. Clone this repository.

2. Create and activate a Python virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy the example environment file and fill in your credentials:

   ```bash
   cp .env.example .env
   ```

5. Edit `.env` to set your OpenAI API key, Discord bot token, announcement channel ID, webhook URLs, and optional test mode settings.

6. Adjust the following in `regional_announcement.py` if needed:

   - `INTER_LANGUAGE_PROCESSING_DELAY_CONFIG` (seconds between processing each language)
   - `REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL` (role ID for emoji reaction trigger)

---

## Running the Bot

Run the bot manually:

```bash
python regional_announcement.py
```

---

## Test Mode

To enable test mode, set the following in your `.env` file:

```
TEST_MODE=True
TEST_CHANNEL_WEBHOOK_URL="your_test_channel_webhook_url"
LOG_LEVEL=DEBUG
```

All translations will be sent to the test channel webhook URL.

---

## Deployment

### Systemd Service (Optional)

Create a systemd service file (e.g., `discord-regional-announcement.service`) with the following content:

```ini
[Unit]
Description=Discord Regional Announcement Translator Bot
After=network.target

[Service]
User=youruser
Group=yourgroup
WorkingDirectory=/path/to/your/repo
Environment="PYTHONUNBUFFERED=1"
ExecStart=/path/to/your/venv/bin/python regional_announcement.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl enable discord-regional-announcement.service
sudo systemctl start discord-regional-announcement.service
```

Check logs with:

```bash
journalctl -u discord-regional-announcement.service -f
```

---

## Configuration

### Environment Variables (`.env`)

- `OPENAI_API_KEY`: Your OpenAI API key.
- `DISCORD_BOT_TOKEN`: Your Discord bot token.
- `ANNOUNCEMENT_CHANNEL_ID`: ID of the announcement channel to monitor.
- `LOG_LEVEL`: Logging level (default: INFO).
- `TEST_MODE`: Set to `True` to enable test mode.
- `TEST_CHANNEL_WEBHOOK_URL`: Webhook URL for test mode.
- `DISCORD_WEBHOOK_URL_<LANGUAGE>`: Webhook URLs for each language (e.g., `DISCORD_WEBHOOK_URL_RUSSIAN`).

### In-Script Configuration

- `INTER_LANGUAGE_PROCESSING_DELAY_CONFIG`: Seconds to wait between processing each language.
- `REGIONAL_ANNOUNCER_ROLE_ID_CONFIG_VAL`: Role ID that can trigger translation with an emoji reaction.

---

## Troubleshooting

- Ensure your Discord bot has the required intents enabled.
- Verify all environment variables are set correctly.
- Check that webhooks are valid and have permissions.
- Review `discord_announcement_bot.log` for detailed logs.
- Handle Discord rate limits by adjusting processing delay if needed.

---

## License

This project is licensed under the MIT License.

---

## Author

[Your Name Here]
