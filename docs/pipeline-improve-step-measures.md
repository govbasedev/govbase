# Improve step: how it is measured

Status: built on 14 December 2026, on the branch `improve/measures` of
`parser-sdk` and of `pipeline`. The owner merges and pushes the
branches. No measure has run on real data yet. Section 19 says what is
not tested.

This document says how the improve step of the pipeline is measured. It
answers two questions:

- How well does the step work?
- Did a code change that the step made in the parser SDK help or harm?

Ten measures answer these questions. Sections 5 to 14 have one measure
each, in the order of their rank. Section 20 says how the ten were
chosen.

Other documents:

- The design of the step is in `docs/pipeline-improve-step-design.md`.
- The commands and the file rules are in the `README.md` of each app:
  "Improve loop" in `parser-sdk`, and "The measures" in `pipeline`.
- The search that the measures get ready for is in
  `docs/mcp-server-spec.md`.

All results live in GitHub. Nothing new goes into D1 or R2. R2 is only
read. Grafana and Linear keep what they have.

Words used in this file:

- **Improve step**: the pipeline step `improve`. It checks the sections
  of new papers. When sections fail, it starts an agent.
- **Agent**: an AI program that reads the `parser-sdk` repository and
  writes a code change.
- **Run**: one pass of the improve step.
- **Check**: one of seven rules that a section or a paper must meet:
  `stack`, `repeat`, `long`, `thin`, `oversize`, `unsplit` and `shred`.
- **Fault**: a section or a paper that fails a check.
- **Proposal**: a code change that the agent suggests.
- **Gate**: the set of rules that a proposal must pass before it
  becomes a GitHub issue.
- **Pull request**: a code change on GitHub that waits for a review.
- **Fix**: a proposal whose pull request is merged.
- **Paper**: a document that a meeting links to, as in the MCP spec.
- **Replay**: to parse the same raw file again with a chosen version of
  the code.
- **Passage**: a part of a paper of about 300 words. Search will find
  passages, not whole papers.
- **Embedding**: the list of numbers that search uses for one passage
  or one question.
- **Benchmark list**: the fixed list of papers that every benchmark run
  uses.
- **Label**: a mark that a person made about one heading. It says that
  the heading is real, or that the line is not a heading.
- **Tick box**: a box in a GitHub comment or issue that a person can
  tick.
- **Guard**: a rule of the benchmark that must hold. When it fails, the
  result is `worse`.
- **Ledger**: one GitHub issue that keeps a record of each run.
- **Scoreboard**: the text of the ledger issue. It shows the totals.
- **Data block**: a hidden JSON note in a GitHub comment. Programs read
  it.
- **Data branch**: a git branch that holds only data files and none of
  the code.
- **Seed case**: a past fault that a test puts back into the code.

---

## 1. The ten measures

| Rank | Measure | It answers | Where the result shows |
| --- | --- | --- | --- |
| 1 | Passage benchmark | Did this code change make the text better, on papers that nobody picked? | A comment on the pull request. For a release, a comment on the ledger issue. |
| 2 | Run ledger | How well does the loop work? | The ledger issue in `parser-sdk`. |
| 3 | Truth set | Is the gain real, by the word of a person? | Two guards and one line of the benchmark report. |
| 4 | Bad-patch test | Can the benchmark see a bad change? | One line of the benchmark report. |
| 5 | Search test | Does search find the right paper and the right passage? | One line of the benchmark report. |
| 6 | Gold set | How many of the parser's headings are real? How many real headings does it find? | One line of the benchmark report. |
| 7 | Grafana fault rate | How many faults do the new papers of each day have? | The Grafana board of the improve step, and the scoreboard. |
| 8 | Release reach | How many papers does a release change? How many papers hold the new text? | One line of the benchmark report, and a pipeline tool. |
| 9 | Model judge | What does a model say about each heading change? | One line of the benchmark report, and one of the scoreboard. |
| 10 | Seeded test | Does the agent find a fault that is known? | The scoreboard. |

Measures 1, 3, 4, 5, 6, 8 and 9 run together, in one workflow:
`benchmark.yml`. Its report has one line or one table for each of them.

## 2. What counts as success and failure

| Level | Success | Failure | Measure |
| --- | --- | --- | --- |
| Run | One proposal or more passes the gate. | No proposal, a refused proposal, a stop at a cap, a failed job, or every proposal fails the gate. | Run ledger |
| Proposal | The owner accepts it, and its pull request is merged. | The owner declines it, or the implement run fails. | Run ledger |
| Fix | The benchmark says `better`, and no guard fails. | The benchmark says `worse`. | Passage benchmark and truth set |
| Loop | The share of words under a good heading goes up at each release. | No change after several merged fixes, or the cost of each fix rises. | Passage benchmark and run ledger |

`same` is not a failure. It is common for a narrow fix, because random
papers may not hold its fault.

## 3. Where the data lives

| Place | What it holds | Who writes it |
| --- | --- | --- |
| The ledger issue in `parser-sdk`. It has the label `improve-ledger`. | One comment for each improve run, and one for each release. Its text is the scoreboard. | The workflows |
| A pull request in `parser-sdk` | The benchmark report, with its tick list | `benchmark.yml`. A person ticks. |
| Issues in `parser-sdk` with the label `improve-gold` | One gold sheet each | `improve-gold.yml`. A person ticks. |
| The branch `improve-data` of `parser-sdk` | `benchmark.json`, `linear-labels.json`, `questions.json` and `seeds/<seed-id>/` | The owner, with `bun run improve:data:save` |
| The part `parserBenchmark` of the pipeline config | The tuning values of the measures | The owner |
| Workflow artifacts, kept for 30 days | The result files of a benchmark run, and the drafted questions | The workflows |

**What the agent cannot read:**

- The data branch. It shares no history with `main`, and the agent job
  gets no copy of it.
- The papers that measure it. The `fetch` job of `improve-propose.yml`
  takes each paper of `benchmark.json` and of `linear-labels.json` out
  of the list of a run. So the agent never works on a paper of the
  benchmark. A seeded test takes no paper out, because its patches
  never become an issue.

