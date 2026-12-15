#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build-pages.py
python3 tools/build-hero-options.py
node tools/build-template.js
node tools/build-search.js
node tools/clean-urls.js
node tools/strip-comments.js .
