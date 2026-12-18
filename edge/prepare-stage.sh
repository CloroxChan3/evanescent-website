#!/bin/sh
set -eu
# Print the private runtime directory for nginx -p. Requires a built home/dist.
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
test -f "$here/../home/dist/index.html"
stage=$(mktemp -d)
cp "$here"/*.conf "$stage/"
ln -s "$here/../home/dist" "$stage/home"
ln -s "$here/../app/static" "$stage/app-static"
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj '/CN=evanescent.cool' \
    -addext 'subjectAltName=DNS:evanescent.cool,DNS:www.evanescent.cool,DNS:img.evanescent.cool,DNS:blog.evanescent.cool' \
    -keyout "$stage/key.pem" -out "$stage/cert.pem" 2>/dev/null
printf '%s\n' "$stage"
