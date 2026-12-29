FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    APP_ENV=production \
    APP_VERSION=1.0.0

RUN groupadd --system appgroup && useradd --system --gid appgroup appuser

WORKDIR /opt/cloud-ops
COPY app.py /opt/cloud-ops/app.py
RUN chown -R appuser:appgroup /opt/cloud-ops

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"

CMD ["python3", "/opt/cloud-ops/app.py"]
