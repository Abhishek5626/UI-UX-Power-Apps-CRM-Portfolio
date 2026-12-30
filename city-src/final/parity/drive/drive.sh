#!/bin/bash
D=/c/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/drive
C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
python $D/routes.py island/island.py island/assets/island.json $D/routes.json > $D/routes.txt
URL=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_9496)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=9496','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
JS=$(sed "s#__ROUTES__#$(cat $D/routes.json)#" $D/drive.js)
CDP_PORT=9496 node island/refshot.mjs final/parity/drive/raw 1440x900 about:blank "g:$URL" w:9000 "c:look around" w:1500 "e:$JS" "e:__drv.slice(1400,2800)" "e:__drv.slice(2800,4200)" "e:__drv.slice(4200,5600)" "e:__drv.slice(5600,7000)" "e:__drv.slice(7000,8400)" 2>&1 | grep -v "^shot\|^click" > $D/out.txt
taskkill //PID $CP //T //F > /dev/null 2>&1
echo DONE
