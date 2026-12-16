# Improve step measures: build report

Date: 15 December 2026.

All ten measures are built, tested and reviewed. The gate values and
the workflow values of the improve loop are in the pipeline config.
No workflow has run yet, and no real service was called.

The spec of what is built is in
`docs/pipeline-improve-step-measures.md`. This file is the report of
the build: where the work is, what was checked, what the review found,
and what the owner does next.

## 1. Where the work is

| Place | State |
| --- | --- |
| `apps/parser-sdk`, `main` | One squash commit, `a29fc38`, of the 43 commits of the branch `improve/measures` and the fixes of a second review. |
| `apps/parser-sdk`, branch `improve-data` | New, with one empty commit. It will hold the data files. |
| `apps/pipeline`, `main` | One squash commit, `1e8d090`, of the 35 commits of the branch `improve/measures` and the fixes of a second review. |
| `docs/pipeline-improve-step-measures.md` | The spec of what is built. |
| `docs/pipeline-improve-run-book.md` | The owner's steps, and the fixes of the second review. |

## 2. What each measure is

| # | Measure | What is built |
| --- | --- | --- |
| 1 | Passage benchmark | `benchmark.yml` compares two versions of the code on a fixed list of papers. It writes a report on the pull request, or on the ledger issue for a release. `readPassages` in the SDK cuts text into passages, and the sizes come from the pipeline config. |
| 2 | Run ledger | One GitHub issue keeps a record of each improve run and each release. `improve-scoreboard.yml` writes the totals into the issue text. |
| 3 | Truth set | `store:read-review-labels` copies the Linear verdicts to a file. Ticks in the report add labels. Two guards of the benchmark use them. |
| 4 | Bad-patch test | The benchmark makes three known bad changes, and checks that it calls each one worse. |
| 5 | Search test | `improve-questions.yml` drafts questions. `improve:search` checks if search finds the right paper and passage. |
| 6 | Gold set | `improve-gold.yml` makes one issue with tick boxes for each of about 20 short papers. |
| 7 | Grafana fault rate | The Grafana panel exists. The scoreboard now shows the same rate, and keeps every run. |
| 8 | Release reach | `store:read-release-reach` prints the papers of each SDK version. The report has one line. |
| 9 | Model judge | `improve:judge` asks Jev about each heading change. A person still decides. |
| 10 | Seeded test | `improve-seeded.yml` puts a known fault back, and checks if the agent finds it. Built, never run. |

## 3. The values that moved to the pipeline config

The owner's rule is that the parser SDK holds no tuning value. A
tuning value is a number that a person changes to make the loop behave
in a different way. Two groups of such numbers were in the tools of
`parser-sdk`. Both are in the pipeline config now.

### 3.1 The gate values

The gate is the set of rules in `parser-sdk` that a proposal of the
agent must pass before a person sees it. Five numbers make its rules
more or less strict. They are the gate values.

**What changed.** The gate values are the part `improve.gate` of the
pipeline config. The improve step sends them to `parser-sdk` in the
start list, as `gate`. The tools of the gate read them from the list.
They hold no default for them, and have no command-line option for
them.

| Gate value | Value | Rule |
| --- | --- | --- |
| `leastFaultDrop` | 10 | 7 |
| `leastFaultDocuments` | 3 | 7 |
| `mostSlowerShare` | 0.2 | 10 |
| `mostWordEdits` | 5,000 | 4 |
| `mostCorpusFileBytes` | 1,000,000 | 2 |

The values are the same as before, so no result changes.

**Where the code is.**

- `pipeline`: the schema and both committed config files hold the
  part. `buildImproveStep.ts` puts it in the list.
- `parser-sdk`: `tools/improve/gateValues.mjs` checks the five values.
  `readFetchPlan.mjs` refuses a list with a missing or wrong value,
  before a file is fetched. `runGate.mjs`, `measureProposal.mjs`,
  `checkPatchPaths.mjs`, `tryProposal.mjs` and `buildBundle.mjs` read
  the values from the list, and stop when one is missing.
