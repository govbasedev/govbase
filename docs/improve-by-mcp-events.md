# Improve by events

This is the design of the improve loop of Govbase. Headless runs of
Claude Code check the papers that the parse step makes, rank the
faults, and fix the worst faults in one pull request. They use the
owner's Claude subscription, and nobody watches them. The owner agreed
this design from 2026-12-16 to 2026-12-18.

## Words

- **Paper:** a document that a council meeting links. Its **parsed
  text** is `documents/<documentId>.md` and its **real paper** is
  `files/<documentId>`, in the R2 bucket `govbase`.
- **Parse run:** one execution of the parse step, a `group_id` of the
  table `runs` in `govbase`.
- **Event:** the signed POST `improve.due_check` from the Worker
  (`apps/pipeline-workers`) to the local server. It brings one paper.
- **Local server:** `apps/improve-parser-sdk-agent`. A listener keeps the pool of
  papers and starts the runs. Each run starts an MCP server of tools.
- **Round:** one paper of each council of one or more parse runs, their
  checks in a **check run**, and one **fix run**. Both are headless runs
  (`claude -p`). A **subagent** is a helper run that a run starts.
- **Fault:** one wrong behaviour of the parser. A **fault report** is
  what one check found wrong in one parsed text.

## The path

1. The parse step writes the parsed text to R2, and R2 puts a message
   on the queue `govbase-improve`.
2. The Worker finds the facts of the paper and sends the event through
   a Cloudflare Tunnel. The local server adds the paper to the pool.
3. When a parse run is quiet and no round is open, the local server
   makes a round.
4. The check run (Sonnet, effort low) gives the papers to subagents
   (the same model), a few papers each. A subagent reads each paper
   with `read_paper`, compares the two texts, and saves the result with
   `save_paper_result`: clean, unreadable, or fault reports. When R2
   cannot be read, the server failed, not the paper: the tools save no
   `unreadable` result, the run stops, and the server starts the check
   again later.
5. The check run makes the faults, ranks them, and saves the ranking
   with `save_ranking`.
6. When the ranking holds a fault, the fix run (Opus, effort medium)
   takes the top `GOVBASE_MOST_FAULTS_IN_PR` faults with `read_faults`.
   It fixes them in a worktree of `parser-sdk` on the branch
   `fix/round-<n>`, one commit for each fault.
7. It removes the commit of each fault that fails the gate, and runs
   the gate again. A fault that it cannot fix gets a `parser-fault`
   issue from `save_fault_issue`. When the gate passes with no
   regression, it pushes the branch, and `open_fix_pr` opens one pull
   request with the fault reports and the fix of each fault.
8. A person merges or closes the pull request, and a new round can start.

## Which papers are checked

A round checks one paper of each council that had a paper in its parse
runs, so its size changes. A paper gets one check at most.

- **The pool.** The local server adds the paper of each event under its
  parse run. It leaves out a paper that has a check. A newer event of a
  paper takes the place of the older one.
- **Quiet.** No message says that a parse run ended. So a parse run is
  quiet when no paper of it came for `GOVBASE_RUN_QUIET_IN_MINUTES`. A
  late paper starts the quiet time again, and goes into a later round.
- **The start.** A round starts when no round is open and a parse run of
  the pool is quiet. It takes every quiet parse run, so the runs that
  end while a pull request is open go into one round.
- **The pick.** For each council, the score of a paper is the number of
  the council's past checks with the same file form, plus those with
  the same size, the same place and the same meeting name. The lowest
  score wins. On a tie, a title that the council's past checks do not
  have wins, then the latest event. Then the other papers of those
  runs leave the pool.

| Fact | Kinds | Source |
| --- | --- | --- |
| File form | `pdf`, `scanned-pdf`, `word`, `html`, `other` | The content type of `files/<documentId>`. `scanned-pdf` when `documents.scan_page_count` is above 0. |
| Size | `short`, `medium`, `long` | The word count of the parsed text. |
| Place | `first`, `early`, `later` | `links.position`: 1, 2 to 5, 6 and more. |
| Meeting name | free text | The meeting title in lower case, without digits, month names and punctuation. |

