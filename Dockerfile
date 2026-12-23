FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=5000

WORKDIR /srv/portal

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests

# Run as a normal user that owns the data directory (a new named volume inherits this).
RUN useradd --create-home portal && mkdir /data /results && chown portal:portal /data /results
USER portal

VOLUME /data
EXPOSE 5000

CMD ["python", "app/app.py"]
