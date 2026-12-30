---
name: read-recently-post
description: Use when bex asks to build, start, continue, or publish a "Read Recently", "Things I Read", or reading-notes post. The first response must be to run gen-read-recently (a blocking first step), then edit the generated draft. Covers the generator workflow, curation rules, disclaimer placement, and promoting the draft to a post.
---

# Read Recently / reading-notes post

## Blocking first step

If bex asks to build, start, or do the next read-recently or reading-notes post,
your **first response** must be: run `gen-read-recently`. Do this before
searching the repo, inspecting prior posts, checking command availability, or
running any tool. The only exception is when bex has already pointed to a
specific existing draft in `_working-notes/`. This is a blocking first step, not
a suggestion.

`gen-read-recently` already picks up the right pieces for this repo and creates a
draft in `_working-notes/`. (`ip-read-recently` is a user-level tool, assumed
installed.)

## Automatic book surfacing

After `gen-read-recently` completes:

1. Detect the most recent published "recently-read" / "things I read" post in `_posts/` (recursively, including the `_posts/YYYY/` subdirectories) by scanning for files matching the pattern (title or metadata will indicate it's a reading-notes post). Extract its publication date.
2. Ensure books bex wants to include have entries in `_data/reading.yml`. If an entry is missing, collect the necessary details and add it with a new stable `book-N` ID. Store all book reactions in that entry's `comment` field, not in the post. Update an existing entry rather than creating a duplicate.
3. Parse `_data/reading.yml` and find all books with a `finished` date >= the last post's date. Use their comments to help curate the selection, but do not copy the comments into the post.
4. Append a `## Books` section at the end of the generated draft (after Instapaper items). Include only the intro below and the selected book covers. Do not add per-book headings, reactions, or quotations; those belong on the reading page through `_data/reading.yml`.
5. Display the finished books as static, curated content: select each book explicitly from `site.data.reading.books` by its `id`, concatenate them into one array, and pass that array to the `currently-reading.html` include with `icon_placement="below"`, `anchor=false`, and `link="reading"`. This renders their cover images in a horizontal, wrapping layout with each cover linking to its entry on the reading page (`/reading/#book-id`). Do **not** pass the currently-reading list — only the specific books finished since the last post. Example:

   ```liquid
   {% assign fb_a = site.data.reading.books | where: "id", "book-27" %}
   {% assign fb_b = site.data.reading.books | where: "id", "book-28" %}
   {% assign finished_books = fb_a | concat: fb_b %}
   <div style="display: flex; flex-wrap: wrap; gap: 24px;">
   {% include currently-reading.html books=finished_books icon_placement="below" anchor=false link="reading" %}
   </div>
   ```

6. Add a brief intro line above the book list: "I track my [book reading](/reading/) on my website and also include it here to give it some visibility."

This surfaces book covers as candidates for inclusion. Curate the selection during editing (reorder or remove entries as appropriate). Edit book reactions in `_data/reading.yml`, not in the post.

## Series curation rules

- Primarily curated reading notes, not a bundle of mini-essays. Commentary should explain why an item stuck, not turn every entry into a standalone post.
- Snark is allowed, but don't let the post become a snark dump. Keep sharp lines that add voice or judgment; cut ones that only sneer.
- A few lighter entries are fine, but each item should earn its place by doing at least one clearly:
  - surface a surprising fact or angle
  - reveal something about the author's own thinking
  - deliver a joke or aside sharp enough to justify the space
- Trim entries that add nothing beyond "I read this" or a placeholder reaction.
- When a disclaimer is needed (see the `blog-publication` skill for the canonical text), place it once near the top so it applies to the whole post.

## Editing the generated draft

The generator gives you scaffolding, not a publishable post. The draft now includes both Instapaper articles (from gen-read-recently) and recently finished books (auto-surfaced from `_data/reading.yml`). Before moving it to `_posts/`:

1. Edit by hand: write the excerpt, tighten the generated title/date range if awkward (the template consumes the generator's `title`, but normalize it before publishing), group items into sections only where the grouping helps, trim weak article entries and extra highlights, curate the book-cover selection, and add the disclaimer once near the top if it applies. The title's date range should start the day *after* the previous post's end date (so the ranges don't overlap) — e.g. if the last post ended 29 Apr, this one starts 30 Apr.
2. Curate both Instapaper and book entries together — they're all candidates and should earn their place by the curation rules above.
3. Once the draft is captured and the post work is done, remind bex to run `move-read-recently` manually — it moves the processed Instapaper items out of the source folder.
4. Promote to a real post: move it from the repo root with `mv` into `_posts/YYYY/` (the post's year subdirectory, not `_posts/` itself). Do not `git mv` from inside `_working-notes/`; that source is git-ignored.

Apply the `blog-publication` skill for final front matter and verification.
