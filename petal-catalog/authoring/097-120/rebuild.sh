#!/bin/sh
set -eu
PYTHON="${PYTHON:-/usr/bin/python3}"
"$PYTHON" editable/fetch.py
"$PYTHON" editable/golden.py
"$PYTHON" editable/sculpt.py
"$PYTHON" -c "import sys;sys.path.insert(0,'editable');from sculpt import *;generate(115,'115_8','soul-splitter-eternal')"
node editable/render.cjs
"$PYTHON" editable/qa.py
