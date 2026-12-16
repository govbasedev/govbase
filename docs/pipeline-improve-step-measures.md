# Improve step: how it is measured

Status: built on 14 December 2026. No measure has run on real data
yet. Section 17 says what is not tested.

This document says how the improve step of the pipeline is measured.
It answers two questions:

- How well does the step work?
- Did a code change that the step made in the parser SDK help or harm?

Ten measures answer them. Sections 5 to 14 have one measure each. All
results live in GitHub.

Other documents:

- The commands and the config fields: the `README.md` of `parser-sdk`
  ("Improve loop") and of `pipeline` ("The measures").
- The owner's steps: `docs/pipeline-improve-run-book.md`.
- The report of the build:
  `docs/pipeline-improve-step-measures-report.md`.

Words used in this file:

- **Check**: one of seven rules that a section or a paper must meet.
- **Fault**: a section or a paper that fails a check.
- **Proposal**: a code change for `parser-sdk` that the agent, an AI
  program, suggests.
- **Gate**: the rules that a proposal must pass before it becomes a
  GitHub issue.
- **Replay**: to parse the same raw file again.
- **Passage**: a part of a paper of about 300 words. Search will find
  passages.
- **Label**: a mark of a person on one heading: real, or not a heading.
- **Guard**: a rule of the benchmark. When it fails, the result is
  `worse`.
- **Ledger**: one GitHub issue with a record of each run. Its text is
  the **scoreboard**, which shows the totals.

---

## 1. The ten measures

| Rank | Measure | It answers |
| --- | --- | --- |
| 1 | Passage benchmark | Did this code change make the text better, on papers that nobody picked? |
| 2 | Run ledger | How well does the loop work? |
| 3 | Truth set | Is the gain real, by the word of a person? |
| 4 | Bad-patch test | Can the benchmark see a bad change? |
| 5 | Search test | Does search find the right paper and passage? |
| 6 | Gold set | How many of the parser's headings are real? How many real headings does it find? |
| 7 | Grafana fault rate | How many faults do the new papers of each day have? |
| 8 | Release reach | How many papers does a release change? How many hold the new text? |
| 9 | Model judge | What does a model say about each heading change? |
| 10 | Seeded test | Does the agent find a fault that is known? |

The rank is a judgment, not a measured value. It weighs how much of
the question a measure answers, and how well this project can run it.

Measures 1, 3, 4, 5, 6, 8 and 9 run together, in the workflow
`benchmark.yml`. Its report has one line or one table for each. The
results of measures 2, 7 and 10 are on the scoreboard.

## 2. What counts as success and failure

| Level | Success | Failure |
| --- | --- | --- |
| Run | One proposal or more passes the gate. | Any other end of the run. |
| Proposal | The owner accepts it, and its pull request is merged. | The owner declines it, or the implement run fails. |
| Fix | The benchmark says `better`, and no guard fails. | The benchmark says `worse`. |
| Loop | The share of words under a good heading goes up at each release. | No change after several merged fixes, or the cost of each fix rises. |

`same` is not a failure. It is common for a narrow fix, because random
papers may not hold its fault.

## 3. Where the data lives

| Place | What it holds |
| --- | --- |
| The ledger issue in `parser-sdk`, label `improve-ledger` | One comment for each improve run and each release. |
| A pull request in `parser-sdk` | The benchmark report, with its tick list. |
| Issues in `parser-sdk`, label `improve-gold` | One gold sheet each. |
| The data branch, `improve-data` of `parser-sdk` | `benchmark.json`, `linear-labels.json`, `questions.json` and `seeds/<seed-id>/`. |

The agent cannot read the data branch. The agent also never works on a
paper that measures it: `improve-propose.yml` takes each paper of
`benchmark.json` and of `linear-labels.json` out of the list of a run.

`bun run improve:data:save <path on the branch> <file>` commits one
file to the local data branch. The owner pushes the branch.

## 4. The values and the benchmark list

**The values.** The parser SDK holds no tuning value. Each size, count,
share, wait and model name is in the pipeline config. The pipeline
README lists each field.

- `parserBenchmark` holds the values of the benchmark. The SDK gets
  them in the benchmark list.
- `improve.gate` holds the five values of the gate rules.
  `improve.workflow` holds five more, such as the caps of proposals.
  The SDK gets both in the start list of a run.

`parser-sdk` refuses a list with a value that is missing or wrong.
Every start value is a first guess, because no run data exists.

**The benchmark list.** `PIPELINE_ENV=development bun run
store:read-paper-sample -- <out file>` in `pipeline` writes it.

