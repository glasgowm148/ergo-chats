**Server Setup Summary (matrix.ergonaut.space on m12-ubuntu)**

**Bookmarks:**

* Nginx Main Config: `/etc/nginx/nginx.conf`
* Telegram Bridge Config: `/opt/mautrix-telegram/data/config.yaml`
* Discord Bridge Config: `/opt/mautrix-discord/config.yaml`



**Telegram Logs**
cd /opt/mautrix-telegram/ && sudo docker compose logs --follow --tail=100

sudo journalctl -u matrix-synapse.service -u mautrix-discord.service -f --no-pager & sudo docker compose -f /opt/mautrix-telegram/docker-compose.yml logs -f

sudo journalctl -u matrix-synapse.service -f --no-pager

**restart**
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl restart matrix-synapse

sudo systemctl restart mautrix-discord
cd /opt/mautrix-telegram/ 
sudo docker compose restart bridge

**Matrix Synapse Homeserver**

LOGS: tail -f /var/lib/matrix-synapse/homeserver.log

* **Installation Method:** Debian package via `apt` (`matrix-synapse-py3`).
* **Service Name:** `matrix-synapse.service`
    * Start: `sudo systemctl start matrix-synapse`
    * Stop: `sudo systemctl stop matrix-synapse`
    * Restart: `sudo systemctl restart matrix-synapse`
    * Status: `sudo systemctl status matrix-synapse`
    * Logs: `sudo journalctl -u matrix-synapse.service -f --no-pager`
* **Main Configuration:** `/etc/matrix-synapse/homeserver.yaml`
    * Loads additional `*.yaml` files from `/etc/matrix-synapse/conf.d/`.
    * **Key Settings Set:**
        * `server_name: "matrix.ergonaut.space"`
        * `public_baseurl: https://matrix.ergonaut.space`
        * `database`: PostgreSQL via Unix socket (`host: /var/run/postgresql`), user `synapse_user`, db `synapse`.
        * `listeners`: `http` on `127.0.0.1:8008` with `x_forwarded: true`.
        * `enable_registration: true` (Using reCAPTCHA).
  * `recaptcha_config`: Set via environment variables (see `.env`).
  * `macaroon_secret_key`: Set via environment variable (see `.env`).
        * `trusted_key_servers`: Set to `matrix.org`, warning suppressed.
* **Logging Configuration:** `/etc/matrix-synapse/matrix.ergonaut.space.log.config` (as defined in `homeserver.yaml`).
* **Signing Key:** `/etc/matrix-synapse/matrix.ergonaut.space.signing.key` (as defined in `homeserver.yaml`).
* **Media Storage:** `/var/lib/matrix-synapse/media_store` (as defined in `homeserver.yaml`).
* **User Registration Script:** `/opt/venvs/matrix-synapse/bin/register_new_matrix_user` (Note: Was unreliable during setup, client registration preferred).

---

**Nginx Reverse Proxy**

* **Installation Method:** Standard package via `apt` (`nginx`).
* **Service Name:** `nginx.service`
    * Reload Config: `sudo systemctl reload nginx`
    * Restart: `sudo systemctl restart nginx`
    * Status: `sudo systemctl status nginx`
    * Test Config: `sudo nginx -t`
* **Main Configuration:** `/etc/nginx/nginx.conf`
* **Site Configuration:** `/etc/nginx/sites-enabled/matrix` (Symlink to `/etc/nginx/sites-available/matrix`).
    * Defines `server` blocks listening on ports 80, 443, and 8448 for `server_name matrix.ergonaut.space;`.
    * Handles HTTP -> HTTPS redirection.
    * Handles TLS/SSL using Certbot certificates for `matrix.ergonaut.space`.
    * Includes `default_server` flag on `listen 443` directives.
    * Proxies requests (`proxy_pass`) to Synapse at `http://127.0.0.1:8008`.
* **Disabled Configs:** `/etc/nginx/sites-enabled/default`, `/etc/nginx/conf.d/matrix.conf` (and potentially `/etc/nginx/sites-enabled/matrix.conf`) were disabled/removed during troubleshooting.
* **Logs:** `/var/log/nginx/access.log`, `/var/log/nginx/error.log`.

---

**PostgreSQL Database**

* **Installation Method:** Standard package via `apt` (`postgresql`, likely version 10 or 12).
* **Service Name:** `postgresql.service` (or version-specific).
    * Reload Config: `sudo systemctl reload postgresql`
    * Restart: `sudo systemctl restart postgresql`
    * Status: `sudo systemctl status postgresql`
