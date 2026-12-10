#!/bin/bash
# 偶影（ouying）载荷：把运行文件铺到 /usr/local/ouying，写 systemd 单元并拉起。
# 幂等：重复执行只更新代码与静态资源，保留 data/settings.json、缓存与日志。
set -u

DIR=/usr/local/ouying
SRC="$(cd "$(dirname "$0")" && pwd)"
LOG=${TRIM_TEMP_LOGFILE:-/tmp/ouying_install.log}
touch "$LOG" 2>/dev/null || LOG=/dev/null

mkdir -p "$DIR/static" "$DIR/data/img" "$DIR/data/logs"
chmod 755 "$DIR" "$DIR/data" "$DIR/data/img" "$DIR/data/logs" 2>/dev/null

# 1) 代码
for f in "$SRC"/*.py; do
    [ -f "$f" ] && install -m 0644 "$f" "$DIR/$(basename "$f")"
done

# 2) 静态 UI
cp -a "$SRC/static/." "$DIR/static/"
find "$DIR/static" -type d -exec chmod 755 {} + 2>/dev/null
find "$DIR/static" -type f -exec chmod 644 {} + 2>/dev/null

# 3) 生命周期脚本
for f in "$SRC"/pkg_*.sh "$SRC"/setup_units.sh "$SRC"/teardown_units.sh; do
    [ -f "$f" ] && install -m 0755 "$f" "$DIR/$(basename "$f")"
done

# 4) 首次安装写默认设置；升级绝不覆盖
if [ ! -f "$DIR/data/settings.json" ]; then
    cat > "$DIR/data/settings.json" <<'JSON'
{
  "savePath": "/影视/网盘转存",
  "port": 22669
}
JSON
    chmod 600 "$DIR/data/settings.json"
fi

# 5) 单元与启动
bash "$DIR/setup_units.sh" >> "$LOG" 2>&1
systemctl enable ouying.service >/dev/null 2>&1
systemctl restart ouying.service >> "$LOG" 2>&1
exit 0
