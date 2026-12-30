#!/bin/zsh
# hear.sh APP.app LIFE NAME [blind] : the packed game from LIFE on, played by the robot with the films, and everything it would have sounded like in a file; nothing comes out of the Mac (ear.c). blind: draws nothing (and shows no films), to try the ear itself
# (--foreground: without it timeout goes into a group of its own, and a run stopped through the waiter played on and kept the drawing seat, 12-29, 9:35 PM)
# -> /tmp/541/541u/sound/game/NAME.f32 (48 kHz, two channels, raw), NAME.f32.when, NAME.f32.held (where the Mac had made the whole game wait), NAME.txt (the game's log), NAME/sound.txt (what it asked for and when)
source "${0:A:h:h}/run/env.sh"; X=$W/sound/game; N=$3; A=$X/$N; rm -rf $A $X/$N.f32 $X/$N.f32.when $X/$N.f32.held $X/$N.txt; mkdir -p $A/saves; ln -sfn "$1" $W/app/ear-$N.app
[[ $X/ear.dylib -nt "$G/Tools/sound/ear.c" ]] || clang -O2 -w -dynamiclib -arch arm64 -framework AudioToolbox -framework CoreAudio -framework AudioUnit -o $X/ear.dylib "$G/Tools/sound/ear.c" || exit 1
print -r -- "#!/bin/zsh
exec env FF_EAR=$X/$N.f32 FF_CORES=\${FF_CORES:-3} DYLD_INSERT_LIBRARIES=$W/fewcores.dylib:$HOME/.local/share/his-cursor/his-cursor.dylib:$X/ear.dylib '$W/app/ear-$N.app/Contents/MacOS/FiveFortyOne' \"\$@\"" > $A/game; chmod +x $A/game
V=(-RenderOffscreen -ResX=640 -ResY=360 -ForceRes -FFFilms); [[ $4 == blind ]] && V=(-nullrhi)
[[ -n $INI ]] && V+=("-ini:Engine:[SystemSettings]:$INI")   # INI=au.Something=1 : as if that line stood in Config/DefaultEngine.ini under [SystemSettings]
[[ -n $STEPS ]] && V+=("-LogCmds=LogAudioTiming VeryVerbose,LogAudioStreamCaching Verbose" "-ini:Engine:[SystemSettings]:au.debug.extra_logging_filter=$STEPS")   # STEPS=bell : every step the engine takes to begin a sound whose name has that in it, into the log
SLOT=ear-$N RANK=0 CORES=3 APP=$A/game timeout --foreground -k 20 ${LIMIT:-2400} "$G/Tools/run/unreal.sh" /Game/Maps/Set $V -Unattended -NoSplash -NoLoadingScreen "-ExecCmds=t.MaxFPS ${FPS:-30},au.DisableAppVolume 1" -FFPath=$2 -FFRobot -FFOn -FFAlbum=$A -FFEvery=9999 -FFSaves=$A/saves -abslog=$X/$N.txt > $A/out.txt 2>&1; print "ended with $?"; grep -h "^ear:" $A/out.txt | sort | uniq -c; rm -f $W/app/ear-$N.app; ls -la $X/$N.f32 | awk '{print $5 / 384000 " s of sound"}'
