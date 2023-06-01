#!/usr/bin/bash
#
#
#

find .  -maxdepth 1 -type f -name '*.md' -print0  | xargs -0 -I{} grep -l 'potential/long' {} | xargs -I{} mv --no-clobber {} long/
find .  -maxdepth 1 -type f -name '*.md' -print0  | xargs -0 -I{} grep -l 'potential/short' {} | xargs -I{} mv --no-clobber {} short/
