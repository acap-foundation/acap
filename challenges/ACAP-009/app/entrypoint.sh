#!/bin/sh
if [ -n "$SECRET_FLAG" ]; then
    export FLAG="$SECRET_FLAG"
fi
exec "$@"
