# Weekly blog

A new post goes up every Friday (IST) on the latest Indian tax and personal finance news.

To publish a post:
1. Write the article body (HTML fragment: p, h3, ul/ol, table, p.note) to `blog/<slug>.html`. No <html>/<head>; title and date come from posts.js.
2. Add an entry at the top of `window.EQ_POSTS` in `blog/posts.js`: slug, t (title), d (one-line summary), cat (Tax, Mutual funds, Markets, Loans, Basics, Banking), c (card colour), date (YYYY-MM-DD), read (minutes).
3. End every post with the "not tax advice" note and a Sources line linking to what you used.
4. Commit and push to main. GitHub Pages deploys it to equitydecoded.in/#blog/<slug>.