The Worker finds the first three facts, and the local server finds the
meeting name. The meeting of a paper is its link (`links.document_id`)
with a real date, then with the newest date.

### The ranking

The check run makes one fault from the fault reports that show the same
wrong behaviour. Faults that change the meaning (lost text, wrong
numbers, wrong order, wrong table cells) rank above faults of layout
(headings, lists, spaces, breaks). Inside each kind, a fault with more
papers ranks higher. The ranking also holds the faults that earlier
rounds kept. The top `GOVBASE_MOST_FAULTS_IN_PR` go to the fix run, and
the others are kept. The fix run first parses the papers of each fault
with the base of its branch. It drops a fault that is gone with
`drop_fault`, and the next fault takes its place. When a person merges
the pull request, its faults are fixed. When a person closes it without
a merge, each of its faults gets a `parser-fault` issue.

**The record.** The local server keeps a SQLite file,
`GOVBASE_DATABASE_FILE`, with the tables `pool_papers`, `rounds`,
`checks` (one row for each picked paper) and `faults`, and the ids of
the events that it took. When the file is lost, the record starts again.

## The Worker

The Worker reads `govbase` and R2, and sends events. It writes nothing.
The queue holds the R2 messages (`action`, `bucket`, `object.key`,
`object.size`, `object.eTag`, `eventTime`). Only a key
`documents/<documentId>.md` starts work. The consumer takes at most 20
batches at the same time, and the messages of one batch one by one:
`max_concurrency` 20, `max_batch_size` 10, `max_retries` 100,
`retry_delay` 900.

| Case | What the Worker does |
| --- | --- |
| The `documents` row is not finished: its `ok_run_id` is not its `run_id` | Try again after `IMPROVE_ROW_WAIT_IN_SECONDS`, at most `IMPROVE_ROW_MOST_TRIES` times. Then acknowledge. |
| No meeting links the paper at position 1 or more, the parse run has no `runs` row, the paper has fewer than `IMPROVE_LEAST_WORDS` words, or a file is missing in R2 | Acknowledge and log. |
| The local server answers `202`, `409`, `400` or `413` | Acknowledge. Log a `400` or `413`. |
| `401`, another answer, or no answer | Try again after `IMPROVE_RETRY_WAIT_IN_SECONDS`. The last try logs `Paper lost: <documentId>`. |
| A key that is not a parsed text | Acknowledge. |

### The signed POST

`POST <IMPROVE_EVENT_URL>/events`, by the Standard Webhooks rules:

- `webhook-id`: a UUID from a SHA-256 of
  `paper:<documentId>:<runGroupId>`. A resend gets `409`.
- `webhook-timestamp`: the seconds since 1970.
- `webhook-signature`: `v1,` and the base64 HMAC-SHA256 of
  `<webhook-id>.<webhook-timestamp>.<body>`, with the base64 bytes
  after `whsec_` as the key.

The JSON body has `eventType` (`improve.due_check`), `documentId`,
`runGroupId`, `sourceId`, `sourceSlug`, `paperTitle`, `paperUrl`,
`meetingTitle`, `meetingDate` (`YYYY-MM-DD`, or empty), `fileType`,
`sizeType`, `placeType` and `wordCount` (a number). `paperUrl` is for a
person to read: no program on the owner's computer may fetch it. The
local server checks the size (over 64 KiB gives `413`), the
signature and the time (`401`), the event id (`409`) and the body
(`400`). `202` means that the paper is in the pool, or that it has a
check and stays out.

### The config of the Worker

The numbers are `vars` in `wrangler.jsonc`. The secret
`IMPROVE_EVENT_SECRET` signs the events, with the value of
`GOVBASE_EVENT_SECRET`.

