# Improve by events

This document is the design of the improve loop of Govbase. Headless
runs of Claude Code check the papers that the parse step makes, rank
the faults that they find, and fix the worst faults in one pull
request. They work on the owner's Claude subscription, not on a paid
API. Nobody needs to watch them.

The owner agreed every part of this design on 2026-12-16,
2026-12-17 and 2026-12-18. The last part, **Left to do**, lists the
work that is not built yet. Its first item is the build of this design.

## Words

- **Paper:** one document that a council meeting links. A paper has a
  document id.
- **Parsed text:** the markdown that the parse step makes from a paper,
  at `documents/<documentId>.md` in the R2 bucket `govbase`.
- **Real paper:** the bytes of the paper as the council sent them, at
  `files/<documentId>` in the same bucket.
- **Parse run:** one execution of the parse step: one execution of a
  Cloud Run job, or one local run. It is a `group_id` of the table
  `runs` in `govbase`.
- **Event:** the signed POST `improve.incorrect_parse` from the Worker
  to the local server. It brings one parsed paper.
- **Pool:** the papers on the local server that wait for a round.
- **Round:** one paper of each council of one or more parse runs, the
  checks of those papers, the ranking of their faults, and one fix.
- **Check:** one comparison of the parsed text of one paper with its
  real paper.
- **Fault report:** what one check found wrong in one parsed text:
  what is wrong, where, and why it matters.
- **Fault:** one wrong behaviour of the parser. It holds the fault
  reports that show that behaviour, on one paper or on several.
- **Headless run:** one run of `claude -p`, Claude Code with no
  terminal and no person. The local server starts it.
- **Check run:** the headless run that checks the papers of a round and
  ranks the faults.
- **Fix run:** the headless run that fixes the top faults of a round.
- **Subagent:** a helper run that a headless run starts itself. It has
  its own model and its own instructions, and it gives back a short
  answer.
- **Local server:** the program in `apps/mcp-internal`: a listener that
  keeps the pool and starts the runs, and an MCP server of tools that
  each run starts.
- **Worker:** the Cloudflare Worker in `apps/pipeline-workers`.
- **Tunnel:** a Cloudflare Tunnel. It gives the local server a public
  address with no open port on the computer.

## The path

### Part 1: collect the papers

1. The parse step writes `documents/<documentId>.md` to R2.
2. R2 puts a message on the queue `govbase-improve`.
3. The Worker reads the message. It finds the meeting, the parse run
   and the facts of the paper, see **The facts of a paper**.
4. The Worker sends the event `improve.incorrect_parse` through the
   tunnel to the local server. The event holds the document id, the
   council, the parse run, the facts and the address of the real paper.
   It holds no text of the paper.
5. The local server checks the signature and adds the paper to the
   pool. It starts no run.

### Part 2: check and rank

6. When a parse run of the pool is quiet, and no round is open, the
   local server makes a round, see **Which papers are checked**.
7. The local server starts the check run. It runs on Sonnet at effort
   low. The skill `improve-check` tells it what to do.
8. The check run gives the papers to subagents, a few papers to each.
   The subagents also run on Sonnet at effort low. A subagent reads the
   parsed text and the real paper of each of its papers with the tool
   `read_paper`, compares them, and saves the result of each paper with
   `save_paper_result`: clean, unreadable, or one or more fault reports.
9. When every paper has a result, the check run makes the faults from
   the fault reports, ranks the faults by severity, and saves the
   ranking with `save_ranking`, see **The ranking**.

### Part 3: fix

10. When the ranking holds at least one fault, the local server starts
    the fix run. It runs on Opus at effort medium. The skill
    `improve-fix` tells it what to do.
11. The fix run reads the top `GOVBASE_MOST_FAULTS_IN_PR` faults with
    `read_faults`. It writes the fixes in a worktree of `parser-sdk` on
    the branch `fix/round-<n>`, with one commit for each fault, and
    tests them with the gate, see **The gate on a local fix**.
12. The fix run removes the commit of each fault that fails its rule of
    the gate, and runs the gate again. Each fault that it cannot fix
    gets a GitHub issue with the label `parser-fault`, made by the tool
    `save_fault_issue`.
