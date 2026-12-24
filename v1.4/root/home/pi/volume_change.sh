#!/bin/bash


case "$1" in
    up) amixer -c 0 set PCM 5%+;volume=$(amixer -c 0 get PCM |grep % |awk '{print $4}'|sed 's/[^0-9]//g'|head -n 1); bar=$(seq -s '─' $(($volume / 3)) | sed 's/[0-9]//g'); notify-send "$bar " -t 150 
      ;;
    down) amixer -c 0 set PCM 5%-;volume=$(amixer -c 0 get PCM |grep % |awk '{print $4}'|sed 's/[^0-9]//g'|head -n 1); bar=$(seq -s '─' $(($volume / 3)) | sed 's/[0-9]//g'); notify-send "$bar " -t 150 
      ;;
esac

