#!/bin/bash

# --- Configuration Variables ---
# !! REPLACE ALL PLACEHOLDER VALUES BELOW !!

# -- PostgreSQL Database Password --
# Choose a very strong, unique password for the Synapse database user.
DB_PASSWORD="${DB_PASSWORD}"

# -- Initial Matrix Admin User --
# Choose the username and password for your first Matrix admin account.
# This user ID will be @your_admin_user:ergonaut.space
ADMIN_USER="${ADMIN_USER}"
ADMIN_PASSWORD="${ADMIN_PASSWORD}"

# -- Let's Encrypt Email --
# Enter the email address for Let's Encrypt certificate registration/notifications.
YOUR_EMAIL="${YOUR_EMAIL}"

# --- End of Configuration Variables ---

# (Optional: export these if needed)
# export DB_PASSWORD ADMIN_USER ADMIN_PASSWORD YOUR_EMAIL


Discord_Token=${DISCORD_TOKEN}
Telegram_Token=${TELEGRAM_TOKEN}


notabot: ${NOTABOT_SECRET}
password: ${NOTABOT_PASSWORD}