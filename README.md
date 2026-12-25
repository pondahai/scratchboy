# ScratchBoy

**可以玩 Scratch 遊戲、也能玩自己設計的遊戲的掌上型遊戲機。**

<img src="sb_pic/JPG/IMG_7673.jpg" alt="五種顏色的 ScratchBoy 排成一列" width="720">

[Scratch](https://scratch.mit.edu) 是兒童學程式常用的平台，但作品通常只能在電腦上玩。
ScratchBoy 透過 Wi-Fi 連到 Scratch 工作室，把裡面的遊戲搬到掌機上，讓自己寫的遊戲有一個可以帶著走的舞台。

## 功能

- 輸入 Scratch 工作室編號，就會列出裡面的遊戲
- 線上直接玩，或下載到掌機，沒有網路也能玩
- 每個遊戲可以設定自己的按鍵
- 在掌機上調整音量、設定 Wi-Fi

## 硬體（v1.4）

| 項目 | 規格 |
|---|---|
| 主機 | Raspberry Pi 3B+（1 GB 記憶體） |
| 輔助晶片 | ATmega32U4：開機動畫、背光、風扇、蜂鳴器 |
| 螢幕 | 3.5 吋 ILI9488，480x320，SPI |
| 聲音 | I2S 單聲道喇叭 (MAX98357) |
| 按鍵 | 方向鍵 4 個、自訂鍵 4 個、動作鍵、選單鍵 |
| 電源 | 5.1V 2.5A，或 2 串鋰電池 |

## 操作

| 按鍵 | 功能 |
|---|---|
| 上、下 | 選擇遊戲 |
| 右 | 切換「下載到掌機」 |
| 動作鍵 | 進入遊戲、按下綠旗 |
| 選單鍵 | 開啟音量與按鍵設定 |

## 安裝

以下適用於已設定好自動登入與基本套件的 Raspberry Pi OS Bullseye（32 位元）。
從空白卡片開始的步驟見 [firsttime.txt](firsttime.txt) 與 [安裝筆記](Scratchboy_Install_Note.md)。

```bash
git clone --depth 1 https://github.com/pondahai/scratchboy.git
cd scratchboy/v1.4/bullseye
bash build_fbcp.sh        # 編譯 LCD 驅動
sudo bash install.sh      # 安裝網頁、服務與系統設定
sudo poweroff
```

關機後**拔掉電源 10 秒再開機**。只用軟體重開機時，32U4 可能會佔住 LCD。

> 整個 repo 約 550 MB，請先確認 SD 卡空間。

## 目前狀態

2026 年 12 月在 Raspberry Pi OS Bullseye 上修復完成：LCD、遊戲清單、下載、離線遊玩與音量都可使用。

已知限制：
- 太大的 Scratch 專案會因記憶體不足而無法執行
- 供電不足時 CPU 會降速，遊戲會變慢
- 模擬器 (RetroPie) 只保留設定，目前沒有安裝

## 文件

| 文件 | 內容 |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | 系統架構：開機流程、顯示、聲音、按鍵、網頁後端 |
| [DEVLOG.md](DEVLOG.md) | 開發日誌：2026 年的修復，以及 2019 到 2021 年的原始記錄 |
| [Scratchboy_Install_Note.md](Scratchboy_Install_Note.md) | 安裝筆記與疑難排解 |
| [firmware/32u4](firmware/32u4/README.md) | 32U4 韌體說明 |
| [production.txt](production.txt) | 組裝注意事項 |
| [使用手冊](manual/SB手冊.pdf) | 操作手冊 (PDF) |

## 目錄

| 路徑 | 內容 |
|---|---|
| `v1.4/` | 目前使用的版本 |
| `v1.1/`、`v1.2/` | 舊版 |
| `firmware/` | 32U4 原始碼 |
| `kernel/2022-ili9488/` | 2022 年的核心 LCD 驅動實驗與重建步驟，目前不使用 |
| `BOM/`、`modules/` | 零件清單與模組資料 |
| `大海面板切割0325/`、`sb_v1_2_front_key/`、`*.stl` | 面板切割圖、按鍵圖與外殼 3D 模型 |
| `tools/` | 部署與診斷腳本，執行前要把樹莓派的登入密碼設在環境變數 `SB_PASSWORD` |
| `game/`、`super mario bros/` | 遊戲素材 |
| `sb_pic/`、`manual/` | 照片與手冊 |

## 歷程

- 2019/09 計畫開始
- 2019/10 初代樣機完成，參加 Maker Faire Taipei 2019
- 2020/11 v1.4 電路板測試
- 2021/05 v1.5 韌體，類比搖桿改由 32U4 讀取
- 2026/12 在 Bullseye 上修復 v1.4

## 聲明

ScratchBoy 是 ScratchBoy 團隊的作品，與 Scratch 官方無關。
Scratch 是 Scratch 基金會與麻省理工學院媒體實驗室終身幼兒園團隊合作的計畫，可在 <https://scratch.mit.edu> 免費使用。
