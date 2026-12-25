# ScratchBoy v1.4 架構說明

掌上型 Scratch 遊戲機：樹莓派 3B+ 跑全螢幕瀏覽器，ATmega32U4 負責周邊與開機動畫。
修復過程與踩過的坑見 [DEVLOG.md](DEVLOG.md)，安裝細節見 [Scratchboy_Install_Note.md](Scratchboy_Install_Note.md)。

## 總覽

```
 按鍵 ──GPIO──> gpiokey1x10.py ──uinput 鍵盤 / 滑鼠點擊──┐
                                                         v
 lighttpd (本機) <──HTTP──> Chromium 全螢幕 (X + matchbox)
   │ 網頁 /var/www/html          │ 畫面                │ 聲音
   │ 後端 /var/www/cgi-bin       v                     v
   v                        /dev/fb0 720x480      ALSA softvol "PCM"
 Scratch 網站 (需要網路)         │                     │
                                 v                     v
                            fbcp-ili9341          I2S (MAX98357) 喇叭
                                 │ SPI
                                 v
 32U4 ──SPI (只在開機時)──> ILI9488 LCD 480x320
  ^
  └── 序列埠 115200：樹莓派的開機訊息
```

## 開機流程

### 為什麼要多一顆 32U4

主要是為了縮短通電後的黑畫面：樹莓派從通電到 LCD 能顯示，中間隔太久。試過兩個方向：

- **由核心驅動 LCD**：2020/01 用核心的 `fbtft` 模組點亮過 LCD，2020/08 研究過用 buildroot 製作快速開機的核心。
  32U4 成功之後，2022/02 又自行編譯核心 5.10.95 並加入 ILI9488 驅動；當時的 SD 卡上驅動是模組形式，開機分割區仍是原廠核心（檔案與重建步驟見 [kernel/2022-ili9488](kernel/2022-ili9488/README.md)）。
  但驅動要等 GPU 韌體跑完、核心載入後才會執行，補不了最前面那段黑畫面；`fbtft` 和 `fbcp-ili9341` 也會搶同一組 SPI。
- **由 32U4 搶先顯示**（2020/08/29 成功，沿用至今）：32U4 通電後不必等樹莓派，可以自己先畫開機動畫。

代價是兩顆晶片共用 LCD 的 SPI 線路，必須有下面的交接流程；交接失敗就會花屏或方向、顏色錯亂。
風扇、背光、蜂鳴器等周邊也由 32U4 負責。

### 步驟

1. 通電後，32U4 在 LCD 上畫開機動畫，同時數序列埠收到的字數。
   - 8 秒內收到 100 個字以上：約 15 秒後執行 `SPI.end()`，放開 LCD。
   - 沒收到：判定樹莓派沒裝，一直畫問號並佔住 LCD。
2. `fbcp.service` 執行 `lcd_reset.py`：等 LCD 線路連續安靜 1 秒（最多等 40 秒），重設 LCD，再啟動 `fbcp-ili9341`。
3. tty1 自動登入 → `~/.bashrc` 執行 `startx` → `~/.xinitrc` 啟動 `scratchboy.sh` 與 `matchbox-window-manager`。
4. `scratchboy.sh` 套用選單用的按鍵表 (`sb_gpio.conf`)，再用 Chromium 開啟本機網頁。
5. Chromium 結束後，原設計會換成 `retro_gpio.conf` 並啟動 `emulationstation`。目前的系統沒有安裝它。

步驟 1 依賴 `cmdline.txt` 有 `console=serial0,115200` 且**沒有 `quiet`**，以及 `config.txt` 的 `dtoverlay=disable-bt`。
只有完全斷電才能確定 32U4 會重新開始；軟體重開機後曾出現它佔住 LCD 的情況。

## 顯示

- X 畫在 720x480 的 framebuffer（由 HDMI 設定產生），`fbcp-ili9341` 複製並縮放到 LCD。
- 必須用 `vc4-fkms-v3d`，不可換成完整的 `vc4-kms-v3d`，否則 fbcp 抓不到畫面。
- LCD 腳位 (BCM)：CS 8、MISO 9、MOSI 10、CLK 11、DC 24、RST 25。
- 確認正確的設定：不反相、旋轉 180 度、SPI 除數 11。編譯參數在 `v1.4/bullseye/build_fbcp.sh`。
- X 的 3D 加速 (glamor) 必須開著，`xorg.conf` 關掉 fkms 不支援的翻頁功能。

## 聲音

