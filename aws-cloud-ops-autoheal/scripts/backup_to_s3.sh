#!/usr/bin/env bash
set -euo pipefail

SOURCE_DIR="${SOURCE_DIR:-./logs}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
S3_BUCKET="${S3_BUCKET:-yasasvi-cloud-ops-backups-ap-south-1}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"
DRY_RUN="${1:-}"

mkdir -p "$BACKUP_DIR"

TIMESTAMP="$(date -u +"%Y%m%d-%H%M%S")"
ARCHIVE_NAME="cloud-ops-backup-${TIMESTAMP}.tar.gz"
ARCHIVE_PATH="${BACKUP_DIR}/${ARCHIVE_NAME}"
CHECKSUM_PATH="${ARCHIVE_PATH}.sha256"

if [[ ! -d "$SOURCE_DIR" ]]; then
  echo "Source directory not found: $SOURCE_DIR" >&2
  exit 1
fi

tar -czf "$ARCHIVE_PATH" -C "$(dirname "$SOURCE_DIR")" "$(basename "$SOURCE_DIR")"
sha256sum "$ARCHIVE_PATH" > "$CHECKSUM_PATH"

echo "Created backup: $ARCHIVE_PATH"
echo "Created checksum: $CHECKSUM_PATH"

if [[ "$DRY_RUN" == "--dry-run" ]]; then
  echo "Dry-run mode: skipping S3 upload to s3://${S3_BUCKET}/archives/${ARCHIVE_NAME}"
else
  if command -v aws >/dev/null 2>&1; then
    aws s3 cp "$ARCHIVE_PATH" "s3://${S3_BUCKET}/archives/${ARCHIVE_NAME}"
    aws s3 cp "$CHECKSUM_PATH" "s3://${S3_BUCKET}/archives/${ARCHIVE_NAME}.sha256"
    echo "Uploaded backup and checksum to s3://${S3_BUCKET}/archives/"
  else
    echo "AWS CLI not installed; local backup retained at $ARCHIVE_PATH" >&2
    exit 1
  fi
fi

find "$BACKUP_DIR" -name "cloud-ops-backup-*.tar.gz*" -type f -mtime +"$RETENTION_DAYS" -delete
echo "Retention cleanup completed (${RETENTION_DAYS} days)"
