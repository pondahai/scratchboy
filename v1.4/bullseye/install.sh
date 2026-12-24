#!/bin/bash
# 把 v1.4 補裝到 Raspberry Pi OS Bullseye (2022-01-28) 上
#
#   sudo bash install.sh [目標根目錄]     預設為 / (正在執行的機器)
#
# 只補上當初沒搬過來或搬錯的部分。被改的系統檔會先備份成 *.sb-bak，可重複執行。
set -euo pipefail

SRC="$(cd "$(dirname "$0")/../root" && pwd)"
ROOT="${1:-/}"; ROOT="${ROOT%/}"
CONFIG="$ROOT/boot/config.txt"
CMDLINE="$ROOT/boot/cmdline.txt"

[ "$(id -u)" = 0 ] || { echo "請用 sudo 執行"; exit 1; }
for f in "$CONFIG" "$CMDLINE" "$ROOT/home/pi/scratchboy.sh"; do
    [ -f "$f" ] || { echo "找不到 $f，停止安裝"; exit 1; }
done

backup() { if [ -e "$1" ] && [ ! -e "$1.sb-bak" ]; then cp -a "$1" "$1.sb-bak"; fi; }

echo "1/5 網頁介面與後端"
cp -r "$SRC/var/www/html/." "$ROOT/var/www/html/"
cp -r "$SRC/var/www/cgi-bin/." "$ROOT/var/www/cgi-bin/"
chown -R 33:33 "$ROOT/var/www"                      # www-data
chmod 755 "$ROOT"/var/www/cgi-bin/*.lua "$ROOT"/var/www/cgi-bin/*.py

echo "2/5 網頁伺服器"
# 原廠設定把 /cgi-bin/ 指到空的 /usr/lib/cgi-bin/，後端全部叫不到
for f in conf-available/10-cgi.conf lighttpd.conf; do
    backup "$ROOT/etc/lighttpd/$f"
    install -m 644 "$SRC/etc/lighttpd/$f" "$ROOT/etc/lighttpd/$f"
done
# 後端程式還有安全漏洞，且 ROM 上傳要先裝 RetroPie 才有用，所以暫時只開放本機
sed -i 's#"^/retro|^/retro/|^/cgi-bin/"#"^$"#' "$ROOT/etc/lighttpd/lighttpd.conf"
grep -qF '!~ "^$"' "$ROOT/etc/lighttpd/lighttpd.conf"
rm -f "$ROOT/etc/lighttpd/conf-enabled/99-scratchboy-lua.conf"   # 內容已包含在 10-cgi.conf

echo "3/5 後端需要的系統權限"
SUDOERS="$(mktemp)"
{ echo "# ScratchBoy 網頁後端"; grep '^www-data ' "$SRC/etc/sudoers"; } > "$SUDOERS"
visudo -cqf "$SUDOERS"
install -m 440 "$SUDOERS" "$ROOT/etc/sudoers.d/scratchboy"
rm -f "$SUDOERS"

echo "4/5 啟動腳本"
backup "$ROOT/home/pi/scratchboy.sh"
# 沿用 127.0.0.1，已存的瀏覽器設定才不會消失
sed 's#http://scratchboy.local/#http://127.0.0.1/#' "$SRC/home/pi/scratchboy.sh" > "$ROOT/home/pi/scratchboy.sh"
chown 1000:1000 "$ROOT/home/pi/scratchboy.sh"
chmod 755 "$ROOT/home/pi/scratchboy.sh"
backup "$ROOT/home/pi/volume_change.sh"
install -o 1000 -g 1000 -m 755 "$SRC/home/pi/volume_change.sh" "$ROOT/home/pi/volume_change.sh"
install -o 1000 -g 1000 -m 755 "$SRC/home/pi/lcd_reset.py" "$ROOT/home/pi/lcd_reset.py"
backup "$ROOT/etc/systemd/system/fbcp.service"
install -m 644 "$SRC/etc/systemd/system/fbcp.service" "$ROOT/etc/systemd/system/fbcp.service"

# 系統的 glamor-test 服務會在 Pi 3 上關掉 3D 加速，遊戲改由 CPU 繪圖就慢到不能玩
rm -f "$ROOT/etc/systemd/system/multi-user.target.wants/glamor-test.service" \
      "$ROOT/usr/share/X11/xorg.conf.d/20-noglamor.conf"
# 關閉閒置 10 分鐘自動關螢幕，並關掉 fkms 不支援的翻頁功能
install -m 644 "$SRC/etc/X11/xorg.conf" "$ROOT/etc/X11/xorg.conf"

# 音量鍵調的是 /etc/asound.conf 的 softvol (PCM)；PulseAudio 會直接開 hw:0 繞過它，所以停用
mkdir -p "$ROOT/etc/systemd/user" "$ROOT/etc/pulse/client.conf.d"
ln -sf /dev/null "$ROOT/etc/systemd/user/pulseaudio.service"
ln -sf /dev/null "$ROOT/etc/systemd/user/pulseaudio.socket"
printf '# ScratchBoy: audio goes straight to ALSA so the volume buttons work\nautospawn = no\n' \
    > "$ROOT/etc/pulse/client.conf.d/scratchboy.conf"

# 大型遊戲：壓縮記憶體當交換空間，並關掉用不到的無障礙功能
install -m 644 "$SRC/etc/systemd/system/scratchboy-zram.service" "$ROOT/etc/systemd/system/scratchboy-zram.service"
mkdir -p "$ROOT/etc/systemd/system/multi-user.target.wants"
ln -sf /etc/systemd/system/scratchboy-zram.service "$ROOT/etc/systemd/system/multi-user.target.wants/scratchboy-zram.service"
install -D -m 644 "$SRC/etc/chromium.d/zz-scratchboy" "$ROOT/etc/chromium.d/zz-scratchboy"

echo "5/5 開機設定"
backup "$CONFIG"
sed -i '/^# >>> scratchboy/,/^# <<< scratchboy/d' "$CONFIG"
cat >> "$CONFIG" <<'CONF'
# >>> scratchboy v1.4
[all]
# I2S 喇叭 (MAX98357)
dtparam=i2s=on
dtoverlay=hifiberry-dac
# Chromium 需要的 3D 加速；fbcp 不能搭配完整的 vc4-kms-v3d
dtoverlay=vc4-fkms-v3d
gpu_mem=128
dtoverlay=disable-bt
arm_freq_min=250
# <<< scratchboy
CONF
backup "$CMDLINE"
# 32U4 靠序列埠的開機訊息判斷樹莓派有沒有裝，quiet 會讓它一直佔住 LCD
sed -i -E '1s/(^| )quiet( |$)/ /' "$CMDLINE"
# 大型遊戲需要較多 CMA 記憶體；cmdline.txt 必須維持單行
for opt in coherent_pool=6M cma=384M; do
    grep -qw -- "$opt" "$CMDLINE" || sed -i "1s/[[:space:]]*\$/ $opt/" "$CMDLINE"
done

echo "完成，重新開機後生效。LCD 驅動請另外執行 build_fbcp.sh。"
