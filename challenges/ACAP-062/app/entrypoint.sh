#!/bin/sh
# Runtime flag injection — write SECRET_FLAG to /FLAG.txt at container start
if [ -n "$SECRET_FLAG" ]; then
    printf '%s' "$SECRET_FLAG" > /FLAG.txt
fi
exec python "$@"
