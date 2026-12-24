# 開發日誌

新的記錄放最上面，2019 到 2021 年的原始記錄在最後。系統如何運作見 [ARCHITECTURE.md](ARCHITECTURE.md)。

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

- **供電不足**：反覆出現低電壓，CPU 會降到 600 MHz。
- **軟體重開機後 32U4 可能佔住 LCD**：原因未查明。目前的做法是關機、斷電，再開機。
- **LCD 偏藍**：曾在照片上看到，未確定是相機還是面板造成。
- **不確定 32U4 燒的是哪一版**：實機行為與 `scratchboy_32u4` 相符，與 v1.5 原始碼不符。
- **模擬器**：沒有安裝 `emulationstation`，ROM 上傳也暫時關閉。
- **舊的 CGI 程式沒有檢查輸入**：目前只開放本機使用。
- **SD 卡空間有限**：7 GB 的卡，清掉舊的系統記錄後剩約 850 MB；記錄會再慢慢累積。

### 決定不處理

- **Mega Man: The Phantom Challenger**：對 1 GB 記憶體來說太大。專案有 21,771 個積木、1,234 張造型、約 34 分鐘的聲音
  （catrio 是 538、151、約 2 分鐘），光是聲音解壓縮就需要約 390 MB 以上。
  加上 zram 並關掉 Chromium 的無障礙功能後，約 4 分鐘可走完載入，但接著瀏覽器分頁就當掉。
  這兩項設定仍保留，因為記憶體用完時掌機較不會卡死。

### 常用檢查

| 要確認的事 | 做法 |
|---|---|
| 32U4 是否放開 LCD | `journalctl -b -u fbcp`，應出現 `LCD bus quiet` |
| 3D 加速是否生效 | `~/.local/share/xorg/Xorg.0.log` 有 `glamor initialized`，沒有 `swrast` |
| 音量控制 | `amixer -c 0 get PCM` 會隨按鍵改變，且 `pgrep pulseaudio` 沒有結果 |
| 供電 | `vcgencmd get_throttled`，`0x0` 為正常 |

---

## 2019 到 2021 年：原始開發記錄

以下是當年的工作記錄 (`readme.txt`)，由舊到新，內容保留原文。
其中的設定與檔案位置屬於當時的版本，現況請看 [ARCHITECTURE.md](ARCHITECTURE.md)。

### 原始檔案說明

````text
檔案說明

/boot/config.txt 螢幕解析度設定，SPI設定

/etc/systemd/system/ 系統服務類
gpiokey1x8.service
fbcp.service
splashscreen.service

/home/pi/.config/autostart 桌面系統自動啟動程序
gpiokey.desktop
fbcp.desktop
scratchboy.desktop

/home/pi/ 主程式
index.html
scratchboy.html
style.css
jquery.malihu.PageScroll2id.min.js
scratchboy.sh

工作記錄

````

### 2019-10-29

````text
20191029
加入settings頁面
使用chrome的web server
以web server模式執行網頁才能存取cookie
把studio id 放在cookie
為了要存取cookie所以chrome不能用隱身模式
導致斷電開機會出現restore page的詢問視窗

安裝lighttpd
啟用 cgi
在/etc/lighttpd/conf-enabled/10-cgi.conf 內設定
	cgi.assign = ( ".py" => "/usr/bin/python" )
	alias.url += ( "/cgi-bin/" => "/var/www/cgi-bin/" )

````

### 2019-10-31

````text
20191031
在lighttpd.conf 加入
$HTTP["remoteip"] != "127.0.0.1" {
  url.access-deny = ( "" )
}

pip3 instlal wifi

修改gpiokey1x8.py
將原本F5改成功能組合鍵
原本「螢幕中間按一下」配合功能鍵變成F5
功能鍵加上下鍵變成調整音量
加入顯示音量條
建立 xbindkeysrc 
~/.xbindkeysrc
裡面添加
# Increase volume
"amixer set Master 5%+;notify-send ' ' -t 500 -h string:synchronous:volume -h int:value:`amixer get Master |grep % |awk '{print $4}'|sed 's/[^0-9]//g'`  -h string:x-canonical-private-synchronous:anything"
   XF86AudioRaiseVolume
# Decrease volume
"amixer set Master 5%-;notify-send ' ' -t 500 -h string:synchronous:volume -h int:value:`amixer get Master |grep % |awk '{print $4}'|sed 's/[^0-9]//g'` -h string:x-canonical-private-synchronous:anything"
   XF86AudioLowerVolume

