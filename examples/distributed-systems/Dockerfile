FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY producer.py worker.py ./
RUN groupadd --system app && useradd --system --gid app app \
    && mkdir -p /app && chown -R app:app /app
USER app
EXPOSE 8000