`bun run improve:data:save <path on the branch> <file>` commits one
file to the local data branch. When the local branch is missing, the
command makes it: from `origin/improve-data` when the repository has
that copy, and with no history otherwise. It saves on the newer of the
local branch and `origin/improve-data`, and stops when each holds a
commit that the other does not have. It checks `benchmark.json`,
`linear-labels.json` and `questions.json` with the rule of their
reader, and it refuses a file that the reader cannot use. It pushes
nothing. The owner pushes with `git push origin improve-data`.

## 4. The values and the benchmark list

**The values.** The sizes, the counts, the shares, the wait and the
model names of the measures are in the pipeline config, not in the
parser SDK. The pipeline writes the values into the benchmark list,
and the SDK tools read them there. Section 18 lists the numbers that
the SDK still holds. The part `parserBenchmark` of the config holds
the values:

| Field | Start value | What it sets |
| --- | --- | --- |
| `seed` | `papers-1` | The order of the papers in the pick. A new seed gives a new list. |
| `randomPaperCount` | 300 | The random papers of the list. |
| `checkPaperCount` | 30 | The most extra papers for each check. |
| `mostReadPapers` | 3,000 | The most stored texts that the pick reads. |
| `passageWords` | 300 | The most words of a passage. |
| `passageLeastWords` | 150 | A heading starts a new passage when the passage before it has this many words or more. |
| `longSectionWords` | 800 | A section with more words counts as long in the report. |
| `shortPassageWords` | 50 | A passage with fewer words counts as short in the report. |
| `mostSlowerShare` | 0.2 | How much slower the parse may be. 0.2 is 20%. |
| `mostWordEdits` | 5,000 | The most word changes of one paper that the benchmark counts. |
| `mostRawBytes` | 20,000,000 | The largest raw file, in bytes, that the benchmark gets. |
| `replayWaitInSeconds` | 900 | The wait for the result of one paper, in seconds. A paper with no result in that time counts as failed. 900 is 15 minutes. |
| `tickedHeadingCount` | 20 | The most heading changes in a tick list. |
| `judgedHeadingCount` | 20 | The most heading changes that the model judge gets. |
| `judgeLeastProbability` | 0.5 | The judge calls a line a heading when its number is this or more. |
| `goldPaperCount` | 20 | The gold sheets to make. |
| `goldPaperMostWords` | 3,000 | The most words of a paper that gets a gold sheet. |
| `questionCount` | 50 | The questions of the search test. |
| `questionModel` | `anthropic/claude-opus-5.5` | The model that drafts the questions, by its OpenRouter name. |
| `quoteLeastWords` | 5 | The fewest words of the answer quote of a question. |
| `quoteMostWords` | 12 | The most words of the answer quote. The config is refused when this is below `quoteLeastWords`. |
| `searchDepth` | 10 | How many papers of a search result count. |
| `embeddingModel` | `@cf/google/embeddinggemma-2` | The embedding model, by its Workers AI name. |
| `embeddingDimensions` | 256 | The size of an embedding. |
| `passagesPerRequest` | 50 | The passages in one request to Workers AI. |

The first four fields are for the pick of the papers. The list holds
`seed` at its top, and each field from `passageWords` down in its part
`values`.

Two values come from other parts of the config, which hold them
already: the model of the judge is `jev.model`, and the limits of the
checks are `improve.limits`.

Every start value is a first guess, because no run data exists.

**The gate values.** The gate of the improve loop follows the same
rule. The gate is the set of rules that a proposal of the agent must
pass before a person sees it. Its five values are the part
`improve.gate` of the pipeline config. The improve step writes them
into the start list as `gate`, and the scripts of the gate read them
there. `parser-sdk` refuses a start list with a gate value that is
missing or wrong. Section 7.3 of `docs/pipeline-improve-step-design.md`
has the five values. Two of them have the name of a benchmark value,
`mostSlowerShare` and `mostWordEdits`. Each pair is two values: one
for the benchmark, in `parserBenchmark`, and one for the gate, in
`improve.gate`.

**The workflow values.** The other tools of the improve loop follow
the rule too. Their five values are the part `improve.workflow` of the
pipeline config: the cap of open proposals, the cap of proposals of
one run, the share of the hold-out set, the share that marks a table,
and the wait of a replay. The improve step writes them into the start
list as `workflow`, and the tools read them there. `parser-sdk`
refuses a start list with a workflow value that is missing or wrong.
Section 6.8 of `docs/pipeline-improve-step-design.md` has the five
values. The wait of a replay is two values with one name,
`replayWaitInSeconds`: one for the improve loop, in
`improve.workflow`, and one for the benchmark, in `parserBenchmark`.

**The benchmark list.** `PIPELINE_ENV=development bun run
store:read-paper-sample -- <out file>` in `pipeline` writes it. The
tool only reads the stores. The store tools of the improve loop do not
set `PIPELINE_ENV`, so the caller gives it.

1. It takes each paper that a meeting links, with a finished parse and
   a source in the list store. The page of the meeting is not a paper.
2. It leaves out a paper with a scanned page, because a replay runs no
   OCR. It leaves out a paper with no file hash, with no address, or
   with an id that is not a plain name.
3. It puts the papers in a fixed order: the order of the SHA-256 hash
   of the seed and the document id. The same seed and the same papers
   give the same list.
4. It reads the stored text of the first `mostReadPapers` papers. A
   paper whose text file is missing is left out. Any other failure of
   the bucket stops the tool, so one seed always gives one list.
5. The first `randomPaperCount` of these papers are the random part.
   Nobody picked them.
6. For each check, it adds up to `checkPaperCount` of the other papers
   that have a fault of that check. Rare faults need this: only 0.9% of
   papers are `shred`, so 300 random papers hold about 3. The tool says
   so when no paper is left for the checks.