會使用
notify-send
但是需要增加D-BUS service才能自動跑起來

````

### 2019-11-04

````text
20191104
在/boot/cmdline.txt 加入
fbcon:map 改不輸出console 到fb

修改 fbcp.service 在啟動與關閉fbcp之前 先執行fbi 以便覆蓋framebuffer畫面
#@lxpanel --profile LXDE 關閉視窗的工具列

改成kiosk模式讓瀏覽器變安靜，奇怪本來測試kiosk模式執行會有問題
full-screen模式會導致每次啟動顯示「按下F11」提示

````

### 2019-11-08

````text
20191108
測試raspi 3 model A+ 發現記憶體只有512M 造成開機chromium運作不起來
修改
/etc/dphys-swapfile
增大swapsize到1024 測試中
開起來了，但是實在太久，都出現page unresponsive了
測試firefox 也是不行
試著移除一些應用程式
移除cups,LXDE

https://www.raspberrypi.org/forums/viewtopic.php?t=103220
這裡建議
用cmdline模式開機
登入後啟動 x window
然後執行xinit單獨執行chromium
並且為了最大化，必須要有個window manager: matchbox
以上放在 ~/.bashrc

gtk-2.0移除
https://die-antwort.eu/techblog/2017-12-setup-raspberry-pi-for-kiosk-mode/
最小安裝chromium
最後還是改成3 Model B 1GB版本
但是剛剛的努力 把一些不相干的程式拿掉了
取消原本用不到的桌面系統 改用matchbox執行單一視窗
整體反應有比較快

原本PWM的靜態雜音也變少了 但播音時的雜音還是有
關於雜音，目前推估應該是載入的東西變少了，所以開機時的靜態雜音變少


````

### 2019-11-09

````text
20191109
為了讓lighttpd的cgi的python能夠執行sudo指令，需要將www-data以及要執行的指令加入/etc/sudoers
為了以sudo指令執行wifi基地台掃描的iwlist指令，如此才能看到所有的基地台：
www-data ALL=NOPASSWD: /sbin/iwlist

關閉螢幕保護
原本的xset 方法無效
改用
/etc/X11/xorg.conf 需創建，並新增下列內容
Section "ServerFlags"
    Option         "blank time" "0"
    Option         "standby time" "0"
    Option         "suspend time" "0"
    Option         "off time" "0"
EndSection

````

### 2019-11-11

````text
20191111
使用
update-alternatives --config x-window-manager
改變桌面管理員
啟動tinywm
https://wiki.debian.org/TinyWM
tinywm不知如何啟動，用了看到的方法都無法啟動
因此暫時改回來openbox
試試看 matchbox-window-manager
之前以為有啟動matchbox結果沒有 都還是openbox 因此今天再試試看
matchbox可以啟動了
開機後待機記憶體比openbox少一點
matchbox 208M
openbox 219M

拿掉 .bashrc裡面的scratchboy啟動，改用 .config/autostart/scratchboy.desktop方式啟動(僅在openbox時有效)

目前觀察發現 .config/autostart/ 裡面的script只有 openbox會用到，其他dekstop manager不會去碰，因此如果要用matchbox來啟動scratchboy必須要在 .xinitrc裡面置入指令啟動

原本的音量控制在切換到matchbox之後失效，要在.xinitrc 裡面重新啟動 xbinkeys&

notify通知系統 改成 https://dunst-project.org/ 
sudo apt install dunst

音量通知系統 效果不好 之後改

````

### 2019-11-12

````text
20191112
wifi功能做到列表部分，可以顯示目前ap以及各AP信號強度顯示

今天第一次去找嘖嘖
嘖嘖方面教很多預熱手段

目前軟硬體有四大問題
1.wifi設定還未完成
2.離線遊玩功能
3.電池供電功能
4.外觀

i2s模組到了，接線後需要安裝驅動：
curl -sS https://raw.githubusercontent.com/adafruit/Raspberry-Pi-Installer-Scripts/master/i2samp.sh | bash 

原/boot/config.txt 裡面的audio要關掉

i2s模組調整音量的方法
https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp/pi-i2s-tweaks

i2s 音量還是不能調整

````

### 2019-11-15

````text
20191115
使用重新安裝系統方式（見firsttime.txt）
根據上述方式設定I2S
則音量可被調整

但重新安裝之後
chromium內的scratch執行變慢，裝了兩套件之後變快 libgles2-mesa-dev xorg-dev

LCD的fbcp的SPI速度原本設錯，現在fps變快很多