* **Configuration Files:**
    * Main: `/etc/postgresql/<version>/main/postgresql.conf`
    * Authentication: `/etc/postgresql/<version>/main/pg_hba.conf` (Modified for `md5` auth for `synapse_user` locally).
* **Data Directory:** `/var/lib/postgresql/<version>/main/`
* **Databases:** `synapse`, `mautrixdiscord`, `mautrixtelegram`.
* **Users:** `synapse_user`, `mautrixtelegram`.
* **Access Command:** `sudo -u postgres /usr/bin/psql <database_name>`
* **Logs:** `/var/log/postgresql/postgresql-*.log`.

---

**Mautrix-Discord Bridge**

* **Installation Method:** Systemd Service (Directly on host).
* **Service Name:** `mautrix-discord.service`
    * Restart: `sudo systemctl restart mautrix-discord`
    * Status: `sudo systemctl status mautrix-discord`
    * Logs: `sudo journalctl -u mautrix-discord.service -f --no-pager`
* **Configuration File:** `/opt/mautrix-discord/config.yaml`
    * **Key Settings:** `homeserver.address: http://localhost:8008`, `homeserver.domain: matrix.ergonaut.space`, `database.uri` (points to PG, check user/db name), `discord.token`, `discord.client_id`, `bridge.displayname_template: '{{or .Nickname .GlobalName .Username}} (Discord)'`, `bridge.public_address: https://matrix.ergonaut.space`, `bridge.enable_webhook_avatars: true`.
* **Data Location:** Likely within `/opt/mautrix-discord/`.
Database: postgres://synapse_user:${MAUTRIX_DISCORD_DATABASE_PASSWORD}@localhost/mautrix_discord?host=/var/run/postgresql
---

**Mautrix-Telegram Bridge**

* **Installation Method:** Docker Compose.
* **Location:** `/opt/mautrix-telegram/`
* **Configuration Files:**
    * Docker Compose: `./docker-compose.yml`
    * Bridge Config: `./data/config.yaml`
* **Docker Services:** `bridge`, `db`.
* **Network Mode (Bridge):** `host`.
* **Key Settings (`data/config.yaml`):**
    * `homeserver.address: http://localhost:8008`
    * `homeserver.domain: matrix.ergonaut.space`
    * `appservice.address: http://localhost:29317`
  * `appservice.database.uri`: `postgres://mautrixtelegram:${MAUTRIX_TELEGRAM_DATABASE_PASSWORD}@localhost/mautrixtelegram?sslmode=disable`
  * `telegram`: Contains `api_id` and `api_hash`. Bot token should be set via environment variable if using bot login.
    * `bridge.permissions`: Configured for `relaybot` and specific admin.
    * `bridge.state_event_formats.name_change`: Set to `''` to disable relaying name changes to Telegram.
* **Management Commands (run from `/opt/mautrix-telegram/`):**
    * `sudo docker compose up -d`
    * `sudo docker compose down`
    * `sudo docker compose restart bridge`
    * `sudo docker compose logs -f bridge`
    * `sudo docker compose ps`
* **Synapse Registration File:** `/etc/matrix-synapse/telegram-registration.yaml`.

---

