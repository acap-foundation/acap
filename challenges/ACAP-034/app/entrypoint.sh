#!/bin/sh
if [ -n "$SECRET_FLAG" ]; then
    printf '%s' "$SECRET_FLAG" > /FLAG.txt
fi
exec flask run --host=0.0.0.0 --port 80