回頭修前一代scratchboy卻還是不能調音量
那一代裝裝拆拆太多次，套件包不知道情況
目前沒有聲音
後來把pulseaudio移除就好了

````

### 2019-11-16

````text
20191116
加上電池，使用醬鴨方式

解析度調成960x640

開始出現
*ERROR* Failed to allocate from CMA:

之前以為是KIOSK的問題 現在好像找到原因
處理中

````

### 2019-11-18

````text
20191118
CMA問題 似乎來自於webgl的底層驅動
在高螢幕解析度與大資源遊戲時會觸發這個錯誤
查了兩天，發現這個錯誤2018就有
但是都不是在運作scratch時發現的
因此綜合審視結果
決定採用折衷辦法

為了解決一個平台遊戲在某個關卡跳不上去的問題
發現要提高螢幕解析度才能讓程式正常
但是這樣一來就導致CMA定位錯誤
並且造成兩個遊戲同樣有這個問題（CMA記憶體不足）
所以退而求其次為了讓系統穩定
因此將解析度退回1.5倍
並起維持那一個程式跳不上去的問題
暫時先醬子

避掉CMA問題
/boot/cmdline.txt:
加入： coherent_pool=6M cma=384M
/boot/config.txt:
1.5x解析度
hdmi_cvt 720 480 60 6 0 0 0

關於離線遊玩
中間人代理似乎是個選項 (squid)
https://www.dinofizzotti.com/blog/2019-01-09-running-a-man-in-the-middle-proxy-on-a-raspberry-pi-3/


環境變數中加入proxy設定
https://www.instructables.com/id/Setting-Up-Proxy-Server-in-Raspberry-Pi/
這會在
/etc/environment
裡面設定proxy的位址

離線遊玩仍然無解

````

### 2019-11-19

````text
20191119
增加wifi帳號密碼功能 /var/www/cgi-bin/wifi.py
增加 visudo權限給 /var/www/cgi-bin/wifi.py
sudo visudo
增加下列
www-data ALL=NOPASSWD: /sbin/iwlist
www-data ALL=NOPASSWD: /sbin/ifup
www-data ALL=NOPASSWD: /sbin/ifdown
www-data ALL=NOPASSWD: /bin/cp
www-data ALL=NOPASSWD: /usr/bin/killall

````

### 2019-11-28

````text
20191128
更換LCD為ILI9488
cmake -DILI9486L=ON -DGPIO_TFT_DATA_CONTROL=24 -DGPIO_TFT_RESET_PIN=25 -DARMV8A=ON -DUSE_DMA_TRANSFERS=ON -DSTATISTICS=0 -DSPI_BUS_CLOCK_DIVISOR=13 -DGPIO_TFT_BACKLIGHT=13 .. 
../config.h 打開 #define BACKLIGHT_CONTROL
必須在fbcp源碼fbcp-ili9341.cpp 中將
          uint16_t r = (pixel >> 8) & 0xFC;
          uint16_t g = (pixel >> 3) & 0xF8;
          uint16_t b = (pixel << 3) & 0xFC;
 改為
          uint16_t r = (pixel >> 10) & 0x03f;
          uint16_t g = (pixel >> 5) & 0x03f;
          uint16_t b = (pixel << 1) & 0x03f;

````

### 2020-01-09

````text
20200109
去泰電雷切工坊製作外殼 兩款

````

### 2020-01-10

````text
20200110
spi lcd有一種啟動方法是利用內建於kernel的驅動
用modprobe啟動
sudo modprobe fbtft_device name=ili9481 gpios=reset:25,dc:24,cs:8,led:13
可以啟動，看到螢幕亮起來，裝置出現 /dev/fb1
但是還不知道如何使用
想起之前的微雪的方法是利用一隻fbcp程式 將fb0 複製到fb1 可是這樣會讓螢幕刷新變得粉慢
目前的方法是直接複製fb0到spi，並且他是採取「像素有變化再傳輸」的策略，因此刷新率比較快

使用fbtft_device的方法
參考來源：https://github.com/notro/fbtft/wiki
測試
raspi-config 或是到 /boot/config.txt 打開 spi

新增
/etc/modules-load.d/fbtft.conf
加入
fbtft_device

新增
/etc/modprobe.d/fbtft.conf
加入
options fbtft_device name=ili9481 gpios=reset:25,dc:24,cs:8,led:13

````

### 2020-01-11

````text
20200111
嘗試快速開機
http://himeshp.blogspot.com/2018/08/fast-boot-with-raspberry-pi.html

