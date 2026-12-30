#!/bin/zsh
# recorder.sh : the voice recorder, put back from what is already on this Mac (a restart empties /private/tmp; 12-28, 2:25 AM). Seconds, and nothing is fetched
V=/tmp/541/fish; mkdir -p $V && cd $V; [ -x v/bin/python ] && v/bin/python -c "import soundfile, scipy; from mlx_audio.tts.models.fish_drama3 import drama3" 2>/dev/null && { echo "the recorder is there"; exit 0; }
uv venv -q --python 3.12 v && uv pip install --offline -q --python v/bin/python "mlx-audio==0.6.13" soundfile scipy && v/bin/python -c "import soundfile, scipy; from mlx_audio.tts.models.fish_drama3 import drama3; print('the recorder is back')"