13. When the gate passes with no regression, the fix run pushes the
    branch, and the tool `open_fix_pr` opens one pull request. Its
    description holds the fault reports and the fix of each fault. When
    no fault passes, no pull request opens.
14. A person reviews the pull request, and merges or closes it. The next
    round can start after that.

### Where each part runs

The local server runs in a Docker container, with no person at it. Its
work folder and its database are on a volume, a folder that stays when
the container stops. The Worker sends every event to one address, the
tunnel of the container.

## Which papers are checked

A round checks one paper of each council that had a paper in the parse
runs of the round. So the number of papers changes from round to round.
Every council of a parse run gets a turn, and the pick gives each
council a mix of paper types over its rounds. A paper gets one check at
most.

### The pool

The local server adds the paper of each event to the pool, under its
parse run. It leaves out a paper that has a check. When a paper is in
the pool already, the newer event takes its place.

A parse run is quiet when no paper of the run came for
`GOVBASE_RUN_QUIET_IN_MINUTES`. No message says that a parse run ended,
so the quiet time stands for its end. A paper that comes after a round
took its parse run starts the quiet time of that run again, and goes
into a later round.

### When a round starts

The local server makes a round when both are true:

- No round is open. A round is open from its start until it ends, see
  **One round at a time**.
- At least one parse run of the pool is quiet.

The round takes the papers of every quiet parse run of the pool. So the
parse runs that end while a pull request is open go into one round
together.

### The pick

For each council of those papers, the local server picks one paper. For
each paper of the council, it adds four counts of the council's past
checks: the checks with the same file form, the same size, the same
place and the same meeting name. The sum is the score of the paper. The
paper with the lowest score wins.

When two papers have the same score, the local server prefers a paper
whose title differs from the titles of the council's past checks. When
they are still equal, it takes the paper whose event came last.

After the pick, every paper of those parse runs leaves the pool. Only
the record of the picked papers stays.

### The facts of a paper

The Worker finds three facts, and the local server finds the fourth.

| Fact | Kinds | Where it comes from |
| --- | --- | --- |
| File form | `pdf`, `scanned-pdf`, `word`, `html`, `other` | The content type of `files/<documentId>`, and `documents.scan_page_count` above 0 for `scanned-pdf` |
| Size | `short`, `medium`, `long` | The word count of `documents/<documentId>.md` |
| Place | `first`, `early`, `later` | `links.position`: 1 is `first`, 2 to 5 is `early`, 6 and more is `later` |
| Meeting name | free text | The meeting title in lower case, without digits, month names and punctuation. So "Cabinet - 12 March 2025" and "Cabinet, 3 April" have the same name. |

The Worker finds the meeting of a paper by `links.document_id`. A paper
that several meetings link counts under one meeting: a meeting with a
real date wins over one without, and then the newest date wins.

### The record

The local server keeps its data in a SQLite file,
`GOVBASE_DATABASE_FILE`, on the volume. It has four tables:

| Table | Holds |
| --- | --- |
| `pool_papers` | One row for each paper of the pool, with its parse run, its council, its titles, its facts and the time of its event. |
| `rounds` | One row for each round: its number, its state, the tries of its runs, its pull request and its times. |
| `checks` | One row for each picked paper: its round, its council, its facts, its title and its result. |
| `faults` | One row for each fault: the round that found it, its fault reports, its rank, its state, and its issue or its pull request. |

It also keeps the ids of the events that it took, so a resend gets
`409` after a restart too. If the file is lost, the record starts
again: the next picks have less variety, and a paper can get a second
check.

### The ranking

The check run makes one fault from the fault reports that show the same
wrong behaviour of the parser. It then ranks the faults:

1. Faults that change the meaning of the text come first: lost text,
   wrong numbers, text in the wrong order, and wrong cells of a table.
2. Faults of layout come next: headings, lists, spaces and breaks.
3. Inside each kind, a fault with more papers comes first.

The ranking holds the new faults and the faults that earlier rounds
kept. The top `GOVBASE_MOST_FAULTS_IN_PR` faults go to the fix run. The
other faults are kept for the ranking of the next round.

Before the fix run fixes a fault, it parses the papers of the fault
with the base of its branch. When the fault is gone, because an earlier
pull request fixed it, the fix run drops the fault with `drop_fault`,
and the next fault of the ranking takes its place.