The tool does not wait for a parse run to end. A document is parsed
once, so a run that still works changes no paper of the list. Such a
run can add papers. So the tool prints a line when a run of the newest
parse group has no end time: if a run of that group still works, the
list misses the papers that the group has not parsed yet. A group is
the tasks of one cloud execution, or one local process.

The line is a hint and no proof:

- It can be printed when no run works. A run that died, or that could
  not save its end time, never gets an end time. Then the line needs
  no action.
- It can be missing while a run works. For example, a run that waits
  between two rounds has an end time. And the tool looks at the newest
  group only, so it does not see a run of an older group.

An OCR run changes no paper of the list, because the list holds no
paper with a scanned page.

The file holds, for each paper: the document id, the title, the
address, the council, the content hash and its parts of the list. The
address is only text for the parser. No request goes to a council
site. The file also holds the config name, the seed, the values, the
check limits and the `textReading` values, so a later change of the
config does not change a result.

The owner saves the file as `benchmark.json` on the data branch.

## 5. Measure 1: the passage benchmark

**It answers:** did this code change make the text better, on papers
that nobody picked?

**When it runs.** The workflow `benchmark.yml` in `parser-sdk` runs:

- for a pull request from a branch of the repository that changes
  `src/`, `package.json` or `bun.lock`,
- for a pushed tag `v*`, against the release tag before it,
- by hand, with a `base` and a `head`.

**How it works.** The workflow has four jobs:

- `fetch` holds the R2 secrets. It reads the list and the labels, and
  it gets the raw files from R2, `files/<documentId>`. It leaves out a
  paper whose bytes do not have the content hash of the list, and a
  file of more than `mostRawBytes` bytes.
- `replay` has no secret. It gets the raw files and the reading values
  only, never the list or a label. It installs the code before the
  change, parses each file with it, and removes it. Only then does it
  install the code after the change, and it parses the files again. So
  the install of the new code cannot change the old code. Each parse
  runs as a user with low rights.
- `report` works out the numbers and writes the report.
- `scoreboard` runs for a release tag only. It starts the workflow
  `improve-scoreboard.yml`, also when `report` failed. It is the only
  job of this workflow that may start a workflow.

The benchmark builds the sections, the faults and the passages again
from each text, with one copy of the code. So both sides get the same
ruler. `readPassages` of the parser SDK cuts the passages, as the
search of the MCP server will, with `passageWords` and
`passageLeastWords` of the list.

The faults, the words, the passages and the parse time count only the
papers that both versions read. A paper that one version could not
read, for example because its replay timed out, moves no number. A
paper that the new code can no longer read is the guard of a worse
outcome. The report gives the papers that each version read.

**The numbers of the report:**

| Group | Number | Decides the result |
| --- | --- | --- |
| Faults | The faults of each check, and all faults. | Yes |
| Words | The share of words under a heading with a fault. The share of words under no heading. | Yes |
| Words | The share of words in a section of more than `longSectionWords` words. | No |
| Passages | The passages under a heading with a fault, under no heading, of fewer than `shortPassageWords` words, and those that start inside a table. | No |
| Guards | Words lost. Words that cannot be counted. Papers with a worse outcome. Parse time. A real heading lost. A false heading back. | Yes |
| Headings | The headings that the new code removed and added. | A person judges them, see section 7. |

**The result is one word:**

- `worse`: a guard fails, the faults rise, or one of the two shares of
  words rises.
- `better`: none of these happened, and the faults fall or one of the
  two shares falls.
- `same`: no change.

The guards:

- A word of a paper is lost.
- The words of a paper changed too much to count: more than
  `mostWordEdits` word changes.
- A paper has a worse outcome. `read` is better than `unread`, and
  `unread` is better than `failed`.
- The parse is slower than `mostSlowerShare` allows.
- A heading that a person called real is lost: the new text of the
  paper has no copy of it.
- A heading that a person called false is back: the old text had no
  copy of it, and the new text has one.

**Where the result is:**

- On a pull request: one comment. The job fails when the result is
  `worse`. A new run deletes the older reports in which nobody ticked a
  box. It reads the comments again after it wrote the new report, and
  it deletes a report only when both reads show no tick.
- For a release tag: one comment on the ledger issue. The scoreboard
  lists each release.
- For each run: the run summary, and the artifact
  `benchmark-result-<run id>`.

The job also fails when the self-test of section 8 fails.

**Limits:**

- A pull request from a fork is not measured.
- With no data branch, no `benchmark.json` on it, or no R2 secret, the
  workflow says so and compares nothing.
- A new fetch of a paper can change its raw file. Then the hash
  differs, and the paper leaves the benchmark. The report gives the
  count of the papers that it compared.
- A runner of GitHub is shared, so the parse time changes from run to
  run. The time guard can fail when the code is not slower. Then run
  the benchmark again, or raise `mostSlowerShare`.
- A tick that a person makes between the second read of the comments
  and the delete of an old report is lost. So tick the newest report.

## 6. Measure 2: the run ledger

**It answers:** how well does the loop work?

**How it works.** The last job of `improve-propose.yml`, `record`,
writes the record of the run. It runs also when another job failed. The
record is one comment on the ledger issue, with a short table for a
person and a data block for programs. The first run makes the issue.

The record holds:

- the run id, the config name, the model, the SDK version and the base
  commit,
- the pipeline's scorecard, the checks that may start the agent, and
  the sizes of the sets,
- the result of the run, and the result of each job,
- the agent's stop reason, turns, dollars and minutes,
- for each proposal: its check, the gate rules that failed, and its
  issue or the reason for no issue.

The result of a run is one word:

| Result | Meaning |
| --- | --- |
| `passed` | One proposal or more passes the gate. |
| `gate-failed` | Every proposal fails the gate. |
| `no-proposal` | The agent gave no proposal. |
| `refused` | Every proposal of the agent was refused. |
| `stopped` | The agent stopped at a cap, and no proposal passes. |
| `not-run` | The agent did not run. |
| `failed` | The `fetch` job or the `measure` job failed, or the `agent` job failed before it gave a proposal. No proposal passes. |

