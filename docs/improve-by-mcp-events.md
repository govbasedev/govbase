# Improve by MCP events

This document is the design of the improve loop of Govbase. A Claude
Code session on the owner's computer checks the papers that the parse
step makes. It works on the owner's Claude subscription, not on a paid
API. MCP events start the work.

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
- **MCP event:** a message that an MCP server pushes into an open Claude
  Code session. The session starts a turn when it gets the event. It is
  the MCP extension `io.modelcontextprotocol/events` (SEP-3415).
- **Local server:** the MCP server in `apps/mcp-internal`. Claude Code
  starts it on the computer where the session runs.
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
5. The local server checks the signature and pushes the event
   `improve.report_due` into the open session.
6. The session starts a turn. The skill `improve-report` tells it what
   to do. It reads the parsed text and the real paper with the tool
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
    server on the owner's Mac.
12. The local server pushes the event `improve.fix_approved`.
13. The session starts a turn. The skill `improve-fix` tells it what to
    do. It reads the issue with the tool `read_fix_request`, writes the
    fix in a worktree of `parser-sdk` on the branch `fix/issue-<n>`,
    and tests it with the gate, see **The gate on a local fix**.
14. When the gate passes, the session pushes the branch, and the tool
    `finish_fix` opens a pull request and writes the result as a
    comment on the issue. When the gate fails, `finish_fix` writes the
    rules that failed as a comment. A person merges the pull request.

### Where each part runs

| Part | First pass | After the proof |
| --- | --- | --- |
| Report | The owner's Mac | Claude Code on the VPS |
| Fix | The owner's Mac | The owner's Mac |

The Worker has two addresses, one for reports and one for fixes. In the
first pass both point to the Mac. The move to the VPS is a change of
the report address, a new tunnel and a new sign-in on the VPS.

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
| `IMPROVE_FIX_RETRY_WAIT_IN_SECONDS` | `3600` | The wait before a fix message is tried again. With 100 tries, a fix waits about four days for the Mac. |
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
| `202` | It took the event and pushed it into the session. | Saves the row and acks. |
| `409` | It took this event id before. | Saves the row and acks. |
| `503` | No session listens, the session has the most work at once, or this computer does not offer the event. | Tries again after the wait. |
| `401` | The signature or the time is wrong. | Logs it and tries again after the wait, until the owner fixes the secret. |
| `400` | The body is not one of the two bodies. | Logs it and acks. A retry cannot help. |
| `413` | The body is over 64 KiB. | Logs it and acks. A retry cannot help. |
| Any other answer, or no answer in time | The tunnel or the computer is down. | Tries again after the wait. |

The local server checks in this order: size, signature, event id, body,
session. It keeps an event id only after it answered `202`.

`GET <address>/ready?eventType=improve.report_due` answers `200` when a
session listens for that event and has room for one more piece of work,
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
the issues of `parser-sdk`. It does not stop a session on the Mac that
uses the owner's own GitHub access, because that label comes with the
owner's login. The skills forbid a session to change a label, and a
permission rule of Claude Code can stop `gh` in the sessions (see
**Left to do**).

### The secrets of the Worker

| Secret | Use |
| --- | --- |
| `IMPROVE_REPORT_SECRET` | Signs report events. The same value is the event secret of the report computer. |
| `IMPROVE_FIX_SECRET` | Signs fix events. The same value is the event secret of the Mac. |
| `GITHUB_WEBHOOK_SECRET` | Checks the GitHub webhook. |

In the first pass both computers are the Mac, so the two event secrets
have the same value.

## The local server

`apps/mcp-internal` is an MCP server on stdio, at protocol revision
`2026-07-28`. Claude Code starts it. It offers events, tools and skills.

### Events

| Event | Payload |
| --- | --- |
| `improve.report_due` | The body of the report event. |
| `improve.fix_approved` | The body of the fix event. |

The only delivery is push (`events/stream`). The server offers no poll
and no webhook. The setting `GOVBASE_EVENT_TYPES` names the events that
one computer offers. The VPS will offer only `improve.report_due`.

The server answers `202` only when an open session takes the event.
It keeps no event across a restart. An event that got no `202` comes
again from the Worker. An event that got `202` counts as a check, so a
session that stops before it ends the work loses that check. The
skills end the work on every error: `mark_paper_clean` with
`isUnreadable` for a report, and `finish_fix` with `failed` for a fix.

### Work at once

A pushed event is open work until the session ends it with a tool:
`save_fault_report`, `mark_paper_clean` or `finish_fix`. The server
takes at most `GOVBASE_MOST_WORK_AT_ONCE` pieces of open work. Open work
older than `GOVBASE_WORK_EXPIRY_IN_MINUTES` counts as ended.

### Tools

