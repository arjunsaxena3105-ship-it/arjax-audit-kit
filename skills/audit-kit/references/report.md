# The report

A business owner will look at it for two minutes on a phone, then again with someone else. So: one idea per page, the finding as the title, the proof below it. Ten pages at most.

## Pages that work for a client audit

1. **Cover** with the marks. They look for their score first, so give it.
2. **The one sentence**, shown, not told (`dots` is good for "most of it came from two posts").
3. **What works by type** (`bars`).
4. **Your best work**, with their own posts (`posts`).
5. **Why it works**: a natural pair side by side (`compare`).
6. **Where marks were lost** (`list`), each with its fix.
7. **The page in ten seconds** (`fixes`): now, and the exact new text.
8. **The next four weeks** (`calendar`), with real ideas and dates.
9. **Goals and what happens next** (`goals`): what you need from them, and how it was checked.

Drop any page you have no evidence for. Six strong pages beat ten.

## Make it theirs

Reports that look like everyone's template get closed. Take the look from the client's own world: a checked exam copy for a coaching centre, an order ticket for a cafe, a training log for a gym, a swatch card for a shop. Set colours, fonts and paper in `theme`, and use `css` for the rest. Decide it from what they actually have on their wall, not from a mood board. One idea, carried through quietly: it must never make the numbers harder to read.

## Writing

- **Title = finding.** "Half your posts are the kind that works least", not "Content analysis".
- Plain words an owner uses. "Typical post", not "median". "People who shared it", not "engagement".
- Their language. Hindi, Hinglish or English, whatever they speak to customers in.
- Short sentences, real post names, exact numbers. No "leverage", "unlock", "boost your presence".
- Every criticism comes with its fix on the same page.
- One quiet mention of your own offer, on the last page. The audit is the pitch.

## report.json

`python KIT/scripts/report.py report.json --out audit.pdf --png preview`

See `examples/report.json` for a full one. Text fields accept `**bold**`. Image paths are relative to `report.json`. Page types:

| `type` | Fields |
|---|---|
| `cover` | `title`, `subtitle`, `facts` [[label, value]], `marks` [[name, mark, page]], `verdict` |
| `dots` | `title`, `text`, `total`, `unit`, `groups` [{`n`, `label`, `text`, `tone`}] |
| `bars` | `title`, `text`, `rows` [{`name`, `posted`, `value`, `tone`}], `note`, `labels` [3 column names] |
| `posts` | `title`, `text`, `items` [{`img`, `value`, `text`}] up to 5 |
| `compare` | `title`, `text`, `left`, `right` {`img`, `value`, `name`, `text`}, `lesson` |
| `list` | `title`, `text`, `items` [{`name`, `text`, `fix`}] up to 6 |
| `fixes` | `title`, `text`, `items` [{`name`, `now`, `new`}] up to 6 |
| `calendar` | `title`, `text`, `days` [names], `weeks` [{`name`, `cells` [{`show`, `idea`}]}], `shows` {name: tone} |
| `goals` | `title`, `columns`, `rows`, `blocks` [{`name`, `text`}], `checked` |
| `html` | `title`, `html`: your own page when none of these fits |

`tone` is `good`, `bad`, `plain`, `a`, `b`, `c` or `d`. Theme: `paper`, `ink`, `accent`, `good`, `bad`, `display`, `body` (Google font names), `pattern` (`plain`, `lines`, `grid`, `dots`).

The script stops if text runs out of a page. Cut words before you shrink type. Then look at the previews yourself: a face cut in half, a wrong picture beside a number, a title that says nothing.

**Pictures:** use covers or frames from their own posts, only for this report. Blur children and customers who did not agree to be in a sales document.
