# honest-jobs

A Claude Code skill that finds jobs you can really get, and rules out the rest using the employer's own words.

Job boards say "Remote, Worldwide". Then you spend an hour on the application, and the company's own page says "Remote (United States)" or "Native-level fluency in German". This skill reads that page first.

- **Checks the employer's page, not the job board.** Country, visa, timezone, language, years, and when the job was really posted.
- **Shows the line.** Every answer comes with a quote. No quote means `unknown`, never a guess.
- **Writes a CV that can't drift from the truth.** A small script fails the CV if a skill, number, job title, date or link isn't in your profile.
- **Never applies for you.** You press submit.

See [a real run on five postings](examples/scan.md): four ruled out, one worth a question first.

## Install

```
npx skills add francis-codex/honest-jobs
```

Or copy `skills/honest-jobs` into `~/.claude/skills/`.

## Use

1. Copy [`profile.example.md`](skills/honest-jobs/assets/profile.example.md) to `profile.md` and put your own facts in it. Keep it out of public repos.
2. Paste a job link and ask:

```
can i apply to this? https://...
```

Or ask it to search:

```
find me remote backend roles from the last 7 days
```

## Try the CV checker in 60 seconds

Needs Python 3.8 or newer and nothing else.

```
git clone https://github.com/francis-codex/honest-jobs && cd honest-jobs
python3 tests/test_check_cv.py
```

The tests take one honest CV and plant lies in it: 40 becomes 40+, "Backend Engineer" becomes "Senior Backend Engineer", 2021 becomes 2020. Each one has to fail.

## Firecrawl

With the [Firecrawl MCP](https://docs.firecrawl.dev/mcp-server) connected, the skill uses `jobs_search` to find fresh roles and `firecrawl_scrape` for job pages that need a browser. It agrees a credit limit with you first. Without Firecrawl, it uses the web tools your agent already has.

Status: the example run used plain web reading. The Firecrawl path is written against the live tool definitions but hasn't had a full run yet.

## What it can't do

- The checker reads skills, headings, numbers and links. A sentence like "led the redesign" still needs your eyes.
- Some job pages block reading. Those come back as NOT READ, not as a yes.
- A page can leave out a rule. When it does, you get the question to ask, not an answer.

MIT license.
