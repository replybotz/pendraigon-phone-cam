#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Explicit, one-time host setup. Does not install packages or unload any module.
set -eu
if [ "$(id -u)" -ne 0 ]; then
    echo 'Run this helper with: sudo sh setup-system.sh' >&2; exit 1
fi
if ! command -v modprobe >/dev/null; then echo 'Install your distribution kmod package.' >&2; exit 1; fi
if [ ! -d /sys/module/v4l2loopback ]; then
    # Let the kernel select an unused device number; do not replace existing cameras.
    if ! modprobe v4l2loopback exclusive_caps=1 card_label='PendrAIgon Phone Cam'; then
        echo 'Could not load v4l2loopback. Check kernel headers, DKMS build and Secure Boot signing.' >&2; exit 1
    fi
else
    # Reuse an existing loopback; do not create duplicates on every invocation.
    FOUND=0
    if command -v v4l2-ctl >/dev/null; then
        for node in /dev/video*; do
            [ -e "$node" ] || continue
            if v4l2-ctl --device "$node" --info 2>/dev/null | grep -q 'v4l2 loopback'; then FOUND=1; fi
        done
    else
        echo 'Install v4l-utils to identify existing loopbacks safely, then rerun.' >&2; exit 1
    fi
    if [ "$FOUND" -eq 0 ]; then
        if command -v v4l2loopback-ctl >/dev/null; then
            v4l2loopback-ctl add -n 'PendrAIgon Phone Cam' -x 1
        else
            echo 'Module already loaded but no virtual device found. Install v4l2loopback utilities, then rerun.' >&2; exit 1
        fi
    fi
fi
printf '%s\n' 'Virtual webcam setup complete. Open Phone Cam and press Refresh.' 'This helper makes no persistent boot configuration. Rerun after reboot if needed.'
