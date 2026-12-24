# Scratchboy v1.4 部署與安裝筆記

## 1. 系統環境需求 (System Requirements)
... (略)

## 0. 部署前環境診斷 (Environment Diagnosis)
在開始安裝前，請先執行以下指令確認系統狀態：
```bash
# 1. 確認系統版本與硬體架構
uname -a

# 2. 確認是否已載入虛擬輸入模組
lsmod | grep uinput

# 3. 確認圖形界面狀態 (pyautogui 需要)
echo $DISPLAY

# 4. 確認 GPIO 權限群組
groups pi | grep gpio
```

## 1. 系統環境需求 (System Requirements)
...

... (中間章節保持不變) ...

## 7. 潛在問題推演與預防 (Troubleshooting & Risks)

### A. Python 權限與 uinput 衝突
*   **問題**：`gpiokey1x10.py` 啟動時提示無法存取 `/dev/uinput`。
*   **預防**：需執行 `sudo modprobe uinput` 並將 pi 加入相關群組，或確保以 root 權限執行。

### B. 現代 Pi OS 的 Python 限制 (PEP 668)
*   **問題**：`pip install` 報錯 "externally-managed-environment"。
*   **預防**：使用 `sudo pip3 install ... --break-system-packages` 或使用 `apt install python3-xxxx`。

### C. Lua CGI 無法執行
*   **問題**：存取網頁時直接顯示 Lua 原始碼。
*   **預防**：檢查 `/etc/lighttpd/conf-enabled/10-cgi.conf`，確保 `.lua` 指向正確的直譯器路徑。

### D. /tmp/ 設定檔權限
*   **問題**：`www-data` 無法寫入 `/tmp/gpio_key_mapping.conf`。
*   **預防**：在 `scratchboy.sh` 啟動前，先清理舊的殘留檔案，並確認 `www-data` 對 `/home/pi/` 配置檔有讀取權限。

### E. 【實戰踩坑】Pillow 套件編譯失敗 (缺少 libjpeg)
*   **問題**：安裝 `pyautogui` 時，其依賴套件 `Pillow` 會在 ARM 架構上嘗試從源碼編譯，並因找不到 `libjpeg` 而報錯 `Failed building wheel for Pillow`。
*   **解法**：放棄用 pip 編譯，改為直接安裝系統預先編譯好的套件：`sudo apt install -y python3-pil python3-tk python3-xlib libjpeg-dev`，之後再執行 `pip3 install pyautogui`。

### F. 【實戰踩坑】無頭模式 (Headless) 導致 PyAutoGUI 崩潰
*   **問題**：在沒有接螢幕或尚未啟動 X11 的狀態下啟動服務，`pyautogui` 匯入時會報錯 `KeyError: 'DISPLAY'` 或是 `Xlib.error.DisplayConnectionError: Can't connect to display ":0"`，導致按鍵驅動崩潰。
*   **解法**：必須透過 `sudo raspi-config nonint do_boot_behaviour B4` 強制開啟 Desktop Autologin，或是在純文字環境下安裝虛擬顯示伺服器 (`Xvfb`)。

### G. 【實戰踩坑】SPI LCD 黑畫面 (fbcp 驅動失效)
*   **問題**：雖然服務啟動，但外接的 SPI LCD 卻呈現黑畫面。日誌顯示 `vc_dispmanx_display_open failed!`。
*   **原因**：`fbcp-ili9341` 驅動依賴舊版的 Broadcom DispmanX API，該 API 與新版 Full KMS 驅動 (`vc4-kms-v3d`) 不相容。此外，如果沒接實體 HDMI，系統就沒畫面可複製。
*   **解法**：必須修改 `/boot/config.txt`：
    1. 將 `dtoverlay=vc4-kms-v3d` 改為 `dtoverlay=vc4-fkms-v3d` (Fake KMS)。
    2. 取消註解 `hdmi_force_hotplug=1`，強制系統產生 Framebuffer。

### H. 【實戰踩坑】LCD 顯示文字模式且 fbcp DMA 衝突 (Arduino 搶佔 SPI)
*   **問題**：`fbcp` 無法啟動，日誌出現 `DMA TX channel was in use!` 或 `DMA channel collision!`，且 LCD 卡在開機文字畫面。更改 DMA 通道甚至可能引發 Raspberry Pi 當機斷網 (Kernel Panic)。
*   **原因**：這是一個極為精妙但危險的「雙大腦」設計。系統通電初期，外接的 Arduino (ATmega32U4) 為了「極速開機體驗」搶先霸佔了 SPI (將 CS 強制拉低) 並畫上文字。當 Raspberry Pi 開機完畢、`fbcp` 準備接手時，發現 SPI 硬體被死鎖，導致 DMA 卡死。
*   **解法**：
    1. **關閉原生 SPI**：必須在 `/boot/config.txt` 註解掉 `#dtparam=spi=on`，防止系統原生驅動與 fbcp 互搶。
    2. **釋放 Arduino 控制權**：必須確保 Arduino (32u4) 在開機一段時間後，會執行 `SPI.end();` 並將 SPI 相關腳位設回 `INPUT`，釋放控制權給 Raspberry Pi。
    3. **緊急救援**：如果改壞設定導致 Pi 無法連線，可將記憶卡插回電腦，在 `boot` 槽的 `cmdline.txt` 最後加入 `systemd.mask=fbcp.service` 來封印驅動，即可安全開機除錯。

