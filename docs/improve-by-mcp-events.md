# Improve by events

This document is the design of the improve loop of Govbase. Headless
runs of Claude Code check the papers that the parse step makes. They
work on the owner's Claude subscription, not on a paid API. Each event
from the Worker starts one run, and nobody needs to watch it.

The owner agreed every part of this design on 2026-12-16,
2026-12-17 and 2026-12-18. The last part, **Left to do**, lists the work that is not
in this build.

## Words

- **Paper:** one document that a council meeting links. A paper has a
  document id.
- **Parsed text:** the markdown that the parse step makes from a paper,
  at `documents/<documentId>.md` in the R2 bucket `govbase`.
- **Real paper:** the bytes of the paper as the council sent them, at
  `files/<documentId>` in the same bucket.
- **Check:** one comparison of the parsed text of one paper with its
  real paper.
- **Event:** a signed POST from the Worker to the local server: a
  report event or a fix event.
- **Headless run:** one run of `claude -p`, Claude Code with no
  terminal and no person. The local server starts one for each event.
- **Local server:** the program in `apps/mcp-internal`: a listener for
  the events, and an MCP server of tools that each headless run
  starts.
- **Worker:** the Cloudflare Worker in `apps/pipeline-workers`.
- **Tunnel:** a Cloudflare Tunnel. It gives the local server a public
  address with no open port on the computer.

## The path

### Part 1: the report

1. The parse step writes `documents/<documentId>.md` to R2.
2. R2 puts a message on the queue `govbase-improve`.
3. The Worker reads the message. It finds the meeting of the paper and
   checks the limits of its meeting date and its parse run, see
   **Which papers are checked**. When both have room, and the paper
   has no check yet, it goes on with that paper.
4. The Worker sends a signed POST through the tunnel to the local
   server. The POST holds the document id, the council and the address
   of the real paper. It holds no text of the paper.
5. The local server checks the signature and starts a headless run
   for the event `improve.report_due`.
6. The skill `improve-report` tells the run what to do. It reads the parsed text and the real paper with the tool
   `read_paper`, and compares them.
7. A paper with faults gets a GitHub issue in `parser-sdk`, made by the
   tool `save_fault_report`. A clean paper gets only a log line, made by
   the tool `mark_paper_clean`.

### Part 2: the human gate

8. A person reads the issue and adds the label `implement` to approve
   it. A person who does not approve closes the issue.

### Part 3: the fix

9. GitHub sends a webhook message to the Worker at `POST /github`.
10. The Worker checks the message and puts a fix message on the queue.
11. The Worker sends a signed POST through the tunnel to the local
    server.
12. The local server starts a headless run for the event
    `improve.fix_approved`.
13. The skill `improve-fix` tells the run what to do. It reads the issue with the tool `read_fix_request`, writes the
    fix in a worktree of `parser-sdk` on the branch `fix/issue-<n>`,
    and tests it with the gate, see **The gate on a local fix**.
14. When the gate passes, the run pushes the branch, and the tool
    `finish_fix` opens a pull request and writes the result as a
    comment on the issue. When the gate fails, `finish_fix` writes the
    rules that failed as a comment. A person merges the pull request.

### Where each part runs

The local server runs in a Docker container, with no person at it. The
Worker has two addresses, one for reports and one for fixes. Both point
to the tunnel of the container. A second container can take one kind
of event: the setting `GOVBASE_EVENT_TYPES` names the events of each
one.

## Which papers are checked

The Worker checks the paper of each message, and no other paper. It
has no window of dates, so a backfill of old meetings gets checks too.
The 30-day window of meetings belongs to the content step only, which
writes news of recent meetings. The Worker makes no check of the
quality of a paper. A paper gets one check at most.

### The limits

- **The meeting date:** at most 30 checks for each meeting date, for
  all councils together. The date is the date of the meeting of the
  paper. When several meetings link the paper, a meeting with a real
  date wins over one without, and then the newest date wins.
- **The parse run:** at most 300 checks for each parse run. A parse run
  is a `group_id` of the table `runs` in `govbase`: one execution of a
  Cloud Run job, or one local run. The run of a paper is the run of its
  `documents.ok_run_id`.

When a limit is full, the Worker drops the message: it acknowledges
it, logs a line, and sends nothing to the local server.

The Worker also drops, with a log line:

