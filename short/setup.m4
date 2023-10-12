divert(`-1')
# 1 - thesis
# 2 - analyst
# 3 - quote
# 4 - company name
# 5 - sector
# 6 - url for further info
changequote(`{',`}')dnl
changecom({/*},{*/})dnl (default is '#')
define({theworks},{
undivert---
tags:
  - thesis/$1
  - analyst/$2
  - sector/$5
...

# $4

<blockquote>
<pre>
$3
</pre>
</blockquote>
[More ...]($6)})