先到 raspi-config 關掉「先建立網路再開機」選項
B2 Wait for Network at Boot Choose whether to wait for network connection during boot               

sudo systemctl disable keyboard-setup.service
sudo systemctl disable apt-daily.service
sudo systemctl disable wifi-country.service
sudo systemctl disable hciuart.service
sudo systemctl disable raspi-config.service
sudo systemctl disable ModemManager.service
sudo systemctl disable triggerhappy.service
sudo systemctl disable avahi-daemon.service 
sudo systemctl disable rpi-eeprom-update.service 

/boot/config.txt with the following changes:

# Disable the rainbow splash screen
disable_splash=1

# Disable bluetooth
dtoverlay=pi3-disable-bt

#Disable Wifi
#dtoverlay=pi3-disable-wifi
 
# Overclock the SD Card from 50 to 100MHz
# This can only be done with at least a UHS Class 1 card
dtoverlay=sdtweak,overclock_50=100
 
# Set the bootloader delay to 0 seconds. The default is 1s if not specified.
boot_delay=0

# Overclock the raspberry pi. This voids its warranty. Make sure you have a good power supply.
force_turbo=1

測試開機模組的載入時間
systemd-analyze 

````

### 2020-01-13

````text
20200113
使用lua作為聲音cgi
在/etc/lighttpd/conf-enabled/10-cgi.conf 內加設定
cgi.assign 加入 , ".lua" => "/usr/bin/lua" 

增加 /var/www/cgi-bin/volume.lua
改用volume.lua來設定音量，反應快很多

````

### 2020-01-15

````text
20200115 藉由新編譯器（其中包含打包器功能）可以使得程式變快
https://forkphorus.github.io/packager/index.html
但不是每個遊戲都能跑，有bug

````

### 2020-01-16

````text
20200116 透明壓克力兩外殼到，透明沒問題，橘色版太厚

````

### 2020-02-05

````text
20200205
加入開機聲

測試打包器
https://github.com/forkphorus/forkphorus
效能大有增進，但是仍在開發階段，不是每個專題都能玩
https://sheeptester.github.io/words-go-here/htmlifier/
原始打包器，利用官網的scratch-vm打包，惟效能就是與官方一致

打包器可以讓專題離線遊玩

````

### 2020-02-07

````text
20200207
修改scratchboy.html
增加綠色勾勾，切換遊戲要玩線上版還是打包版（打包並存檔）
離線遊玩功能完成

chromium出現無法更新的畫面，不知道要從哪裡關掉
測試一
sudo apt-mark hold chromium-browser 結果：不是這個原因
後來使用啟動參數
--check-for-update-interval=604800
延長更新間隔

````

### 2020-02-10

````text
20200210
每個遊戲的綠色勾勾（本地下載）整合到網路連線清單
在線上模式的遊戲列表中使用空白鍵啟動下載遊戲檔案
下載打包完成後，遊戲旁會出現綠色勾勾
在離線模式時就會出現下載的遊戲了

````

### 2020-02-13

````text
20200213
跑一下javascipt測試網頁 
https://browserbench.org/JetStream/
測試chromium啟動選項對分數有無影響 答案：無影響
 --enable-accelerated-compositing

````

### 2020-02-14

````text
20200214
使用plymouth早期開機畫面模組
加入 /usr/share/plymouth/
可以正常動作，從hdmi輸出可以看到
但是fbcp跟不上
fbcp起來後馬上就進去xwindow
因此畫面被刷掉，剛好一片黑
調整了service的啟動順序
最後可以在fbcp啟動時看到動畫的最後停格畫面

本次還有調整的檔案：
/boot/cmdline.txt 加入 quiet splash silent plymouth.ignore-serial-consoles
/boot/config.txt 遮掉 disable_splash=1

````

### 2020-02-15

````text
20200215
測試64位元版本作業系統是否對效能有改進？
兩組測試
1.gentoo-on-rpi-64bit
2.Debian64Pi

什麼！？chromium-browser沒有arm64的版本？結果原來是叫做chromium
在64位元系統 實驗chromium執行scratch 沒有看到明顯效能增進

````

### 2020-02-17

````text
20200217
實驗 在config.txt裡面 開arm_64bit=1 然後執行sudo rpi-updte 啟動arm64核心

因為肺炎疫情的關係，供應鏈恐有問題
目前要確定究竟要樹莓3還是樹莓4
猜測：可能會因為系統調教的不同而需要固定一種樹莓版型

