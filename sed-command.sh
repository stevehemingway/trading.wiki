mdl -c rules.config -i short | sed  -E 's/^short\/[^:]+\:[0-9]+: (\w+) .*/\1/' | sort -u
