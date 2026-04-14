FROM php:5-apache

COPY . .
WORKDIR /var/www/html

# Use @FLAG@ as default so the placeholder stays in index.php when no build-arg given.
# The entrypoint replaces @FLAG@ with $SECRET_FLAG at container start.
ARG SECRET_FLAG=@FLAG@

RUN sed -i s/@FLAG@/$SECRET_FLAG/g index.php

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80

ENTRYPOINT ["/entrypoint.sh"]
CMD ["apache2-foreground"]
