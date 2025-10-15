#!/usr/bin/env bash
set -euo pipefail
systemctl --user disable --now lattice-false-trails.service || true
rm -f "$HOME/.config/systemd/user/lattice-false-trails.service"
systemctl --user daemon-reload
echo "Uninstalled."
