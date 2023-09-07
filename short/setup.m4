divert(`-1')
changequote(`{',`}')dnl
changecom({/*},{*/})dnl (default is '#')
define({theworks},{
divert(0)---
tags:
  - thesis/$1
  - sector/$5
  - analyst/$2
...

# $4

<blockquote>
<pre>
$3
</pre>
</blockquote>
[More ...]($6)})
