FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .

RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libc6-dev git \
 && pip install --no-cache-dir -r requirements.txt \
 && apt-get purge -y --auto-remove gcc libc6-dev git \
 && rm -rf /var/lib/apt/lists/*

COPY bot ./bot

RUN useradd -m app && chown -R app /app

USER app

EXPOSE 8080

CMD ["python", "-m", "bot"]
