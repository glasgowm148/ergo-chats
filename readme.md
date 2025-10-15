# ergo-chats

Matrix Chat Infrastructure (Synapse + Mautrix Bridges + Bots)
 
 Public-ready configuration and tooling for running a Matrix homeserver (Synapse), bridging to Discord/Telegram/WhatsApp/Signal with Mautrix, and operating lightweight Discord bots and chat-summary tools.
 
 - Single consolidated `.env` (see `.env.example`).
 - No secrets in code or configs; everything reads from environment variables.
 - Clear layout for Synapse, bridge configs, bots, and optional tools.

## What’s included
- Matrix Synapse configuration (homeserver, appservice registrations, Nginx)
- Mautrix bridges:
  - Discord — bridge Discord channels to Matrix rooms (bi‑directional, supports webhooks/avatars)
  - Telegram — bridge Telegram groups/chats to Matrix rooms (bot login mode)
  - WhatsApp — bridge WhatsApp personal and group chats to Matrix rooms
  - Signal — bridge Signal personal and group chats to Matrix rooms
- Discord bots:
  - AI Chat Bot (simple responder using Chatbase)
  - Spam/utility bots (basic moderation helpers)
  - Regional announcement bot (post announcements to multiple regional webhooks)
- Chat export + summary tools (optional): export Discord chats and generate summaries

## Repository layout
```
docs/                     # Setup & operational notes (public-safe)
srv/
  etc/                    # Service configs (Synapse, Nginx, registrations)
    matrix-synapse/
      homeserver.yaml     # Uses env vars only (no inline secrets)
      *-registration.yaml # Appservice registrations (tokens via env)
  opt/
    mautrix-discord/      # Bridge config (Discord)
    mautrix-telegram/
      data/config.yaml    # Bridge config (Telegram)
    mautrix-whatsapp/     # Bridge config (WhatsApp)
    mautrix-signal/       # Bridge config (Signal)
    bots/
      ai_chat/            # Discord AI bot (Chatbase)
      spam_bots/          # Discord moderation utilities
      discord-regional-announcement/  # Multi-webhook regional announcements

tools/
  summaries/              # Chat export + summary tooling
    export_chat.sh        # Export helper (loads root .env)
    requirements.txt      # Python deps for the toolchain
```

## Bridges explained
- Discord (srv/opt/mautrix-discord)
  - Maps Discord channels to Matrix rooms, syncing messages, edits, reactions, and media.
  - Supports webhooks/avatars and display name templates.
  - Auth and DB credentials are taken from environment variables.
- Telegram (srv/opt/mautrix-telegram)
  - Bridges Telegram groups and chats to Matrix rooms using a Telegram bot token.
  - Supports bi‑directional messaging and media; AS/HS tokens are env‑driven.
- WhatsApp (srv/opt/mautrix-whatsapp)
  - Bridges personal and group chats to Matrix rooms; DB and tokens from env.
- Signal (srv/opt/mautrix-signal)
  - Bridges personal and group chats to Matrix rooms; provisioning shared secret and keys from env.

## Quick start
1) Configure environment
- Copy `.env.example` to `.env` and fill your values (keep `.env` private).
- All configs and scripts read from the environment; do not put secrets into YAML or code.

2) Configure Synapse
- Use `srv/etc/matrix-synapse/homeserver.yaml` as reference.
- Place appservice registration files (`*-registration.yaml`) alongside homeserver config and include them in Synapse’s configuration.

3) Configure bridges
- For each bridge under `srv/opt/mautrix-*`, review the provided `config.yaml`.
- Ensure related env vars (AS/HS tokens, DB credentials, provisioning secrets) are set in `.env`.
- Start your bridges via your preferred method (containers, services). No secrets are stored in the YAML.

4) Optional: Discord bots
- AI Chat Bot: `cd srv/opt/bots/ai_chat && pip install -r requirements.txt && python bot.py`
  - Requires: `DISCORD_BOT_TOKEN`, `CHATBASE_API_KEY` in env
- Spam Bot: `cd srv/opt/bots/spam_bots && pip install -r requirements.txt && python emoji_remove.py`
  - Requires: `DISCORD_BOT_TOKEN` in env
- Regional Announcement: `cd srv/opt/bots/discord-regional-announcement`
  - See its README for usage. Configure one or more regional webhook URLs via env (e.g., `DISCORD_WEBHOOK_URL`, `DISCORD_WEBHOOK_URL_SPANISH`, `DISCORD_WEBHOOK_URL_FRENCH`, etc.).

5) Optional: Chat summaries
- `cd tools/summaries && pip install -r requirements.txt`
- Export chats: `./export_chat.sh 1w server` (loads root `.env` and optional `config/.env` overrides)
- Generate/post summary: `python summarise.py`

## Configuration & secrets
- All secrets are referenced via environment variables. See `.env.example` for a complete, grouped list.
- The tools in `tools/summaries` also load the root `.env`, with `tools/summaries/config/.env` as an optional override.
- `.gitignore` blocks secret files and build artifacts by default.

## Security note
- If tokens/keys were ever present in version history, rotate them.
- Consider adding a secret scanner (e.g., gitleaks, trufflehog) in your CI or local hooks.

## Contributing & license
- Issues and PRs are welcome. Please update `docs/` when changing configs or behavior.
- Add a LICENSE file (e.g., MIT/Apache‑2.0) appropriate for your use.
