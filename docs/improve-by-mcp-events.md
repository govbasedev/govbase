# Improve by MCP events

This document is the design of the improve loop of Govbase. A Claude
Code session on the owner's computer checks the papers that the parse
step makes. It works on the owner's Claude subscription, not on a paid
API. MCP events start the work.

The owner agreed every part of this design on 2026-12-16 and
2026-12-17. The last part, **Left to do**, lists the work that is not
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
3. The Worker reads the message. It finds the council of the paper and
   decides if the council is due a check, see **Which papers are
   checked**. When the council is due, it picks one paper from the
   council's pile.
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

The Worker checks two papers of each council in a window of 30 days,
and at most 30 papers a day. It makes no check of the quality of a
paper.

### When a council is due

For a council, the Worker counts:

- **Window papers:** the council's papers whose meeting date is in the
  window, whose parse is finished, and whose position is 1 or more. The
  meeting page itself, at position 0, is not a paper. A meeting with no
  date is not in the window. A meeting dated after today is in the
  window, because a council often publishes an agenda before the
  meeting.
- **Checks in the window:** the council's checks of the last 30 days.
- **The gap:** the window papers divided by 2, rounded up, and at
  least 1.
- **New papers:** the window papers whose parse finished after the
  council's last check.

The council is due when it has fewer than 2 checks in the window, and
it has no check in the window or its new papers are at least the gap.

So a council with 40 papers in the window gets a check after each 20
new papers. A council with 4 papers gets a check after each 2. A
council with no check gets one on its next paper.

### The pile

When a council is due, the Worker does not take the paper that came
with the message. It looks at the council's pile: its new papers, or
its window papers when it has no check in the window. A paper that had
a check before is not in the pile. The Worker reads at most the 50
newest papers of the pile.

For each paper of the pile, the Worker finds three facts:

| Fact | Kinds | Where it comes from |
| --- | --- | --- |
| File form | `pdf`, `scanned-pdf`, `word`, `html`, `other` | The content type of `files/<documentId>`, and `documents.scan_page_count` above 0 for `scanned-pdf` |
| Size | `short`, `medium`, `long` | The word count of `documents/<documentId>.md` |
| Place | `first`, `early`, `later` | `links.position`: 1 is `first`, 2 to 5 is `early`, 6 and more is `later` |

A paper with fewer than 150 words leaves the pile.

### The pick

For each paper of the pile, the Worker adds three counts of the
council's past checks: the checks with the same file form, the checks
with the same size and the checks with the same place. The sum is the
paper's score. The paper with the lowest score wins.

When two papers have the same score, the Worker prefers a paper whose
title differs from the titles of the council's past checks. When they
are still equal, it takes the newest parse.

The Worker never waits for a kind of paper. A council that publishes
only PDF papers still gets its checks, and the size and the place make
the variety.

### The record of checks

The Worker keeps one row for each check in the table
`improve_checks`. The table is in a D1 database of its own,
`govbase-improve`, with the binding `IMPROVE_DB`. The Worker reads the
councils, the meetings and the papers from the database `govbase`
(binding `DB`), and it never writes to `govbase` for the improve loop.
It makes the table when it does not exist. It saves the row only after
the local server took the event.

D1 cannot join two databases. So the Worker reads the papers of a pile
from `govbase`, asks `govbase-improve` which of them have a check, and
takes them out. A paper with a check under any council never comes
back into a pile. The pile limit counts only the papers that are left.

| Column | Holds |
| --- | --- |
| `id` | The event id of the check (see **The signed POST**). |
| `source_id` | The council. |
| `document_id` | The paper. |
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
| `IMPROVE_MOST_CHECKS_A_DAY` | `30` | The most checks in one day, in UTC. |
| `IMPROVE_CHECKS_IN_WINDOW` | `2` | The checks of each council in the window. |
| `IMPROVE_WINDOW_IN_DAYS` | `30` | The length of the window. |
| `IMPROVE_LEAST_WORDS` | `150` | A paper with fewer words is not checked. |
| `IMPROVE_SHORT_MOST_WORDS` | `1000` | The most words of a `short` paper. |
| `IMPROVE_MEDIUM_MOST_WORDS` | `5000` | The most words of a `medium` paper. More is `long`. |
| `IMPROVE_EARLY_LAST_PLACE` | `5` | The last position of an `early` paper. |
| `IMPROVE_PILE_MOST_PAPERS` | `50` | The most papers of a pile that the Worker reads. |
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

The consumer takes one batch at a time (`max_concurrency` 1), so two
messages of one council never race. The queue settings are
`max_batch_size` 10, `max_retries` 100 and `retry_delay` 900.

| Case | What the Worker does |
| --- | --- |
| The paper of the message has no finished row in D1 yet | Try again after `IMPROVE_ROW_WAIT_IN_SECONDS`, at most `IMPROVE_ROW_MOST_TRIES` times, then acknowledge. The parse step writes the file to R2 before it saves the row. |
| A paper of a council that is not due | Acknowledge, log. |
| The day has 30 checks | Try again at the start of the next UTC day. A wait is at most 12 hours, so a long wait comes in two steps. |
| The local server is not ready | Try again after `IMPROVE_RETRY_WAIT_IN_SECONDS`. In one batch, only one message of each council waits. The others are acknowledged, because the pile comes from D1, not from the message. |
| The local server took the event | Save the check row, acknowledge. |
| An empty pile | Acknowledge, log. |
| A key that is not a parsed text, or a key in a sub-folder of `documents/` | Acknowledge. |

Before it reads a pile, the Worker asks the local server if it is
ready. So a Mac that is off costs no reads of R2. After one "not
ready" answer, it asks no more in that batch. A fix message has no
ready check and no daily limit.

