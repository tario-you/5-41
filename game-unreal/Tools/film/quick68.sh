#!/bin/zsh
# quick68.sh : only the changed files, then the camera copy film68 and its first unseen start (no full build)
G="."; F=/tmp/541/541u/film; cd "$G"
OLDH=1 Tools/run/one.sh FFUp FFOwner FFWriter || exit 1
for f in Source/FiveFortyOne/*.(cpp|h|inl); do cmp -s $f /tmp/541/541u/app/five-forty-one/$f || print "differs from the copy: ${f:t}"; done
$F/app.sh film68 || exit 1; codesign --verify $F/film68.app && print "$(date '+%-I:%M:%S %p') film68 whole"; $F/first.sh $F/film68.app; ls -la $F/film68.app.once | awk '{print $8}'
