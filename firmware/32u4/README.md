# ScratchBoy 32U4 韌體

ATmega32U4 負責開機動畫、LCD 背光、風扇、蜂鳴器和溫度偵測（v1.5 另外讀取類比搖桿），並跟樹莓派共用 LCD 的 SPI 線路。

| 資料夾 | 檔案日期 | 說明 |
|---|---|---|
| `scratchboy_32u4` | 2020-12-28 | v1.4 時期的版本，LCD 的 CS 由 A1 固定拉低 |
| `scratchboy_32u4_v1_5` | 2021-05-23 | v1.5，CS 改到腳位 4，加上風扇控制 |
| `libraries/ILI9488` | 2021-07-22 | 使用的 LCD 函式庫（MIT 授權，Adafruit / Jaret Burkett） |

> **不確定目前燒在掌機上的是哪一版。** 實機在序列埠收到開機訊息時會放開 LCD，這跟 `scratchboy_32u4` 相符；
> v1.5 原始碼則把接收序列埠的那段關掉了（`if(0)`），照理一定會判定樹莓派沒裝。
> 重新燒錄前，請先備份掌機上原有的韌體，也不要直接燒這份 v1.5。

## 跟樹莓派的約定

開機後約 8 秒內要從序列埠 (115200) 收到至少 100 個字，否則會判定樹莓派沒裝，一直畫問號並佔住 LCD。
收到的話，約 15 秒後執行 `SPI.end()` 放開 LCD。樹莓派端的對應處理見 `v1.4/root/home/pi/lcd_reset.py`。

## 其他相依函式庫

以下是 2026-12 電腦上安裝的版本，不一定是當年編譯時用的：

- Adafruit GFX Library 1.12.6
- TimerOne 1.1.1
- [Moving Average Library](https://github.com/AlexandreHiroyuki/MovingAverage_ArduinoLibrary) 3.2.0