**The scoreboard.** The workflow `improve-scoreboard.yml` writes it,
and no other workflow does. Its script reads every record, every
proposal issue and every pull request, and writes the text of the
ledger issue again. GitHub already keeps the state of each issue and
pull request, so the script keeps no copy. One run of the workflow
works at a time, and each run reads everything again. So an older run
never writes over a newer one. The scoreboard has these parts:

| Part | What it shows |
| --- | --- |
| Runs | The runs by result. A warning line when the last three runs gave no proposal that passes. |
| Proposals by check | Proposals, passes, issues, decisions, merges, and fixes that were undone. |
| Failed gate rules | How often each rule of the gate failed. |
| Decisions | Issues accepted, declined and waiting. The mean days to a decision and to a merge. |
| Cost by model | Runs, turns and dollars for each model. |
| Fault rate by SDK version | See section 11. |
| Heading changes that a person read | The right changes out of the changes that a person read. How often the model judge agrees. |
| Seeded tests | See section 14. Their cost is not in the cost of the loop. |
| Releases | The benchmark result of each release tag. |

An issue counts as accepted from its pull request. With no pull
request, an open issue counts as accepted from its first implement run
that failed. An issue that was closed as not planned counts as
declined.

The workflow starts:

- when a proposal issue gets or loses a label, is closed or is opened
  again,
- when a pull request of a proposal is opened or closed,
- when `improve-propose.yml`, `improve-implement.yml` or
  `benchmark.yml` asks for it, after it added a record or a comment,
- by hand.

A tick in a benchmark report does not start it. The tick counts at the
next start.

The owner marks a merged fix that was undone later with the label
`undone` on its issue.

**Limits:**

- A record counts only when a workflow wrote it, or an owner, a member
  or a collaborator of the repository.
- A local run has no turns and no cost. It writes its record to the run
  folder, and it prints the command that adds the record to the ledger.
- The dollars are the estimate of Claude Code, not the bill of
  OpenRouter.
- The ledger issue must not get the label `sdk-improvement`, because
  the workflow counts the open proposals by that label.
- The data block holds ids, numbers and check names only. No text from
  the agent goes into it.
- The scoreboard reads at most 5,000 proposal issues and 5,000 pull
  requests. It warns when a list is that long.
- No workflow pins the ledger issue. The owner pins it by hand.

**To compare two models:** start `improve-propose.yml` two times with
the same list and another `model`, with `IMPROVE_WRITES_ISSUES` off.
Both runs get the same papers and the same gate.

## 7. Measure 3: the truth set

**It answers:** is the gain real? The checks are rules, not the truth.
A label of a person is the truth.

**How it works.** A label says that one heading of one paper is real,
or that the line is not a heading. Labels come from two places:

1. **Ticks on the pull request.** The benchmark report lists up to
   `tickedHeadingCount` headings that the new code removed or added,
   with the line before and the line after each. A person ticks each
   change that is wrong, and then ticks the last box. Only then do the
   changes count. A change with no tick counts as right.
2. **Verdicts in Linear.** `PIPELINE_ENV=development bun run
   store:read-review-labels -- <out file>` in `pipeline` writes one label for each decided review of the
   team of the improve step. `Confirmed` and `Escalated` mean a real
   fault. `False alarm` means that the text was right. For the four
   heading checks, a real fault means that the line is not a heading,
   and a false alarm means that the heading is real. The owner saves
   the file as `linear-labels.json` on the data branch. The file holds
   `createdAt`, the time of the copy.

Each benchmark run joins the two. A heading with two different labels
is left out. The benchmark replays the labelled papers too. Its two
heading guards use the labels: a real heading must stay, and a false
heading must not come back.

**The hash of a label.** A label holds the content hash of the paper
that the person judged. The benchmark counts a label only when the
replayed file has that hash. So a label stops to count when the bytes
of its paper change. The report gives the number of labels that do not
count.

**What the pipeline tool leaves out.** The tool counts each review that
it leaves out, and prints the counts:

- a review with no verdict,
- a review whose record cannot be read: a record with no heading or no
  SDK version is one of these,
- a review whose paper is not listed now, or has no file hash,
- a review whose paper was downloaded again after the review,
- a review of a text of a pre-release SDK version.

**Where the result is:** the line "Labels of people" of the benchmark
report, the two guards, and the part "Heading changes that a person
read" of the scoreboard.

**Limits:**

- Ticks cover only what a patch changed. Verdicts cover only flagged
  sections. A wrong heading that no check flags is still missed. The
  gold set covers that case.
- `Confirmed` says that the fault is real. It does not say which fix is
  right.
- The pipeline tool knows that a paper was downloaded again from the
  time of its read run. It leaves the review out when the read run
  started after the parse run of the review record. So after a new
  download of every paper, each older review is left out, also when the
  bytes are the same.
- The tool compares the start times of the two runs. A run id holds
  the time at which its process started, not the time of a download or
  of a parse. So the rule is exact while a read run and a parse run of
  two processes do not work at the same time. When they do, the tool
  can go wrong in two ways:
  - It can leave out a good label.
  - It can keep a label of bytes that the person did not see.

  The chain of `cloud:run` is safe: its read step ends before its
  parse step starts.
- Linear stays the place of the verdicts. The file on the data branch
  is a copy for tests, and it is as old as its `createdAt`.

## 8. Measure 4: the bad-patch test

**It answers:** can the benchmark see a bad change?

**How it works.** Each benchmark run also tests itself. It makes three
known bad changes to the text of the code before the change:

- one turns headings into plain lines,
- one drops the text at the end of each paper,
- one turns short plain lines into headings.

The benchmark must call each of the three `worse`.

**Where the result is:** the line "Self-test" of the benchmark report.
When a bad change is not called `worse`, the line says so, the job of
`benchmark.yml` fails, and the result above it is not to be trusted.

**Limits:** it tests the benchmark, not a fix. It needs no model and no
extra replay.

## 9. Measure 5: the search test

