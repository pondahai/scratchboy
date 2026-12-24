#!/bin/sh
#matchbox-window-manager -use_cursor no&

sudo -u www-data cp /home/pi/sb_gpio.conf /tmp/gpio_key_mapping.conf
sudo systemctl restart gpiokey1x10.service
/usr/bin/chromium-browser --kiosk  --disable-pinch --overscroll-history-navigation=0 --disable-extensions --disable-translate --disable-infobars --disable-session-crashed-bubble --ignore-gpu-blacklist --ignore-gpu-blocklist --enable-webgl --check-for-update-interval=604800 --app="http://scratchboy.local/?v=`date +%s`"

sudo -u www-data cp /home/pi/retro_gpio.conf /tmp/gpio_key_mapping.conf
sudo systemctl restart gpiokey1x10.service
emulationstation
killall xinit