1. It takes each paper with a finished parse and no scanned page,
   because a replay runs no OCR.
2. It puts the papers in a fixed order, from the hash of the seed and
   the document id. The same seed and papers give the same list.
3. The first 300 papers are the random part. Nobody picked them.
4. For each check, it adds up to 30 other papers with a fault of that
   check. Rare faults need this.

The file holds the values and the content hash of each paper. So a
later change of the config does not change a result. The owner saves
it as `benchmark.json` on the data branch, and makes a new list after
each change of `parserBenchmark`.

## 5. Measure 1: the passage benchmark

**When it runs.** `benchmark.yml` in `parser-sdk` runs for a pull
request that changes `src/`, `package.json` or `bun.lock`, for a pushed
tag `v*`, and by hand.

**How it works.**

- The job `fetch` gets the raw files from R2. It leaves out a paper
  whose bytes do not have the content hash of the list.
- The job `replay` has no secret. It parses each file with the code
  before the change, and then with the code after the change.
- The job `report` builds the sections, the faults and the passages
  again from each text, with one copy of the code. So both sides get
  the same ruler. It counts only the papers that both versions read.

**The result is one word:**

- `worse`: a guard fails, the faults rise, or one of two shares of
  words rises. The two shares are the words under a heading with a
  fault, and the words under no heading.
- `better`: none of these happened, and the faults fall or one of the
  two shares falls.
- `same`: no change.

**The guards:**

- A word of a paper is lost.
- The words of a paper changed too much to count.
- A paper has a worse outcome, such as `unread` after `read`.
- The parse is slower than `mostSlowerShare` allows.
- A heading that a person called real is lost.
- A heading that a person called false is back.

**Where the result is:** one comment on the pull request, or on the
ledger issue for a release tag. The job fails when the result is
`worse`, or when the self-test of section 8 fails.

**Limits:**

- A pull request from a fork is not measured.
- A runner of GitHub is shared, so the time guard can fail by chance.
  Then run the benchmark again, or raise `mostSlowerShare`.

## 6. Measure 2: the run ledger

**How it works.** The last job of `improve-propose.yml`, `record`,
writes the record of the run as one comment on the ledger issue. It
runs also when another job failed. The record holds the config name,
the model, the SDK version, the result, the cost of the agent, and the
gate rules that each proposal failed.

The result of a run is one word: `passed`, `gate-failed`,
`no-proposal`, `refused`, `stopped`, `not-run` or `failed`.

**The scoreboard.** Only `improve-scoreboard.yml` writes it. It reads
every record, proposal issue and pull request, and writes the text of
the ledger issue again. It shows:

- the runs by result, with a warning when the last three runs gave no
  proposal that passes,
- the proposals by check, and how often each gate rule failed,
- the decisions of the owner, and the cost by model,
- the fault rate by SDK version, the seeded tests, and the benchmark
  result of each release.

**Limits:**

- A local run, `dev:step:local:improve`, has no turns and no cost. It
  prints the command that adds its record to the ledger.
- The dollars are the estimate of Claude Code, not the bill of
  OpenRouter.

## 7. Measure 3: the truth set

The checks are rules, not the truth. A label of a person is the truth.

**How it works.** Labels come from two places:

1. **Ticks on the pull request.** The benchmark report lists headings
   that the new code removed or added. A person ticks each change that
   is wrong, and then ticks the last box. A change with no tick counts
   as right.
2. **Verdicts in Linear.** `PIPELINE_ENV=development bun run
   store:read-review-labels -- <out file>` in `pipeline` writes one
   label for each decided review. The owner saves the file as
   `linear-labels.json` on the data branch.

Each benchmark run joins the two, and replays the labelled papers too.
The two heading guards use the labels. A label holds the content hash
of its paper. It counts only when the replayed file has that hash.

**Limits:**

- Ticks cover only what a patch changed. Verdicts cover only flagged
  sections. The gold set covers a wrong heading that no check flags.
- The pipeline tool compares the start times of the read run and the
  parse run of a paper. This is exact only while the two do not work
  at the same time. The chain of `cloud:run` is safe.

## 8. Measure 4: the bad-patch test

**How it works.** Each benchmark run tests itself. It makes three known
bad changes to the text of the code before the change:

- one turns headings into plain lines,
- one drops the text at the end of each paper,
- one turns short plain lines into headings.

The benchmark must call each of the three `worse`. When it does not,
the job fails, and its result is not to be trusted.

**Limits:** it tests the benchmark, not a fix.

## 9. Measure 5: the search test

**How it works.**