- A gate with no values writes no result. It stops with an error. A
  written result would count in the scoreboard as a proposal that
  failed.

**What stops working.**

1. `parser-sdk` refuses a start list with no gate values. So the
   pipeline is pushed first, as before.
2. A local config file that lists the `improve` part needs the five
   `gate` lines. A part in the local file replaces the whole part.
   Without the lines, every step stops at startup, and the message
   names `improve.gate`. The agent cannot read this file, so the owner
   checks it.
3. A proposal issue of a run before this change cannot be implemented.
   Its saved list has no gate values. The comment on the issue says
   only that the workflow stopped before a result. No local run exists
   on this computer. The agent cannot see GitHub.
4. A seed case that was made before this change is refused. No seed
   case exists yet.
5. Five command-line options are gone: `--least-fault-drop`,
   `--least-fault-documents`, `--most-slower-share`,
   `--most-word-edits` and `--most-corpus-file-bytes`. The command
   `improve:guard` needs the list file as its third argument.

### 3.2 The workflow values

Five more numbers were in the tools of `parser-sdk`. They are not
values of a gate rule. They steer the other work of the workflow, so
they are named the workflow values.

**What changed.** The workflow values are the part `improve.workflow`
of the pipeline config. The improve step sends them to `parser-sdk` in
the start list, as `workflow`. The tools read them from the list. They
hold no default for them, and have no command-line option for them.

| Workflow value | Value | Use |
| --- | --- | --- |
| `mostOpenProposals` | 3 | When this many proposals are open, a run stops before the agent starts. |
| `mostRunProposals` | 3 | The most proposals that the agent makes in one run. |
| `holdoutShare` | 0.3 | The share of the target papers that the agent never sees. |
| `mostTableShare` | 0.5 | A too-long section with a larger share of table lines is marked as a table. |
| `replayWaitInSeconds` | 900 | A paper with no result in this many seconds counts as failed. |

The benchmark replays papers too, and it gets no start list. So its
part of the config has a wait of its own:
`parserBenchmark.replayWaitInSeconds`, 900. The pipeline tool
`store:read-paper-sample` writes it into the benchmark list.

The values are the same as before, so no result changes. The wait was
15 minutes, and 900 seconds is 15 minutes.

**Where the code is.**

- `pipeline`: the schema and both committed config files hold the part
  `improve.workflow` and the field `parserBenchmark.replayWaitInSeconds`.
  `buildImproveStep.ts` puts the part in the list.
  `tools/stores/readPaperSample.mjs` puts the wait in the benchmark
  list.
- `parser-sdk`: `tools/improve/workflowValues.mjs` checks the five
  values, and `tools/improve/replayWait.mjs` checks the wait.
  `readFetchPlan.mjs` refuses a list with a missing or wrong value,
  before a file is fetched. `buildBundle.mjs` reads the two shares from
  the list. `replayDocuments.mjs` reads the wait from its values file.
  `benchmarkList.mjs` refuses a benchmark list with no wait.
- `readProposalNumbers.mjs` is new. It prints the proposal numbers
  `1` to `mostRunProposals` for the gate loops.

**What stops working.**

1. `parser-sdk` refuses a start list with no workflow values. So the
   pipeline is pushed first, as before.
2. `parser-sdk` refuses a benchmark list with no wait. No benchmark
   list is saved yet, as far as the agent can see. A list that was
   saved before this change must be made again with
   `store:read-paper-sample`.
3. A local config file that lists the `improve` part needs the five
   `workflow` lines. One that lists the `parserBenchmark` part needs
   the line `replayWaitInSeconds`. Without the lines, every step stops
   at startup. The agent cannot read this file, so the owner checks
   it.
4. A proposal issue or a seed case of a run before this change cannot
   be used. Its saved list has no workflow values.
5. Five command-line options are gone: `--wait-minutes`,
   `--holdout-share`, `--most-table-share`, `--most-open-proposals` and
   `--most-run-proposals`.

