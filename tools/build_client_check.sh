#!/usr/bin/env bash
# Проверочная сборка клиента через esbuild (когда Vite недоступен). Результат: client/dist-verify/
# Настоящая сборка проекта: cd client && npm install && npm run build
set -euo pipefail
cd "$(dirname "$0")/../client"
ESB=${ESBUILD:-/opt/npm-tools/node_modules/.bin/esbuild}
rm -rf dist-verify && mkdir dist-verify
NODE_PATH=${NODE_PATH:-$(npm root -g)} "$ESB" src/main.tsx --bundle --outdir=dist-verify --jsx=automatic \
  --define:process.env.NODE_ENV='"development"' --loader:.css=css --log-level=warning
cat > dist-verify/index.html <<'HTML'
<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>BookNest</title><link rel="stylesheet" href="main.css"></head><body><div id="root"></div><script type="module" src="main.js"></script></body></html>
HTML
echo "build ok: $(du -k dist-verify/main.js | cut -f1) KB js"
