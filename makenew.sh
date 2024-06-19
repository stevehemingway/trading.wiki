#!/bin/bash

if [ $# -lt 1 ]
then
	echo "$0 ticker (e.g. AAPL)"
  return -1
elif [ -f "$1.m4"  ]
then
  echo "File $1.m4 exists"
else
	cat <<-"eol"  >"$1.m4"
include(`../setup.m4')dnl
theworks(thesis,
analyst,
{quote},
company_name,
sector,
{https://report-url})
eol
	echo "now edit ./$1.m4"
fi

