#!/bin/bash
# 編譯 LCD (ILI9488) 螢幕驅動 fbcp-ili9341，在樹莓派上以 pi 執行：bash build_fbcp.sh
#
# 2026-12-24 在實機確認：方向、不反相、除數 11 都沿用 2020 年的設定，
# 顏色換算則用 fbcp 原廠寫法 (2019 年改的 >>10 / >>5 / <<1 只有四分之一亮度)。
# 面板是 ILI9488：補丁把伽瑪和電壓改成 32U4 函式庫用的 ILI9488 數值 (原本是 ILI9486L 的)。
# 若方向或顏色又錯亂，先看 journalctl -u fbcp 有沒有 "STILL BUSY"：那是 32U4 沒放開 LCD，不要急著改這裡。
# DMA 接收通道不可設成 7 以上（lite 通道），否則 fbcp 一啟動就退出、LCD 全黑；用預設值 (TX 7 / RX 1) 就好。
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HOME/fbcp-src-v14"; DEST="$HOME/fbcp-ili9341/build/fbcp-ili9341"

if [ ! -d "$SRC" ]; then
    git clone -q https://github.com/juj/fbcp-ili9341.git "$SRC.tmp"
    git -C "$SRC.tmp" checkout -q 7fd16bf
    git -C "$SRC.tmp" apply --whitespace=nowarn "$HERE/fbcp-scratchboy.patch"
    mv "$SRC.tmp" "$SRC"
fi
mkdir -p "$SRC/build" "$(dirname "$DEST")"; cd "$SRC/build"
cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 -DGPIO_TFT_BACKLIGHT=13 \
      -DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=11 \
      -DDISPLAY_ROTATE_180_DEGREES=1 -DDISPLAY_INVERT_COLORS=OFF -DCMAKE_CXX_FLAGS="" ..
make -j2
if [ -e "$DEST" ] && [ ! -e "$DEST.sb-bak" ]; then cp -a "$DEST" "$DEST.sb-bak"; fi
cp fbcp-ili9341 "$DEST.new"; mv "$DEST.new" "$DEST"
echo "完成，重新開機後生效。"