When a person merges the pull request, its faults are fixed. When a
person closes it without a merge, each of its faults gets a GitHub
issue with the label `parser-fault`, so a person decides what to do.

## The Worker

The Worker reads `govbase` and R2, and sends events. It keeps no
record, and it never writes to `govbase` or to R2.

### The queue

The queue `govbase-improve` holds the messages of R2. The body of a
message has `action`, `bucket`, `object.key`, `object.size`,
`object.eTag` and `eventTime`. Only keys that start with `documents/`
and end with `.md` start work.

The consumer takes one batch at a time (`max_concurrency` 1), and the
messages of a batch one by one. The queue settings are `max_batch_size`
10, `max_retries` 100 and `retry_delay` 900.

| Case | What the Worker does |
| --- | --- |
| The paper of the message has no finished row in D1 yet | Try again after `IMPROVE_ROW_WAIT_IN_SECONDS`, at most `IMPROVE_ROW_MOST_TRIES` times, then acknowledge. The parse step writes the file to R2 before it saves the row. A row is finished when its `ok_run_id` is its `run_id`, so a new parse of a paper counts under its new parse run. |
| No meeting links the paper at position 1 or more | Acknowledge, log. The meeting page itself, at position 0, is not a paper. |
| The parse run of the paper has no row in `runs` | Acknowledge, log. |
| A paper with fewer than `IMPROVE_LEAST_WORDS` words, or with no real paper or no parsed text in R2 | Acknowledge, log. |
| The local server took the event (`202` or `409`) | Acknowledge. |
| The local server is down, or gives another answer | Try again after `IMPROVE_RETRY_WAIT_IN_SECONDS`. The last try logs `Paper lost: <documentId>`. |
| A key that is not a parsed text, or a key in a sub-folder of `documents/` | Acknowledge. |

### The signed POST

The Worker sends each event as `POST <IMPROVE_EVENT_URL>/events`,
signed by the Standard Webhooks rules:

- `webhook-id`: the event id, a UUID made from a SHA-256 of the text
  `paper:`, the document id, `:` and the parse run. A resend of the same
  message has the same id, and the local server answers `409`. A new
  parse of the paper in a new parse run makes a new id.
- `webhook-timestamp`: the time in seconds since 1970.
- `webhook-signature`: `v1,` and the base64 HMAC-SHA256 of
  `<webhook-id>.<webhook-timestamp>.<body>`. The key is the bytes of
  the secret after `whsec_`, read as base64.

The body of the event:

