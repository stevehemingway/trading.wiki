dnl divert(`2')
define(`theworks',`
	define(`thethesis', $1)
	define(`theanalyst', $2)
	define(`thequote', $3)
	define(`thecompany',$4)
	define(`thesector',$5)

changecom(`/*',`*/')dnl
divert(`1')---
tags:
  - thesis/thethesis
  - sector/thesector
  - analyst/theanalyst
...undivert(`1')

# thecompany

<blockquote>
thequote
</blockquote>')
