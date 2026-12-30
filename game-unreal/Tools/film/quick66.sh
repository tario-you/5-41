#!/bin/zsh
# quick66.sh : only the changed files, then the camera copy film66 and its first unseen start (no full build)
G="."; F=/tmp/541/541u/film; cd "$G"
OLDH=1 Tools/run/one.sh FFFolk FFMode FFStage FFSenate FFNote FFUp FFWriter FFOwner FFEvader FFClerk FFKin FFColonel FFMedic FFFounder FFBoard FFFight FFTop || exit 1
for f in Source/FiveFortyOne/*.(cpp|h|inl); do cmp -s $f /tmp/541/541u/app/five-forty-one/$f || print "differs from the copy: ${f:t}"; done
$F/app.sh film66 || exit 1; codesign --verify $F/film66.app && print "$(date '+%-I:%M:%S %p') film66 whole"; $F/first.sh $F/film66.app; ls -la $F/film66.app.once | awk '{print $8}'