| Tool | What it does |
| --- | --- |
| `read_paper` | Copies the parsed text, the scan words (when they exist) and the real paper of one document from R2 to the work folder, and gives their paths and facts. |
| `save_fault_report` | Makes a GitHub issue in `parser-sdk` with the label `parser-fault` and a hidden data block, and ends the work of the document. |
| `mark_paper_clean` | Logs that the paper has no fault, and ends the work of the document. |
| `read_fix_request` | Reads an approved issue, its comments and its data block, copies its paper from R2 to the fix folder, and makes the try folder. |
| `fetch_control_papers` | Copies the random papers of the benchmark list from R2 to the control folder of the gate, so the session needs no R2 key. It stops after a time limit, and the session calls it again until no paper is left. |
| `finish_fix` | Opens a pull request when the gate passed, writes the result of the fix as a comment on the issue, and ends the work of the issue. |

### Skills

| Skill | Tells the session |
| --- | --- |
| `improve-report` | How to compare a parsed text with its real paper, what counts as a fault, and how to report it. |
| `improve-fix` | How to write a fix in a worktree of `parser-sdk`, how to test it with the gate, and how to end the work. |

### Settings

The server reads its settings from the environment. The secrets live in
an env file outside git.

| Setting | Meaning |
| --- | --- |
| `GOVBASE_EVENT_SECRET` | The event secret, `whsec_` and base64. |
| `GOVBASE_EVENT_PORT` | The port of the listener on `127.0.0.1`. |
| `GOVBASE_EVENT_TYPES` | The events that this computer offers. |
| `GOVBASE_MOST_WORK_AT_ONCE` | The most open work. |
| `GOVBASE_WORK_EXPIRY_IN_MINUTES` | When open work counts as ended. |
| `GOVBASE_WORK_FOLDER` | Where `read_paper` puts its files. |
| `GOVBASE_R2_ENDPOINT`, `GOVBASE_R2_BUCKET`, `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | Read access to the R2 bucket `govbase`. |
| `GOVBASE_GITHUB_TOKEN`, `GOVBASE_GITHUB_REPOSITORY`, `GOVBASE_FAULT_LABEL` | Issues in `parser-sdk`. |
| `GOVBASE_PARSER_SDK_FOLDER` | The checkout of `parser-sdk` where a fix starts. The work folder must be outside it. |
| `GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS` | The most time of one call of `fetch_control_papers`. |
| `GOVBASE_LOG_FILE` | The log file. The server never writes a log to stdout, which is the protocol channel. |

### What a session needs

The proof of 2026-12-17 showed what a session needs to get events:

- Claude Code 2.1.345 or later, signed in to claude.ai on Pro, Max or
  Ultra.
- `CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1` and
  `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0`.
- A local, interactive terminal session. Not agent view, not `-p`.
- No permission mode that skips prompts.
- No LLM gateway: `ANTHROPIC_BASE_URL` must be empty.
- For a fix: Docker on the Mac, and a checkout of `parser-sdk`.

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
Mac, in the worktree of the fix.

- **The fix folder**, `<work folder>/fix-<n>/`. The tool
  `read_fix_request` writes it: `issue.json` with the issue, its
  comments and its data block; the real paper of each document as
  `raw/<documentId>.body` and `raw/<documentId>.json`; and the parsed
  text as `parsed/<documentId>.md`. The gate adds `control/` and
  `gate/`. The session writes nothing here.
- **The try folder**, `<work folder>/try-<n>/`. It holds the session's
  folders: `worktree/` (the fix, on the branch `fix/issue-<n>`),
  `proposal/`, `data/` (`benchmark.json`), `base/` (a clean checkout
  of the base) and `out/` (the output of the gate, with `gate.json`).
  `finish_fix` takes a passed `gate.json` only from inside the work
  folder.
- **The proposal folder**, `try-<n>/proposal/`. The session writes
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
file of the Mac, and no network apart from the package registry.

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

- Prove an event that arrives while the session is busy.
- Prove several events in a row.
- Prove a session that stays open for days.
- Prove MCP events in Claude Code on Linux, before the move to the VPS.
- Find out if a skill of the server asks for approval at each use,
  which would stop work while nobody watches.
- Set the two word limits of the sizes from real papers.
- A scanned paper can reach the session before its OCR run. The session
  then compares without the scan words.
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
- A Claude Code permission rule that stops `gh issue edit`, `gh label`
  and `gh api` in the sessions, as a second guard after the skills.
- Check the R2 keys and the GitHub token of the local server once at
  start. Today a wrong key in the right form ends each paper as "not
  checked", and only the log says why.
- A short outage of R2 or GitHub ends a paper as "not checked", or
  posts a failed comment on an approved fix. Decide if the session
  should wait and try again first.
- Keep the papers of the benchmark list out of the checks. The Worker
  cannot read `benchmark.json` today, so a session can report a paper
  that also measures the fixes, and a fix can be tuned to that paper.