- a paper that no meeting links at position 1 or more. The meeting
  page itself, at position 0, is not a paper;
- a paper whose meeting has no real date, of the form `YYYY-MM-DD`;
- a paper whose parse run has no row in `runs`;
- a paper that has a check;
- a paper with fewer than 150 words, or with no real paper or no
  parsed text in R2.

### The facts of a paper

For the paper, the Worker finds three facts:

| Fact | Kinds | Where it comes from |
| --- | --- | --- |
| File form | `pdf`, `scanned-pdf`, `word`, `html`, `other` | The content type of `files/<documentId>`, and `documents.scan_page_count` above 0 for `scanned-pdf` |
| Size | `short`, `medium`, `long` | The word count of `documents/<documentId>.md` |
| Place | `first`, `early`, `later` | `links.position`: 1 is `first`, 2 to 5 is `early`, 6 and more is `later` |

The facts go in the report event and in the row of the check. They do
not choose a paper.

### The record of checks

The Worker keeps one row for each check in the table
`improve_checks`. The table is in a D1 database of its own,
`govbase-improve`, with the binding `IMPROVE_DB`. The Worker reads the
councils, the meetings and the papers from the database `govbase`
(binding `DB`), and it never writes to `govbase` for the improve loop.
It makes the table when it does not exist. It saves the row only after
the local server took the event.

D1 cannot join two databases. So the Worker reads the meeting and the
parse run of the paper from `govbase`, and then counts in
`govbase-improve` the checks of the paper, of its meeting date and of
its parse run.

| Column | Holds |
| --- | --- |
| `id` | The event id of the check (see **The signed POST**). |
| `source_id` | The council. |
| `document_id` | The paper. |
| `event_date` | The meeting date of the paper. |
| `run_group_id` | The parse run of the paper, the `group_id` of its `runs` row. |
| `file_type` | The file form. |
| `size_type` | The size. |
| `place_type` | The place. |
| `title` | The title of the paper. |
| `word_count` | The word count of the parsed text. |
| `created_at_unix_ms` | When the local server took the event. |

### The config of the Worker

Every number is a value in `vars` of `wrangler.jsonc`. No number is in
the code.

| Setting | Value | Meaning |
| --- | --- | --- |
| `IMPROVE_MOST_CHECKS_A_DATE` | `30` | The most checks of one meeting date, for all councils. |
| `IMPROVE_MOST_CHECKS_A_RUN` | `300` | The most checks of one parse run. |
| `IMPROVE_LEAST_WORDS` | `150` | A paper with fewer words is not checked. |
| `IMPROVE_SHORT_MOST_WORDS` | `1000` | The most words of a `short` paper. |
| `IMPROVE_MEDIUM_MOST_WORDS` | `5000` | The most words of a `medium` paper. More is `long`. |
| `IMPROVE_EARLY_LAST_PLACE` | `5` | The last position of an `early` paper. |
| `IMPROVE_RETRY_WAIT_IN_SECONDS` | `900` | The wait before a message is tried again. At most 43,200 (12 hours). |
| `IMPROVE_REQUEST_TIME_LIMIT_IN_SECONDS` | `10` | The most time for one request to the local server. |
| `IMPROVE_FIX_RETRY_WAIT_IN_SECONDS` | `3600` | The wait before a fix message is tried again. With 100 tries, a fix waits about four days for the local server. |
| `IMPROVE_MOST_TRIES` | `100` | The tries of a message, the same as `max_retries` of the queue. The last try logs `Fix lost: <n>` or `Report lost: <documentId>`. |
| `IMPROVE_ROW_WAIT_IN_SECONDS` | `300` | The wait when the paper of a message has no finished row in D1 yet. |
| `IMPROVE_ROW_MOST_TRIES` | `6` | The tries for that row. Then the message is acknowledged, because the parse of the paper failed. |
| `IMPROVE_TITLE_MOST_CHARACTERS` | `1000` | The Worker cuts a paper title and a meeting title to this length. |
| `IMPROVE_APPROVER_LOGINS` | the owner's GitHub login | The people whose label `implement` starts a fix. |
| `IMPROVE_REPORT_URL` | the tunnel address | Where report events go. |
| `IMPROVE_FIX_URL` | the tunnel address | Where fix events go. |
| `IMPROVE_APPROVAL_LABEL` | `implement` | The label that approves a fault report. |
| `IMPROVE_FAULT_LABEL` | `parser-fault` | The label of every fault report. |
| `IMPROVE_REPOSITORY` | `govbasedev/parser-sdk` | The repository of the fault reports. |