```json
{
  "eventType": "improve.incorrect_parse",
  "documentId": "...",
  "runGroupId": "govbase-pipeline-dev-parse-ab12c",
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

`meetingDate` is an empty text when the meeting has no real date, of
the form `YYYY-MM-DD`.

`paperUrl` is the council's address of the paper. It is for a person
to read. No program of Govbase on the owner's computer may fetch it:
every request to a council goes through the deployed browser or relay.
The local server reads the real paper from R2.

The local server answers:

| Answer | Meaning | What the Worker does |
| --- | --- | --- |
| `202` | It took the event. The paper is in the pool, or it has a check and stays out. | Acknowledges. |
| `409` | It took this event id before. | Acknowledges. |
| `401` | The signature or the time is wrong. | Logs it and tries again after the wait, until the owner fixes the secret. |
| `400` | The body is not the body of the event. | Logs it and acknowledges. A retry cannot help. |
| `413` | The body is over 64 KiB. | Logs it and acknowledges. A retry cannot help. |
| Any other answer, or no answer in time | The tunnel or the computer is down. | Tries again after the wait. |

The local server checks in this order: size, signature, event id, body.

### The config of the Worker

Every number is a value in `vars` of `wrangler.jsonc`. No number is in
the code.

| Setting | Value | Meaning |
| --- | --- | --- |
| `IMPROVE_LEAST_WORDS` | `150` | A paper with fewer words is not sent. |
| `IMPROVE_SHORT_MOST_WORDS` | `1000` | The most words of a `short` paper. |
| `IMPROVE_MEDIUM_MOST_WORDS` | `5000` | The most words of a `medium` paper. More is `long`. |
| `IMPROVE_EARLY_LAST_PLACE` | `5` | The last position of an `early` paper. |
| `IMPROVE_RETRY_WAIT_IN_SECONDS` | `900` | The wait before a message is tried again. At most 43,200 (12 hours). |
| `IMPROVE_REQUEST_TIME_LIMIT_IN_SECONDS` | `10` | The most time for one request to the local server. |
| `IMPROVE_MOST_TRIES` | `100` | The tries of a message, the same as `max_retries` of the queue. |
| `IMPROVE_ROW_WAIT_IN_SECONDS` | `300` | The wait when the paper of a message has no finished row in D1 yet. |
| `IMPROVE_ROW_MOST_TRIES` | `6` | The tries for that row. Then the message is acknowledged, because the parse of the paper failed. |
| `IMPROVE_TITLE_MOST_CHARACTERS` | `1000` | The Worker cuts a paper title and a meeting title to this length. |
| `IMPROVE_EVENT_URL` | the tunnel address | Where the events go. |

The secret `IMPROVE_EVENT_SECRET` signs the events. The same value is
`GOVBASE_EVENT_SECRET` of the local server.

The two word limits of the sizes are first guesses. Set them from real
papers after the first weeks.

## The local server

`apps/mcp-internal` has two parts:

- **The listener** is a program that runs all the time. It takes the
  events on `GOVBASE_EVENT_PORT`, keeps the pool and the record, makes
  the rounds, starts the runs, and watches the pull request of a round.
- **The tool server** is an MCP server on stdio, at protocol revision
  `2026-07-28`. Each headless run starts its own copy, from the MCP
  config that the listener gives it.

### One round at a time

The listener runs one headless run at a time: the check run of a round,
and then its fix run. A round ends when one of these is true:

- Its ranking holds no fault, so no fix run starts.
- Its fix run opened no pull request.
- Its pull request is merged or closed. The listener asks GitHub for
  the state of the pull request every
  `GOVBASE_PULL_REQUEST_WAIT_IN_MINUTES`.

### Stops and tries

A run can stop before its work is done: at a usage limit of the plan,
at its turn limit, or at its time limit. The listener stops a run that
is older than its time limit: first with SIGINT, so the turn ends, then
with SIGTERM.

- **A check run** saves the result of each paper at once, so a stop
  loses no result. The listener starts the check run again after
  `GOVBASE_RUN_RETRY_WAIT_IN_MINUTES`, and `read_round` gives only the
  papers with no result. After `GOVBASE_RUN_MOST_TRIES` tries, a paper
  with no result counts as not checked, and the check run ranks the
  results that it has.
- **A fix run** that stops before it opened its pull request or its
  issues starts again after the same wait, with a new try folder. After
  `GOVBASE_RUN_MOST_TRIES` tries, each fault that went to the fix run
  gets a GitHub issue with the label `parser-fault`.

### The check run

The listener starts the check run in the work folder, with this
command:

```sh
claude -p "/improve-check" \
  --model "$GOVBASE_CHECK_MODEL" --effort "$GOVBASE_CHECK_EFFORT" \
  --agents <work folder>/agents.json \
  --output-format json \
  --permission-mode dontAsk --permission-prompts none \
  --strict-mcp-config --mcp-config <the MCP config of the tool server> \
  --allowedTools <the allowed tools of the check run> \
  --max-turns "$GOVBASE_CHECK_RUN_MOST_TURNS"
```

- **The subagent.** `agents.json` defines the subagent `paper-checker`:
  the model `GOVBASE_CHECK_MODEL`, the effort `GOVBASE_CHECK_EFFORT`,
  the tools `read_paper`, `save_paper_result` and `Read`, and the
  instructions of a check: how to compare a parsed text with its real
  paper, what counts as a fault, and how to report it. The listener
  writes the file before each run.
- **The groups.** The check run gives each subagent
  `GOVBASE_PAPERS_A_CHECKER` papers, and runs at most
  `GOVBASE_CHECKERS_AT_ONCE` subagents at once. `read_round` gives both
  numbers.
- **The context.** A subagent gives back only a short answer, and its
  results are saved by the tool. So the papers never fill the context
  of the check run.

### The fix run

The listener starts the fix run in the work folder, with this command:

```sh
claude -p "/improve-fix" \
  --model "$GOVBASE_FIX_MODEL" --effort "$GOVBASE_FIX_EFFORT" \
  --output-format json \
  --permission-mode dontAsk --permission-prompts none \
  --strict-mcp-config --mcp-config <the MCP config of the tool server> \
  --allowedTools <the allowed tools of the fix run> \
  --max-turns "$GOVBASE_FIX_RUN_MOST_TURNS"
