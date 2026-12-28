# ARJAX Audit Kit

**Give Claude Code a page. Get an audit you can carry into the meeting.**

This is how I audit pages at my own studio: sort every post by what the viewer sees, find what really works, mark the page, and hand over a plan with dates. It works for a client, for someone you want as a client, or for your own account.

> Audit this bakery's Instagram for my meeting tomorrow. 1,840 followers. The post list is in posts.csv.

## What you get

| Part | What it does |
|---|---|
| **The real picture** | How many views came from one lucky post, and what a typical post gets without it |
| **What works** | Every type of post compared fairly, so "post more of this" has a number behind it |
| **What hurts** | Silences, five posts in one hour, views that look paid, a link that goes nowhere |
| **Marks and fixes** | A score for the page, each mark with its reason and its fix |
| **Four weeks of ideas** | Real post ideas with dates, built from what already worked for that page |
| **A designed PDF** | Up to 10 pages in the client's own colours and fonts, not one template for everyone |
| **Then and now** | Run it again later and see what changed since the last audit |

## Install

In Claude Code:

```
/plugin marketplace add arjunsaxena3105-ship-it/arjax-audit-kit
/plugin install audit-kit@arjax-audit
```

Or copy the folder `skills/audit-kit` into `.claude/skills/` in your home folder.

**You need:** Claude Code, Python 3.9+ and Chrome or Edge. No API keys, no paid tools, nothing to pip install. Works on Windows, Mac and Linux, tested on Windows.

## Try it in one minute

Say to Claude: *"Use the audit kit on its own example and show me the PDF."* The example is a made-up bakery.

## What to expect, honestly

- **It does not scrape Instagram.** You bring the numbers: Insights screenshots, a sheet, or the public page open in your own browser. Thirty posts are enough to start.
- **Public numbers have limits.** Saves, follows and watch time are only in the owner's Insights. The audit says what it could not see.
- **Marks are a judgement.** The counting is exact. The score is an opinion with reasons.
- **An audit is not a signed client.** It shows that you understand their work. The meeting is still yours.
- **Ask before you publish a client's audit.** Their numbers belong to them.

## What is inside

```
skills/audit-kit/
  SKILL.md                    how Claude runs an audit
  references/collect.md       which numbers, and where to find them
  references/method.md        how to read them, and the usual traps
  references/own-account.md   auditing your own page
  references/report.md        how to write and design the report
  scripts/analyze.py          the counting
  scripts/report.py           the PDF
  examples/                   a made-up bakery
```

MIT licence. Fonts load from Google Fonts. Not connected to Instagram or Meta.