The two word limits of the sizes are first guesses. Set them from real
papers after the first weeks.

## The messages

### The queue

The queue `govbase-improve` holds two kinds of message.

- **A paper message** comes from R2. Its body has `action`, `bucket`,
  `object.key`, `object.size`, `object.eTag` and `eventTime`. Only keys
  that start with `documents/` and end with `.md` start work.
- **A fix message** comes from the Worker itself, from `POST /github`.
  Its body is `{"messageType": "fix", "issueNumber": 123, "issueUrl":
  "https://github.com/...", "deliveryId": "..."}`. `deliveryId` is the
  header `X-GitHub-Delivery`. It makes the event id, and it is not in
  the POST to the local server.

The consumer takes one batch at a time (`max_concurrency` 1), and the
messages of a batch one by one. So two messages never race, and the
counts of the limits are right. The queue settings are
`max_batch_size` 10, `max_retries` 100 and `retry_delay` 900.

| Case | What the Worker does |
| --- | --- |
| The paper of the message has no finished row in D1 yet | Try again after `IMPROVE_ROW_WAIT_IN_SECONDS`, at most `IMPROVE_ROW_MOST_TRIES` times, then acknowledge. The parse step writes the file to R2 before it saves the row. A row is finished when its `ok_run_id` is its `run_id`, so a new parse of a paper counts under its new run. |
| The meeting date or the parse run of the paper has its most checks | Acknowledge, log. Send nothing to the local server. |
| A paper with a check, no meeting date, no `runs` row, too few words or a missing file | Acknowledge, log. |
| The local server is not ready | Try again after `IMPROVE_RETRY_WAIT_IN_SECONDS`. |
| The local server took the event | Save the check row, acknowledge. |
| A key that is not a parsed text, or a key in a sub-folder of `documents/` | Acknowledge. |

The Worker asks the local server if it is ready only for a paper that
passed every rule above. So a paper that a rule drops never waits.
After one "not ready" answer, it asks no more in that batch. A fix
message has no ready check, and the limits do not hold for it.

The Worker finds the meeting of a paper by `links.document_id`. The
pipeline makes the index `links_by_document` for it, at the start of a
list run. In the chain, the list step runs before the parse step, so
the index is there before the first paper message. A paper that
meetings of several councils link counts under its newest dated
meeting, and gets one check.

### The signed POST

The Worker sends each event as `POST <address>/events`, signed by the
Standard Webhooks rules:

- `webhook-id`: the event id, a UUID made from a SHA-256 of a fixed
  text. For a report the text is `report:` and the document id. A
  paper is checked once at most, so its id never changes, whatever
  message brings it. For a fix the text holds the issue number and the
  id of the GitHub delivery. So a resend of the same event has the same
  id, the local server answers `409`, and the Worker keeps one row. It
  never makes a second issue.
- `webhook-timestamp`: the time in seconds since 1970.
- `webhook-signature`: `v1,` and the base64 HMAC-SHA256 of
  `<webhook-id>.<webhook-timestamp>.<body>`. The key is the bytes of
  the secret after `whsec_`, read as base64.

The body of a report event:

```json
{
  "eventType": "improve.report_due",
  "documentId": "...",
  "sourceId": "...",
  "sourceSlug": "adur-district-council",
  "paperTitle": "...",
  "paperUrl": "https://...",
  "meetingTitle": "...",
  "meetingDate": "2026-12-15",
  "fileType": "pdf",
  "sizeType": "long",
  "placeType": "later",
  "wordCount": 8123
}
```

The body of a fix event:

```json
{
  "eventType": "improve.fix_approved",
  "issueNumber": 123,
  "issueUrl": "https://github.com/govbasedev/parser-sdk/issues/123"
}
```

`paperUrl` is the council's address of the paper. It is for a person
to read. No program of Govbase on the owner's computer may fetch it:
every request to a council goes through the deployed browser or relay.
The local server reads the real paper from R2.

The local server answers:

