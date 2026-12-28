---
name: audit-kit
description: Audits a social media page from its real numbers and turns the result into a plan and a designed PDF - for a client (or someone you want as a client) or for your own account. Sorts every post by type, finds what really earns views, shares and follows, separates lucky hits from what works, marks the page, and writes the next 4 weeks. Use it whenever someone wants to audit an Instagram, Reels, Shorts or TikTok page, prepare for a client meeting or pitch, show a business what is wrong with its content, asks "why is this page not growing", "what is working on my account", "read my insights", "compare with last month", or pastes insights screenshots or a list of posts with views, even if they never say "audit".
---

# Audit Kit

An audit answers three questions, in this order: **what is really happening, why, and what to do next.** A list of tips is not an audit. If a sentence would be equally true for another page, cut it.

`KIT` below means the folder this file is in. Never write someone's data into it. Each audit gets its own folder:

```
audits/<page>/
  posts.csv      one row per post
  notes.md       what you saw, with links
  stats.json     made by analyze.py
  report.json    the pages you write
  img/           screenshots used in the report
  audit.pdf      the result
```

## Pick the job

| Job | Numbers you have | Result |
|---|---|---|
| **Client** (or a page you want as a client) | Public ones: views, likes, comments, captions, dates | PDF of up to 10 pages, safe to hand over |
| **Own account** | Public ones plus Insights: shares, saves, follows, watch time, retention | A short report, and a comparison with the last audit |

For an own-account audit, read `references/own-account.md` too.

## The steps

1. **Collect.** Read `references/collect.md`. Ask for the page, the goal (followers, enquiries, footfall, sales) and any Insights they have, in one message. Then fill `posts.csv`. Leave a number you cannot see empty: an empty cell is honest, a 0 is a lie the maths will believe.
2. **Watch, then sort.** Open the top 10, the bottom 10 and a few from the middle. Give every post one `type` in plain words that fit this page ("Owner talks to camera", "Offer poster"), 5 to 10 types in all. The types are where the insight comes from, so sort by what the viewer sees, not by the caption.
3. **Count.** `python KIT/scripts/analyze.py posts.csv --followers N --out stats.json`. Read `references/method.md` before you interpret it.
4. **Find the one sentence.** The finding the owner will repeat to someone else, such as "half your views came from two posts that never mention you". Everything in the report supports it. If you cannot find it, go back to step 2.
5. **Check the reasons.** For each finding, look for a boring explanation first: a boost, a joint post, one lucky hit, a post that is a day old, too few posts. Say which ones you could not rule out.
6. **Plan.** Turn what already works into 2 to 4 repeatable shows, then into a dated calendar with real post ideas, not "educational content". Fit it to what they can film.
7. **Report.** Read `references/report.md`, write `report.json`, then run `python KIT/scripts/report.py report.json --out audit.pdf --png preview`. Look at every preview page yourself before showing it.
8. **Hand over.** Give the PDF, the one sentence, the three findings, and what you could not check. For a client, add the 60-second version to say in the meeting.

## Rules that keep an audit trustworthy

- **Every number has a source and a date.** If someone asks "where is this from?", the answer is a row in `posts.csv`.
- **Typical means the middle post (median), never the average.** One lucky hit makes an average useless.
- **Under 3 posts of a type is a hint, not a finding.** Say "only 2 so far".
- **Start with what is good.** People act on advice from someone who saw their best work. Show the real good posts, not politeness.
- **Criticise the post, never the person.** Assume the owner will read it next to whoever made it.
- **Goals are not guarantees.** Name the assumption behind each target.
- **Marks are your judgement.** Say so in the report.
- **Don't invent.** No made-up client quotes, benchmarks, competitor numbers or industry averages. A missing number goes under "What we need from you".
- **It is their business.** Don't publish a client's audit or show it to another client without their yes. Blurring the name is not enough when the numbers can be recognised.

## Later visits

Same page again: keep the old folder, make a new dated one, and run `analyze.py` with `--split <date of the last audit>`. Start the new report with last time's goals and whether each was met, including the ones that were missed.
