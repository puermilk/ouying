#!/bin/bash
# 偶影载荷：写出 systemd 单元并 reload（需要 root）。幂等。
set -u
DIR=/usr/local/ouying
U=/etc/systemd/system

cat > "$U/ouying.service" <<EOF
[Unit]
Description=ouying - wogg video library for fnOS
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=$DIR
Environment=OUYING_DATA=$DIR/data
Environment=OUYING_HOST=0.0.0.0
Environment=OUYING_PORT=22669
Environment=OUYING_SOCKET=/var/apps/ouying/target/app.sock
Environment=PYTHONUNBUFFERED=1
ExecStart=/usr/bin/python3 $DIR/server.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
exit 0