| Answer | Meaning | What the Worker does |
| --- | --- | --- |
| `202` | It took the event and started a headless run. | Saves the row and acks. |
| `409` | It took this event id before. | Saves the row and acks. |
| `503` | The listener runs the most work at once, or this computer does not offer the event. | Tries again after the wait. |
| `401` | The signature or the time is wrong. | Logs it and tries again after the wait, until the owner fixes the secret. |
| `400` | The body is not one of the two bodies. | Logs it and acks. A retry cannot help. |
| `413` | The body is over 64 KiB. | Logs it and acks. A retry cannot help. |
| Any other answer, or no answer in time | The tunnel or the computer is down. | Tries again after the wait. |

The local server checks in this order: size, signature, event id, body,
run. It keeps an event id only after it answered `202`.

`GET <address>/ready?eventType=improve.report_due` answers `200` when a
computer offers that event and has room for one more run,
and `503` when not. The Worker asks it before each report event. After
one `503`, it asks no more in that batch.

### The GitHub webhook

`POST /github` takes the GitHub event `issues`. The Worker checks the
header `X-Hub-Signature-256` with `GITHUB_WEBHOOK_SECRET`. It keeps the
message only when:

- the action is `labeled`, and the label is `IMPROVE_APPROVAL_LABEL`;
- the issue has the label `IMPROVE_FAULT_LABEL`;
- the repository is `IMPROVE_REPOSITORY`;
- the sender is a person (`sender.type` is `User`) whose login is in
  `IMPROVE_APPROVER_LOGINS`.

It then puts a fix message on the queue and answers `200`. Any other
message gets `200` and nothing else. A label from a login that is not
in the list also gets an error line. A wrong signature gets `401`.

The list of logins stops a label from any other person who can edit
the issues of `parser-sdk`. It does not stop a run that
uses the owner's own GitHub access, because that label comes with the
owner's login. The skills forbid a run to change a label, and the
allowed tools of a run hold no `gh`, see **The headless run**.

### The secrets of the Worker

| Secret | Use |
| --- | --- |
| `IMPROVE_REPORT_SECRET` | Signs report events. The same value is the event secret of the report computer. |
| `IMPROVE_FIX_SECRET` | Signs fix events. The same value is the event secret of the fix computer. |
| `GITHUB_WEBHOOK_SECRET` | Checks the GitHub webhook. |

While one container takes both kinds of event, the two event secrets
have the same value.

## The local server

`apps/mcp-internal` has two parts:

- **The listener** is a program that runs all the time. It takes the
  events on `GOVBASE_EVENT_PORT`, keeps the event ids, answers
  `/ready`, and starts one headless run for each event it takes.
- **The tool server** is an MCP server on stdio, at protocol revision
  `2026-07-28`. Each headless run starts its own copy, from the MCP
  config that the listener gives it.

### Events

| Event | What the listener does |
| --- | --- |
| `improve.report_due` | Starts a headless run with the skill `improve-report` and the body of the report event. |
| `improve.fix_approved` | Starts a headless run with the skill `improve-fix` and the body of the fix event. |

The listener pushes no MCP event. The setting `GOVBASE_EVENT_TYPES`
names the events that one computer offers.

The listener answers `202` only when it started the run. It keeps no
event across a restart. An event that got no `202` comes again from
the Worker. An event that got `202` counts as a check, so a run that
stops before it ends the work loses that check. The skills end the work
on every error: `mark_paper_clean` with `isUnreadable` for a report,
and `finish_fix` with `failed` for a fix.

### Work at once

A headless run is open work until its process ends. The listener runs
at most `GOVBASE_MOST_WORK_AT_ONCE` runs at once. It stops a run that
is older than `GOVBASE_WORK_EXPIRY_IN_MINUTES`: first with SIGINT, so
the turn ends, then with SIGTERM.

### The headless run

The listener starts each run in the work folder, with this command:

```sh
claude -p "/improve-report <the body of the event>" \
  --output-format json \
  --permission-mode dontAsk --permission-prompts none \
  --strict-mcp-config --mcp-config <the MCP config of the tool server> \
  --allowedTools <the allowed tools of the skill> \
  --max-turns <GOVBASE_RUN_MOST_TURNS>
```

- **No prompts.** `dontAsk` denies each tool call that is not allowed,
  and `--permission-prompts none` tells the model that nobody can
  approve it. The run goes on and does not wait for a person.
