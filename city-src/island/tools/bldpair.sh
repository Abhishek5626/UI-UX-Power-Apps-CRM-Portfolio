#!/bin/bash
# bldpair.sh <tag> : his site + ours, desktop 1440x900 and phone 390x844, Look around then 2x "zoom in" -> final/parity/raw_bld/<tag>/{his,ours}_{d,m}*.jpg
T=$1; P=${P:-9457}; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
OURS=${OURS:-http://127.0.0.1:5207/city-src/island/index.html}; HIS=https://danielyesung.com/
PROF=$(cygpath -w $C/final/tmp_chrome_$P)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=$P','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
for who in his ours; do U=$HIS; [ $who = ours ] && U=$OURS
 for sz in 1440x900 390x844; do s=d; [ $sz = 390x844 ] && s=m
  CDP_PORT=$P DPR=2 node island/refshot.mjs final/parity/raw_bld/$T $sz about:blank "g:$U" w:12000 "c:look around" w:3000 s:${who}_${s}0 "c:zoom in" w:900 "c:zoom in" w:2500 s:${who}_${s}2 2>&1 | grep -v "^shot\|^click" | tail -2 &
  wait; done; done
taskkill //PID $CP //T //F > /dev/null 2>&1
