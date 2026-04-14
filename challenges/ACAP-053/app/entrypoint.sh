#!/bin/sh
# Runtime flag injection — write SECRET_FLAG to flag.txt at container start
if [ -n "$SECRET_FLAG" ]; then
    printf '%s\n' "$SECRET_FLAG" > /app/flag.txt
fi
exec "$@"
