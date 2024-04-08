for i in *.md
do
	[ -f ${i%.*}.m4 ] || mv $i ${i%.*}.m4
done

