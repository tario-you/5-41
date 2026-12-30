#!/bin/zsh
# packnext6.sh : when nothing of the speed measurement runs any more (whatever its runs are called, twenty seconds long), the newest program with a real mouse click on the clock's card, and beside it everything in the project as the version after his: next4.sh next6, then a filming copy film58
zmodload zsh/zselect; W=/tmp/541/541u; V=$HOME/.local/state/waiters; say() { print "$(date '+%-I:%M:%S %p') $*" }; T=$SECONDS; Q=0
measures() { local D; for D in $V/power-*(N/); do [[ -e $D/end.json ]] && continue; [[ -n $(find $D/run.json -mmin -240 2>/dev/null) ]] && { print ${D:t}; return 0; }; done; return 1; }
until (( Q >= 5 || SECONDS - T > 5400 )); do measures >/dev/null && Q=0 || (( Q++ )); zselect -t 400; done; say "the measurement is over"
G="."; cd "$G"; N=${1:-next6}; M=${2:-film59}
# a pack that did not build once made a filming copy out of the program of before, and two chats were about to judge it (12-29, 9:10 AM): what fails ends here
O=$(/tmp/541/s/589849505096/scratchpad/next4.sh $N 2>&1); print -r -- "$O" | cut -c1-240; print -r -- "$O" | grep -q " done$" || { say "NOT PACKED, no $M"; exit 1; }; say "packed"
$W/film/app.sh $M && $W/film/first.sh $W/film/$M.app || exit 1; say "$M may play"
{ $W/film/click.sh click9 $W/film/$M.app Limbo 75 & $W/film/click.sh key9 $W/film/$M.app Limbo 75 -FFByKey & wait } 2>&1 | sed 's/^/cards: /'
