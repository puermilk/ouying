#!/bin/bash
# 偶影载荷：停止并移除 systemd 单元（需要 root）。幂等。
set -u
U=/etc/systemd/system

systemctl stop ouying.service    >/dev/null 2>&1
systemctl disable ouying.service >/dev/null 2>&1
rm -f "$U/ouying.service"
systemctl daemon-reload
systemctl reset-failed >/dev/null 2>&1
exit 0
