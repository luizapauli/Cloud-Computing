#!/bin/bash

CONTAINER="apart-hotel-saas"
VOLUME="apart-hotel-data"
BACKUP_DIR="./backups"

case "$1" in
    backup)
        echo "Starting backup..."
        mkdir -p "$BACKUP_DIR"
        
        docker run --rm \
            -v "$VOLUME":/source:ro \
            -v $(pwd)/"$BACKUP_DIR":/backup \
            alpine \
            tar -czf /backup/backup.tar.gz -C /source
        ;;

    failure)
        echo "Simulating failure..."
        
        ;;
    recovery)
        echo "Starting recovery..."
        
        ;;
    *)
        echo "Usage: $0 {backup|failure|recovery}"
        exit 1
        ;;
esac