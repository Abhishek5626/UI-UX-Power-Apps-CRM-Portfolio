#!/bin/bash
# motionrun.sh <who:his|ours> <WxH> <name> <timeline>  (one headless muted Chrome on $P, killed after)
P=${P:-9462}; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
U=https://danielyesung.com/; [ $1 = ours ] && U=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_$P)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=$P','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
CDP_PORT=$P node island/tools/motionstrip.mjs ${OUT:-final/parity/motion/raw} $2 $U ${1}_$3 "$4" 2>&1 | tail -3
taskkill //PID $CP //T //F > /dev/null 2>&1