## 4. Checks on the final code

- **`parser-sdk`:** 707 tests pass on `main`, coverage 100%. Format,
  lint, types and docs check pass.
- **`pipeline`:** 729 tests pass on `main`, coverage 100%. Format,
  lint, Effect lint, types and docs check pass.
- **Each commit of the gate values and of the workflow values:** the
  tests of the changed folders, lint, format and types pass on each
  commit alone.
- **Both apps together:** a list made from each committed pipeline
  config passes the list check of the SDK, with its gate values and
  its workflow values. A list with one value left out is refused, for
  each of the ten. The benchmark list of each config passes too. The
  config check of the pipeline and the check of the SDK give the same
  answer for 48 edge values, such as a wait of 2,147,483 seconds and
  one of 2,147,484.
- **Breaks made on purpose:** 27 small breaks of the code of the
  workflow values, such as a fixed cap put back. Each one fails a
  test.
- **Design doc:** the old-name check prints nothing.

## 5. Review

Rule 11 of the workspace asks for a review of each code change.

### 5.1 The ten measures

The `reviewer` agent ran 5 rounds on `parser-sdk` and 7 rounds on
`pipeline`. The last round of each app found no defect.

**What it found:**

- Round 1, on the whole build: 48 findings.
- Rounds 2 to 6, each on the fixes of the round before: 30 findings.

**What was fixed:** each finding, apart from the 12 below. Examples:

- Each size and limit of the benchmark now comes from the pipeline
  config.
- `readPassages` gives no passage for a limit that is not a number.
- The report says how many heading changes got no answer from the
  model judge.
- In `benchmark.yml`, only one small job for tags may start another
  workflow.
- Pre-release versions sort by number.

**What is left open, with the reason:**

1. The time guard of the benchmark can fail by chance, because a
   GitHub runner is shared. Run the benchmark again, or raise
   `mostSlowerShare`.
2. `readPassages` leaves out the words of scanned pages. Section 5.3
   of the MCP spec puts them in. The `embed` step must settle this.
3. The review record holds no content hash, so the label tool compares
   the start times of two runs. That is exact only when a read run and
   a parse run of two processes do not work at the same time. The
   chain of `cloud:run` is safe.
4. A tick that a person makes in the moment an old report is deleted
   is lost. Tick the newest report.
5. A drafted question has no length rule. A person reads each draft.
6. When Jev cannot be reached at the last heading change, the report
   shows one missing answer, but not the reason.
7. One log line says "1 heading changes judged".
8. The scoreboard does not give each number by check and by model
   together.
9. The three bad patches differ from the proposal. The proposal's
   patch looks like a gain to the rules, so the benchmark cannot call
   it worse without labels.
10. The truth set is not one committed `truth.json`. It is the label
    file on the data branch, plus the ticks.
11. File names in `tools/` do not follow the naming rule of `src/`.
    The rule is written for `src/`.
12. "A document is parsed once" holds only while the run guard keeps
    two parse runs apart. The sample tool relies on it.

### 5.2 The gate values

The `reviewer` agent ran 4 rounds on `parser-sdk` and 2 rounds on
`pipeline`. It found no wrong result of the gate and no defect in the
pipeline code. The last round of each app found nothing new.

**What it found, and what was done:**

