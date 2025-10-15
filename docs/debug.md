## Restart All

sudo systemctl restart matrix-synapse
sudo docker compose -f /opt/mautrix-telegram/docker-compose.yml restart
sudo systemctl restart mautrix-discord



## Logs All

sudo journalctl -u matrix-synapse.service -u mautrix-discord.service -f --no-pager & sudo docker compose -f /opt/mautrix-telegram/docker-compose.yml logs -f

## Synapse 

**Restart**

sudo systemctl restart matrix-synapse

**Logs** 

sudo journalctl -u matrix-synapse.service -f --no-pager

LOGS: tail -f /var/lib/matrix-synapse/homeserver.log

grep -E "WARN|ERROR" /var/lib/matrix-synapse/homeserver.log

## Postgres

sudo -u postgres psql -d synapse

sudo journalctl -u postgresql@12-main.service -e --no-pager
sudo systemctl reload postgresql
sudo systemctl restart postgresql@12-main
sudo systemctl status postgresql@12-main
/lib/systemd/system/postgresql@.service

CREATE DATABASE "mautrix-signal";
CREATE USER mautrixsignal WITH PASSWORD '${MAUTRIX_SIGNAL_DATABASE_PASSWORD}';
GRANT ALL PRIVILEGES ON DATABASE "mautrix-signal" TO mautrixsignal;
\q

postgres://mautrixsignal:${MAUTRIX_SIGNAL_DATABASE_PASSWORD}@localhost/mautrix-signal?sslmode=disable

## Discord

sudo journalctl -u mautrix-discord.service -f --no-pager

tail -f /opt/mautrix-discord/logs/mautrix-discord.log

sudo systemctl stop mautrix-discord
sudo systemctl status mautrix-discord

## Telegram

**Restart**

cd /opt/mautrix-telegram/ 
sudo docker compose restart bridge

**Logs**

cd /opt/mautrix-telegram/ && sudo docker compose logs --follow --tail=100

## Nginx
sudo nginx -t
sudo systemctl restart nginx


sudo systemctl restart mautrix-discord


## WhatsApp
sudo -u postgres psql -d synapse
CREATE DATABASE "mautrix-whatsapp";
CREATE USER mautrixwhatsapp WITH PASSWORD '${MAUTRIX_WHATSAPP_DATABASE_PASSWORD}';
GRANT ALL PRIVILEGES ON DATABASE "mautrix-whatsapp" TO mautrixwhatsapp;
\q


sudo -u postgres psql mautrixtelegram -c "SELECT * FROM telegram_file WHERE mxc LIKE '%dZyrblQsKQmeASviEhEZICim%';"
1745837602

sudo -u postgres psql mautrixtelegram -c "SELECT COUNT(*) FROM telegram_file WHERE timestamp < 1745358671;"

sudo -u postgres psql mautrixtelegram -c "DELETE FROM telegram_file WHERE timestamp < 1745837602;"