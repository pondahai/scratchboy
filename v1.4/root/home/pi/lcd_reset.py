#!/usr/bin/python3
"""啟動 fbcp 前，等 32U4 放開 LCD 的 SPI 線路，再重設 LCD (ILI9488)。

32U4 通電後會先在 LCD 上畫開機動畫，約 15 秒後才放手。兩邊同時送訊號會讓
方向、顏色錯亂或花屏。32U4 若在 8 秒內沒從序列埠收到 100 個字，會判定樹莓派
沒裝並一直畫問號，所以 cmdline.txt 要有 console=serial0 而且不能有 quiet。
"""
import time
import RPi.GPIO as G

CS, MISO, MOSI, CLK, DC, RST = 8, 9, 10, 11, 24, 25
QUIET_SECONDS = 1.0     # 線路要連續安靜這麼久才接手
MAX_WAIT = 40.0


def wait_for_quiet_bus():
    for pin in (CS, MOSI, CLK, DC):
        G.setup(pin, G.IN, pull_up_down=G.PUD_OFF)
    start = quiet_since = time.monotonic()
    last = None
    while True:
        now = time.monotonic()
        levels = (G.input(CLK), G.input(MOSI), G.input(DC))
        if levels != last:
            last, quiet_since = levels, now
        if now - quiet_since >= QUIET_SECONDS:
            print("LCD bus quiet after %.1fs" % (now - start), flush=True)
            return
        if now - start >= MAX_WAIT:
            print("LCD bus STILL BUSY after %.0fs: 32U4 has not released it" % MAX_WAIT, flush=True)
            return


def read_id():
    G.output(CS, 0)
    G.output(DC, 0)
    for i in range(7, -1, -1):          # 指令 0x04：讀 ID
        G.output(MOSI, 0x04 >> i & 1)
        G.output(CLK, 1)
        G.output(CLK, 0)
    G.output(DC, 1)
    value = 0
    for _ in range(25):                 # 1 個空位元 + 24 位元 ID
        value = value << 1 | G.input(MISO)
        G.output(CLK, 1)
        G.output(CLK, 0)
    G.output(CS, 1)
    return value & 0xFFFFFF


def reset():
    G.output(CS, 1)
    for level, wait in ((1, .02), (0, .05), (1, .2)):
        G.output(RST, level)
        time.sleep(wait)


G.setwarnings(False)
G.setmode(G.BCM)
G.setup(RST, G.OUT, initial=1)
wait_for_quiet_bus()
for pin, level in ((CS, 1), (MOSI, 0), (CLK, 0), (DC, 1)):
    G.setup(pin, G.OUT, initial=level)
G.setup(MISO, G.IN)
reset()
print("LCD ID: %06x" % read_id(), flush=True)