| # | App | Finding | What was done |
| --- | --- | --- | --- |
| 1 | `parser-sdk` | The wait time of a replay, 15 minutes, is still in the SDK. It can fail rule 3. | Not moved in that change. It moved with the workflow values. Section 3.2 has it. |
| 2 | `parser-sdk` | The README and `AGENTS.md` said that the gate holds no tuning value. That was too much. | Fixed. Both name the five values, and the README lists the numbers that stay. |
| 3 | `parser-sdk` | A removed option on the command line was dropped without a message. | Fixed. The five gate tools stop when they get an option that they do not know. |
| 4 | `parser-sdk` | A proposal issue of an older run cannot be implemented. | Not changed. Rule 12 of the workspace allows no code for the old form. Section 3.1 tells the owner. |
| 5 | Both | The SDK takes a `mostSlowerShare` of 0 or more. The pipeline config takes 0 to 1. | Kept. The config is the stricter side, so it can never send a value that the SDK refuses. Both READMEs say it. |
| 6 | `parser-sdk` | The command lines of two tools had no test. | Fixed. Each has a test now. |
| 7 | `parser-sdk` | No test showed that the tools still take their real options. | Fixed. The tests pass each real option. |
| 8 | `pipeline` | Three of the five ranges had no test. | Fixed. One test gives each of the five a wrong value, twice. |
| 9 | `pipeline` | A test looked like a guard between the two apps. It cannot read the SDK. | Fixed. Its name and its message say what it does. |
| 10 | `pipeline` | The config does not check the start rule against the gate values. | Not built. The README and the design doc say how the values must fit. Section 7 has it. |
| 11 | `pipeline` | The new README table had another form than the other tables. | Fixed. |
| 12 | `parser-sdk` | This report still said that the gate values were not changed. | Fixed. Section 3.1 has it. |
| 13 | `parser-sdk` | No test showed that the guard command takes its size from the list file. | Fixed. One function does the read, and a test calls it. |
| 14 | `parser-sdk` | The message of one test no longer said what the test checks. | Fixed. |

**One fault that the agent found in its own work.** A new test of the
guard command made git read the repository of the SDK itself. Inside
the gate, another user runs the tests on a copy of the repository. The
test could fail there, and then every proposal would fail rule 1. That
part of the test is removed. A check of each commit in a folder with
no git history found it.

### 5.3 The workflow values

The `reviewer` agent ran 3 rounds on `parser-sdk` and 2 rounds on
`pipeline`. It found no wrong result of the loop. The last round of
each app found nothing new.

**What it found, and what was done:**

| # | App | Finding | What was done |
| --- | --- | --- | --- |
| 1 | `pipeline` | The config took a replay wait above 2,147,483 seconds, which `parser-sdk` refuses. Both reviewers found it. | Fixed. Both waits have the limit in the config, with tests. |
| 2 | Both | A hold-out share of 0 turns rule 8 off, and a share of 1 gives the agent no paper. No README said it. Both reviewers found it. | The range is kept. The config checks the range of a number, as it does for the other shares. Both READMEs and the design doc now say what 0 and 1 do. Section 7 has the open point. |
| 3 | `pipeline` | No test showed that a config with a missing value is refused. | Fixed. One test leaves out the part, then each value. |
| 4 | `parser-sdk` | The README part on the local run still said "proposals 1 to 3". | Fixed. |
| 5 | `parser-sdk` | A proposal issue of a run before this change cannot be implemented. The comment on the issue says only that the workflow stopped before a result. | Not changed. Rule 12 of the workspace allows no code for the old form. Section 3.2 tells the owner. |
| 6 | `parser-sdk` | The agent may make `mostRunProposals` proposals when fewer places are free. The gate measures each one. | Not changed. It was the same before, with the fixed number three. The READMEs and the design doc say it now. Section 7 has the open point. |
| 7 | `parser-sdk` | The script that prints the proposal numbers dropped an option without a message. | Fixed. It stops with exit code 2. |
| 8 | `parser-sdk` | No test showed that the two gate loops and the local run take the count from the list. | Fixed. One function finds the proposal folders of the local run, with a test. One test reads the text of the two loops. |
| 9 | `parser-sdk` | One test name did not say what the test checks. | Fixed. |
| 10 | `parser-sdk` | The README list of the numbers that the SDK still holds left some out: the count of raw files in the prompt, the cap of one open proposal for each check, the least length of the API key that is searched for, and the wait before a new try of a model request. | Fixed. The list names them. |
| 11 | `parser-sdk` | The test of the two loops passed with a second loop over fixed numbers. | Fixed. It needs one loop in each file. It still reads the text only, and its name says so. |
| 12 | `parser-sdk` | `readProposalNumbers.mjs` has two exported functions. The rule of one function for each file is written for `src/`. | Not changed. The other files of `tools/improve/` export several functions too. |

