FROM tiangolo/uvicorn-gunicorn-fastapi:python3.9

RUN pip3 install lxml==5.2.2

COPY . /app

# Use FLAG as default so flag.txt stays as "FLAG" when no build-arg given.
# The entrypoint overwrites /app/flag.txt with $SECRET_FLAG at container start.
ARG SECRET_FLAG=FLAG

RUN sed -i s/FLAG/$SECRET_FLAG/g flag.txt

RUN chmod +x /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]