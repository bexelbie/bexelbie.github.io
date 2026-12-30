---
title: "Things I Read: 11 - 30 Dec 2026"
date: 2026-12-30 16:10:00 +0100
excerpt: "A note on Joe Biden’s Amtrak encounter and four science fiction books I finished in December."
classes: wide reading-notes-post
series: things-i-read
---

The run from early December to the end of the year has kept me busy before taking a break for the holidays. I have been loving my new Xteink X3 reader and have read more books than articles, so here is your one article :D.

* [Of All the Trains on the Northeast Corridor, Joe Biden Walked Onto Mine](https://www.nytimes.com/2026/12/10/us/politics/biden-amtrak-train.html)

    > At this, the agent in the seat next to his cut in.
    > “I don’t think we should do this on the record,” he said.

    The Secret Service has publicly walked a fine line between providing the physical security a protectee requires and being "witnesses" to that protectees' actions.  As I understand it, they argue that they shouldn't be held to account as witnesses because they are only there "accidentally" because protection requires close proximity.  Here the move from "physical protection" to "general protection" seems more overt. I am surprised the agency allowed for this kind of scope creep, I'd argue it isn't what tax dollars should pay for, and I suspect it speaks to a very interesting relationship between the current President and his Secret Service agents.

## Books

I track my [book reading](/reading/) on my website and also include it here to give it some visibility.

{% assign fb_a = site.data.reading.books | where: "id", "book-36" %}
{% assign fb_b = site.data.reading.books | where: "id", "book-38" %}
{% assign fb_c = site.data.reading.books | where: "id", "book-39" %}
{% assign fb_d = site.data.reading.books | where: "id", "book-40" %}
{% assign finished_books = fb_a | concat: fb_b | concat: fb_c | concat: fb_d %}
<div style="display: flex; flex-wrap: wrap; gap: 24px;">
{% include currently-reading.html books=finished_books icon_placement="below" anchor=false link="reading" %}
</div>
