#!/bin/bash
root=${1^^} # converts to uppercase

if [ $# -lt 1 ]
then
	echo "$0 ticker (e.g. AAPL)"
  return -1
elif [ -f "$root.m4"  ]
then
  echo "File $root.m4 exists"
else
	cat <<-"eol"  >"$root.m4"
include(`../setup.m4')dnl
theworks(fraud,
analyst,
{see below},
company_name,
sector,
{https://report-url})
eol
	echo "now edit ./$root.m4"
fi

