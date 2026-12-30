#!/bin/zsh
# then70.sh : next13 is packed (its first start waits until nobody has touched the Mac for two minutes), then the test copy film70 of the same source
F=/tmp/541/541u/film; $F/pack7.sh next13; C=$?; $F/quick70.sh; exit $C