```

### What every run has

- **No prompts.** `dontAsk` denies each tool call that is not allowed,
  and `--permission-prompts none` tells the model that nobody can
  approve it. The run goes on and does not wait for a person.
- **The allowed tools.** The check run may use `read_round`,
  `read_paper`, `save_paper_result`, `save_ranking`, the tool that
  starts a subagent, and reads in the work folder. The fix run may use
  `read_faults`, `fetch_control_papers`, `drop_fault`,
  `save_fault_issue` and `open_fix_pr`, edits in the try folder,
  `make check`, the gate, and the git commands of the branch
  `fix/round-<n>`. No list holds `gh`, so a run cannot change a label or
  merge a pull request. The lists are on the command line, because
  `claude -p` does not use the allow rules of `.claude/settings.json` in
  a folder that was never trusted.
- **The tool server only.** `--strict-mcp-config` keeps out an
  `.mcp.json` of the folder. `claude -p` connects such servers with no
  question.
- **The skills.** Claude Code does not support the skills of an MCP
  server in `claude -p`. So the skills are files in the work folder,
  `.claude/skills/improve-check/SKILL.md` and
  `.claude/skills/improve-fix/SKILL.md`, and the prompt is the name of
  the skill. The listener copies them from the app before each run.
- **The result.** The listener reads the JSON of the run: `is_error`,
  `subtype`, `num_turns`, `total_cost_usd` and `session_id`. It logs
  them with the round number. A run with `is_error` true, or with a
  `subtype` that is not `success`, gets an error line. A run can fail
  inside with exit code 0, so the listener reads the JSON and not only
  the exit code.

### Tools

| Tool | What it does |
| --- | --- |
| `read_round` | Gives the papers of the round that have no result, with their facts, the faults that earlier rounds kept, and the two group numbers. |
| `read_paper` | Copies the parsed text, the scan words (when they exist) and the real paper of one document from R2 to the round folder, and gives their paths and facts. |
| `save_paper_result` | Saves the result of one paper: clean, unreadable, or its fault reports. |
| `save_ranking` | Saves the faults of the round, the fault reports of each fault, and their ranks. |
| `read_faults` | Gives the top faults of the round, copies their papers from R2 to the fix folder, and makes the try folder. |
| `fetch_control_papers` | Copies the random papers of the benchmark list from R2 to the control folder of the gate, so the run needs no R2 key. It stops after a time limit, and the run calls it again until no paper is left. |
| `drop_fault` | Marks a fault as gone, when the base of the branch has no such fault now. |
| `save_fault_issue` | Makes a GitHub issue in `parser-sdk` with the label `parser-fault`, with the fault reports of a fault and the rules of the gate that failed. |
| `open_fix_pr` | Opens the pull request when the gate passed. Its description holds, for each fault, the rank, the fault reports with the council and the title of each paper, and the fix. |

### Skills

| Skill | Tells the run |
| --- | --- |
| `improve-check` | How to share the papers among the subagents, how to make faults from the fault reports, and how to rank them. |
| `improve-fix` | How to fix each fault in its own commit in a worktree of `parser-sdk`, how to test the fix with the gate, how to remove a fault that fails, and how to end the work. |

### Settings

The listener and the tool server read their settings from the
environment. The secrets live in an env file outside git. The numbers
of the runs are first guesses.

| Setting | Value | Meaning |
| --- | --- | --- |
| `GOVBASE_EVENT_SECRET` | a secret | The event secret, `whsec_` and base64. |
| `GOVBASE_EVENT_PORT` | `8788` | The port of the listener on `127.0.0.1`. |
| `GOVBASE_RUN_QUIET_IN_MINUTES` | `30` | When a parse run counts as ended. |
| `GOVBASE_MOST_FAULTS_IN_PR` | `10` | The most faults of one pull request. |
| `GOVBASE_CHECK_MODEL` | `sonnet` | The model of the check run and of its subagents. |
| `GOVBASE_CHECK_EFFORT` | `low` | The effort of the check run and of its subagents. |
| `GOVBASE_FIX_MODEL` | `opus` | The model of the fix run. |
| `GOVBASE_FIX_EFFORT` | `medium` | The effort of the fix run. |
| `GOVBASE_PAPERS_A_CHECKER` | `5` | The papers of one subagent. |
| `GOVBASE_CHECKERS_AT_ONCE` | `4` | The most subagents at once. |
| `GOVBASE_CHECK_RUN_MOST_TURNS` | `300` | The most turns of a check run, `--max-turns`. |
| `GOVBASE_FIX_RUN_MOST_TURNS` | `200` | The most turns of a fix run. |
| `GOVBASE_CHECK_RUN_TIME_LIMIT_IN_MINUTES` | `360` | When the listener stops a check run. |
| `GOVBASE_FIX_RUN_TIME_LIMIT_IN_MINUTES` | `240` | When the listener stops a fix run. |
| `GOVBASE_RUN_RETRY_WAIT_IN_MINUTES` | `60` | The wait before a stopped run starts again. |
| `GOVBASE_RUN_MOST_TRIES` | `5` | The most tries of a run. |
| `GOVBASE_PULL_REQUEST_WAIT_IN_MINUTES` | `15` | The wait between two looks at the state of the pull request. |
| `GOVBASE_WORK_FOLDER` | a folder on the volume | Where the runs start, and where the round folders are. |
| `GOVBASE_DATABASE_FILE` | a file on the volume | The SQLite file of the record. |
| `GOVBASE_R2_ENDPOINT`, `GOVBASE_R2_BUCKET`, `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | secrets | Read access to the R2 bucket `govbase`. |
| `GOVBASE_GITHUB_TOKEN`, `GOVBASE_GITHUB_REPOSITORY`, `GOVBASE_FAULT_LABEL` | a secret, `govbasedev/parser-sdk`, `parser-fault` | Pull requests and issues in `parser-sdk`. |
| `GOVBASE_PARSER_SDK_FOLDER` | a folder | The checkout of `parser-sdk` where a fix starts. The work folder must be outside it. |
| `GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS` | `120` | The most time of one call of `fetch_control_papers`. |
| `GOVBASE_LOG_FILE` | a file | The log file. The tool server never writes a log to stdout, which is the protocol channel. |
| `CLAUDE_CODE_OAUTH_TOKEN` | a secret | The token of the owner's Claude subscription, from `claude setup-token`. |