1. The workflow `improve-questions.yml` drafts the questions. A model
   writes one question and the quote that answers it, for a passage of
   a random paper. A person reads the drafts and saves them.
2. The benchmark gets an embedding of each passage and each question
   from Workers AI. An embedding is the list of numbers that search
   uses for one text. The test ranks the papers for each question by
   their nearest passage, before the change and after it.
3. It counts the questions whose paper is in the first `searchDepth`
   papers, and those whose nearest passage holds the quote.

The result decides nothing.

**Limits:**

- It needs the secrets `CLOUDFLARE_ACCOUNT_ID` and
  `CLOUDFLARE_API_TOKEN`. Without them, the report says "Not run".
- A heading is one line of a passage, so the signal of one fix is
  small.

## 10. Measure 6: the gold set

It is the only measure that finds a heading that the parser missed.

**How it works.** The workflow `improve-gold.yml` makes gold sheets. A
gold sheet is an issue that lists the short lines of one paper. A
person ticks each real heading, writes the headings that the list does
not have, and ticks the last box. Each benchmark run reads the
finished sheets and gives two numbers, before and after:

- **Precision:** the share of the parser's headings that are real.
- **Recall:** the share of the real headings that the parser found.

**Limits:** the sheets are for short papers only, and each one costs
some minutes of a person.

## 11. Measure 7: the Grafana fault rate

**How it works.** The improve step sends its scorecard to Grafana at
each run. The panel "Fault rate by SDK version" shows the faults for
each 1,000 sections. The scoreboard has the same rate. Grafana keeps
14 days. The ledger keeps every run.

**Limits:** each SDK version is measured on other papers. So this rate
shows a trend, and it cannot compare two versions.

## 12. Measure 8: the release reach

**How it works.**

- **Before a release.** The line "Release cost" of the benchmark report
  gives the papers whose text changes. The planned `embed` step will
  embed each changed paper again, so this is also a cost.
- **After a release.** `PIPELINE_ENV=development bun run
  store:read-release-reach` in `pipeline` counts the stored documents
  by the SDK version of their text.

## 13. Measure 9: the model judge

**How it works.** The benchmark asks Jev if each listed heading change
is a heading. Jev is a model of TypeSafe that answers a fixed question
with a number. The report says how many changes the judge calls right.
The scoreboard says how often the judge agrees with the person who
ticked. The judge decides nothing.

**Limits:** it needs the secret `JEV_API_KEY`. Nothing proves its
answers yet. The share of agreement is the proof, and it needs ticks of
a person first.

## 14. Measure 10: the seeded test

**How it works.**

1. `bun run improve:seed:build <seed-id> <fix-commit> <list.json>
   <out-folder>` in `parser-sdk` makes a seed case: a past fault that
   the test puts back into the code. The owner saves it under
   `seeds/<seed-id>/` on the data branch.
2. The workflow `improve-seeded.yml` takes a `seed` and a `model`,
   and starts `improve-propose.yml`.
3. Each job applies the reverse of the fix, and makes the checkout a
   new repository with one commit. So the agent cannot read the fix in
   the history.

A seeded run opens no issue.

**Limits:**

- Each case costs one agent run.
- A seed goes stale when later commits change the same lines, or when
  the gate values or the workflow values change.

## 15. Set-up that the owner does

`docs/pipeline-improve-run-book.md` has the steps. Two rules:

1. Push `pipeline` and the data branch before `parser-sdk`.
   `parser-sdk` refuses a start list with no gate values or no
   workflow values.
2. A local config file that lists the `improve` part needs the lines
   of `improve.gate` and `improve.workflow`. One that lists
   `parserBenchmark` needs `replayWaitInSeconds`. Without them, each
   step stops when it starts.

## 16. Open points

Section 6 of the report has more, such as the two ends of the hold-out
share.

- A paper that an agent saw before the benchmark list was made can be
  in the list.
- Some numbers stay in `parser-sdk`, by the owner's decision of 15
  December 2026, such as the limits of the agent. The README of
  `parser-sdk` lists them under "The workflow values".
- `readPassages` reads the markdown of a document only, so the words
  of a scanned page are in no passage. The MCP spec puts them in. The
  `embed` step must settle this.

## 17. Not tested yet

- No workflow has run. `gh` and Docker are not installed where the
  code was built.
- No call went to GitHub, D1, R2, Linear, Jev, Workers AI or
  OpenRouter. Unit tests with made-up replies check each tool.
- The replay time of the benchmark list on a GitHub runner is not
  measured. The `replay` job stops after 240 minutes.
- No seed case exists, so no seeded test has run.
