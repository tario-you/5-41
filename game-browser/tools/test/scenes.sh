#!/bin/zsh
# scenes.sh [from:seconds:name ...] : records what each scene sends to the speakers, makes no sound, and prints its loudness (LUFS), peak (dB) and silent stretches, quietest first
# one run on purpose: this Mac's keeper lets each chat's oldest run go on and holds the others while the cores are full
T=${0:A:h}; P=${T:h:h}; S=/tmp/541/541; mkdir -p $S/ear $S/test; cp $T/*.mjs $T/*.js $S/test/; [ -d $S/test/node_modules/puppeteer-core ] || (cd $S/test && echo '{"type":"module"}' > package.json && npm i --no-save --no-audit --no-fund puppeteer-core > $S/npm.log 2>&1)
export BASE=http://localhost:4178; cd "$P"; PORT=4178 MIND_LOCAL= node server.js > $S/server.log 2>&1 & SV=$!
cd $S/test; node browser.mjs $S/ws.txt > $S/browser.log 2>&1 & BR=$!; sleep 6; rm -f $S/ear/*.wav(N) $S/ear/*.log(N) $S/ear/out.txt
L=($@); [ $#L -gt 0 ] || L=(0:125:front 14:95:shred 28:60:note 27:60:rally 33:60:silo 16:55:table 1:50:works 2:50:ward 4:45:day 6:45:bakery 7:45:news 22:45:owner 23:45:date 39:45:topbunk 40:45:reel 5:40:chess 13:40:audit 15:40:count 21:40:pitch 32:40:plan 34:40:janitor 9:35:claim 26:35:senate 3:28:limbo)
one() { local a=(${(s.:.)1}) n; n=$a[3]; timeout 440 node $S/test/sound.mjs "/?film=soup&from=${a[1]}" ${a[2]} ear/$n > $S/ear/$n.log 2>&1; [ -f $S/ear/$n.wav ] || { echo "$n 0 none $(tail -1 $S/ear/$n.log | cut -c1-120)" >> $S/ear/out.txt; return }
 ffmpeg -nostdin -hide_banner -i $S/ear/$n.wav -af "ebur128=peak=true,silencedetect=n=-55dB:d=4" -f null - </dev/null 2>&1 | awk -v n=$n '/silence_duration/{k++} /^ +I:/{i=$2} /^ +Peak:/{p=$2} END{printf "%s %s %s silent=%d\n",n,i,p,k}' >> $S/ear/out.txt }
work() { local i; for ((i=$1;i<=${#L};i+=3)); do one $L[$i]; done }
work 1 & A=$!; work 2 & B=$!; work 3 & C=$!; wait $A $B $C; kill $SV; kill -9 $BR 2>/dev/null; sort -k2 -n $S/ear/out.txt