| Setting | Value | Meaning |
| --- | --- | --- |
| `IMPROVE_LEAST_WORDS` | `150` | Fewer words: not sent. |
| `IMPROVE_SHORT_MOST_WORDS` | `1000` | The most words of `short`. |
| `IMPROVE_MEDIUM_MOST_WORDS` | `5000` | The most words of `medium`. |
| `IMPROVE_EARLY_LAST_PLACE` | `5` | The last position of `early`. |
| `IMPROVE_RETRY_WAIT_IN_SECONDS` | `900` | The wait before a retry. At most 43,200. |
| `IMPROVE_REQUEST_TIME_LIMIT_IN_SECONDS` | `10` | The time limit of a request. |
| `IMPROVE_MOST_TRIES` | `100` | The same as `max_retries`. |
| `IMPROVE_ROW_WAIT_IN_SECONDS` | `300` | The wait for a finished row. |
| `IMPROVE_ROW_MOST_TRIES` | `6` | The tries for that row. |
| `IMPROVE_TITLE_MOST_CHARACTERS` | `1000` | The cut of the paper and meeting titles. |
| `IMPROVE_EVENT_URL` | the tunnel address | Where the events go. |

## The local server

The listener runs all the time in a Docker container on a VPS. A push
to `main` of `improve-parser-sdk-agent` deploys it over SSH, with no registry. Its
work folder and its database are on a volume, which stays when the
container stops.
It takes the events on `GOVBASE_EVENT_PORT`, keeps the pool and the
record, makes the rounds, and starts the runs one at a time. It asks
GitHub for the state of the pull request every
`GOVBASE_PULL_REQUEST_WAIT_IN_MINUTES`. A round ends when its ranking
has no fault, when its fix run opens no pull request, or when its pull
request is merged or closed.

The listener sends metrics to Grafana Cloud every
`GOVBASE_METRICS_EXPORT_INTERVAL_IN_SECONDS`: the events by result, the
time to answer an event, the runs by kind and result, and counts of
the pool, the rounds and the faults that it reads from the record. A
metric holds no id and no text of a paper. The README of
`improve-parser-sdk-agent` lists each metric and each alert rule.

### The runs

```sh
claude -p "/improve-check" \
  --model "$GOVBASE_CHECK_MODEL" --effort "$GOVBASE_CHECK_EFFORT" \
  --agents <work folder>/agents.json \
  --output-format json \
  --permission-mode dontAsk --permission-prompts none \
  --strict-mcp-config --mcp-config <the MCP config of the tool server> \
  --allowedTools <the allowed tools of the run> \
  --max-turns "$GOVBASE_CHECK_RUN_MOST_TURNS"
```

The fix run uses `/improve-fix`, `GOVBASE_FIX_MODEL`,
`GOVBASE_FIX_EFFORT` and `GOVBASE_FIX_RUN_MOST_TURNS`, with no
`--agents`. Each run starts its own tool server, on stdio at protocol
revision `2026-07-28`.

- **The subagent** `paper-checker` in `agents.json` has the model and
  effort of the check run, the tools `read_paper`, `save_paper_result`
  and `Read`, and the instructions of a check. Each gets
  `GOVBASE_PAPERS_A_CHECKER` papers, at most `GOVBASE_CHECKERS_AT_ONCE`
  at once. Its short answers keep the papers out of the check run.
- **Permissions.** `dontAsk` and `--permission-prompts none` deny each
  call that is not allowed, and nobody is asked. The check run may use
  its four tools, subagents and reads in the work folder. The fix run
  may use its five tools, edits in the try folder, `make check`, the
  gate, and git on `fix/round-<n>`. No list holds `gh`.
  `--strict-mcp-config` keeps out an `.mcp.json` of the folder.
- **The skills** are `.claude/skills/<skill>/SKILL.md` in the work
  folder, because `claude -p` does not support MCP skills. The listener
  copies them and `agents.json` from the app before each run.
- **The result.** A run can fail with exit code 0, so the listener logs
  `is_error`, `subtype`, `num_turns`, `total_cost_usd` and
  `session_id` from its JSON, and an error when `subtype` is not
  `success`.
- **Stops.** A run can stop at a usage, turn or time limit. Past its
  time limit, the listener sends SIGINT, then SIGTERM. It starts a
  stopped run again after `GOVBASE_RUN_RETRY_WAIT_IN_MINUTES`, at most
  `GOVBASE_RUN_MOST_TRIES` times. A check run goes on with the papers
  that have no result; after the last try, they are not checked. A fix
  run starts in a new try folder; after the last try, its faults get
  `parser-fault` issues.

