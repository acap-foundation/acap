FROM php:7.4-apache

COPY . /var/www/html/

EXPOSE 80

RUN apt-get update -y

RUN apt-get install -y curl

# Use <FLAG> as default so the placeholder stays in index.php when no build-arg given.
# The entrypoint replaces <FLAG> with $SECRET_FLAG at container start.
ARG SECRET_FLAG=<FLAG>
RUN sed -i "s|<FLAG>|$SECRET_FLAG|" /var/www/html/index.php

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["apache2-foreground"]