在RPi4 4G 開  arm_64bit=1  然後跑 JetSteam2 跑分結果無差異 跟 32一樣都是 24分多

測試chromium上的v8效能
https://www.babylonjs.com/demos/v8/ 
MBA:40~5x
RPi3B:11~12
RPi4B:19~20

聽說有個輕量版kiosk : kweb 試試看
https://www.raspberrypi.org/forums/viewtopic.php?t=40860
結論：沒有比較快，還是用RPi4才是解決方案

````

### 2020-02-21

````text
20200221
加裝兩顆按鍵 gpio0 gpio1
計畫：
將右側四顆鍵改為用戶自定義
有預設定義
但每個遊戲也可以獨立定義

````

### 2020-02-25

````text
20200225
測試16340電池，發現輸出電流不足，應該要選「動力」版本
測試開機聲音，用短一點的音檔，然後發現聲音會很早出來，要在service裡面加：
After=local-fs.target
才能與畫面同步出現

````

### 2020-03-03

````text
20200303
raspberry 4關閉第二個hdmi可節省0.01A
vcgencmd display_power 0 7

````

### 2020-03-04

````text
20200304
完成右側四按鍵用戶設定機制

````

### 2020-03-09

````text
20200309
config.txt加入下列，可降低待機耗電量與溫度60->55度
arm_freq_min=250

````

### 2020-03-10

````text
20200310
修正無密碼wifi的情況處理

````

### 2020-03-15

````text
20200315
完成專案列表頁面，按鈕設定的提示

測試在chromium-browser的起始頁使用scratchboy.local
以便讓cookie以及localstorage的取用可以維持一致
因為cookie以及localstorage是跟隨網域的
使用domain name可讓網域維持一致（測試中）

````

### 2020-03-16

````text
20200316
實驗安裝retropie
https://github.com/petrockblog/RetroPie-Setup
先做Basic Install

在第一次安裝時，要在setup選單中，找出splash設定將其關閉，才不會影響到我們自己的開機畫面
實驗紅白機成功
Configuration / tools -> splashscreen

實驗按鍵配置ok
修改gpiokey1x10.py將滑鼠功能規範在設定字串中，使其按鍵可以被指定為鍵盤，
當指定項目為-1則指定為滑鼠功能
現在要研究scratchboy中啟動retropie的方式

````

### 2020-03-17

````text
20200317
修改lighttpd.conf
維持現制外部ip根目錄讀取
加入開放retro目錄讀取，供retropie上傳rom之用

````

### 2020-03-18

````text
20200318
在atari部分：
發現無法固定模擬器型號（default:800,需要改成5200）
結果是要按select鍵+X進入retroarch的選單在option裡面改
因為sb只有六鍵：
select,start,A,B,
其中任天堂磁碟機需要L shoulder
而retroarch需要X
啊！這樣好了，我就設定L shoulder跟X就好啦！試試看
原來啊！用Y也可以
那按鍵設定改成X,Y就好了

````

### 2020-03-20

````text
20200320
外部ROM檔上傳器完成
連接到內部ROM檔資料夾
限制其他目錄訪問

增加收集/etc/sudoers
如有增加可直接覆蓋
之前都要用visudo指令添加

另
/boot/config.txt
原遮蔽的i2s 設定指令打開
不然會在裝好的機器上解開並覆蓋root.tar時
把聲音給弄不見

````

### 2020-03-21

````text
20200321
修正rom檔的上傳機制問題
當檔案路徑有hyphen的時候
對導致檔案名單不顯示
原因是
lua處理字串時，作為pattern的字串裡面不能有hyphen
而list.lua中做檔案顯示的地方有用到string.find
所以把
string.find第二參數的字串裡面把字串變數加:gsub("%-","%%-")
就可以了

````

### 2020-03-23

````text
20200323
加入roms清單的下載與刪除開關
已實現下載機制
刪除機制尚未實現

確立 retro_gpio.conf
+------------------------------+
| +--------+                   |
| |        |                   |
| |        +X                  |
| |        6                   |
| |  +--+Y     A+-----+ ALT    |
| |  | 20     1                |
| |  |      B+--------+ CTRL   |
| |  |     0                   |
| |  |                         |
| |  +----------------+ SHIFT  |
| |                            |
| +-------------------+ SPACE  |
|                              |
|                              |
|    FUNC_OPT---------+ 5      |
|                              |
|    FUNC_ACTION------+ 16     |
|                              |
+------------------------------+

````

### 2020-03-24

