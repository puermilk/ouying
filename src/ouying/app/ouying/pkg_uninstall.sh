#!/bin/bash
# 偶影载荷：卸载时停服务、移除 systemd 单元，保留 data/（设置、缓存、日志）。
set -u
DIR=/usr/local/ouying

bash "$DIR/teardown_units.sh" >/dev/null 2>&1
echo "偶影已停止；数据保留在 $DIR/data"

# 想彻底清干净时手动执行：
#   rm -rf /usr/local/ouying
exit 0
