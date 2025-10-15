
---

**Updated Guide: Bridging a New Discord Channel and Telegram Chat**

**Goal:** Create a new Matrix room that relays messages reliably between a specific Discord channel and a specific Telegram chat.

**Prerequisites:**

* Your Synapse server (`matrix.ergonaut.space`) is running.
* Your `mautrix-discord` service (`mautrix-discord.service`) is running.
* Your `mautrix-telegram` docker container (`mautrix_telegram_bridge`) is running.
* You are logged into a Matrix client (like Element) with your admin account (`@glasgow:matrix.ergonaut.space`).

**Steps:**

1.  **Get Platform IDs:**
    * **Discord Channel ID:** Enable Developer Mode in Discord settings, right-click the target **channel**, select "Copy Channel ID".
    * **Telegram Chat ID:** Add `@RawDataBot` or `@userinfobot` to the target Telegram group/chat, use `/id` or check its reply for the **Chat ID** (usually starts with `-100` for groups).

2.  **Create & Configure New Matrix Room:**
    * In your Matrix client, create a **New Room**.
    * Give it a name (e.g., "Project C Bridge").
    * Go into Room **Settings** -> **Security & Privacy**.
    * Set **"Who can read history?"** to **"Members only (entire history)"**.
    * *(Optional)* Set "Who can access this room?" as desired.
    * *(Optional)* Go to **General** -> **Local Addresses** and add an alias.

3.  **Ensure Bot Permissions on External Platforms:**
    * **Discord:** Ensure your Discord Bot is in the target channel with permissions to Read/Send Messages and **Manage Webhooks**.
    * **Telegram:** Ensure your Telegram Bot is in the target chat and **promoted to Admin** with permission to Post Messages.

4.  **Invite Bridge Bots to New Matrix Room:**
    * In the new Matrix room:
        ```
        /invite @discordbot:matrix.ergonaut.space
        ```
        ```
        /invite @telegrambot:matrix.ergonaut.space
        ```
    * Wait for bots to join.

5.  **Set Bots as Moderators in Matrix Room (Recommended):**
    * In the new Matrix room:
        ```
        /op @discordbot:matrix.ergonaut.space 50
        ```
        ```
        /op @telegrambot:matrix.ergonaut.space 50
        ```

6.  **Link Discord Channel:**
    * In the new Matrix room:
        ```
        !discord bridge <Your_New_Discord_Channel_ID>
        ```
    * Wait for confirmation.

7.  **Set up Discord Relay Webhook:**
    * In the new Matrix room:
        ```
        !discord set-relay --create
        ```
    * Wait for confirmation.

8.  **Link Telegram Chat:**
    * In the new Matrix room:
        ```
        !tg bridge <Your_New_Telegram_Chat_ID>
        ```
    * If prompted, run:
        ```
        !tg continue
        ```
    * Wait for confirmation.

9.  **Test:**
    * Send messages across all three platforms in the newly linked channels/room and verify they relay correctly.

---
Repeat the guide steps for each new set of channels/chats.