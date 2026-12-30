#!/bin/zsh
# capped.sh MB COMMAND... : runs COMMAND and ends it itself once it holds more than MB of memory (footprint, read every 5 s): 12-30, five of my graphics runs at 9 GB cost another chat its import. Says its highest at the end
cap=$1; shift; "$@" & p=$!; trap 'kill $p 2>/dev/null; exit 143' TERM INT; top=0
while kill -0 $p 2>/dev/null; do m=$(footprint $p 2>/dev/null | awk '/Footprint:/ {for (i=1; i<=NF; i++) if ($i == "Footprint:") {v=$(i+1); u=$(i+2); print int(u == "GB" ? v*1024 : u == "KB" ? v/1024 : v); exit}}'); m=${m:-0}; [ $m -gt $top ] && top=$m; [ $m -gt $cap ] && { echo "line over $cap MB ($m): ended by itself"; kill $p; break; }; sleep 5; done
wait $p; c=$?; echo "line highest memory $top MB"; exit $c