**It answers:** does search find the right paper and the right passage,
before the change and after it?

**How it works.**

1. **The questions.** The workflow `improve-questions.yml` drafts them.
   The model `questionModel` writes one question and the quote that
   answers it, for a passage of a random paper. The drafter asks again
   after a lost connection or a busy reply, and stops with an error
   when OpenRouter refuses the key. A question is kept only
   when its quote is in the passage and has `quoteLeastWords` to
   `quoteMostWords` words. The question itself has no length rule: the
   person who reads the drafts takes a poor question out. A held
   question of a paper that left the list is dropped. A person reads
   the drafts and saves them as `questions.json` on the data branch.
2. **The test.** The benchmark cuts each paper into passages, on both
   sides. It gets an embedding of each passage and of each question
   from Workers AI, with `embeddingModel` and `embeddingDimensions`.
   The text of a passage for the embedding is the title line, the
   heading and the passage, as in section 5.3 of the MCP spec. The test
   ranks the papers for each question by their nearest passage.
3. **The counts.** The questions whose paper is in the first
   `searchDepth` papers. The questions whose nearest passage holds the
   quote.

**Where the result is:** the line "Search test" of the benchmark
report. It decides nothing.

**Limits:**

- It needs the secrets `CLOUDFLARE_ACCOUNT_ID` and
  `CLOUDFLARE_API_TOKEN`. Without them, or without questions, the
  report says "Not run".
- The search is among the papers of the benchmark list only, not among
  all papers.
- A heading is one line of a passage, so the signal of one fix is
  small.
- The test keeps no embedding. Each run makes them again.
- When the `embed` step is built, the passage sizes and the model must
  be the same in both places.

## 10. Measure 6: the gold set

**It answers:** how many of the parser's headings are real, and how
many real headings does it find? It is the only measure that finds a
heading that the parser missed.

**How it works.** The workflow `improve-gold.yml` makes gold sheets. A
gold sheet is an issue that lists the short lines of one paper. A
person ticks each real heading, writes the headings that the list does
not have, and ticks the last box. The sheets are for the random papers
of at most `goldPaperMostWords` words, until `goldPaperCount` sheets
exist.

Each benchmark run reads the finished sheets. It gives two numbers,
before and after:

- **Precision:** the share of the parser's headings on the sheets that
  are real.
- **Recall:** the share of the real headings that the parser found.

Each heading text of a paper counts once. A sheet holds the content
hash of its paper, as a label does, and it counts by the same rule.

**Where the result is:** the line "Gold sheets" of the benchmark
report.

**Limits:**

- A sheet counts only when a workflow made it, or an owner, a member or
  a collaborator, and its last box has a tick.
- Short papers only, so the numbers say little about long papers.
- A sheet costs some minutes of a person.

## 11. Measure 7: the Grafana fault rate

**It answers:** how many faults do the new papers of each day have?

**How it works.** The improve step sends its scorecard to Grafana at
each run. The board of the improve step has the panel "Fault rate by
SDK version": the faults for each 1,000 sections.

The scoreboard has the same rate, from the scorecards of the run
records. Grafana keeps 14 days on the Free plan. The ledger keeps every
run.

**Limits:** each SDK version is measured on other papers. So this rate
shows a trend, and it cannot compare two versions. The benchmark
compares them.

## 12. Measure 8: the release reach

**It answers:** how many papers does a release change, and how many
stored papers hold the text of the newest version?

**How it works.**

- **Before a release.** The line "Release cost" of the benchmark report
  gives the papers whose text changes, among all papers of the list and
  among the random papers alone. A paper that only one of the two
  versions can read counts as changed. The share among the random
  papers is the estimate for all stored papers. The `embed` step of the
  MCP spec will embed each changed paper again, so this is also a cost.
- **After a release.** `PIPELINE_ENV=development bun run
  store:read-release-reach` in `pipeline`
  counts the stored documents by the SDK version of their text. It
  counts each finished row, the pages of meetings too. It counts typed
  text and scan text apart, and it marks the version of the installed
  code. The versions come oldest first. A pre-release comes before its
  release, and `beta.2` comes before `beta.10`.

**Limits:** the count after a release measures the parse runs of the
owner, not the fix.

## 13. Measure 9: the model judge

**It answers:** what does a model say about each heading change?

**How it works.** The benchmark asks Jev if each listed heading change
is a heading. Jev is a model of TypeSafe that answers a fixed question
with a number. It gets the first `judgedHeadingCount` changes of the
tick list, one request for each.

The judge calls an added heading right when its number is
`judgeLeastProbability` or more. It calls a removed heading right when
its number is below that. The judge asks again after a reply with an
error. It stops when Jev refuses the key or cannot be reached. The
report says how many listed changes got no answer. When the judge
stopped before it asked Jev about each of them, the report also says
how many it did not ask about. The change at which Jev could not be
reached counts as asked.

**Where the result is:** the line "Model judge" of the benchmark
report says how many changes the judge calls right. The scoreboard says
how often the judge agrees with the person who ticked. The judge
decides nothing.

**Limits:**

- It needs the secret `JEV_API_KEY`. Without it, the report says "Not
  run".
- Nothing proves its answers yet. The share of agreement on the
  scoreboard is the proof, and it needs ticks of a person first.

## 14. Measure 10: the seeded test

**It answers:** does the agent find a fault that is known?

**How it works.**

1. **The seed case.** `bun run improve:seed:build <seed-id>
   <fix-commit> <list.json> <out-folder>` in `parser-sdk` makes it,
   from a commit that fixed a fault and the list of the run that found
   the fault. It writes `seed.patch` and `list.json`. The patch is the
   reverse of the fix in `src`, `test`, `corpus`, `README.md` and
   `AGENTS.md`. The owner saves both files under `seeds/<seed-id>/` on
   the data branch.
2. **The start.** The workflow `improve-seeded.yml` takes a `seed` and
   a `model`. It checks that the code with the seed still passes
   `make check`. Then it starts `improve-propose.yml` with the seed and
   with the commit that it checked. `improve-propose.yml` stops when it
   runs on another commit.
