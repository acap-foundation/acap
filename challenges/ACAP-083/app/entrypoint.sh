#!/bin/sh
if [ -n "$SECRET_FLAG" ]; then
    printf '<?php %s ?>\n' "$SECRET_FLAG" > /FLAG.php
fi
exec "$@"
