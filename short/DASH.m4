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
</blockquote>})

define({quote},{So far so good. $DASH is a case study in the excesses of ‘sending money to Planet Palo Alto’ that has taken place since the 2008 financial crisis. The trouble is that we are no longer trading our grandfather’s stock market.

Identifying bad, overvalued companies with rapacious executive compensation plans is no longer enough. In the age of the meme stock, short selling has become a very different game. This is not a wistful obituary to Melvin Capital, and I will spare you the lecture on the benefits that the short selling community have delivered to overall market health. Listen to the best in the game, Jim Chanos -- slayer of Enron -- on that topic.

We have to play the markets we have, not the markets that ‘should be’. Notwithstanding the seductive tales of ‘Roaring Kitty’ and ‘honest ‘apes’ doing a number on the suits’ in Wall Street, the process of identifying stocks that are vulnerable to a short squeeze has been entirely systematized and professionalized.

Professional traders constantly monitor situations, where short sellers can get caught in a Gamestop $GME -like situation. They are able to take advantage of market structure in a number of ways:

    The dominance of passive investment flows in today’s markets.

    The well understood hedging requirements of listed option dealers.

-- [substack post](https://www.blindsquirrelmacro.com/p/the-end-of-the-dash-for-trash)
})
theworks({economics},{blind-squirrel},quote, {DoorDash}, {Communication Services})

