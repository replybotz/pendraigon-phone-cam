#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
SOURCE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$SOURCE/install.py" "$@"
