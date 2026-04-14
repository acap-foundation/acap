FROM python:3.8-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends iputils-ping curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

# Use a placeholder so /FLAG.txt has a known value when no build-arg given.
# The entrypoint overwrites /FLAG.txt with $SECRET_FLAG at container start.
ARG SECRET_FLAG=RUNTIME_FLAG_PLACEHOLDER
RUN printf '%s' "$SECRET_FLAG" > /FLAG.txt

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

WORKDIR /app
ENTRYPOINT ["/entrypoint.sh"]
CMD ["app.py"]