- **The allowed tools.** Each skill has its own list. The report list
  holds the three tools of a report, and reads in the work folder. The
  fix list adds edits in the try folder, `make check`, the gate, and
  the git commands of the branch `fix/issue-<n>`. No list holds `gh`,
  so a run cannot change a label. The lists are on the command line,
  because `claude -p` does not use the allow rules of
  `.claude/settings.json` in a folder that was never trusted.
- **The tool server only.** `--strict-mcp-config` keeps out an
  `.mcp.json` of the folder. `claude -p` connects such servers with no
  question.
- **The skills.** Claude Code does not support the skills of an MCP
  server in `claude -p`. So the skills are files in the work folder,
  `.claude/skills/improve-report/SKILL.md` and
  `.claude/skills/improve-fix/SKILL.md`, and the prompt starts with the
  name of the skill.
- **The result.** The listener reads the JSON of the run: `is_error`,
  `subtype`, `num_turns`, `total_cost_usd` and `session_id`. It logs
  them with the event id. A run with `is_error` true, or with a
  `subtype` that is not `success`, gets an error line. A run can fail
  inside with exit code 0, so the listener reads the JSON and not only
  the exit code.

### Tools

| Tool | What it does |
| --- | --- |
| `read_paper` | Copies the parsed text, the scan words (when they exist) and the real paper of one document from R2 to the work folder, and gives their paths and facts. |
| `save_fault_report` | Makes a GitHub issue in `parser-sdk` with the label `parser-fault` and a hidden data block, and ends the work of the document. |
| `mark_paper_clean` | Logs that the paper has no fault, and ends the work of the document. |
| `read_fix_request` | Reads an approved issue, its comments and its data block, copies its paper from R2 to the fix folder, and makes the try folder. |
| `fetch_control_papers` | Copies the random papers of the benchmark list from R2 to the control folder of the gate, so the run needs no R2 key. It stops after a time limit, and the run calls it again until no paper is left. |
| `finish_fix` | Opens a pull request when the gate passed, writes the result of the fix as a comment on the issue, and ends the work of the issue. |

### Skills

| Skill | Tells the run |
| --- | --- |
| `improve-report` | How to compare a parsed text with its real paper, what counts as a fault, and how to report it. |
| `improve-fix` | How to write a fix in a worktree of `parser-sdk`, how to test it with the gate, and how to end the work. |

### Settings

The listener and the tool server read their settings from the
environment. The secrets live in an env file outside git.

