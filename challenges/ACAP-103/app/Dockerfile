
FROM python:3.8-slim-buster

WORKDIR /app

RUN sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g; s|security.debian.org/debian-security|archive.debian.org/debian-security|g' /etc/apt/sources.list && sed -i '/buster-updates/d' /etc/apt/sources.list && apt-get update -o Acquire::Check-Valid-Until=false && apt-get install -y curl

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY app.py app.py
COPY templates/ templates/

ARG SECRET_FLAG
ENV FLAG=$SECRET_FLAG

CMD ["python3", "app.py"]
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
