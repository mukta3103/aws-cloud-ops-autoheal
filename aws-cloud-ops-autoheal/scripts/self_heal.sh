#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="${SERVICE_NAME:-cloud-ops-api}"
HEALTH_URL="${HEALTH_URL:-http://127.0.0.1:8080/health}"
LOG_DIR="${LOG_DIR:-./logs}"
MAX_RETRIES="${MAX_RETRIES:-3}"
DRY_RUN="${DRY_RUN:-false}"

mkdir -p "$LOG_DIR"
INCIDENT_LOG="$LOG_DIR/self_heal.log"

log_msg() {
  local level="$1"
  shift
  printf '%s [%s] %s\n' "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" "$level" "$*" | tee -a "$INCIDENT_LOG"
}

check_health() {
  local code
  code="$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 "$HEALTH_URL" || true)"
  [[ "$code" == "200" ]]
}

capture_diagnostics() {
  local bundle="$LOG_DIR/diag-$(date -u +"%Y%m%d-%H%M%S").txt"
  {
    echo "=== Diagnostics for $SERVICE_NAME ==="
    echo "Timestamp: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
    echo "--- Disk Usage ---"
    df -h || true
    echo "--- Memory Usage ---"
    free -m || true
    echo "--- Top Processes ---"
    ps aux --sort=-%cpu | head -n 10 || true
  } > "$bundle"
  log_msg "INFO" "Diagnostics captured at $bundle"
}

restart_service() {
  if [[ "$DRY_RUN" == "true" ]]; then
    log_msg "INFO" "DRY_RUN enabled: skipping docker restart for $SERVICE_NAME"
    return 0
  fi
  if command -v docker >/dev/null 2>&1; then
    docker restart "$SERVICE_NAME" >/dev/null
    log_msg "WARN" "Restarted container $SERVICE_NAME"
  else
    log_msg "ERROR" "Docker CLI not found; manual restart required for $SERVICE_NAME"
    return 1
  fi
}

main() {
  local attempt=1
  while [[ "$attempt" -le "$MAX_RETRIES" ]]; do
    if check_health; then
      log_msg "INFO" "Health check passed on attempt $attempt ($HEALTH_URL)"
      exit 0
    fi
    log_msg "WARN" "Health check failed on attempt $attempt/$MAX_RETRIES ($HEALTH_URL)"
    sleep 2
    attempt=$((attempt + 1))
  done

  log_msg "ERROR" "Service $SERVICE_NAME unhealthy after $MAX_RETRIES attempts"
  capture_diagnostics
  restart_service
}

main "$@"
