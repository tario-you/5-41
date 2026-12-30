#!/bin/zsh
# pair.sh BEFORE AFTER OUT.jpg : the two side by side, before on the left
magick \( "$1" -resize 1280x720^ -gravity center -extent 1280x720 \) \( "$2" -resize 1280x720^ -gravity center -extent 1280x720 \) +append -quality 90 "$3" && ls -la "$3"