`Chromium → ALSA default → softvol（控制項 PCM）→ dmix → I2S 音效卡`，設定在 `/etc/asound.conf`。

- 音量選單每次調 10%，由 `volume.lua` 執行 `amixer -c 0 set PCM`。數值存在 cookie，網頁載入時會重新套用。
- 這張音效卡沒有硬體音量，所以聲音一定要經過 softvol。**PulseAudio 必須停用**：它會直接開啟 `hw:0`，讓音量鍵失效。

## 記憶體

樹莓派 3B+ 只有 1 GB，瀏覽器很容易用完。`scratchboy-zram.service` 提供 768 MB 的壓縮交換空間 (zram)，
`/etc/chromium.d/zz-scratchboy` 關掉系統預設開啟的無障礙功能以節省資源。
Scratch 會在載入時把所有聲音解壓縮到記憶體，所以聲音總長度比檔案大小更能預測遊戲跑不跑得動。

## 模擬器 (RetroPie)

目前的系統沒有安裝模擬器，repo 只保留設定：

| 路徑 | 內容 |
|---|---|
| `v1.4/root/home/pi/.emulationstation/` | EmulationStation 的按鍵與介面設定 |
| `v1.4/root/home/pi/retro_gpio.conf` | 模擬器用的按鍵表 |
| `v1.4/root/var/www/html/retro`、`cgi-bin/*_roms.lua`、`DragAndDropFileUploading.lua` | 管理 ROM 的網頁與後端 |
| `v1.1/root/opt/retropie/configs/` | 舊版的 RetroArch 與 AdvanceMAME 設定，v1.4 沒有對應檔案 |

## 按鍵

`gpiokey1x10.py` 把 10 個 GPIO 按鍵轉成鍵盤事件。按鍵表在 `/tmp/gpio_key_mapping.conf`，
程式會再重排一次，因為 LCD 與按鍵板是上下顛倒安裝的。重排後的實際對應：

| BCM | 功能 | BCM | 功能 |
|---|---|---|---|
| 0 | 上 | 26 | 自訂鍵 `sw10` |
| 6 | 下 | 27 | 自訂鍵 `sw11` |
| 1 | 左 | 22 | 自訂鍵 `sw8` |
| 23 | 右 | 12 | 自訂鍵 `sw6` |
| 5 | 動作鍵 | 16 | 選單鍵 |

- 動作鍵 = 在畫面正中央按滑鼠左鍵。
- 選單鍵 = 在畫面最上緣 (y=0) 按滑鼠右鍵。`index.html` 的 `#menu_hotspot` 負責接住它，不可移除。
- 兩鍵同時按 = 關閉 Chromium。
- 每個遊戲可以有自己的按鍵表：網頁呼叫 `gpio_restart.lua` 改寫設定檔，再重啟 `gpiokey1x10.service`。

## 網頁與後端

| 檔案 | 用途 |
|---|---|
| `index.html` | 外框：音量與按鍵選單、Wi-Fi 狀態，用 iframe 載入其他頁面 |
| `scratchboy.html` | 遊戲清單，上下選擇、右鍵切換「已下載」 |
| `studio_settings.html` | 設定 Scratch 工作室編號 |
| `wifi_settings.html` + `wifi.py` | Wi-Fi 設定 |
| `htmlifier-offline.html` | 把專案打包成單一 HTML 供離線遊玩 |
| `scratch_api.py` | Scratch 網站的本機代理：讀工作室清單、取得下載用的 token |
| `save_pic.lua`、`upload_html.lua` | 儲存下載的縮圖與打包好的遊戲到 `/var/www/html` |

- **線上遊玩**：載入 `scratch.mit.edu/projects/<編號>/embed`。
- **離線遊玩**：載入本機的 `<編號>.html`。
- 工作室編號、音量、上次的遊戲存在 cookie；已下載清單和各遊戲按鍵表存在 localStorage。
  兩者都跟網址綁定，所以 Bullseye 安裝沿用 `http://127.0.0.1/`，不可任意改網址。
- 後端只開放給本機。部分舊的 CGI 程式沒有檢查輸入，修好之前不要對區域網路開放。

## Repo 目錄

| 路徑 | 內容 |
|---|---|
| `v1.4/root` | 要放到樹莓派上的檔案，路徑與實機相同 |
| `v1.4/bullseye` | Raspberry Pi OS Bullseye 的安裝腳本、LCD 驅動編譯腳本與補丁 |
| `firmware/32u4` | 32U4 原始碼與 LCD 函式庫 |
| `v1.1`、`v1.2` | 舊版，僅供參考 |
