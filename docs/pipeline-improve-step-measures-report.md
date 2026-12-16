# Improve step measures: build report

Date: 15 December 2026.

All ten measures are built, tested and reviewed. The gate values and
the workflow values of the improve loop are in the pipeline config.
No workflow has run yet, and no real service was called.

The spec is in `docs/pipeline-improve-step-measures.md`. It says what
each measure is. This file is the report of the build: where the work
is, what was checked, what the review found, and what the owner does
next.

## 1. Where the work is

| Place | State |
| --- | --- |
| `apps/parser-sdk`, `main` | One squash commit, `a29fc38`, of the 43 commits of the branch `improve/measures` and the fixes of a second review. |
| `apps/parser-sdk`, branch `improve-data` | New, with one empty commit. It will hold the data files. |
| `apps/pipeline`, `main` | One squash commit, `1e8d090`, of the 35 commits of the branch `improve/measures` and the fixes of a second review. |
| `docs/pipeline-improve-run-book.md` | The owner's steps, and the fixes of the second review. |

## 2. The values that moved to the pipeline config

The owner's rule is that the parser SDK holds no tuning value. A
tuning value is a number that a person changes to make the loop behave
in a different way. Ten such numbers were in the tools of `parser-sdk`.
They are in the pipeline config now, in two parts:

- **The gate values**, the part `improve.gate`. The gate is the set of
  rules that a proposal of the agent must pass before a person sees
  it. These five numbers make its rules more or less strict.
- **The workflow values**, the part `improve.workflow`. These five
  numbers steer the other work of the workflow.

| Part | Value | Start value | Use |
| --- | --- | --- | --- |
| `gate` | `leastFaultDrop` | 10 | Rule 7 of the gate |
| `gate` | `leastFaultDocuments` | 3 | Rule 7 |
| `gate` | `mostSlowerShare` | 0.2 | Rule 10 |
| `gate` | `mostWordEdits` | 5,000 | Rule 4 |
| `gate` | `mostCorpusFileBytes` | 1,000,000 | Rule 2 |
| `workflow` | `mostOpenProposals` | 3 | When this many proposals are open, a run stops before the agent starts. |
| `workflow` | `mostRunProposals` | 3 | The most proposals that the agent makes in one run. |
| `workflow` | `holdoutShare` | 0.3 | The share of the target papers that the agent never sees. |
| `workflow` | `mostTableShare` | 0.5 | A too-long section with a larger share of table lines is marked as a table. |
| `workflow` | `replayWaitInSeconds` | 900 | A paper with no result in this many seconds counts as failed. |

The improve step sends both parts to `parser-sdk` in the start list of
a run. The tools read the values from the list. They hold no default
for them, and have no command-line option for them.

The benchmark replays papers too, and it gets no start list. So it has
a wait of its own: `parserBenchmark.replayWaitInSeconds`, 900. The
pipeline tool `store:read-paper-sample` writes it into the benchmark
list.

The values are the same as before, so no result changes.

**Where the code is.**

- `pipeline`: the schema and both committed config files hold the two
  parts and the benchmark wait. `buildImproveStep.ts` puts the parts
  in the start list.
- `parser-sdk`: `gateValues.mjs`, `workflowValues.mjs` and
  `replayWait.mjs` in `tools/improve/` check the values.
  `readFetchPlan.mjs` refuses a list with a missing or wrong value,
  before a file is fetched.
- A gate with no values stops with an error and writes no result. A
  written result would count in the scoreboard as a proposal that
  failed.

**What stops working.**

1. `parser-sdk` refuses a start list with no gate values or no
   workflow values. So the pipeline is pushed first.
2. `parser-sdk` refuses a benchmark list with no wait. A list that was
   saved before this change must be made again.
3. A local config file that lists the `improve` part needs the five
   `gate` lines and the five `workflow` lines. One that lists the
   `parserBenchmark` part needs the line `replayWaitInSeconds`. A part
   in the local file replaces the whole part. Without the lines, every
   step stops at startup. The agent cannot read this file, so the
   owner checks it.