3. **The run.** The jobs `fetch`, `agent` and `measure` each plant the
   seed: the job applies the patch, and it makes the checkout a new
   repository with one commit. So the agent cannot read the fix in the
   history. The patch file is removed before the agent starts.

A seeded run reads no open proposal, takes no paper out of its list,
and opens no issue. Its record says that it is a seeded test.

**Where the result is:** the part "Seeded tests" of the scoreboard,
with the seed, the model, the result and the cost of each run.

**Limits:**

- Each case costs one agent run.
- A seed goes stale when later commits change the same lines. The
  builder and the workflow both say so.
- The list of a seed case must come from a run of a pipeline that
  names its config in the list.
- A later commit that describes the fix again can still tell the agent
  the answer. The seed puts back only the files of the fix commit.

## 15. How the three commands feed the measures

| Command | Path | Record in the run ledger |
| --- | --- | --- |
| `cloud:step:improve` | The start call, then `improve-propose.yml` | The job `record` |
| `dev:step:improve` | The same | The job `record` |
| `dev:step:local:improve` | The list file, then `improve:local:propose` | The script writes it to the run folder. The owner adds it with the printed command. |

All three end in the same proposal and the same pull request. So the
benchmark and the labels are the same for all three.

A local run needs the data branch. It fetches `origin/improve-data`,
and it uses the newer of that copy and the local branch. It stops when
no copy exists, or when the two copies have gone apart. It takes the
papers of the benchmark out of its list, as the workflow does.

## 16. Set-up that the owner does

Do the steps in this order.

1. Merge and push `improve/measures` in `pipeline` first. After the
   change in `parser-sdk`, a start list with no config name, with no
   gate values or with no workflow values is refused. A local config
   file that lists the `improve` part needs the five lines of
   `improve.gate` and the five lines of `improve.workflow` first,
   because a part of the local file replaces the whole part. A local
   file that lists the `parserBenchmark` part needs the line
   `replayWaitInSeconds`. Without these lines, each step stops when it
   starts.
2. In `parser-sdk`, push the data branch: `git push origin
   improve-data`. Do this before the next step, because the `fetch` job
   stops without the branch. The branch can be empty at first.
3. Merge and push `improve/measures` in `parser-sdk`.
4. Add the secrets `JEV_API_KEY`, `CLOUDFLARE_ACCOUNT_ID` and
   `CLOUDFLARE_API_TOKEN` in `parser-sdk`. Without them, the model
   judge and the search test do not run. The other measures do.
5. Make the benchmark list. In `pipeline`: `PIPELINE_ENV=development
   bun run store:read-paper-sample -- <file>`, with the config that the improve
   step runs with. In `parser-sdk`: `bun run improve:data:save
   benchmark.json <file>`, then `git push origin improve-data`. Make a
   new list after each change of the part `parserBenchmark`.
6. Start `improve-gold.yml`, and tick the sheets.
7. Start `improve-questions.yml`. Read the drafts in its artifact. Save
   them with `bun run improve:data:save questions.json <file>`, and
   push the data branch.
8. When the review in Linear has verdicts: `PIPELINE_ENV=development
   bun run store:read-review-labels -- <file>` in `pipeline`, then `bun run
   improve:data:save linear-labels.json <file>` in `parser-sdk`, and
   push the data branch. Do this again when new verdicts exist.
9. For a seeded test: make a seed case, save it, push the data branch,
   and start `improve-seeded.yml`.
10. Pin the ledger issue, after the first run made it. It has the
    label `improve-ledger`.

## 17. Decisions of the owner

The owner decided these on 13, 14 and 15 December 2026.

| Topic | Decision |
| --- | --- |
| The passage rule | One function of the parser SDK, `readPassages`. The caller gives the sizes, and the function holds none of its own. |
| The Linear verdicts | A dated copy may live in GitHub, for tests. |
| The data branch | The branch `improve-data` of `parser-sdk` holds the files that the agent must not read. |
| The run ledger | Comments on one GitHub issue. |
| The benchmark | 300 random papers, and up to 30 more for each check. It runs on each pull request that touches `src/`, and on each release tag. |
| The review record | It holds the heading and the SDK version. A review issue that was made before this change cannot be read. |
| The start list | It names its config. `parser-sdk` refuses a list with no config name. |
| The gate values | The five values of the gate rules are the part `improve.gate` of the pipeline config. The rules in `parser-sdk` hold none of the five, and `parser-sdk` refuses a start list that lacks one. |
| The workflow values | The two caps of proposals, the hold-out share, the table share and the wait of a replay are the part `improve.workflow` of the pipeline config. The benchmark has its own wait in `parserBenchmark`. The tools in `parser-sdk` hold none of them and have no command-line option for one. `parser-sdk` refuses a start list or a benchmark list that lacks one. The wait is in seconds. |
| The numbers that stay in `parser-sdk` | The numbers that the README of `parser-sdk` lists under "The workflow values" stay in `parser-sdk`. The pipeline config gets none of them. |

## 18. Limits

What the measures cover of the weak points of the loop:

| Weak point of the loop | What covers it |
| --- | --- |
| A failed gate result was a workflow file that GitHub deletes after 30 days. | The run ledger keeps each result. |
| The gate protects only headings with no fault. A patch that removes a real heading with a false flag counts as a gain. | The two heading guards of the benchmark, when a person labelled the heading. The tick list, for the changes of the patch. |
| The hold-out set of a run has 12 papers at most. | The benchmark, on 300 random papers. |
| Grafana measures each SDK version on other papers. | The benchmark, on the same papers. |
| The agent can read every file on `main`. | The data branch. |

What stays open:

- A paper that an agent saw before the benchmark list was made can be
  in the list.
- The pipeline config and the list can differ after a change of the
  config. The list wins, until the owner makes a new list.