**Two faults that the agent found in its own work.**

- A test of the cap of open proposals did not check if the run goes
  on. A fixed cap of three in the code passed every test. The test now
  checks it. A set of 17 small breaks of the code, each made on
  purpose, found this. Each of the 17 now fails a test.
- One of these breaks gave the replay a fixed wait of 15 minutes. Its
  test then left a program in an endless loop, and the check waited
  for it. The agent stopped the check and put the file back from its
  copy. The later checks have a time limit.

## 6. Choices made without the owner

1. `store:read-paper-sample` does not stop when a parse run has no end
   time. It prints a note. A stop was built first. The review showed
   that a run that died would block the tool for ever, and that the
   stop protected nothing.
2. The label tool leaves a review out when its paper was downloaded
   again after the parse. It can leave out a good label. It prints the
   count.
3. Some fixed numbers stay in the new SDK tools: the bad patch `drop`
   keeps 90% of the text, and each tool has its retry count and wait
   times. They are read as parts of the test and of the network code,
   not as tuning values. The owner decided on 15 December 2026 that
   they stay in `parser-sdk`.
4. A failed implement run counts as "accepted" in the scoreboard,
   because the owner accepted the proposal.
5. The pull request check fails when the self-test fails, and when the
   result is `worse`.
6. The scoreboard reads at most 5,000 records, and warns when more
   exist.
7. The pipeline config refuses `quoteMostWords` below
   `quoteLeastWords`.
8. The gate values are five, not four. `mostCorpusFileBytes` was a
   value of `runGate.mjs`, and it moved with the other four. The owner
   was told before the work.
9. The five gate tools, `readFetchPlan.mjs` and `improve:replay` stop
   when they get an option that they do not know. The other tools of
   `tools/improve/` still drop such an option without a message.
10. A gate with no values stops with an error and writes no
    `gate.json`.
11. The name of the new part is `improve.workflow`, and the list part
    is `workflow`.
12. The wait is in seconds, not in minutes. The pipeline rule asks for
    a whole number with its unit in the name, and the other waits of
    the config are in seconds.
13. `mostRunProposals` now also sets how many proposals the agent
    makes. Before, the number three was fixed in four more places: the
    prompt of the agent, the gate loop of `improve-propose.yml`, the
    gate loop of the local run in Docker, and the local run itself.
    All four follow the value now. With the value 3, nothing changes.
14. `parser-sdk` and the pipeline config refuse a wait above 2,147,483
    seconds. This is a limit of Bun, the runtime of the scripts, not a
    tuning value: a longer wait makes the timer stop each paper after
    one millisecond.
15. The gate checks the wait of the list before it writes a file. So a
    list with no wait stops the gate before candidate code runs.
16. The benchmark has its own wait, and does not share the wait of the
    improve loop. The two can differ.

## 7. Seen, not changed

- **Numbers that stay in `parser-sdk`.** The pipeline config has none
  of them. The README of `parser-sdk` lists them under "The workflow
  values". The owner decided on 15 December 2026 that they stay.

  | Number | Where | Value |
  | --- | --- | --- |
  | The limits of the agent | `env` of `improve-propose.yml` and `improve-implement.yml` | 250 turns, 20 US dollars, 40 minutes |
  | The largest raw file of the improve loop | `env` of the same two workflows | 20,000,000 bytes |
  | The runs of the scoreboard warning | `buildScoreboard.mjs` | The last 3 runs with an agent gave no proposal that passes the gate. |
  | The share of the bad patch that drops text | `runBenchmark.mjs` | It keeps the first 0.9 of the words. |
  | The tries of a request to a model | `draftQuestions.mjs`, `judgeHeadings.mjs`, `runSearchTest.mjs` | 3, 3 and 4 |
  | The wait for an answer of a model | The same three scripts | 120, 60 and 120 seconds |
  | The wait before a new try of a request to a model | The same three scripts | 2, 1 and 2 seconds before the second try. It doubles before each try after it. |
  | The cap of one open proposal for each check | `readFetchPlan.mjs`, `readPublishPlan.mjs` | A rule of the code, not a value |
  | The least length of the API key that the check of the proposal files searches for | `checkProposalFiles.mjs` | 8 characters |
  | The time limits of the jobs | Each workflow file | Such as 120 minutes for the `measure` job |
  | The days that a workflow keeps its files | Each workflow file | 1 or 30 days |
  | The raw files that the agent adds to the corpus for a proposal | `tools/improve/prompt.txt` | One to three |

  Other numbers only bound a text, a list or the form of a file, such
  as the most rows of a table in a report, or the 5,000 issues that
  the scoreboard reads.