4. A proposal issue or a seed case of a run before this change cannot
   be used. Its saved list has no values. The comment on the issue
   says only that the workflow stopped before a result.
5. Ten command-line options are gone, one for each value. The command
   `improve:guard` needs the list file as its third argument.

## 3. Checks on the final code

- **`parser-sdk`:** 707 tests pass on `main`, coverage 100%. Format,
  lint, types and docs check pass.
- **`pipeline`:** 729 tests pass on `main`, coverage 100%. Format,
  lint, Effect lint, types and docs check pass.
- **Each commit of the values:** the tests of the changed folders,
  lint, format and types pass on each commit alone.
- **Both apps together:** a list made from each committed pipeline
  config passes the list check of the SDK. A list with one value left
  out is refused, for each of the ten. The config check of the
  pipeline and the check of the SDK give the same answer for 48 edge
  values.
- **Breaks made on purpose:** 27 small breaks of the code of the
  workflow values, such as a fixed cap put back. Each one fails a
  test.

## 4. Review

Rule 11 of the workspace asks for a review of each code change. The
`reviewer` agent did each review. The last round of each review found
nothing new.

### 4.1 The ten measures

Five rounds on `parser-sdk`, and seven on `pipeline`. Round 1 found 48
findings on the whole build. The later rounds found 30 more, each on
the fixes of the round before.

**What was fixed:** each finding, apart from the 12 below. Examples:

- Each size and limit of the benchmark now comes from the pipeline
  config.
- In `benchmark.yml`, only one small job for tags may start another
  workflow.
- Pre-release versions sort by number.

**What is left open:**

1. The time guard of the benchmark can fail by chance, because a
   GitHub runner is shared.
2. `readPassages` leaves out the words of scanned pages. The `embed`
   step must settle this.
3. The review record holds no content hash, so the label tool compares
   the start times of two runs. That is exact only while a read run
   and a parse run do not work at the same time.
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

### 4.2 The gate values

Four rounds on `parser-sdk`, and two on `pipeline`. The review found
14 findings, and no wrong result of the gate.

**Fixed, 10 findings:** tests that were missing, README text that said
too much, and a removed option that a tool dropped without a message.
The five gate tools now stop when they get an option that they do not
know.

**Not changed, 4 findings:**

1. The wait of a replay was still in the SDK. It moved later, with the
   workflow values.
2. A proposal issue of an older run cannot be implemented. Rule 12 of
   the workspace allows no code for the old form.
3. The SDK takes a `mostSlowerShare` of 0 or more. The pipeline config
   takes 0 to 1. The config is the stricter side, so it can never send
   a value that the SDK refuses.
4. The config does not check the start rule against the gate values.
   Section 6 has it.

### 4.3 The workflow values

Three rounds on `parser-sdk`, and two on `pipeline`. The review found
12 findings, and no wrong result of the loop.

**Fixed, 8 findings:** tests that were missing, README text, and one
real defect. The config took a replay wait above 2,147,483 seconds,
which `parser-sdk` refuses. Both waits have the limit in the config
now.

**Not changed, 4 findings:**

1. A hold-out share of 0 or of 1 is still taken. The READMEs now say
   what each does. Section 6 has it.
2. A proposal issue of a run before this change cannot be implemented.
   Rule 12 allows no code for the old form.
3. The agent may make `mostRunProposals` proposals when fewer places
   are free. It was the same before. Section 6 has it.
4. `readProposalNumbers.mjs` has two exported functions. The rule of
   one function for each file is written for `src/`.

### 4.4 Faults that the agent found in its own work

- A new test of the guard command made git read the repository of the
  SDK itself. Inside the gate, another user runs the tests on a copy
  of the repository. The test could fail there, and then every
  proposal would fail rule 1. That part of the test is removed.
- A test of the cap of open proposals did not check if the run goes
  on. A fixed cap of three in the code passed every test. A set of 17
  breaks made on purpose found this. Each of the 17 now fails a test.
- One of these breaks left a program in an endless loop, and the check
  waited for it. The agent stopped the check and put the file back.
  The later checks have a time limit.

## 5. Choices made without the owner

