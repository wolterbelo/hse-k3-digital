#!/bin/sh
# Backup harian database + foto. Jalankan dari folder proyek di server:
#   sh deploy/backup.sh
# Jadwalkan tiap jam 02:00 dengan:  crontab -e
#   0 2 * * * cd /root/hse-k3-digital && sh deploy/backup.sh >> backup.log 2>&1
set -e
TGL=$(date +%F)
DIR=backups
mkdir -p "$DIR"
COMPOSE="docker compose -f docker-compose.prod.yml --env-file .env.prod"

$COMPOSE exec -T db pg_dump -U hse hse_k3 | gzip > "$DIR/db_$TGL.sql.gz"
$COMPOSE exec -T backend tar czf - -C /app media > "$DIR/media_$TGL.tar.gz"

# simpan 14 hari terakhir saja
find "$DIR" -name "*.gz" -mtime +14 -delete
echo "Backup $TGL selesai: $(ls -1 $DIR | wc -l) file di folder $DIR"
