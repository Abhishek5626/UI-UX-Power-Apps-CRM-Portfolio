SP="$1"; OUT="$2"; M="$(cat "$SP/measure.js")"; B="http://127.0.0.1:5207/city-src/island/ui-preview.html"
export CDP_PORT=9471
for N in 1 2 3 4 5; do
  echo "== L$N phone"; DPR=2 node refshot.mjs "$OUT" 390x844 "$B?layout=$N&s=play" w:800 s:L${N}_p_play "e:$M" \
    g:"$B?layout=$N&s=menu" w:2200 s:L${N}_p_menu "e:$M" g:"$B?layout=$N&s=panel" w:2200 s:L${N}_p_panel "e:$M" \
    g:"$B?layout=$N&s=passport" w:2200 s:L${N}_p_pass "e:$M" g:"$B?layout=$N&s=play&skin=b" w:2200 s:L${N}_p_play_b "e:$M" \
    g:"$B?layout=$N&s=panel&skin=c" w:2200 s:L${N}_p_panel_c
  echo "== L$N desk"; DPR=1 node refshot.mjs "$OUT" 1440x900 "$B?layout=$N&s=play" w:800 s:L${N}_d_play "e:$M" \
    g:"$B?layout=$N&s=panel" w:2200 s:L${N}_d_panel "e:$M" g:"$B?layout=$N&s=postcard&skin=c" w:2200 s:L${N}_d_post_c "e:$M"
done
echo "== game index L3"; DPR=1 node refshot.mjs "$OUT" 390x844 "http://127.0.0.1:5207/city-src/island/index.html?layout=3" w:9000 "e:getComputedStyle(document.querySelector('.u-top')||document.body).display" s:L3_game