- **The two ends of the hold-out share.** The config takes a share of
  0 and of 1. With 0 the hold-out set is empty, so rule 8 has nothing
  to judge and passes. With 1 the work set is empty, so the agent does
  not start. The READMEs and the design doc say it. The owner decides
  if the config must refuse them.
- **More proposals than free places.** The agent may make
  `mostRunProposals` proposals when fewer places are free. The gate
  measures each one, and the first ones that pass fill the free
  places. It was the same before the change, with the fixed number
  three.
- **The time of the `measure` job.** Each proposal of a run adds one
  gate run to the `measure` job, and the job has 120 minutes. A larger
  `mostRunProposals` needs more time. The job stops at its limit, and
  then no proposal of the run becomes an issue.
- **The start rule and the gate.** The pipeline config does not check
  the start rule against the two gate values of rule 7. With
  `improve.leastFaults` at or below `gate.leastFaultDrop`, the step
  starts a workflow that can stop before the agent starts. The
  committed values fit: 20 and 5 against 10 and 3.
- **The run record.** The record of a run in the ledger holds the
  name of the config, but not the gate values or the workflow values.
  After a change of `improve.gate` or of `improve.workflow`, the
  scoreboard counts runs together that worked by different values. A
  `gate.json` whose measure ran holds the gate values that it used, as
  `measure.settings`.
- **Dead parse run.** The improve step is not ready while the newest
  parse group has a run with no end time. A run that died keeps that
  state until the next parse run that has a paper to parse.

## 8. Not tested

- No workflow has run. `gh` and Docker are not installed where the
  code was built.
- No call went to GitHub, D1, R2, Linear, Jev, Workers AI or
  OpenRouter. Unit tests with made-up replies check each tool.
- The three new store tools have not read the stores in the cloud.
- The time of a full benchmark run on a GitHub runner is not known.
  The `replay` job stops after 240 minutes.
- No seed case exists, so no seeded test has run.
- Each start value in `parserBenchmark` is a first guess.
- The gate has not run with a list of the real pipeline. A scratch
  check built a list from each committed config, and the list check of
  the SDK took it.
- The gate loop of `improve-propose.yml` and of the local run in Docker
  now reads its proposal numbers from a script. The script has a test.
  The two loops have not run.

## 9. The owner's steps

`docs/pipeline-improve-run-book.md` has the steps up to the first
measured run. Two later steps are not in it:

1. When Linear has verdicts, which needs `improve.review.mode: person`:
   - In `apps/pipeline`: `PIPELINE_ENV=development bun run
     store:read-review-labels -- <file>`.
   - In `apps/parser-sdk`: `bun run improve:data:save
     linear-labels.json <file>`, then push the data branch.
2. For a seeded test: make a seed case with `bun run improve:seed:build
   <seed-id> <fix-commit> <list.json> <out-folder>`, save its two files
   under `seeds/<seed-id>/` with `improve:data:save`, push the data
   branch, and start `improve-seeded.yml`.

Two more points:

- **Agreed break:** after the pipeline push, an old review issue in
  Linear can no longer be read. One that still waits expires at the
  next review run.
- **`readPassages`:** another app can use it only after an SDK release
  and `make bump-sdk` in that app.
