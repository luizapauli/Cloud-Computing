#!/bin/bash

CONTAINER="apart-hotel-saas"
VOLUME="apart-hotel-data"
BACKUP_DIR="./backups"
IMAGE="apart-hotel-saas"

case "$1" in
    backup)
        echo "Starting backup..."
        mkdir -p "$BACKUP_DIR"

        docker run --rm \
            -v "$VOLUME":/source:ro \
            -v "$(pwd)/$BACKUP_DIR:/backup" \
            alpine \
            sh -c 'tar -czf /backup/backup.tar.gz -C /source rooms.db'
        echo "t_backup: [$(date '+%d/%m/%Y - %H:%M:%S')]"
;;

    failure)
        echo "Simulating failure..."
        echo "t_failure: [$(date '+%d/%m/%Y - %H:%M:%S')]"

        docker stop "$CONTAINER"
        docker rm "$CONTAINER"

        echo "Removing Docker Volume..."
        docker volume rm "$VOLUME"

        echo "Volume failure completed."

;;
    recovery)
        echo "Starting recovery..."

        echo "Creating Docker volume..."
         docker volume create "$VOLUME"

        echo "Restoring database..."

        docker run --rm \
            -v "$VOLUME":/restore \
            -v "$(pwd)/$BACKUP_DIR:/backup:ro" \
            alpine \
            tar -xzf /backup/backup.tar.gz -C /restore

        echo "Creating container..."
        docker run -d \
            --name "$CONTAINER" \
            -p 8000:8000 \
            -v "$VOLUME":/data \
            "$IMAGE"

        echo "Recovery completed successfully"
        echo "t_recovery: [$(date '+%d/%m/%Y - %H:%M:%S')]"
        ;;
    *)
        echo "Usage: $0 {backup|failure|recovery}"
        exit 1
        ;;
esac