`sonnet` and `opus` are aliases: Claude Code takes the newest model of
each kind. The Docker image fixes the version of Claude Code, so the
models change only when the owner changes that version.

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
- For a fix: a checkout of `parser-sdk`, git access that can push the
  branch `fix/round-<n>`, and Docker for the gate.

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
| `parser-sdk` | The gate reads a round folder of the local server, not a run of the improve step, and checks the rule of each fault on its own papers. See **The gate on a local fix**. |
| `parser-sdk` | The tools that counted the issues and pull requests of the old loop (the run record, the scoreboard, the seeded measure, the truth labels) count the new pull requests, issues and branches, or go when they cannot. The Linear review labels go: nobody makes them now. |
| `pipeline` | The paper sample (`store:read-paper-sample`) takes its limits and its gate values from the config part `parserBenchmark`, and writes them into `benchmark.json`. |
| `pipeline-workers` | The Worker reads the queue, finds the facts of each paper, and sends each paper to the local server. |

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

- **The round folder**, `<work folder>/round-<n>/`. It holds the papers
  that `read_paper` copied for the check run, the fix folder and the
  try folders.
- **The fix folder**, `round-<n>/fix/`. The tool `read_faults` writes
  it: `faults.json` with the top faults, their fault reports and their
  papers; the real paper of each document of those faults as
  `raw/<documentId>.body` and `raw/<documentId>.json`; and the parsed
  text as `parsed/<documentId>.md`. The gate adds `control/` and
  `gate/`. The run writes nothing here.
