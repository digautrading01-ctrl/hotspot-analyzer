# Single-stage image: runs the Flask web server and the background cron worker.
# SQLite data is stored on a mounted volume; swap DATABASE_URL for Postgres if needed.
FROM python:3.12-slim

# Runtime deps: gcc/libpq for psycopg2; ca-certificates for HTTPS calls
RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc libpq-dev ca-certificates \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

ENV FLASK_ENV=production
ENV PORT=3000
EXPOSE 3000

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh
CMD ["/usr/local/bin/docker-entrypoint.sh"]