| Setting | Meaning |
| --- | --- |
| `GOVBASE_EVENT_SECRET` | The event secret, `whsec_` and base64. |
| `GOVBASE_EVENT_PORT` | The port of the listener on `127.0.0.1`. |
| `GOVBASE_EVENT_TYPES` | The events that this computer offers. |
| `GOVBASE_MOST_WORK_AT_ONCE` | The most headless runs at once. |
| `GOVBASE_WORK_EXPIRY_IN_MINUTES` | When the listener stops a run. |
| `GOVBASE_RUN_MOST_TURNS` | The most turns of one run, `--max-turns`. |
| `GOVBASE_WORK_FOLDER` | Where the runs start, and where `read_paper` puts its files. |
| `GOVBASE_R2_ENDPOINT`, `GOVBASE_R2_BUCKET`, `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | Read access to the R2 bucket `govbase`. |
| `GOVBASE_GITHUB_TOKEN`, `GOVBASE_GITHUB_REPOSITORY`, `GOVBASE_FAULT_LABEL` | Issues in `parser-sdk`. |
| `GOVBASE_PARSER_SDK_FOLDER` | The checkout of `parser-sdk` where a fix starts. The work folder must be outside it. |
| `GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS` | The most time of one call of `fetch_control_papers`. |
| `GOVBASE_LOG_FILE` | The log file. The tool server never writes a log to stdout, which is the protocol channel. |
| `CLAUDE_CODE_OAUTH_TOKEN` | The token of the owner's Claude subscription, from `claude setup-token`. A secret. |

### What a headless run needs

- A Docker container with a user that is not root.
- Claude Code at a fixed version, with `DISABLE_AUTOUPDATER=1`.
- `CLAUDE_CODE_OAUTH_TOKEN`. `claude setup-token` makes it, for a Pro,
  Max or Ultra plan, and it lasts one year.
- No `ANTHROPIC_API_KEY` and no `ANTHROPIC_AUTH_TOKEN`. When one is
  set, `claude -p` uses it and not the subscription.
- No `--bare`. Bare mode does not read the token, and it skips the
  skills of the work folder.
- No LLM gateway: `ANTHROPIC_BASE_URL` must be empty.
- For a fix: a checkout of `parser-sdk`, and Docker for the gate.

## What leaves the improve loop

The path above replaces the old start of the improve loop. Each tool of
the old loop goes, changes or stays.

### What goes

| App | What goes |
| --- | --- |
| `pipeline` | The improve step, its store, its start call, its Linear review issue, its config part `improve`, its dashboard and alerts, and the commands `dev:step:improve`, `dev:step:local:improve`, `cloud:step:improve`, `store:read-review-report` and `store:read-review-labels`. |
| `parser-sdk` | The workflows `improve-propose.yml` and `improve-implement.yml`, the action `improve-agent`, the commands `improve:local:propose`, `improve:local:implement` and `improve:try`, and the tools that only they used: the start list, the agent bundle, the agent prompts and the proposal helpers. |
| `pipeline-workers` | The address `POST /linear/improve`, the review of sections in the Linear team `Improve`, and the escalation of a review to GitHub. |

### What changes

| App | What changes |
| --- | --- |
| `parser-sdk` | The gate reads a fix folder of the local server, not a run of the improve step. See **The gate on a local fix**. |
| `parser-sdk` | The tools that counted the issues and pull requests of the old loop (the run record, the scoreboard, the seeded measure, the truth labels) count the new issues, labels and branches, or go when they cannot. The Linear review labels go: nobody makes them now. |
| `pipeline` | The paper sample (`store:read-paper-sample`) takes its limits and its gate values from the config part `parserBenchmark`, and writes them into `benchmark.json`. |
| `pipeline-workers` | The Worker reads the queue, checks the paper of each message against the limits, and keeps the table `improve_checks`. |

### What stays

- The benchmark of the parser SDK, its workflows, its data branch
  `improve-data` and its measures.
- The tools that the gate and the benchmark share: the replay, the
  measure of a proposal, the word changes, the patch rules, the release
  plan.
- The Linear review board of the pipeline and `POST /linear` of the
  Worker. The content step uses them.

### The gate on a local fix

The gate tests a fix before it becomes a pull request. It runs on the
computer of the local server, in the worktree of the fix.

- **The fix folder**, `<work folder>/fix-<n>/`. The tool
  `read_fix_request` writes it: `issue.json` with the issue, its
  comments and its data block; the real paper of each document as
  `raw/<documentId>.body` and `raw/<documentId>.json`; and the parsed
  text as `parsed/<documentId>.md`. The gate adds `control/` and
  `gate/`. The run writes nothing here.
- **The try folder**, `<work folder>/try-<n>/`. It holds the run's
  folders: `worktree/` (the fix, on the branch `fix/issue-<n>`),
  `proposal/`, `data/` (`benchmark.json`), `base/` (a clean checkout
  of the base) and `out/` (the output of the gate, with `gate.json`).
  `finish_fix` takes a passed `gate.json` only from inside the work
  folder.
- **The proposal folder**, `try-<n>/proposal/`. The run writes
  `patch.diff` and `proposal.json` (`title`, `checkId`, `cause`,
  `rule`). `checkId` is one of the fault checks of the parser SDK, or
  null for a fault that no check finds. When the issue names a check,
  the proposal names the same check.
- **The values.** The gate reads its values from `benchmark.json` on
  the data branch `improve-data`. The pipeline writes them there from
  `parserBenchmark`: `leastFaultDrop`, `leastFaultDocuments`,
  `mostCorpusFileBytes`, `mostSlowerShare`, `mostWordEdits`,
  `replayWaitInSeconds` and the seven limits.
- **The sets.** The work set is the papers of the issue. The control
  set is the random papers of the benchmark list, apart from the papers
  of the issue. The tool `fetch_control_papers` copies their real
  papers from R2 to `fix-<n>/control/` once, and the gate runs with no
  R2 key.
- **The rules.** The fix must pass `make check`, touch only allowed
  paths, keep the word edits and the time of the control set under
  their limits, and keep the corpus under its size. When `checkId`
  names a check, the faults of that check must drop on the work set.
  When `checkId` is null, or the SDK finds no fault of the named check
  in the work set before the fix, the parsed text of every work paper
  must change. `gate.json` says which of the two rules ran.

The gate runs in Docker, so the code of a fix gets no key, no other
file of the computer, and no network apart from the package registry.

The section **The gate on a local fix** of the `parser-sdk` README
gives the commands.

## The owner's steps

The set-up steps, in the order of the deploys, are section 1 of
`docs/pipeline-improve-run-book.md`. Its section 2 tests the loop, and
its section 7 removes what is left of the old improve step.

## Left to do

### The content step

The content step moves to the same start as the improve loop, and a
model writes the article.

1. The parse step writes the parsed text to R2, and R2 puts a message
   on a queue.
2. The Worker reads the message and asks Jev about the paper. This
   moves the content logic of the pipeline into the Worker: the due
   rule, the 30-day meeting window, the scan words, the cut into
   parts, the 14 questions, the news value and its limits.
3. A paper over the line, and under a cap, goes on. The line is a
   least news value; a fixed line takes the place of "the best 3 of a
   batch".
4. The Worker calls the ChatGPT API, which writes the article. The
   ChatGPT key is a secret of the Worker.
5. The draft goes to Linear as one issue.
6. A person gives feedback as a comment on the issue. The Linear
   webhook brings the comment to the Worker, and ChatGPT writes the
   article again with the comments. This repeats until the person
   approves or rejects the issue.
7. The publish step puts each approved article on the site.

Open points of the content step:

- The section review in Linear stops. One review stays, of the finished
  article.
- The content step of the pipeline is deleted, with its commands and
  its config part `content`.
- The OpenAI model, and the instructions of the writer.
- Writing samples of each council: articles of local news, scraped by a
  manual script that is not part of the pipeline, stored in R2, and
  given to the writer as a guide to style. Before the script runs:
  check the terms of each news site and the law on text mining, never
  reuse a phrase of a sample, and stop a draft that shares a long run
  of words with a sample. A news site that is a source in D1 is
  fetched only through the deployed browser or relay.
- What the site shows of an article, and how the publish step runs.
- Recent news only. The content step writes stories of recent meetings
  only. It does nothing for the papers of a long range run, such as
  `cloud:period`, which parses the papers of past periods. Those papers
  also land in R2 and put messages on the queue, so the Worker must
  know a long range run and skip its papers.

### The improve loop

- Build the headless start in `apps/mcp-internal`: the listener, the
  command of a run, the skill files in the work folder, the allowed
  tools of each skill, and the Docker image. Then change the run book:
  it starts and watches an interactive session today.
- Prove several headless runs at once on one subscription. The Claude
  Code docs give no limit for runs at once. The runs share the usage
  limits of the plan.
- Prove that a run starts its skill from the prompt `/improve-report`.
- Decide how a container runs the Docker gate of a fix. The Docker
  socket of the host would give a run control of the host.
- Limit the outbound network of the container to the hosts that Claude
  Code, R2 and GitHub need.
- Make a new token with `claude setup-token` before the old one ends,
  after one year. The docs do not say what a run does with a token that
  ended.
- Set the two word limits of the sizes from real papers.
- A scanned paper can reach a run before its OCR run. The run then
  compares without the scan words.
- A dead letter queue for messages that fail too many times. A
  backfill puts many messages on the queue at once, and the local
  server takes a few at a time. A message that waits 100 tries, about
  25 hours with a wait of 900 seconds, is lost with `Report lost`.
- Decide the bar of the gate for a small issue. When the papers of an
  issue have fewer faults than `leastFaultDrop`, the fix must remove
  all of them, while a large issue passes with a drop of
  `leastFaultDrop`.
- Run the Docker gate once by hand. Docker cannot run where it was
  built, so only its parts have tests.
- The Docker gate mounts the git folder of the owner's `parser-sdk`
  checkout, read-only. Keep any token out of its `.git/config`.
- Check the R2 keys and the GitHub token of the local server once at
  start. Today a wrong key in the right form ends each paper as "not
  checked", and only the log says why.
- A short outage of R2 or GitHub ends a paper as "not checked", or
  posts a failed comment on an approved fix. Decide if the run
  should wait and try again first.
- Keep the papers of the benchmark list out of the checks. The Worker
  cannot read `benchmark.json` today, so a run can report a paper
  that also measures the fixes, and a fix can be tuned to that paper.