````text
20200324
因為握持舒適度的關係，今天實驗180度顛倒配置
修改
boot/config.sys 將螢幕180度轉
display_rotate=2

gpiokey1x10.py 將按鍵對應做調整（只改這一處就不用改其他地方）

````

### 2020-03-26

````text
20200326
檢討scratchboy為何要顛倒配置
因為書本型的圓弧在下方比較舒適，所以樹莓的hdmi埠必須向上出口，之後usb與網路埠就會在左，導致電源部分必須在右，而螢幕的連接器就變成必須在左，因此螢幕就會是倒反顯示。

````

### 2020-03-31

````text
20200331
emulatuonstation 裝好之後，要到 retro-setup 設定 opt/packages 加裝 advmame
另外
gpiokey1x10加入雙功能鍵按下後送出 ESC鍵
結論：
取消ESC鍵功能
本來是要用來在mame裡面進入設定選單用的
後來確定這樣無效
要變成外接鍵盤，先把功能組合鍵設好：
按tab打開選單
UI Select  -> lalt
UI Cancel -> 1 5 

````

### 2020-04-07

````text
20200407
首頁加入wifi狀態顯示

````

### 2020-05-08

````text
20200508
今天發現第二例 SW4 故障，會造成SW4長時間低電位，約1.2V，於是程式以為長按，經線路觀察發現，或許是太靠近P+線路，可能是充電器插入時有電弧跳入。
需考慮加入保護電路（BAT99以及10歐姆），還有就是把線路避開。

目前這一例是強制用提升電阻1k歐姆把電位強制拉在高電位，觀察中。

後來還是會出現電壓低下的問題，直接通電樹莓派，該腳位是正常3.2V，於是更換主板試試看。
更換主板後一切正常，研判可能是密集板加工的細屑造成短路？

````

### 2020-05-12

````text
20200512
再審查開機時間發現兩點
一是重開機時ext4 recovery
可能可以從檔案系統去下手，不讓斷電影響ext4
[    1.247659] hub 1-1:1.0: 4 ports detected
[    5.753071] EXT4-fs (mmcblk0p2): recovery complete
[    5.772885] EXT4-fs (mmcblk0p2): mounted filesystem with ordered data mode. Opts: (null)
二是random: crng init done
想辦法關掉crng
[   11.392487] brcmfmac: brcmf_c_preinit_dcmds: Firmware: BCM4345/6 wl0: Mar  2 2020 23:30:41 version 7.45.202 (r724630 CY) FWID 01-72f6ece2
[   15.966754] random: crng init done
[   15.966780] random: 7 urandom warning(s) missed due to ratelimiting

關於crng問題，有一個可能的討論串
https://askubuntu.com/questions/1018907/ubuntu-installation-stuck-at-random-crng-init-done

把rng-tools remove掉之後 沒有差別 感覺這個時間差 好像是正常的

````

### 2020-05-21

````text
20200521
送出v1.2 pcb 給 jlcpcb
加入
1.風扇規劃
2.電量量測
3.麥克風模組
4.預計攝影機模組位置在左上角，可由樹莓派拉軟排線上來正面，再黏貼方式固定模組

202005
補出先前沒有記錄到的
在v1.2版本
原gpio20改為gpio23
因為給麥克風用
修改 /home/pi/retro_gpio.conf ， sb_gpio.conf 以及 gpiokey1x10.py  
/var/www/cgi-bin/gpio_restart.lua
以上 程式 內原本20改23

+------------------------------+
| +--------+                   |
| |        |                   |
| |        +X                  |
| |        6                   |
| |  +--+Y     A+-----+ ALT    |
| |  | 23      1                |
| |  |      B+--------+ CTRL   |
| |  |     0                   |
| |  |                         |
| |  +----------------+ SHIFT  |
| |                            |
| +-------------------+ SPACE  |
|                              |
|                              |
|    FUNC_OPT---------+ 5      |
|                              |
|    FUNC_ACTION------+ 16     |
|                              |
+------------------------------+

````

### 2020-08-06

````text
20200806
修改外殼，按鍵上次開始使用剛性彎曲結構，但是按下去時接觸不良，
原因是彎曲段太短，造成下壓角度太陡，這次把彎曲段加長5mm
十字鍵底盤部分中心加挖圓孔，用來固定中心柱，
因為十字鍵會有誤觸情形，需要中心柱撐住

````

### 2020-08-24

````text
20200824
研究buildroot製作快速開機的核心

````

### 2020-08-29

````text
20200829
快速開機改用32u4搶先啟動LCD的方式，成功

````

