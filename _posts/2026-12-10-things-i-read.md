---
title: "Things I Read: 4 Aug - 10 Dec 2026"
date: 2026-12-10 19:40:00 +0100
excerpt: "Notes on expertise, blame, SQLite's code of ethics, and two books from a longer stretch of reading."
classes: wide reading-notes-post
series: things-i-read
---

It's been a little while between summer vacation and the start of school, and two very hard months. I didn't do nearly as much reading as I felt like I should have. I'm going to give myself grace and space on that.

Disclaimer: I work at Microsoft on upstream Linux in Azure. These are my personal notes and opinions.

* [The Last Human Release of SQLite \| HackerNoon](https://hackernoon.com/the-last-human-release-of-sqlite)

    The article is a moderately interesting read about SQLite. I think I knew that they didn't take very much outside contribution, but I hadn't paid much attention to it. What was more interesting than the article was a Mastodon thread that followed the toot where I found this article. In that thread it came out that this project has a code of ethics that is essentially a copy of a very specific set of Christian teachings.

    As I would expect in my Mastodon feed, there were some people who were upset about this reference to a specific religion's ethos. I've chosen not to link to the thread.

    One could argue that SQLite and its authors are so successful at what they are already doing that you just have to take this particular choice and live with it. One could also argue that this choice makes the authors problematic. And originally, I was going to pick one of those lanes and place this article into the appropriate section below.

    But writing this now several days later, I was reminded of what I said in the Mastodon thread. I remarked that I had sat with my discomfort over this choice by the authors of SQLite, and I realized that this was actually one of the better uses of this kind of religious ethos that I had ever seen. Too often we see a viewpoint, whether it originates in a religion or not, be used less as a guide for action and more as a weapon for attack, or to further the othering of a group.

    While it is possible that there is something I don't know about the authors of SQLite, I have genuinely been led to believe that they have followed this code of ethics themselves. They also state explicitly: ["No one is required to follow The Rule, to know The Rule, or even to think that The Rule is a good idea."](https://sqlite.org/codeofethics.html) Given that they've not put any restrictions on the use of the software, accept almost no outside contribution, and  I'm not aware of them having tried to promulgate this idea as "the right solution that all projects should adopt", I'm led to believe that the statement is true.

    The origin story the document gives is fascinating because the only reason they added the document was supposedly to fulfill a checkbox requirement they had been handed to have a code of conduct as part of a procurement process. I support codes of conduct being present and I suspect this same belief is what motivated that procurement requirement. But it is an interesting irony that it was the project being forced to do something by people whose beliefs held that as important that caused them to take a step that others are now finding offense with, but which hasn't become problematic in action.

    I'm very conflicted about this, and that's why I've written so much in this roundup about it. And I feel like my thoughts will change, and others may make thoughtful arguments to me that will sway my opinion. But this felt like a refreshingly deep philosophical problem to consider as opposed to so many of the ones that I feel like we're being forced to contemplate.

## The department of "We are already doing that"

* [There Are Over 1 Million N.Y.C. Street Signs. Here’s How They Are Made.](https://www.nytimes.com/2026/08/15/nyregion/nyc-street-sign-shop.html)

    > Since June 2024, the shop has made replicas of popular signs for online drops

    I love it when cities discover these kinds of souvenir opportunities. While it may not make these services self-sufficient, the idea that a general fund is enriched from services the municipality already has to provide brings me joy. I also love that nobody outsourced this like so many state license plates ...

* [I Create Recipes for a Living. Here’s How I Fed My Family Really Well for $28 a Day.](https://cooking.nytimes.com/article/budget-cooking)

    > I’m a recipe developer by trade who works from home, so I’m ahead of the game.

    This is the punchline. I remember in college, there was a PostScript document going around about a research report that had been written in whatever we called the study of "home economics" at the time. The researchers set out to feed a family of four based on the US government nutritional guidelines and using the food support money that the U.S. government provided to those in need. Much like the people in this article, they were successful.

    However, the punchline of that research, as I recall it, was that to feed a family of four, you had to start from core basic ingredients and dedicate one human being's full-time labor to food preparation because everything started from scratch. Sadly, I can't find this document on today's modern internet.

## The department of "Other people are the problem"

* [The Dark Side of Mindfulness](https://www.theatlantic.com/ideas/2026/09/meditation-willoughby-britton-downsides/688474/)

    > The mentality seemed to be “Try our product and if you don’t like it, then you did it wrong,” Britton said.


* [Conservative Freedom Fest with Kid Rock canceled after only 6 VIP tickets sell](https://www.usatoday.com/story/entertainment/music/2026/09/22/freedom-fest-cancelled-low-vip-ticket-sales/91894276007/)

    > "Those people that didn't buy VIP tickets, it wasn't 'cause they don't like Trump or don't support Trump. I know these people. They're all Trump supporters. The reason why, they didn't buy VIP tickets, is because they're just not very good human beings," [the organizer] said in a Sept. 22 livestream. "It's got nothing to do with Trump. It's to do with money. These people value money more than anything else in the world. It's sad."

* [LibreOffice's 'no AI' stance meets LLM-assisted code](https://www.theregister.com/ai-and-ml/2026/10/29/libreoffices-no-ai-stance-meets-llm-assisted-code/5306084)

    > Ah, another high-quality Mastodon discussion.

    The quote above is from LibreOffice's Mastodon account, quoted by Liam Proven. Liam is a close friend, and I'm disappointed that he chose to frame the article around AI. The real story here was, "everybody in this conversation's a jerk, and people should stop being jerks."

* [Mysterious Request Scrambles Major Supreme Court Gun Case](https://www.nytimes.com/2026/11/07/us/politics/supreme-court-guns-plaintiff.html)

    > In an unusual move, the lead plaintiff in one of two cases challenging semiautomatic weapons bans has asked to drop out weeks before the cases are heard.

    The measure of a person is what they would do if they knew they would never be found out (or judged).

## Books

I track my [book reading](/reading/) on my website and also include it here to give it some visibility.

{% assign fb_a = site.data.reading.books | where: "id", "book-35" %}
{% assign fb_b = site.data.reading.books | where: "id", "book-37" %}
{% assign finished_books = fb_a | concat: fb_b %}
<div style="display: flex; flex-wrap: wrap; gap: 24px;">
{% include currently-reading.html books=finished_books icon_placement="below" anchor=false link="reading" %}
</div>

## And finally

* [How pen caps work](https://drmaciver.substack.com/p/how-pen-caps-work)

    > it turns out that pen caps’ mechanics are fascinating, and if you didn’t find this information incredibly interesting I really don’t know what to tell you.
