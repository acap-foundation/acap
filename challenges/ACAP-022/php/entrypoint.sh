#!/bin/sh
# Runtime flag injection — override build-time FLAG env var with SECRET_FLAG
if [ -n "$SECRET_FLAG" ]; then
    export FLAG="$SECRET_FLAG"
fi
exec docker-php-entrypoint "$@"