## 8. 全自動部署策略 (Zero-touch Deployment Strategy)
為了達成無人值守安裝，部署腳本必須包含以下自動化補修邏輯：

### A. 自動環境修補 (Auto-Patching)
1.  **系統架構偵測**：自動判斷 Pi 版本，選擇正確的編譯參數。
2.  **斷行符號校正**：在傳輸 `.sh` 和 `.py` 檔案時，自動執行 `tr -d '\r'` 將 CRLF 轉換為 LF，防止執行失敗。
3.  **X11 權限補正**：自動在服務檔中注入 `Environment=DISPLAY=:0` 並檢查 `xhost +` 權限。

### B. 靜默安裝流程 (Silent Install)
1.  使用 `DEBIAN_FRONTEND=noninteractive` 執行 apt 安裝。
2.  使用 `sed` 或 `echo` 自動修改 `/etc/lighttpd/conf-enabled/10-cgi.conf` 以支援 Lua（注意 `cgi.assign` 必須使用 `+=` 以防衝突）。

### C. 部署腳本功能清單 (`deploy_scratchboy_auto.py`)
1.  **SFTP 鏡像備份**：將本地 `v1.4/root` 的目錄結構完整鏡像到遠端 Pi。
2.  **依賴自動化**：檢查並補齊 `uinput`, `pyautogui`, `lighttpd` 等。
3.  **服務重載**：自動執行 `daemon-reload` 並啟動所有 `.service`。

---
*   **硬體**: Raspberry Pi (支援 GPIO, 建議有 SPI LCD 螢幕)。
*   **作業系統**: Raspberry Pi OS (建議帶有桌面版本，因為需要 Chromium 和 X11)。
*   **關鍵組件**: 
    *   **uinput**: 用於模擬鍵盤/滑鼠輸入。
    *   **X11 (Desktop)**: `pyautogui` 和 `chromium` 運行必須。
    *   **Web Server**: Lighttpd + Lua CGI。

## 2. 第一階段：安裝系統依賴 (Dependencies)
在 Pi 上執行以下指令安裝必要的軟體包：

```bash
# 更新系統
sudo apt update

# 安裝 Python 依賴
sudo apt install -y python3-rpi.gpio python3-uinput python3-pip
sudo pip3 install pyautogui --break-system-packages

# 安裝網頁伺服器與 Lua
sudo apt install -y lighttpd lua5.3
sudo lighty-enable-mod cgi

# 安裝瀏覽器與遊戲介面 (如需模擬器模式)
sudo apt install -y chromium-browser emulationstation
```

## 3. 第二階段：部署核心腳本 (Core Scripts)
將本地 `v1.4/root` 中的檔案上傳至 Pi 的對應位置：

*   **主程式**: `/home/pi/gpiokey1x10.py`, `/home/pi/scratchboy.sh`
*   **配置檔**: `/home/pi/*.conf` (sb_gpio, retro_gpio)
*   **網頁內容**: 將 `root/var/www/` 內容複製到 Pi 的 `/var/www/`
*   **CGI 權限**: 確保 `/var/www/cgi-bin/*.lua` 具有執行權限：
    ```bash
    sudo chmod +x /var/www/cgi-bin/*.lua
    ```

## 4. 第三階段：配置系統服務 (System Services)
註冊並啟動 Systemd 服務，讓系統開機自動執行：

1.  **複製服務檔**:
    將 `root/etc/systemd/system/` 下的 `.service` 檔案複製到 Pi。
2.  **啟用服務**:
    ```bash
    sudo systemctl enable gpiokey1x10.service
    sudo systemctl enable fbcp.service (如有安裝螢幕)
    sudo systemctl daemon-reload
    ```

## 5. 第四階段：關鍵設定調整
*   **uinput 權限**: 確保系統載入 uinput 模組。
    ```bash
    echo "uinput" | sudo tee -a /etc/modules
    ```
*   **目錄權限**: Scratchboy 會在 `/tmp/` 建立設定檔，需確保 `www-data` 有權限讀取 `/home/pi/` 的配置：
    ```bash
    sudo chown pi:www-data /home/pi/*.conf
    chmod 644 /home/pi/*.conf
    ```

