# Asset-Driven Designer v2.4 — Zero-Setup Developer Launch Engine Container
# Includes Python 3.11, Playwright Chromium, FFmpeg, and Noto CJK + DejaVu fonts.
#
# Usage:
#   docker build -t ai-design-skills .
#   docker run --rm -v "$PWD":/work ai-design-skills launch-kit /work --lang en --zip --out-dir /work/exports/kit

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends \
      git \
      ffmpeg \
      fonts-noto-cjk \
      fonts-dejavu-core \
      libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 \
      libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
      libgbm1 libasound2 libpango-1.0-0 libcairo2 && \
    fc-cache -f && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY packages ./packages
COPY skills ./skills
COPY web_studio ./web_studio
COPY docs ./docs

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir ".[tts]" && \
    python3 -m playwright install chromium

WORKDIR /work
ENTRYPOINT ["ads"]
CMD ["--help"]
