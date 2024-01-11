#!/bin/sh
#
#
if [ $# -lt 2 ]
then
	echo "$0 subdirectory (e.g. short) ticker (e.g. AAPL)"
else
	cp example.m4 "$1"/"$2".m4
fi

