#!/bin/zsh
# the one new copy, with everything mended, before the second country day: built, first started while nobody is at the Mac (first.sh), then the main camera changes over at door 11; if that moment came too late, it films from door 11 again all the same
W=/tmp/541/541u; H=$W/film/h; $W/film/link.sh film20 || exit 1; $W/film/first.sh $W/film/film20.app 14400 || exit 1; touch $H/11-Land.bad; exec $W/film/on.sh $H movie-16 10-Limbo 11 $W/film/j $W/film/film20.app
