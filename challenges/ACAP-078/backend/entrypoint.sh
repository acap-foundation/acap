#!/bin/sh
# Runtime flag injection — replace <FLAG> placeholder in index.php at container start
if [ -n "$SECRET_FLAG" ]; then
    sed -i "s|<FLAG>|$SECRET_FLAG|g" /var/www/html/index.php
fi
exec docker-php-entrypoint "$@"