1. `store:read-paper-sample` does not stop when a parse run has no end
   time. It prints a note. A run that died would block the tool for
   ever.
2. The label tool leaves a review out when its paper was downloaded
   again after the parse. It can leave out a good label. It prints the
   count.
3. A failed implement run counts as "accepted" in the scoreboard,
   because the owner accepted the proposal.
4. The pull request check fails when the self-test fails, and when the
   result is `worse`.
5. The scoreboard reads at most 5,000 records, and warns when more
   exist.
6. The pipeline config refuses `quoteMostWords` below
   `quoteLeastWords`.
7. The gate values are five, not four. `mostCorpusFileBytes` moved
   with the other four. The owner was told before the work.
8. The five gate tools, `readFetchPlan.mjs` and `improve:replay` stop
   when they get an option that they do not know. The other tools of
   `tools/improve/` still drop such an option without a message.
9. The name of the new part is `improve.workflow`, and the list part
   is `workflow`.
10. The wait is in seconds, not in minutes, as the other waits of the
    config are.
11. `mostRunProposals` now also sets how many proposals the agent
    makes. Before, the number three was fixed in four more places.
    With the value 3, nothing changes.
12. `parser-sdk` and the pipeline config refuse a wait above 2,147,483
    seconds. This is a limit of Bun, the runtime of the scripts: a
    longer wait makes the timer stop each paper after one millisecond.
13. The gate checks the wait of the list before it writes a file. So a
    list with no wait stops the gate before candidate code runs.
14. The benchmark has its own wait, and does not share the wait of the
    improve loop. The two can differ.

## 6. Seen, not changed

- **Numbers that stay in `parser-sdk`.** The owner decided on 15
  December 2026 that they stay. The README of `parser-sdk` lists them
  under "The workflow values". The main ones:
  - The limits of the agent: 250 turns, 20 US dollars and 40 minutes.
  - The largest raw file of the improve loop: 20,000,000 bytes.
  - The scoreboard warning: the last 3 runs gave no proposal that
    passes.
  - The bad patch that drops text keeps the first 0.9 of the words.
  - The tries and the waits of a request to a model.
  - The time limit of each job, and the days that a workflow keeps its
    files.
- **The two ends of the hold-out share.** The config takes a share of
  0 and of 1. With 0 the hold-out set is empty, so rule 8 has nothing
  to judge and passes. With 1 the work set is empty, so the agent does
  not start. The owner decides if the config must refuse them.
- **More proposals than free places.** The agent may make
  `mostRunProposals` proposals when fewer places are free. The gate
  measures each one, and the first ones that pass fill the free
  places.
- **The time of the `measure` job.** Each proposal of a run adds one
  gate run to the job, and the job has 120 minutes. A larger
  `mostRunProposals` needs more time. When the job stops at its limit,
  no proposal of the run becomes an issue.
- **The start rule and the gate.** The pipeline config does not check
  the start rule against the two gate values of rule 7. With
  `improve.leastFaults` at or below `gate.leastFaultDrop`, the step
  starts a workflow that can stop before the agent starts. The
  committed values fit: 20 and 5 against 10 and 3.
- **The run record.** The record of a run holds the name of the
  config, but not the gate values or the workflow values. After a
  change of them, the scoreboard counts runs together that worked by
  different values.
- **Dead parse run.** The improve step is not ready while the newest
  parse group has a run with no end time. A run that died keeps that
  state until the next parse run that has a paper to parse.

## 7. Not tested

- No workflow has run. `gh` and Docker are not installed where the
  code was built.
- No call went to GitHub, D1, R2, Linear, Jev, Workers AI or
  OpenRouter. Unit tests with made-up replies check each tool.
- The three new store tools have not read the stores in the cloud.
- The time of a full benchmark run on a GitHub runner is not known.
  The `replay` job stops after 240 minutes.
- No seed case exists, so no seeded test has run.
- Each start value in `parserBenchmark` is a first guess.
- The gate has not run with a list of the real pipeline.
- The two gate loops now read their proposal numbers from a script.
  The script has a test. The loops have not run.

## 8. The owner's steps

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
