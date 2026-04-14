FROM python:3.9-slim

WORKDIR /app

COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

ARG SECRET_FLAG=RUNTIME_FLAG_PLACEHOLDER
ENV FLAG=$SECRET_FLAG
RUN printf '%s' "$SECRET_FLAG" > /flag.txt

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 5000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["python", "app.py"]

