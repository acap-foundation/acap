FROM php:5-apache

COPY . .
WORKDIR /var/www/html

ARG SECRET_FLAG

RUN sed -i s/@FLAG@/$SECRET_FLAG/g index.php

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/entrypoint.sh"]
CMD ["apache2-foreground"]
