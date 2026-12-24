# 開發日誌

新的記錄放最上面。系統如何運作見 [ARCHITECTURE.md](ARCHITECTURE.md)。

## 2026-12-24：在 Raspberry Pi OS Bullseye 上修復 v1.4

環境：樹莓派 3B+、Bullseye 32 位元、核心 5.10.92、Chromium 126。

### 已解決

**Scratch 清單和下載失效**
- 原因：舊的工作室清單介面已停用；下載專案需要 token，而新介面不允許瀏覽器從其他網站讀取。
- 解法：新增 `scratch_api.py` 作為本機代理。沒有網路或沒設定工作室時，改列出已下載的遊戲。

**網頁後端全部叫不到**
- 原因：原廠 lighttpd 把 `/cgi-bin/` 指到空的資料夾。
- 解法：安裝腳本補上本專案的 lighttpd 設定與 sudo 權限。

**LCD 全黑**
- 原因：編譯 fbcp 時把 DMA 接收通道設成 7 以上，程式一啟動就退出。
- 解法：使用預設值。

**LCD 鏡像、顏色錯亂、花屏，而且每次都不同**
- 原因：32U4 和樹莓派同時驅動 LCD。核心參數 `quiet` 讓序列埠沒有訊息，32U4 便判定樹莓派沒裝，一直不放手。
- 解法：移除 `quiet`；`lcd_reset.py` 等線路安靜後才重設 LCD 並啟動 fbcp。
- 教訓：一開始一直改方向、反相和顏色參數，都是在追症狀。設定對不對，要先確認 32U4 已放手才能判斷。

**畫面上方有白邊**
- 解法：拿掉網頁邊距。選單鍵原本是靠那條白邊接到點擊，所以補上透明的 `#menu_hotspot`。

**遊戲慢到不能玩**
- 原因：系統的 `glamor-test` 服務在 Pi 3 上關閉 3D 加速，改由 CPU 繪圖。
- 解法：停用該服務，並關掉 fkms 不支援的翻頁功能（否則會一直寫入錯誤記錄）。
- 結果：離線版 catrio 按住右鍵 8 秒，畫面從完全沒更新，變成 14 次取樣有 11 次更新。

**音量調整沒有作用**
- 原因：Bullseye 內建 PulseAudio，它直接開啟音效卡，繞過音量鍵控制的 softvol。
- 解法：停用 PulseAudio，聲音改走 `/etc/asound.conf`。
- 驗證：以測試音確認 softvol 會改變振幅（100% → 15999、60% → 1528、30% → 260、0% → 0）；
  實機遊戲中，音效卡由 Chromium 直接使用，選單可調整音量。

### 尚未解決

- **Mega Man: The Phantom Challenger 無法載入**：停在載入畫面 3 分鐘以上，記憶體和交換空間都用完。
- **供電不足**：反覆出現低電壓，CPU 會降到 600 MHz。
- **軟體重開機後 32U4 可能佔住 LCD**：原因未查明。目前的做法是關機、斷電，再開機。
- **LCD 偏藍**：曾在照片上看到，未確定是相機還是面板造成。
- **不確定 32U4 燒的是哪一版**：實機行為與 `scratchboy_32u4` 相符，與 v1.5 原始碼不符。
- **模擬器**：沒有安裝 `emulationstation`，ROM 上傳也暫時關閉。
- **舊的 CGI 程式沒有檢查輸入**：目前只開放本機使用。
- **SD 卡空間不足**：7 GB 的卡只剩約 170 MB，系統記錄佔了 700 MB 以上。

### 常用檢查

| 要確認的事 | 做法 |
|---|---|
| 32U4 是否放開 LCD | `journalctl -b -u fbcp`，應出現 `LCD bus quiet` |
| 3D 加速是否生效 | `~/.local/share/xorg/Xorg.0.log` 有 `glamor initialized`，沒有 `swrast` |
| 音量控制 | `amixer -c 0 get PCM` 會隨按鍵改變，且 `pgrep pulseaudio` 沒有結果 |
| 供電 | `vcgencmd get_throttled`，`0x0` 為正常 |