A paper is new after a check when its parse run started after the
check. `documents.ok_run_id` holds the start of the parse run, not the
time of each paper. So the papers of the run that made a check never
count as new for that check, and a council gets at most one check in
one parse run.

The Worker finds the meeting of a paper by `links.document_id`. The
pipeline makes the index `links_by_document` for it, at the start of a
list run. In the chain, the list step runs before the parse step, so
the index is there before the first paper message. A paper that
meetings of several councils link starts work for the council of its
newest meeting, and it can be in the pile of each of those councils.

### The signed POST

The Worker sends each event as `POST <address>/events`, signed by the
Standard Webhooks rules:

- `webhook-id`: the event id, a UUID made from a SHA-256 of a fixed
  text. For a report the text is `report:` and the document id. A
  paper is checked once at most, so its id never changes, whatever
  message picks it. For a fix the text holds the issue number and the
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
and `503` when not. The Worker asks it before each pile. After one
`503`, it asks no more in that batch.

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
| `pipeline-workers` | The Worker reads the queue, picks papers and keeps the table `improve_checks`. |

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

Do these in this order. A push to `main` of `pipeline` or
`pipeline-workers` deploys at once, so each thing that a deploy needs
comes first.

**The pipeline**

1. Remove `improve` from the local config of the pipeline and from the
   config secret `PIPELINE_CONFIG` of the cloud jobs: the part
   `improve`, the part `secrets.improve`, and `improve` in
   `run.steps`. A local part `parserBenchmark` must also get
   `papersAtOnce`, `limits`, `leastFaultDrop`, `leastFaultDocuments`
   and `mostCorpusFileBytes`. The config refuses a part that it does not
   know, so every step stops at startup while an old part is there.
2. Merge and push `improve/by-events` of `pipeline`.
3. Make `benchmark.json` again, because the gate needs its new values:
   `bun run store:read-paper-sample` in `apps/pipeline`, then
   `bun run improve:data:save` in `apps/parser-sdk`, then push the
   branch `improve-data`.

**The parser SDK**

4. Merge and push `improve/by-events` of `parser-sdk`, only after step
   3. Its readers refuse a benchmark list without the new values.
5. Make the labels `parser-fault`, `implement` and `undone` in
   `parser-sdk`.

**Cloudflare and GitHub**

6. Make the queue: `wrangler queues create govbase-improve`. Make the
   database: `wrangler d1 create govbase-improve --jurisdiction eu`, and
   put its id in `database_id` of the binding `IMPROVE_DB` in
   `wrangler.jsonc`, in place of the placeholder
   `replace-with-the-id-of-govbase-improve`. The Worker makes the table
   itself. The deploy fails while the queue is missing, and is expected
   to fail while the database id is wrong. If it does not fail, each
   paper message fails at the table until it is lost. So do this step
   first.
7. Make the R2 notification:
   `wrangler r2 bucket notification create govbase --event-type object-create --queue govbase-improve --prefix documents/ --suffix .md --jurisdiction eu`.
8. Make a tunnel with a fixed address. It needs a domain on Cloudflare.
   Point it at `http://127.0.0.1:<GOVBASE_EVENT_PORT>` on the Mac.
9. Make one event secret: `whsec_` and the base64 of 32 random bytes.
   Put it in the Worker as `IMPROVE_REPORT_SECRET` and
   `IMPROVE_FIX_SECRET`, and in the env file of the local server as
   `GOVBASE_EVENT_SECRET`.
10. Set `IMPROVE_REPORT_URL` and `IMPROVE_FIX_URL` in `wrangler.jsonc`
    to the tunnel address, and `IMPROVE_APPROVER_LOGINS` to the GitHub
    login of each person who may approve a fault report.
11. In GitHub, add a webhook to `parser-sdk`: the address
    `https://<worker address>/github`, the event `Issues` only, the
    content type `application/json`, and a secret. Put the same secret
    in the Worker as `GITHUB_WEBHOOK_SECRET`.
12. Remove the old review: the Linear webhook to `/linear/improve`, and
    the Worker secrets `LINEAR_IMPROVE_WEBHOOK_SECRET`,
    `LINEAR_CLIENT_ID`, `LINEAR_CLIENT_SECRET` and `GITHUB_ISSUE_TOKEN`.
13. Merge and push `improve/by-events` of `pipeline-workers`. This
    deploys the Worker.

**The Mac**

14. Fill the env file of the local server, and add the server to Claude
    Code, as `apps/mcp-internal/README.md` says. Install Docker for the
    gate.
15. Start the session:
    `CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1 CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0 claude`,
    and ask it to subscribe to `improve.report_due` and
    `improve.fix_approved`.
16. Test the fix path: add `implement` to a test issue that has
    `parser-fault`. The Worker log shows `Fix queued: <n>`, then
    `Fix sent: <n>: <id>`.

**Clean up by hand**

17. Delete the Grafana dashboard `pipeline-improve` and the alerts
    `pipeline-improve-start-failing` and
    `pipeline-improve-escalation-lost`, and the Linear team `Improve`.
    In `parser-sdk`, delete the secret `IMPROVE_APP_PRIVATE_KEY`, the
    variables `IMPROVE_WRITES_ISSUES` and `IMPROVE_APP_ID`, and the
    GitHub App that they name. The `improve` rows of the D1 table
    `runs` stay as old data.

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
- A dead letter queue for messages that fail too many times.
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
- Decide the rule for "new papers" after a check. Today it compares
  the start of the parse run, so a council gets at most one check in
  one parse run.
- Keep the papers of the benchmark list out of the pile. The Worker
  cannot read `benchmark.json` today, so a session can report a paper
  that also measures the fixes, and a fix can be tuned to that paper.
