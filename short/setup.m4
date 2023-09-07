dnl divert(`2')
changequote(`{',`}')
changecom({/*},{*/})dnl (default is '#')
define({theworks},{
divert({1})---
tags:
  - thesis/$1
  - sector/$5
  - analyst/$2
...undivert({1})

# $4

<blockquote>
$3
</blockquote>
[More ...]($6)})

