#!/bin/zsh
# firm.sh [good|one|none] [1|2] : the rules of Thrale & Co. by themselves: what comes in, how the war stands, what each bank bought, every fifteen seconds
G="${0:A:h:h:h}"; W=/tmp/541/541land; mkdir -p $W; S=${SRC:-$G/Source/FiveFortyOne}; clang++ -std=c++20 -O2 -I$S -o $W/firm "$G/Tools/land/firm.cpp" "$S/FFFirm.cpp" "$S/FFRealm.cpp" || exit 1; $W/firm ${1:-good} ${2:-1} | cut -c1-200
