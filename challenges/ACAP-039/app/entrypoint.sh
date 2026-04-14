#!/bin/sh
if [ -n "$SECRET_FLAG" ]; then
    sed -i "s|FLAG|$SECRET_FLAG|g" /app/flag.txt
fi
exec "$@"