- A seed case holds the start list of the run that it was made from,
  with the gate values and the workflow values of that day. After a
  change of `improve.gate` or of `improve.workflow`, a seeded test
  still works by the old values, until the owner makes the seed case
  again.
- The wait of a replay changes a result. A paper with no result in
  that time counts as failed: this can fail rule 3 of the gate, and it
  is a worse outcome in the benchmark.
- `parser-sdk` still holds these numbers, and the pipeline config has
  none of them. The owner decided on 15 December 2026 that they stay
  in `parser-sdk`. The README of `parser-sdk` lists them under "The
  workflow values":
  - The limits of the agent and the size limit of a raw file of the
    improve loop, fixed at the top of the two workflows: 250 turns, 20
    US dollars, 40 minutes and 20,000,000 bytes.
  - The time limit of each job, and the days that a workflow keeps its
    files, in each workflow file.
  - The scoreboard warns when the last 3 runs with an agent gave no
    proposal that passes the gate.
  - The bad-patch test of the benchmark has a known bad change that
    drops text. It keeps the first 0.9 of the words.
  - A request to a model has 3 or 4 tries, and waits 60 or 120 seconds
    for an answer. It waits 1 or 2 seconds before the second try, and
    the wait doubles before each try after it. This is true of the
    draft of the questions, of the model judge and of the search test.
  - A check has at most one open proposal. This is a rule of the code,
    not a value.
  - The check of the proposal files searches for the API key of the
    agent only when the key has 8 characters or more.
  - The prompt tells the agent to add one to three raw files to the
    corpus for each proposal.
  - Numbers that only bound a text, a list or the form of a file, such
    as the most rows of a table in a report.
- The config takes a hold-out share of 0 and of 1. With 0 the hold-out
  set is empty, so rule 8 of the gate has nothing to judge and passes.
  With 1 the work set is empty, so the agent does not start. The owner
  decides if the config must refuse them.
- The agent may make `mostRunProposals` proposals when fewer places
  are free. The gate measures each one, and the first ones that pass
  fill the free places. This costs agent money and gate time for a
  proposal that cannot become an issue in that run.
- The config does not check the start rule of the improve step against
  the two gate values of rule 7. With a start rule at or below them,
  the step starts a workflow that can stop before the agent starts.
- The SDK takes only a version of the form `1.2.3`. A pipeline that
  runs a pre-release version of the SDK sends a list that `parser-sdk`
  refuses.
- Google gives the embedding model a prefix for a question and one for
  a passage. The search test uses none, as the MCP spec has none yet.
  Section 16 of the MCP spec has this open point.
- `readPassages` reads the markdown of a document only. The words of a
  scanned page are in another file, so they are in no passage. Section
  5.3 of the MCP spec puts the scan words into the passages. The
  `embed` step must settle this. The benchmark list has typed papers
  only, so the numbers of the benchmark do not change with it.
- The review record holds no content hash. So the label tool uses the
  time of the read run, as section 7 says. A hash in the record would
  be exact.
- The scoreboard gives the proposals by check, and the cost by model.
  It does not give each number by check and by model together.

## 19. Not tested yet

- No workflow has run. `gh` and Docker are not installed where the
  code was built.
- No call went to GitHub, D1, R2, Linear, Jev, Workers AI or
  OpenRouter. Unit tests with made-up replies check each tool.
- `store:read-review-labels` has not read a real Linear team.
- `store:read-paper-sample` and `store:read-release-reach` have not
  read the stores in the cloud. They ran on a local test database with
  12 papers. After the last changes to them, only their unit tests ran.
- The replay time of the benchmark list on a GitHub runner is not
  measured. The `replay` job stops after 240 minutes.
- No seed case exists, so no seeded test has run.
- Every start value of section 4 is a first guess.
- The scores of section 20 are a judgment, not a measured value.

## 20. How the ten were chosen

The ten come from 20 rounds of work on 13 December 2026, before the
build. Each round removed the weakest of three ideas, and a new idea
took its place. The reasons in this section say what was true then.

### 20.1 The tests

Rounds 1 to 10 used five tests:

1. Truth: does the number follow real quality?
2. Link: can it name the run or the fix?
3. Store: GitHub first, no new D1 table.
4. Cost: person time, money, new secrets.
5. Reach: does it work for all three commands?

Rounds 11 to 20 added four tests from the MCP spec:

6. Unit: does it count words and passages, as search will?
7. Release cost: does it count the papers to embed again?
8. Limits: no new table in `govbase`, no copy of paper text, no request
   to a council site.
9. Timing: does it work before the `embed` step exists, and after?

### 20.2 Rounds 1 to 10

The start three were:

- **Gate score:** the gate's own numbers on each proposal.
- **Grafana fault rate:** the faults for each section, by SDK version.
- **Review share:** the share of flagged faults that a person confirms
  in Linear.

| Round | Removed | Why it was the weakest | Came in |
| --- | --- | --- | --- |
| 1 | Gate score | Every issue passed the gate, so it always says "pass". | Run ledger: a kept record of each run |
| 2 | Grafana fault rate | Different papers for each version. 14 days of memory. | Target re-check: parse a fix's own target papers again |
| 3 | Target re-check | Its papers were picked for their faults. It repeats the gate. | Fixed benchmark set: the same random papers, before and after |
| 4 | Review share | It measures the checks, not the fixes. | Cost for each fix |
| 5 | Cost for each fix | It is three fields of the ledger. Now part of the run ledger. | Fix survival: fixes that are not undone later |
| 6 | Fix survival | It needs months and many fixes. Now one line of the ledger. | Reader numbers: the two aims of the design |
| 7 | Reader numbers | On production they have Grafana's fault. Now numbers of the benchmark. | Model judge: a model such as Jev rates the split |
| 8 | Model judge | A new answer on each run. It costs money and needs a new secret. | Gold set: a person marks every true heading |
| 9 | Gold set | Too much person time before the first number. One paper has 371,027 words. | Seeded test: put a known fault back |
| 10 | Seeded test | Each case costs an agent run. | Verdict set: Linear verdicts, replayed as tests |

