# 2022 年的 ILI9488 核心驅動實驗

2022/02 自行編譯 Linux 5.10.95，嘗試由核心直接驅動 LCD。這是歷史記錄，**掌機目前不使用**，
現在的 LCD 驅動是 `fbcp-ili9341`（見 [v1.4/bullseye/build_fbcp.sh](../../v1.4/bullseye/build_fbcp.sh)）。

檔案取自 2026/12/24 修復前的 SD 卡，內容未修改。沒有記錄顯示當時 LCD 是否點亮。

| 檔案 | 內容 |
|---|---|
| `fb_ili9488.c` | 當時最後使用的驅動，標示作者為 BIRD TECHSTEP (2019)，GPL v2 以上 |
| `ili9488.patch` | 最早套用的補丁，作者 sachin (2016)；其中的驅動後來被上面那個檔案取代 |
| `kernel.config` | 核心設定，放到原始碼目錄時要改名為 `.config` |

## 重建步驟

依 SD 卡上的 Git 資料與指令記錄整理，尚未重新執行過。在樹莓派上：

```bash
sudo apt install git build-essential flex bison libssl-dev libncurses-dev bc
KDIR="$PWD/linux"
git init "$KDIR" && cd "$KDIR"
git fetch --depth=1 https://github.com/raspberrypi/linux b0272c695e99a8dcc3a01298db56361333f1fdcf
git checkout FETCH_HEAD
```

1. 複製 `fb_ili9488.c` 到 `drivers/staging/fbtft/`。
2. 在該目錄的 `Makefile` 加入 `obj-$(CONFIG_FB_TFT_ILI9488)     += fb_ili9488.o`。
3. 在該目錄的 `Kconfig` 加入：

   ```
   config FB_TFT_ILI9488
   	tristate "FB driver for the ILI9488 LCD Controller"
   	depends on FB_TFT
   	help
   	  Generic Framebuffer support for ILI9488
   ```

4. 複製 `kernel.config` 為原始碼目錄的 `.config`。
5. 執行 `make -j4`，再執行 `sudo make modules_install`。驅動是模組 (`=m`)。

當時編好的核心沒有裝進開機分割區。