**Certbot (Let's Encrypt)**

* **Installation Method:** Standard package via `apt` (`certbot`).
* **Configuration/Certificates:** `/etc/letsencrypt/` (`live`, `archive`, `renewal`).
* **Certificate Managed:** `matrix.ergonaut.space`.
* **Renewal:** Automatic via `certbot.timer` (`sudo systemctl list-timers`). Test with `sudo certbot renew --dry-run`.

---

**Firewall (UFW)**

* **Status:** `inactive` (last reported). **Enable recommended:** `sudo ufw enable`.
* **Rules Needed:** SSH (22), HTTP (80), HTTPS (443), potentially 8448 if Nginx still listens there.
    * `sudo ufw allow ssh`
    * `sudo ufw allow http`
    * `sudo ufw allow https`
    * `sudo ufw allow 8448/tcp` (If needed)
* **Check Status:** `sudo ufw status verbose`.

---

**Important Notes:**

* **Backups:** Regularly back up configuration directories (`/etc/matrix-synapse/`, `/etc/nginx/`, `/etc/letsencrypt/`, `/opt/mautrix-discord/`, `/opt/mautrix-telegram/`) and PostgreSQL databases.
* **MySQL Errors:** Underlying `apt`/`dpkg` errors related to `mysql-server` still exist on the system and should ideally be fixed (`sudo dpkg --configure -a` or `sudo apt --fix-broken install`).
* **`psql` PATH:** Use `/usr/bin/psql` explicitly when running manual PostgreSQL commands.



**Updated Section: Purging Old Media Files**

- **Purpose:** Free disk space by removing files in `/opt/bridge/media` that haven’t been modified in the past 30 days.
- **Dry Run:**  
  ```bash
  find /opt/bridge/media -type f -mtime +30 -print
  ```  
  Verify the list of files that will be deleted.
- **Deletion:**  
  ```bash
  sudo find /opt/bridge/media -type f -mtime +30 -delete
  ```  
  Permanently removes files older than 30 days.
- **Clean Up Empty Directories (Optional):**  
  ```bash
  sudo find /opt/bridge/media -type d -empty -delete
  ```  

---

**Updated Section: General Disk Space Cleanup**

- **Check Overall Disk Usage:**  
  ```bash
  df -h
  du -sh /var/* 2>/dev/null
  ```  
  Determine which directories are occupying the most space.
- **Clean Package Cache and Unused Packages (Debian/Ubuntu):**  
  ```bash
  sudo apt-get clean
  sudo apt-get autoremove
  ```
- **Limit Systemd Journal Logs:**  
  ```bash
  sudo journalctl --vacuum-size=100M
  ```  
  This command reduces the journal logs to about 100 MB.
- **Find Large Files:**  
  ```bash
  sudo find / -type f -size +100M 2>/dev/null
  ```  
  Review and remove files that are no longer needed.

---

**New Changes and Fixes as of April 29, 2025**

---

**Matrix Synapse Media Store Move:**

* Media moved from `/var/lib/matrix-synapse/media_store/` to `/mnt/synapse_media/media_store/`.
* Updated `media_store_path` inside `/etc/matrix-synapse/homeserver.yaml` to:
  ```yaml
  media_store_path: /mnt/synapse_media/media_store
  ```
* Directory permissions for `/mnt/synapse_media/media_store` set correctly:
  ```bash
  sudo chown -R matrix-synapse:matrix-synapse /mnt/synapse_media/media_store
  sudo chmod -R 755 /mnt/synapse_media/media_store
  ```

---

**Nginx SSL and Open Sockets Fixes:**


* Added inside `/etc/nginx/nginx.conf`:
  ```
  worker_rlimit_nofile 8192;
  ```
* Confirmed reload and no SSL cache errors after:
  ```bash
  sudo nginx -t
  sudo systemctl reload nginx
  ```

---

**Mautrix-Discord Avatar Proxy Fix:**

* Updated Nginx site `/etc/nginx/sites-available/matrix` to have:
  ```nginx
  location /mautrix-discord/avatar/ {
      proxy_pass http://localhost:29334/mautrix-discord/avatar/;
      proxy_set_header Host $host;
      proxy_set_header X-Real-IP $remote_addr;
      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
      proxy_set_header X-Forwarded-Proto $scheme;
  }
  ```
  (note: important trailing slash `/` was added after `/avatar/`)

* Restarted services:
  ```bash
  sudo systemctl restart nginx
  sudo systemctl restart mautrix-discord
  ```

* Verified mautrix-discord is correctly listening on port `29334`:
  ```bash
  sudo lsof -i :29334
  ```

---

**Commands to View All Matrix Logs in One Terminal:**

```bash
sudo journalctl -u matrix-synapse.service -u mautrix-discord.service -f --no-pager & sudo docker compose -f /opt/mautrix-telegram/docker-compose.yml logs -f
```

---

**Ongoing Debugging:**

* Verified avatar upload POST requests happen correctly.
* Currently debugging why final avatar update does not reflect in clients.
* Next step: Test direct avatar URL resolution.

Example generated URL format:

```bash
https://matrix.ergonaut.space/mautrix-discord/avatar/{server}/{id}/{hash}
```

(need real values from logs to construct exact testable URL)

---

**System Resource Improvements:**

* Regularly vacuuming PostgreSQL tables.
* Reducing disk bloat by purging old `/opt/bridge/media/` content older than 30 days.

---

**Overall Status:**

* Matrix, Telegram, and Discord bridges operational.
* SSL issues under control.
* File descriptor limits corrected.
* Avatar proxy still partially pending full confirmation.

---

(End of today's updates)

