#!/bin/zsh
# keynow.sh : the newest program in a copy of its own, and the last answer of the clock's card by its number
F=/tmp/541/541u/film; $F/app.sh filmkey || exit 1
python3 -I -c "import sys; sys.exit(0 if 'FFByKey'.encode('utf-16le') in open('$F/filmkey.app/Contents/MacOS/FiveFortyOne','rb').read() else 1)" || { print "the program is not the new one"; exit 1; }
$F/first.sh $F/filmkey.app 1200 && $F/click.sh key10 $F/filmkey.app Limbo 62 -FFByKey