### 2020-08-30

````text
20200830
hx-2s-jh20 b-沒有通p- ，而max17043的BAT-是直接接地，
所以 max17043測量低測電池的方法不奏效

````

### 2020-09-01

````text
20200901
32u4加入
1.樹莓派未安裝的問號閃爍
2.風扇pwm控制

電源電壓應該調在5.08V 不能是5.1V 這在無樹莓派運作時會導致螢幕白化

````

### 2020-09-15

````text
20200915
昨天第一台樣品寄出去到台南

安裝RetroPie時要注意
出現了Cant find system的錯誤
原因是一開始忘記是安裝RetroPie而去裝了emulationstation
造成home/pi目錄下有了一個.emulationstation設定檔案
單獨編譯安裝EmulationStation是不會動的
後來移除掉/usr/local/bin/emulationstaiton而改回安裝RetroPie
結果RetroPie的emulationstation去讀取了家目錄的設定檔
因此造成錯誤
將設定檔移除後就正常了


````

### 2020-09-21

````text
20200921
scratchboy台南方面的建議：
1.十字鍵會誤觸，尤其在上下時會誤觸右鍵
2.硬體建議加按鍵用來當作綠旗與紅叉專用w
3.軟體應走向框架化，易維護
4.電池電力應加強

其中左上右下鍵可加元件
電力可改電池容量為18650，電路板會稍微加大

````

### 2020-09-24

````text
20200924
十字鍵改良：
使用軟性膠板做十字鍵的固定件
確立十字鍵下方的中柱高度
可有效防止上下時誤觸左右

````

### 2020-10-19

````text
20201019
再實驗max17043電池計量模組
只連接 bat_middle,gnd,sda, scl
原模組確定故障，等待新模組到來

````

### 2020-10-23

````text
20201023
實驗fbcp的參數
其中config.h裡面的
打開 #define NO_THROTTLING
打開 #define USE_GPU_VSYNC
打開 #define ALWAYS_INTERLACING
打開 #define THROTTLE_INTERLACING
全開
加上DSPI_BUS_CLOCK_DIVISOR=8
實驗
目前螢幕顯示流暢

````

### 2020-10-29

````text
20201029
max17043模組到，實驗
發現max17043是非原廠的，因為i2c位址是0x32
正在實驗程式
發現電池只能撐幾分鐘，正在查原因

````

### 2020-11-03

````text
20201103
max17043模組目前運作可以偵測電壓
百分比方面看起來假假，感覺是根據電壓去算的百分比
因為非正品，所以觀察中
另外
今天下訂xl6009自動升降壓模組
因為原本mp1584穩壓模組根據手冊
需要3V壓差才能穩定動作
因此試試看自動升降壓模組

````

### 2020-11-05

````text
20201105
自動升降壓模組到
測試
需在輸出端加電容2200uF/16V
測試中

````

### 2020-11-18

````text
20201118
scratchboy v1.4 PCB測試
因為鋰電池盒的高度關係，塑膠柱須從原本的20mm改成22mm
壓克力尺寸也因為電池盒高度關係必須重新考慮
scratchboy v1.4的32u4程式，因為走線有變動，程式需修改ㄓ
TFT_RST從原本的A0改成12
fbcp的DSPI_BUS_CLOCK_DIVISOR要改成11不然螢幕會花花

````

### 2020-11-23

````text
20201123
HX-2S-JH20二串保護限流板
設計的過電流關閉電流值過小
導致系統運作到電池低電壓時
電流抽動導致保護板關閉
因此今天實驗將保護電路中的3904偏壓分壓電組的10k改成20k
提高限流電流值
實驗中

原本未滿電
從10:39(4335mV)到11:31(3585mV)
11:32後開始充電
到13:00亮綠燈
13:00 - 11:32 = 1:28

推測應該沒有放完
稍後測試放電

13:10(4375mV)
14:41(3515mV)
delta= 1:31
直接量測電池電壓
6.6V
斷電後回彈至
6.8V
還沒有到電池終止電壓3V

接下來測試將電阻再加大
看看是否有差別

20k - > 47k

換電組發現無法延長時間
後來發現其中一顆鋰電池剩下3V
應該是電池內部低電壓保護啟動

換電池繼續測

15:58(4765mV)
17:05(4195mV)
delta= 1:07


````

### 2020-11-24

````text
20201124
繼續測試電池跑時
11:51(4815mV)
13:11(4155mV)
delta= 1:20
電池殘餘電壓
兩顆都是3.6V
昨天的推論似乎不對

