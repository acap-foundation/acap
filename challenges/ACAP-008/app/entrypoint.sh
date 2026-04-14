#!/bin/sh
# Runtime flag injection — override build-time baked flag with SECRET_FLAG env var
if [ -n "$SECRET_FLAG" ]; then
    export FLAG="$SECRET_FLAG"
    printf '%s' "$SECRET_FLAG" > /flag.txt
fi
exec "$@"
