ls -1 | grep -E '[a-z]+.*.md$' | xargs -I{} mv --no-clobber {} ..