- **The try folder**, `round-<n>/try-<t>/`. It holds the run's
  folders: `worktree/` (the fix, on the branch `fix/round-<n>`),
  `proposal/`, `data/` (`benchmark.json`), `base/` (a clean checkout
  of the base) and `out/` (the output of the gate, with `gate.json`).
  `open_fix_pr` takes a passed `gate.json` only from inside the work
  folder.
- **The proposal folder**, `try-<t>/proposal/`. The run writes
  `patch.diff` and `proposal.json`: a `title`, and a list `faults`.
  Each item of the list has `faultId`, `checkId`, `cause`, `rule` and
  `commit`. `checkId` is one of the fault checks of the parser SDK, or
  null for a fault that no check finds. When a fault report names a
  check, the proposal names the same check for its fault.
- **The values.** The gate reads its values from `benchmark.json` on
  the data branch `improve-data`. The pipeline writes them there from
  `parserBenchmark`: `leastFaultDrop`, `leastFaultDocuments`,
  `mostCorpusFileBytes`, `mostSlowerShare`, `mostWordEdits`,
  `replayWaitInSeconds` and the seven limits.
- **The sets.** The work set of a fault is the papers of its fault
  reports. The control set is the random papers of the benchmark list,
  apart from the papers of the faults of the round. The tool
  `fetch_control_papers` copies their real papers from R2 to
  `fix/control/` once, and the gate runs with no R2 key.
- **The rules of the whole fix.** The fix must pass `make check`, touch
  only allowed paths, keep the word edits and the time of the control
  set under their limits, and keep the corpus under its size. The
  control set is the check for regressions.
- **The rule of each fault.** When `checkId` names a check, the faults
  of that check must drop on the work set of the fault. When `checkId`
  is null, or the SDK finds no fault of the named check in the work set
  before the fix, the parsed text of every paper of the work set must
  change. `gate.json` gives the result of the whole fix, and of each
  fault with the rule that ran.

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

- Build this design: the Worker in `pipeline-workers`, the listener,
  the tool server, the skills, the subagent and the Docker image in
  `mcp-internal`, and the gate of a round in `parser-sdk`. Then change
  the run book to this design.
- Prove that a subagent of `--agents` runs at its own model and effort.
- Prove several subagents at once on one subscription. The Claude Code
  docs give no limit for runs at once. The runs share the usage limits
  of the plan.
- Prove that a run starts its skill from the prompt `/improve-check`.
- Set the first guesses of the local server from the first rounds: the
  quiet time, the papers of one subagent, the subagents at once, the
  turn limits and the time limits.
- Set the rule of the meeting name from real meeting titles.
- Decide how a container runs the Docker gate of a fix. The Docker
  socket of the host would give a run control of the host.
- Limit the outbound network of the container to the hosts that Claude
  Code, R2 and GitHub need.
- Protect the branch `main` of `parser-sdk`, so the git access of the
  local server cannot push to it.
- Make a new token with `claude setup-token` before the old one ends,
  after one year. The docs do not say what a run does with a token that
  ended.
- Set the two word limits of the sizes from real papers.
- A scanned paper can reach a check before its OCR run. The check then
  compares without the scan words.
- A dead letter queue for messages that fail too many times. When the
  local server is down for more than about 25 hours, a message waits
  100 tries and is lost with `Paper lost`.
- Decide the bar of the gate for a small fault. When the papers of a
  fault have fewer faults of its check than `leastFaultDrop`, the fix
  must remove all of them, while a large fault passes with a drop of
  `leastFaultDrop`.
- Run the Docker gate once by hand. Docker cannot run where it was
  built, so only its parts have tests.
- The Docker gate mounts the git folder of the owner's `parser-sdk`
  checkout, read-only. Keep any token out of its `.git/config`.
- Check the R2 keys and the GitHub token of the local server once at
  start. Today a wrong key in the right form ends each paper as "not
  checked", and only the log says why.
- A short outage of R2 or GitHub ends a paper as "not checked", or a
  fault as an issue. Decide if the run should wait and try again first.
- Keep the papers of the benchmark list out of the pool. The local
  server can read `benchmark.json` from the data branch `improve-data`,
  so a check never reports a paper that also measures the fixes.
