#!/bin/sh
# Copies index.html to each section address so vyant.ai/platforms/ etc. load directly.
# Run after every change to index.html, before committing.
set -e
cd "$(dirname "$0")"
for v in platforms products capital resources about policies; do
  mkdir -p "$v"
  cp index.html "$v/index.html"
done
cp index.html 404.html
