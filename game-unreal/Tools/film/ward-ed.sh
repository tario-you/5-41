#!/bin/zsh
# ward-ed.sh : as heads-ed.sh, the hospital only
sed -e 's/^one Ward & one Bakery & wait; one Table & one Silo & wait; for M in Ward Bakery Table Silo;/rm -rf $D\/Ward; one Ward; for M in Ward;/' /tmp/541/541u/film/heads-ed.sh > /tmp/541/541u/film/.ward-ed-run.sh; exec zsh /tmp/541/541u/film/.ward-ed-run.sh