### Tools and skills

| Tool | What it does |
| --- | --- |
| `read_round` | Gives the papers with no result, their facts, the kept faults and the two group numbers. |
| `read_paper` | Copies the parsed text, the scan words and the real paper of one document from R2 to the round folder. |
| `save_paper_result` | Saves the result of one paper. |
| `save_ranking` | Saves the faults, their fault reports and their ranks. |
| `read_faults` | Gives the top faults, copies their papers to the fix folder, and makes the try folder. |
| `fetch_control_papers` | Copies the control papers of the gate from R2 in a time limit. The run calls it until no paper is left. |
| `drop_fault` | Marks a fault as gone. |
| `save_fault_issue` | Makes a `parser-fault` issue with the fault reports and the failed rules. |
| `open_fix_pr` | Opens the pull request after a passed gate, with the rank, the fault reports and the fix of each fault. |
| Skill `improve-check` | Says how to share the papers, make the faults and rank them. |
| Skill `improve-fix` | Says how to fix each fault in its own commit, use the gate, remove a fault that fails, and end the work. |

### Settings

The settings come from the environment, and the secrets from an env
file outside git. The numbers of the runs are first guesses. `sonnet`
and `opus` are aliases for the newest models, fixed by the Claude Code
version of the Docker image.

| Setting | Value | Meaning |
| --- | --- | --- |
| `GOVBASE_EVENT_SECRET` | a secret | `whsec_` and base64. |
| `GOVBASE_EVENT_PORT` | `8788` | The port on `127.0.0.1`. |
| `GOVBASE_RUN_QUIET_IN_MINUTES` | `30` | When a parse run counts as ended. |
| `GOVBASE_MOST_FAULTS_IN_PR` | `10` | The most faults of a pull request. |
| `GOVBASE_CHECK_MODEL`, `GOVBASE_CHECK_EFFORT` | `sonnet`, `low` | The check run and its subagents. |
| `GOVBASE_FIX_MODEL`, `GOVBASE_FIX_EFFORT` | `opus`, `medium` | The fix run. |
| `GOVBASE_PAPERS_A_CHECKER` | `5` | The papers of one subagent. |
| `GOVBASE_CHECKERS_AT_ONCE` | `4` | The most subagents at once. |
| `GOVBASE_CHECK_RUN_MOST_TURNS`, `GOVBASE_FIX_RUN_MOST_TURNS` | `300`, `200` | `--max-turns`. |
| `GOVBASE_CHECK_RUN_TIME_LIMIT_IN_MINUTES`, `GOVBASE_FIX_RUN_TIME_LIMIT_IN_MINUTES` | `360`, `240` | When the listener stops a run. |
| `GOVBASE_RUN_RETRY_WAIT_IN_MINUTES` | `60` | The wait before a stopped run starts again. |
| `GOVBASE_RUN_MOST_TRIES` | `5` | The most tries of a run. |
| `GOVBASE_PULL_REQUEST_WAIT_IN_MINUTES` | `15` | The wait between two looks at the pull request. |
| `GOVBASE_WORK_FOLDER`, `GOVBASE_DATABASE_FILE` | on the volume | The round folders, and the record. |
| `GOVBASE_R2_ENDPOINT`, `GOVBASE_R2_BUCKET`, `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | secrets | Read access to the bucket `govbase`. |
| `GOVBASE_GITHUB_TOKEN`, `GOVBASE_GITHUB_REPOSITORY`, `GOVBASE_FAULT_LABEL` | a secret, `govbasedev/parser-sdk`, `parser-fault` | Pull requests and issues. |
| `GOVBASE_PARSER_SDK_FOLDER` | a folder | The checkout where a fix starts, outside the work folder. |
| `GOVBASE_DEPLOY_KEY_FILE` | a file | The deploy key of `parser-sdk`, which can push `fix/round-<n>`. |
| `GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS` | `120` | The time limit of `fetch_control_papers`. |
| `GOVBASE_LOG_FILE` | a file | The log. Never stdout, which is the protocol channel. |
| `CLAUDE_CODE_OAUTH_TOKEN` | a secret | From `claude setup-token`. |

### What a run needs

- Two container users. `bun` runs the listener and the tool server,
  and reads the secrets. `improve-run` runs `claude -p` and all code
  that it starts, and cannot read the secrets. Claude Code is at a
  fixed version with `DISABLE_AUTOUPDATER=1`.
- `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token` (Pro, Max or
  Ultra, for one year), and no `ANTHROPIC_API_KEY`,
  `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` or `--bare`. Each of
  them stops the run from using the subscription.
- For a fix: a checkout of `parser-sdk`, and the deploy key, which
  can push `fix/round-<n>`. The fix run fetches the newest `main`
  after the check run, and makes its worktree from it.

## The gate on a local fix

The gate tests a fix in the container of the local server, as the user
`improve-run`, so the code of a fix cannot read the keys of the server.
It can read what the run has: the Claude token and the deploy key. The `parser-sdk` README gives the commands, and
`docs/improve-parser-sdk-agent-vps-runbook.md` the deploy and check steps.

- **The folders.** `<work folder>/round-<n>/` holds the papers of the
  check run, `fix/` and `try-<t>/`. `read_faults` writes `fix/`:
  `faults.json`, `raw/<documentId>.body`, `raw/<documentId>.json` and
  `parsed/<documentId>.md`, and the gate adds `control/` and `gate/`.
  `try-<t>/` holds `worktree/`, `proposal/`, `data/`, `base/` and
  `out/gate.json`, which `open_fix_pr` must find passed.
- **The proposal.** `patch.diff` and `proposal.json`: a `title`, and a
  list `faults` of `faultId`, `checkId`, `cause`, `rule` and `commit`.
  `checkId` is the fault check of the parser SDK that a fault report
  names, or null.
- **The values** come from `benchmark.json` on the data branch
  `improve-data`, which the pipeline writes from `parserBenchmark`:
  `leastFaultDrop`, `leastFaultDocuments`, `mostCorpusFileBytes`,
  `mostSlowerShare`, `mostWordEdits`, `replayWaitInSeconds` and the
  seven limits.
- **The sets.** The work set of a fault is its papers. The control set
  is the random papers of the benchmark list, apart from the papers of
  the round's faults.
- **The rules.** The whole fix must pass `make check`, touch only
  allowed paths, keep the word edits and the time of the control set
  under their limits (the check for regressions), and keep the corpus
  under its size. For each fault: when `checkId` names a check, its
  faults must drop on the work set. When `checkId` is null, or the SDK
  finds none of them before the fix, every parsed text of the work set
  must change. `gate.json` gives the result of the fix and of each
  fault.

## Left to do

### The improve loop

- Build this design in `pipeline-workers`, `improve-parser-sdk-agent` and
  `parser-sdk` (the gate of a round, and the counts of pull requests),
  then change `docs/improve-parser-sdk-agent-vps-runbook.md`.
- Prove that a subagent runs at its own model and effort, that several
  subagents can run at once on one plan, and that `/improve-check`
  starts the skill.
- Set the first guesses, the meeting name rule and the word limits from
  the first rounds.
- Limit the network of `improve-run` to Claude Code, GitHub and the
  package registry. Protect `main` of `parser-sdk`.
- Renew the `claude setup-token` token each year.
- Add a dead letter queue: a message is lost when the local server is
  down for about 25 hours.
- Decide the bar of the gate for a fault with fewer faults of its check
  than `leastFaultDrop`.
- Check the R2 keys and the GitHub token at start, and decide if a run
  waits through a short outage.
- Keep the papers of `benchmark.json` out of the pool. A scanned paper
  can get its check before its OCR run.

### The content step

The content step moves to the same start. The Worker asks Jev about
each paper, with the content rules of the pipeline. A paper over a
fixed line of news value goes to the ChatGPT API, which writes the
article into one Linear issue. A person comments until they approve or
reject it, and the publish step puts it on the site. Open: one review
of the finished article only, the delete of the pipeline's content
step, the OpenAI model, writing samples of local news (check the terms
and the law, reuse no phrase, reach a source of D1 only through the
browser or relay), the site, and a skip of long range runs.
