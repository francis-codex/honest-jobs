# Eligibility rules

Read this before giving any verdict.

## Where the answer comes from

Only the employer's own posting counts: their careers page, or the applicant tracking page they link to (Greenhouse, Lever, Ashby, Workable, BambooHR, Zoho Recruit and similar). Job boards copy, trim and mislabel. A "Worldwide" tag on a board is a lead, never evidence.

If the board and the employer disagree, the employer wins. Say that they disagreed.

Many of these pages are drawn by JavaScript and look empty to a simple reader. The same posting is usually in a public data feed: `boards-api.greenhouse.io/v1/boards/<company>/jobs/<id>` for Greenhouse, `<company>.bamboohr.com/careers/<id>/detail` for BambooHR, or a JSON block inside the page. That still counts as the employer's page.

If the page contradicts itself, for example a passed closing date next to an open apply button, the check is `unknown`. Show both lines.

## The eight checks

For each one, copy the exact line from the employer's page. No line, no answer: write `unknown`.

| Check | Look for | Blocks when |
|---|---|---|
| Open | apply button, closing date, "no longer accepting" | the page says it is closed |
| Real age | the date on the employer's page | older than the user's limit. Warn, don't block |
| Country | "based in", "must reside", a list of countries | the user's country is outside it |
| Work permission | "authorized to work", "no sponsorship", clearance | the user has no permission there and none is offered |
| Timezone | "GMT to GMT+4", "4 hours overlap with EST" | the user can't work those hours |
| Language | "fluent", "working proficiency", "used daily" | it is required and not in the profile |
| Years | "5+ years mobile" | required and the profile is clearly short. One year short is a gap, not a block |
| Must-have skills | the "required" list only | the core skill of the job is missing |

## Required or preferred

"Must", "required", "minimum" and "you have" are required. "Nice to have", "bonus", "ideally" and "preferred" are not. If a page doesn't say which, treat it as a gap and say so.

## "Remote" is not a country

"Remote" alone tells you nothing about where they can hire. "Remote (US)" means the US. A page that only says "Remote" gets `unknown` for country, plus the question the user should ask the employer.

The other way round, "worldwide", "global" or "anywhere" in the location line of the employer's own page does confirm country. It also covers work permission, unless the page adds a permit or citizenship condition.

## Verdicts

- **APPLY**: page is open, country and work permission are confirmed by a quote, nothing blocks.
- **ASK FIRST**: nothing blocks, but country, work permission or another deciding check is `unknown`. Give the one question to send.
- **RULED OUT**: at least one check blocks. Give the quote that blocks it.
- **NOT READ**: the employer's page didn't load or wasn't found. Never upgrade this to APPLY from a board listing.

Never soften RULED OUT because the rest of the job is a great match. If the user wants to apply anyway, that is their call: help them, and tell them what the page says first.
