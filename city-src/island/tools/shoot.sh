#!/bin/bash
# shoot.sh <round> : live page at 1440x900 + 390x844 (welcome = default zoom, look = after Look around), pairs vs ref
R=$1; P=${P:-9444}; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
URL=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_$P)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=$P','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); echo chrome pid $CP; sleep 4
for sz in d:1440x900 m:390x844; do k=${sz%%:*}; WH=${sz#*:}; o=final/parity/raw_kit/${k}_$R
  CDP_PORT=$P node island/refshot.mjs $o $WH $URL "e:localStorage.clear(),sessionStorage.clear(),location.href" "g:$URL" w:9000 s:welcome "c:look around" w:2500 s:look "e:(()=>{const R=__rt,i=R.world().islands[0];R.G.view='world';R.G.follow=false;R.G.glide={t:[i.c[0],i.top+2,-i.c[1]],dist:innerWidth<700?74:62,ms:600};return 1})()" w:2200 s:isl0 "e:(()=>{const R=__rt,i=R.world().islands[1];R.G.view='world';R.G.follow=false;R.G.glide={t:[i.c[0],i.top+2,-i.c[1]],dist:innerWidth<700?74:62,ms:600};return 1})()" w:2200 s:isl1 "e:(()=>{const R=__rt,i=R.world().islands[2];R.G.view='world';R.G.follow=false;R.G.glide={t:[i.c[0],i.top+2,-i.c[1]],dist:innerWidth<700?74:62,ms:600};return 1})()" w:2200 s:isl2 "e:(()=>{const R=__rt,i=R.world().islands[3];R.G.view='world';R.G.follow=false;R.G.glide={t:[i.c[0],i.top+2,-i.c[1]],dist:innerWidth<700?74:62,ms:600};return 1})()" w:2200 s:isl3 "e:JSON.stringify(window.__stats||null)" 2>&1 | tail -3
done
taskkill //PID $CP //T //F > /dev/null 2>&1
REFD=final/ref_desk; REFM=final/ref_phone
python island/pair.py $REFD/01_welcome.jpg final/parity/raw_kit/d_$R/welcome.jpg final/parity/look_kit_d_$R.jpg
python island/pair.py $REFM/01_welcome.jpg final/parity/raw_kit/m_$R/welcome.jpg final/parity/look_kit_m_$R.jpg
python island/pair.py $REFD/02_lookaround.jpg final/parity/raw_kit/d_$R/look.jpg final/parity/look_kit_d_${R}_look.jpg
python island/pair.py $REFM/02_lookaround.jpg final/parity/raw_kit/m_$R/look.jpg final/parity/look_kit_m_${R}_look.jpg
for n in 0 1 2 3; do  # per-island pairs (ref has no per-island stills: its start island Look-around frame)
  python island/pair.py $REFD/02_lookaround.jpg final/parity/raw_kit/d_$R/isl$n.jpg final/parity/look_kit_d_${R}_isl$n.jpg
  python island/pair.py $REFM/02_lookaround.jpg final/parity/raw_kit/m_$R/isl$n.jpg final/parity/look_kit_m_${R}_isl$n.jpg
done
echo pairs done