經過示波器分析暫態
發現的確是電池保護ic hy2120進入過放電保護狀態而關掉mosfet
（IC輸出信號早於bjt基極電壓，電池電壓的確在運作時急遽下降）
因此電池的確容量變小了

````

### 2020-12-02

````text
20201202
模擬器EmulationStation的theme設定為pixel
圖形與文字大小適合scratchboy的小螢幕

````

### 2020-12-03

````text
20201203
發現chrome更新之後，wifi密碼設定頁面，
載入後自動對焦密碼第一格的功能不見了
autofocus失效！
改成在onload時手動呼叫密碼第一格的 .focus()

````

### 2020-12-09

````text
20201209
整理v1.2成為v1.4
將原本/opt下的retropie拿掉
改成打包/home/pi底下的.emulationstation

````

### 2020-12-10

````text
20201210
陸陸續續遇到不明原因開機鎖住
應該是電池保護板動作了
因為只要把保護板取下再插回（用排針排母方式）
就可以解除
現象：電壓不足，樹莓派無法開機（亮燈隨後熄燈），32u4蜂鳴器短促一聲隨即靜止，不斷重複上述

````

### 2020-12-14

````text
20201214（一）
上述1210現象是在一大早上班剛插上充電電源的時候
會重複開機關機是因為此時電池保護板關閉輸出
系統全依賴充電器供電
而系統的瞬時電流過大導致充電器關閉重開因此導致

思考一開始並無此現象
比較前後改動差異
是否為改了保護板上的限流偵測電阻的緣故？
今天換上未修改的保護板測試

````

### 2020-12-17

````text
20201217
經過更換保護板，一天靜置，今天早上開機，仍然發生電源鎖住的問題
（系統依賴充電器供電，但瞬時電流供應不足，導致不斷重開機）
同時發現，此時的電池偵測板在i2cdetect -y 1指令中是消失的
一直要到保護板的兩端腳那一側脫離再插上之後，這一切才會恢復正常
持續觀察中

分析線路
再根據前後差異
這個現象是在換成186502電池之後
推論
有可能是電池本身的保護線路啟動，將輸出關閉
因此透過將附載移除（斷開保護板）讓電池保護電路復歸

````

### 2020-12-18

````text
20201218（五）
今日實驗：昨天把電池交換放，早上來先量測電壓，4.2V 3.9V，先插充電器再開電源，可以開機。
上次發現這個現象是停兩天沒開機之後發生的。
上上次也是。
持續觀察。

````

### 2020-12-25

````text
20201225
開始測試psp拇指搖桿與其類比開關轉換電路
將拇指搖桿的類比輸出轉換成開關式輸出

2020126
發生一次開機鎖住，發生過程：
先以電池開機正常，後隨即插入充電器就發生斷電，即進入電池無輸出現象
後將保護電路板拔出插入，即恢復正常

````

### 2020-12-31

````text
20201231
早上主機又發生斷電，情況是，先電池開機，後插上充電器，就發生斷電
把保護板拿開後重新插上，就正常
重複拔插充電器也沒有再發生
究竟是為何？

之前有遇到幾次，gpiokey1x10.py當掉
今天看到其中一條訊息（不確定之前的當掉是否為此原因）
於是上網找方案
在原始碼中加入
pyautogui.FAILSAFE = False

````

### 2021-02-04

````text
20210204
檢討
搖桿：改psp搖桿 目前可以 角落方向還需要再多玩幾次確認
電池：改成18650 尚未測試使用時間 還需要以新電池來測試
升降壓電路：目前可以 但需搭配新電池一起測試確認
人機界面：近期都在玩模擬器 但傾向重新規劃按鍵功能 避免增加使用左上右上
按鍵：右四按鍵的壓克力能燃存在容易斷裂的問題 須尋找替代方案
電池監控：模組運作正常 需安排設計程式讀入與顯示 尋找系統背景程式方式運作方案

````

### 2021-02-08

````text
20210208
關於插充電器後保護板鎖死一事
目前更換回舊的充電器
經過幾天拔插
沒有出現這個現象
持續觀察

````

### 2021-05-22

````text
20210522
Arduino 修改 將類比搖桿改用32u4的adc轉換後 輸出數位信號給樹莓派的上下左右
其中32u4幾個gpio有改動 詳見 kicad v1.5
注意！lcd的cs必須強制給active 因為交給Arduino ili9488 程式庫控制 會有螢幕閃動的問題
詳見Arduino 32u4 v1.5 原始碼

````