## 6. 第五階段：啟動與測試流程
1.  **手動測試按鍵驅動**:
    ```bash
    sudo python3 /home/pi/gpiokey1x10.py
    ```
2.  **測試網頁介面**:
    在瀏覽器輸入 `http://192.168.0.22/` 檢查是否能看到介面。
3.  **執行主啟動程式**:
    ```bash
    sh /home/pi/scratchboy.sh
    ```

### G. 【實戰踩坑】SPI LCD 黑畫面 (fbcp 驅動失效)
*   **問題**：雖然服務啟動，但外接的 SPI LCD 卻呈現黑畫面。日誌顯示 `vc_dispmanx_display_open failed!`。
*   **原因**：`fbcp-ili9341` 驅動依賴舊版的 Broadcom DispmanX API，該 API 與新版 Full KMS 驅動 (`vc4-kms-v3d`) 不相容。此外，如果沒接實體 HDMI，系統就沒畫面可複製。
*   **解法**：必須修改 `/boot/config.txt`：
    1. 將 `dtoverlay=vc4-kms-v3d` 改為 `dtoverlay=vc4-fkms-v3d` (Fake KMS)。
    2. 取消註解 `hdmi_force_hotplug=1`，強制系統產生 Framebuffer。

### H. 【實戰踩坑】LCD 顯示文字模式且 fbcp DMA 衝突 (Arduino 搶佔 SPI)
*   **問題**：`fbcp` 無法啟動，日誌出現 `DMA TX channel was in use!` 或 `DMA channel collision!`，且 LCD 卡在開機文字畫面。更改 DMA 通道甚至可能引發 Raspberry Pi 當機斷網 (Kernel Panic)。
*   **原因**：這是一個極為精妙但危險的「雙大腦」設計。系統通電初期，外接的 Arduino (ATmega32U4) 為了「極速開機體驗」搶先霸佔了 SPI (將 CS 強制拉低) 並畫上文字。當 Raspberry Pi 開機完畢、`fbcp` 準備接手時，發現 SPI 硬體被死鎖，導致 DMA 卡死。
*   **解法**：
    1. **關閉原生 SPI**：必須在 `/boot/config.txt` 註解掉 `#dtparam=spi=on`，防止系統原生驅動與 fbcp 互搶。
    2. **釋放 Arduino 控制權**：必須確保 Arduino (32u4) 在開機一段時間後，會執行 `SPI.end();` 並將 SPI 相關腳位設回 `INPUT`，釋放控制權給 Raspberry Pi。
    3. **緊急救援**：如果改壞設定導致 Pi 無法連線，可將記憶卡插回電腦，在 `boot` 槽的 `cmdline.txt` 最後加入 `systemd.mask=fbcp.service` 來封印驅動，即可安全開機除錯。

## 8. 全自動部署策略 (Zero-touch Deployment Strategy)
為了達成無人值守安裝，部署腳本必須包含以下自動化補修邏輯：

### A. 自動環境修補 (Auto-Patching)
1.  **系統架構偵測**：自動判斷 Pi 版本，選擇正確的編譯參數。
2.  **斷行符號校正**：在傳輸 `.sh` 和 `.py` 檔案時，自動執行 `tr -d '\r'` 將 CRLF 轉換為 LF，防止執行失敗。
3.  **X11 權限補正**：自動在服務檔中注入 `Environment=DISPLAY=:0` 並檢查 `xhost +` 權限。

### B. 靜默安裝流程 (Silent Install)
1.  使用 `DEBIAN_FRONTEND=noninteractive` 執行 apt 安裝。
2.  使用 `sed` 或 `echo` 自動修改 `/etc/lighttpd/conf-enabled/10-cgi.conf` 以支援 Lua（注意 `cgi.assign` 必須使用 `+=` 以防衝突）。

### C. 部署腳本功能清單 (`deploy_scratchboy_auto.py`)
1.  **SFTP 鏡像備份**：將本地 `v1.4/root` 的目錄結構完整鏡像到遠端 Pi。
2.  **依賴自動化**：檢查並補齊 `uinput`, `pyautogui`, `lighttpd` 等。
3.  **服務重載**：自動執行 `daemon-reload` 並啟動所有 `.service`。

## 9. 深度系統還原配置 (Deep System Restoration)
根據 `v1.4/root/etc` 與 `boot` 目錄的源碼分析，要達到 100% 的系統還原，必須補齊以下底層配置：

### A. 網頁伺服器後端權限 (`etc/sudoers`)
Lua CGI 腳本需要控制系統硬體（重啟、調音量、設定 WiFi）。必須在 `/etc/sudoers.d/scratchboy` 中加入 `www-data` 的免密碼執行權限：
```text
www-data ALL=NOPASSWD: /sbin/ifup, /bin/cp, /usr/bin/killall, /usr/bin/amixer, /bin/systemctl, /sbin/wpa_cli, /bin/mv, /bin/chown, /bin/chmod, /bin/rm
```

