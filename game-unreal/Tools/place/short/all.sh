#!/bin/zsh
# all.sh SHOT... : films the ones named, one after the other
for q in $@; do Z=(); case $q in s02) L=6;;; s08) L=8;; s10) L=9;;; s15) L=5;; s17) L=8;; s21) L=10;; s25) L=12;; esac; "${0:A:h}/film.sh" $q $L $Z; done
