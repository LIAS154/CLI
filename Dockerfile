FROM python:3.11-slim

# Playwrightと軽量Chromiumに必要な最小限のパッケージをインストール
RUN apt-get update && apt-get install -y \
    wget gnupg ca-certificates \
    libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 \
    libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 \
    libxrandr2 libgbm1 libasound2 libpango-1.0-0 libcairo2 \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir gradio playwright pillow && \
    playwright install chromium

COPY app.py .

# Renderはデフォルトでポート10000を使うため指定
ENV GRADIO_SERVER_NAME="0.0.0.0"
ENV GRADIO_SERVER_PORT=10000

EXPOSE 10000

CMD ["python", "app.py"]
