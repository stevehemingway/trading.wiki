divert(`-1')
# 1 - thesis
# 2 - analyst
# 3 - quote
# 4 - company full name
# 5 - sector
# 6 - url
changequote(`{',`}')dnl
changecom({/*},{*/})dnl (default is '#')
define({theworks},{
divert({0})---
tags:
  - thesis/$1
  - analyst/$2
  - sector/$5
...

# $4 (patsubst(__file__,{\.m4$}))

<blockquote>
<pre>
$3
</pre>
</blockquote>

[More ...]($6)})
