#!/usr/bin/env bash
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
UNIT="$HOME/.config/systemd/user/lattice-false-trails.service"
mkdir -p "$(dirname "$UNIT")"
cat > "$UNIT" <<EOF
[Unit]
Description=Lattice False Trails

[Service]
ExecStart=$(command -v python3) -m false_trails.runner
WorkingDirectory=$APP_DIR
Restart=always
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now lattice-false-trails.service
echo "Installed & started (user) systemd service."