After round 10: run ledger, fixed benchmark set, verdict set.

### 20.3 Rounds 11 to 20, with the MCP spec in mind

What the MCP spec changes for this work:

- **Headings get a second user.** The planned `embed` step starts a
  passage at a heading. It also puts the section heading into the text
  of each passage (MCP spec 5.3). So one wrong heading goes into every
  passage under it.
- **The unit changes.** In the sample of the improve design (its
  section 5.2), 79 sections of more than 5,000 words hold 49% of all
  words. They are 79 of about 1,800 faults. A count of faults says
  `repeat` matters most. A count of words says `oversize` matters most.
  Example: `THEACCOUNTINGSTATEMENTS` has 94,540 words under it, so
  about 315 passages get that heading.
- **A fix now has a cost.** A paper whose text changes is embedded
  again (MCP spec 5.5). More passages make the Vectorize bill larger
  (MCP spec 5.8).
- **Production search gives no signal.** A usage event of the MCP
  server holds no input of a tool.

| Round | Removed | Why it was the weakest | Came in |
| --- | --- | --- | --- |
| 11 | Fixed benchmark set, first form | It counts sections. Search will use passages. | Passage benchmark: the same papers, counted in words and passages |
| 12 | Verdict set, Linear only | No verdict exists yet. The agent can read a label file in the repository. | Search test: fixed questions, does search find the right passage |
| 13 | Search test | A heading is one line of a passage, so the signal is small. | Search use numbers: the usage events of the MCP server |
| 14 | Search use numbers | An event holds no search words and no paper id. | Embed counts: papers embedded again after a release |
| 15 | Embed counts | True numbers, but too late to stop a bad fix. | Embedding drift: how far a paper's search numbers move |
| 16 | Embedding drift | It shows a change, not if the change is good. | Agent task test: an agent answers fixed questions |
| 17 | Agent task test | It costs model money. The result changes with the agent's model. | Release reach: the share of papers on the newest SDK version |
| 18 | Release reach | It measures the owner's parse run, not the fix. | Bad-patch test: known bad changes must fail |
| 19 | Bad-patch test | It tests the gate and the benchmark, not a fix. Now the self-test of the benchmark. | Tick-box audit: a person ticks wrong heading changes on the pull request |
| 20 | Tick-box audit alone | It sees only what a patch changed. | Truth set: the ticks and the Linear verdicts together |

After round 20: run ledger, passage benchmark, truth set.

### 20.4 The ranked list

The rounds named 23 ideas. Eight of them are parts of the first three,
so they have no rank of their own. That leaves 15 options. The first
ten are the ten measures.

| Rank | Option | Power | Fit | Score | Why it has this rank |
| --- | --- | --- | --- | --- | --- |
| 1 | Passage benchmark | 8 | 7 | 100% | It answers the main question: did the text get better? It also counts harm and the cost of a release. |
| 2 | Run ledger | 6 | 9 | 96% | The only measure of the loop itself. It is cheap, and it works from the first run. |
| 3 | Truth set | 7 | 7 | 88% | The only truth from a person. It needs the benchmark, and some minutes of a person. |
| 4 | Bad-patch test | 4 | 9 | 64% | Known answers, and almost no cost. It tests the gate and the benchmark, not a fix. |
| 5 | Search test | 5 | 5 | 45% | The real test for search. A heading is one line of a passage. |
| 6 | Gold set | 8 | 3 | 43% | The truest measure, and the only one that finds a missed heading. It costs the time of a person. |
| 7 | Grafana fault rate | 3 | 8 | 43% | Free, and it covers all new papers. Different papers for each version, and 14 days of memory. |
| 8 | Release reach | 2 | 9 | 32% | One count. It shows if a fix reached the papers. It measures the parse run, not the fix. |
| 9 | Model judge | 4 | 4 | 29% | It can judge what no check flags. Nothing proves its answers yet, and they change from run to run. |
| 10 | Seeded test | 5 | 3 | 27% | A true benchmark of the agent. Each case costs an agent run. |

How the score is made:

- The score is a judgment. It is not a measured value, because no run
  data exists.
- **Power**, 0 to 10: how much of the question the option answers, and
  how true its answer is. It comes from tests 1, 2, 6 and 7.
- **Fit**, 0 to 10: how well this project can run the option. It comes
  from tests 3, 4, 5, 8 and 9.
- **Score**: power times fit, as a share of the best option.
- Ranks 6 and 7 have the same score. The gold set comes first, because
  its power is higher.

The five options after the first ten are not built:

| Rank | Option | Power | Fit | Score |
| --- | --- | --- | --- | --- |
| 11 | Embed counts | 2 | 6 | 21% |
| 12 | Target re-check | 2 | 5 | 18% |
| 13 | Agent task test | 4 | 2 | 14% |
| 14 | Embedding drift | 1 | 4 | 7% |
| 15 | Search use numbers | 1 | 3 | 5% |

The eight ideas that are parts of the first three:

| Idea | Now part of |
| --- | --- |
| Fixed benchmark set | Passage benchmark: it is the new form. |
| Reader numbers | Passage benchmark: the word numbers. |
| Gate score | Run ledger: fields of each record. |
| Cost for each fix | Run ledger: a line of the scoreboard. |
| Fix survival | Run ledger: a line of the scoreboard. |
| Review share | Truth set: the same Linear verdicts. |
| Verdict set | Truth set: one of its two feeders. |
| Tick-box audit | Truth set: one of its two feeders. |

## 21. Sources

Read on 13 December 2026.

- [GitHub: Actions settings for a repository, retention](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
- [Grafana Cloud pricing, retention of the Free plan](https://grafana.com/pricing/)
- [OpenRouter: credit and rate limits, the key endpoint](https://openrouter.ai/docs/api_reference/limits)
- [Linear: API and webhooks, key permissions](https://linear.app/docs/api-and-webhooks)
- [github-limits, a community list of GitHub limits](https://github.com/dead-claudia/github-limits)
