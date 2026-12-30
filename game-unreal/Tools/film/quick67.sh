#!/bin/zsh
# quick67.sh : only the changed files, then the camera copy film67 and its first unseen start (no full build)
G="."; F=/tmp/541/541u/film; cd "$G"
OLDH=1 Tools/run/one.sh FFFolk FFOwner || exit 1
for f in Source/FiveFortyOne/*.(cpp|h|inl); do cmp -s $f /tmp/541/541u/app/five-forty-one/$f || print "differs from the copy: ${f:t}"; done
$F/app.sh film67 || exit 1; codesign --verify $F/film67.app && print "$(date '+%-I:%M:%S %p') film67 whole"; $F/first.sh $F/film67.app; ls -la $F/film67.app.once | awk '{print $8}'
