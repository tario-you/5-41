#!/bin/zsh
# quick64.sh : only the changed files, then the camera copy film64 and its first unseen start (no full build)
G="."; F=/tmp/541/541u/film; cd "$G"
OLDH=1 Tools/run/one.sh FFUp FFWriter FFCountry FFDesk FFDate || exit 1
for f in Source/FiveFortyOne/*.(cpp|h|inl); do cmp -s $f /tmp/541/541u/app/five-forty-one/$f || print "differs from the copy: ${f:t}"; done
$F/app.sh film64 || exit 1; codesign --verify $F/film64.app && print "$(date '+%-I:%M:%S %p') film64 whole"; $F/first.sh $F/film64.app; ls -la $F/film64.app.once | awk '{print $8}'