### B. 網頁伺服器核心路由 (`etc/lighttpd/lighttpd.conf`)
原始設計包含特定的路由別名與安全阻擋：
*   **Alias**: 將 `/retro` 指向 `/var/www/html/retro`。
*   **Security**: 預設阻擋非 `127.0.0.1` 的連線，確保只能在 Pi 本機的 Chromium 內操作。

### C. 極簡視窗環境與自動登入 (Minimal Kiosk & Console Autologin)
Scratchboy 並未使用肥重的 PIXEL 桌面，而是採用了**極簡化 Kiosk 架構**來節省資源並實現開機即遊戲：
1.  **Console Autologin**: 系統設定為開機自動登入純文字終端機 (`tty1`)。
2.  **停用原生 GUI**: 必須徹底關閉預設的 `lightdm` 服務，並將啟動目標設為 `multi-user.target`，以防止系統顯示管理器搶奪控制權。
3.  **觸發 X Server**: `~/.bashrc` 會偵測 `tty1` 並自動執行 `startx`。
4.  **載入 Matchbox**: `~/.xinitrc` 會啟動輕量級視窗管理器 `matchbox-window-manager` 並在背景載入 Chromium。
*   **修復指令**: 
    部署腳本會安裝 `xserver-xorg xinit matchbox-window-manager`，並使用以下指令徹底關閉原生 GUI 並設定為純文字自動登入：
    ```bash
    sudo raspi-config nonint do_boot_behaviour B2
    sudo systemctl set-default multi-user.target
    sudo systemctl disable lightdm
    ```

### D. 硬體與音效層 (`boot/config.txt` & `etc/asound.conf`)
原始專案使用了 I2S DAC 音效卡並強制輸出了 720x480 的 HDMI 訊號。
*   如果使用原廠硬體：需覆寫 `/boot/config.txt` 並複製 `asound.conf` 來路由音訊。
*   如果是標準 Pi：這部分需謹慎套用，以免造成無畫面或無聲音。

---

### 目前待確認事項 (To-do List)：
1.  **螢幕驅動**: 您的 Pi 目前是接 HDMI 還是像原始設計一樣接 SPI 小螢幕？如果是 SPI，我們需要編譯 `fbcp-ili9341`。
2.  **網頁資源**: `root/var/www/` 下是否有完整的 HTML/JS 資源？
3.  **音效硬體**: `logo-sound.service` 會用到音效，需確認 Pi 的音源輸出（HDMI 或 3.5mm）。

### I. 【實戰踩坑】LCD 鏡像、反色、花屏或全黑 (2026-12-24)
*   **LCD 全黑**：`fbcp` 編譯時不可把 `DMA_RX_CHANNEL` 設成 7 以上，否則一啟動就退出。用預設值即可。
*   **方向、顏色每次不同，或花屏**：32U4 還在畫 LCD，與樹莓派互搶 SPI。32U4 開機後約 8 秒內要從序列埠收到 100 個字，否則會判定樹莓派沒裝並一直畫問號。
*   **解法**：`cmdline.txt` 要有 `console=serial0,115200`，而且**不能有 `quiet`**；`config.txt` 要有 `dtoverlay=disable-bt`。改完必須**完全斷電**再開，因為軟體重開機不會重啟 32U4。
*   **檢查**：`journalctl -b -u fbcp` 應出現 `LCD bus quiet`；若出現 `STILL BUSY` 表示 32U4 沒有放手。
*   **正確設定**：見 `v1.4/bullseye/build_fbcp.sh` (不反相、旋轉 180 度、SPI 除數 11、原廠顏色換算)。
*   **32U4 原始碼**：在 `firmware/32u4`，說明見該資料夾的 README。

### J. 【實戰踩坑】遊戲很慢、畫面幾乎不動 (2026-12-24)
*   **原因**：Raspberry Pi OS 的 `glamor-test` 服務會在 Pi 3 上自動關閉 X 的 3D 加速，Chromium 只能用 CPU 繪圖 (`swrast`)。
*   **解法**：`sudo raspi-config nonint do_glamor 0` 後重開機 (`install.sh` 已包含)。要還原則執行 `sudo raspi-config nonint do_glamor 1`。
*   **檢查**：`~/.local/share/xorg/Xorg.0.log` 應出現 `glamor initialized`，且沒有 `swrast`。
*   **注意**：軟體重開機後，32U4 可能又佔住 LCD (`STILL BUSY`)；請關機、斷電再開。

### K. 【實戰踩坑】音量調整沒有作用 (2026-12-24)
*   **原因**：PulseAudio 直接開啟音效卡，繞過 `/etc/asound.conf` 的 softvol (`PCM`)。
*   **解法**：停用 PulseAudio (`install.sh` 已包含)，重開機後生效。
