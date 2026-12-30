#!/bin/zsh
# hall-again.sh : films shot 25 and compares every picture of it with a fresh drawing
export NS=4; "${0:A:h}/all.sh" s25 && REST=20 uv run --offline --no-project --with numpy python "${0:A:h}/same.py" s25 12 /tmp/541/541u/film/short/spare/s25.mp4
