# Improve loop: how it is measured

Status: built on 17 December 2026. No measure has run on real data
yet. Section 15 says what is not tested.

This document says how the improve loop is measured. The loop is in
`docs/improve-by-mcp-events.md`. In short: a Claude Code session on the
owner's Mac reports the faults of a parsed paper as a GitHub issue. A
person approves the issue. A session then writes a fix. The fix becomes
a pull request only when it passes the gate.

This document answers two questions:

- How well does the loop work?
- Did a fix in the parser SDK help or harm?

Eight measures answer them. Sections 5 to 12 have one measure each.
The results live in GitHub. The one exception is the count of the
release reach after a release: a pipeline tool prints it.

Other documents:

- The loop and the owner's set-up: `docs/improve-by-mcp-events.md`.
- The commands and the config fields: the `README.md` of `parser-sdk`
  ("Improve loop") and of `pipeline` ("Parser benchmark").
- The steps to use the measures: `docs/pipeline-improve-run-book.md`.

Words used in this file:

- **Session**: a Claude Code session on the owner's Mac.
- **Check**: one of seven rules that a section or a paper must meet.
- **Fault**: a section or a paper that fails a check.
- **Fault report**: a GitHub issue in `parser-sdk` with the label
  `parser-fault`. A session writes it. It ends with a hidden data
  block, `<!-- govbase-fault-report {...} -->`. The block names the
  papers and the check.
- **Fix**: a code change for `parser-sdk` that a session writes for an
  approved fault report, on the branch `fix/issue-<n>`.
- **Gate**: the rules that a fix must pass before it becomes a pull
  request. It runs in Docker on the Mac.
- **Replay**: to parse the same raw file again.
- **Passage**: a part of a paper of about 300 words. Search will find
  passages.
- **Truth label**: a mark of a person on one heading: real, or not a
  heading. A GitHub label, such as `implement`, is a different thing:
  a tag on an issue.
- **Guard**: a rule of the benchmark. When it fails, the result is
  `worse`.
- **Ledger**: the GitHub issue with the label `improve-ledger`. Its
  comments hold the benchmark report of each release. Its text is the
  **scoreboard**, which shows the totals.

---

## 1. The eight measures

| Rank | Measure | It answers |
| --- | --- | --- |
| 1 | Passage benchmark | Did this code change make the text better, on papers that nobody picked? |
| 2 | Scoreboard | How well does the loop work? |
| 3 | Truth set | Is the gain real, by the word of a person? |
| 4 | Bad-patch test | Can the benchmark see a bad change? |
| 5 | Search test | Does search find the right paper and passage? |
| 6 | Gold set | How many of the parser's headings are real? How many real headings does it find? |
| 7 | Release reach | How many papers does a release change? How many hold the new text? |
| 8 | Model judge | What does a model say about each heading change? |

The rank is a judgment, not a measured value. It weighs how much of
the question a measure answers, and how well this project can run it.

Measures 1, 3, 4, 5, 6, 7 and 8 run together, in the workflow
`benchmark.yml`. Its report has one line or one table for each.
Measure 2 is the scoreboard. Measure 7 also has a pipeline tool for the
time after a release.

## 2. What counts as success and failure

| Level | Success | Failure |
| --- | --- | --- |
| Report | A person approves it. | A person declines it. |
| Fix | The gate passes, and the pull request is merged. | The gate fails, or a person later marks the fix `undone`. |
| Benchmark | The result is `better`, and no guard fails. | The result is `worse`. |
| Loop | The share of words under a good heading goes up at each release. | No change after several merged fixes. |

A person approves a report with the label `implement`. A person
declines a report when they close it as not planned.

`same` is not a failure. It is common for a narrow fix, because random
papers may not hold its fault.

## 3. Where the data lives

| Place | What it holds |
| --- | --- |
| Issues in `parser-sdk`, label `parser-fault` | One fault report each, with its data block. A comment of the session gives the result of the gate. The labels `implement` and `undone` are the marks of a person. |
| A pull request in `parser-sdk`, from a branch `fix/issue-<n>` | The benchmark report, with its tick list. |
| The ledger issue in `parser-sdk`, label `improve-ledger` | One comment for each release. Its text is the scoreboard. |
| Issues in `parser-sdk`, label `improve-gold` | One gold sheet each. |
| The data branch, `improve-data` of `parser-sdk` | `benchmark.json` and `questions.json`. |

`bun run improve:data:save <path on the branch> <file>` commits one
file to the local data branch. The owner pushes the branch. The gate
and the workflows read the copy on GitHub.

## 4. The values and the benchmark list

**The values.** A tuning value is a number that a person may change to
make a rule more or less strict. The parser SDK holds no tuning value.
It holds only the numbers that its README lists under "The numbers that
the SDK holds".

The pipeline config part `parserBenchmark` holds every value of the
benchmark and of the gate. The pipeline README lists each field. The
judge model is `jev.model`, from another part of the config.

- The sample tool picks the papers with `seed`, `randomPaperCount`,
  `checkPaperCount`, `mostReadPapers` and `papersAtOnce`.
- It writes the seed, the seven `limits` of the checks and the other
  fields, in `values`, into `benchmark.json`. Among them are the values
  of the gate: `leastFaultDrop`, `leastFaultDocuments`,
  `mostCorpusFileBytes`, `mostSlowerShare` and `mostWordEdits`. The
  gate and the benchmark also take `mostRawBytes` and
  `replayWaitInSeconds` from there.

The gate and the benchmark read their values only from
`benchmark.json`. `parser-sdk` refuses a list with a value that is
missing or wrong. Each value is a first guess, because no measure has
run on real data. To change a value, change it in the pipeline config,
and save a new list on the data branch.

**The benchmark list.** `PIPELINE_ENV=development bun run
store:read-paper-sample -- <out file>` in `pipeline` writes it.

1. It takes each paper with a finished parse and no scanned page,
   because a replay runs no OCR.
2. It puts the papers in a fixed order, from the hash of the seed and
   the document id. The same seed and papers give the same list.
3. It reads the text of the first `mostReadPapers` papers of that
   order, `papersAtOnce` at once.
4. The first `randomPaperCount` papers that it read are the random
   part. Nobody picked them.
5. For each check, it adds up to `checkPaperCount` other papers with a
   fault of that check. Rare faults need this.

The file holds the values and the content hash of each paper. So a
later change of the config does not change a result. The owner saves
it as `benchmark.json` on the data branch, and makes a new list after
each change of `parserBenchmark`.

## 5. Measure 1: the passage benchmark

**When it runs.** `benchmark.yml` in `parser-sdk` runs:

- for a pull request from a branch of this repository that changes
  `src/`, `package.json` or `bun.lock`, such as the pull request of a
  fix,
- for a pushed release tag `v*`, against the release tag before it,
- by hand, with a `base` and a `head`.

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
ledger issue for a release tag. The job fails when the self-test of
section 8 fails. On a pull request, it also fails when the result is
`worse`.

**Limits:**

- A pull request from a fork is not measured.
- A runner of GitHub is shared, so the time guard can fail by chance.
  Then run the benchmark again, or raise `mostSlowerShare`.

## 6. Measure 2: the scoreboard

**How it works.** Only the workflow `improve-scoreboard.yml` writes the
scoreboard. It reads every comment, every fault report and every pull
request. Then it writes the text of the ledger issue again. It starts:

- when a fault report gets or loses a label, is closed, or is opened
  again,
- when a pull request from a branch `fix/issue-<n>` is opened or
  closed,
- after the benchmark of a release,
- by hand.

The scoreboard shows:

- the fault reports by check, with the counts approved, declined,
  waiting, merged and undone,
- the mean days from a report to its decision, and from a report to
  the merge of its fix,
- the heading changes that a person read, and how often the model
  judge agrees with the person,
- the benchmark result of each release.

**How it counts.**

- A report gets its check from its data block. A report with no check
  of the SDK counts in the row `no SDK check`.
- An approved report has the label `implement`, or a pull request from
  its branch `fix/issue-<n>`. Its decision counts from that pull
  request.
- A declined report is closed as not planned.
- A waiting report is open, with no `implement` and no pull request.
- A merged fix that a person later finds wrong gets the label `undone`
  on its fault report.
- A comment counts only when a workflow, an owner, a member or a
  collaborator of the repository wrote it.

**Limits:**

- A tick in a benchmark report does not start the workflow. The tick
  counts at the next start.
- It reads at most 5,000 fault reports and 5,000 pull requests. It
  warns when a list is that long.

## 7. Measure 3: the truth set

The checks are rules, not the truth. A truth label of a person is the
truth.

**How it works.** Truth labels come only from the ticks on the
benchmark report of a pull request. The report lists up to
`tickedHeadingCount` headings that the new code removed or added. A
person ticks each change that is wrong, and then ticks the last box. A
change with no tick counts as right. The ticks count only after the
last box has a tick.

Each benchmark run reads the ticks, and replays the labelled papers
too. The two heading guards use the truth labels. A heading with two
different labels is left out. A label holds the content hash of its
paper. It counts only when the replayed file has that hash.

**Limits:**

- Ticks cover only the headings that a fix changed. The gold set
  (section 10) covers the other headings.
- Tick the newest report. The benchmark deletes its older reports that
  have no tick, and a tick made during that delete is lost.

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
   a random paper. A person reads the drafts and saves them as
   `questions.json`.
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

**Limits:** the sheets are for short papers only, of at most
`goldPaperMostWords` words. Each sheet takes some minutes of a person.

## 11. Measure 7: the release reach

**How it works.**

- **Before a release.** The line "Release cost" of the benchmark
  report gives the papers whose text changes. It gives the count of
  all papers, and of the random papers alone. The share among the
  random papers is the estimate for the stored papers. The planned
  `embed` step embeds a paper again when its text changes, so this is
  also a cost.
- **After a release.** `PIPELINE_ENV=development bun run
  store:read-release-reach` in `pipeline` counts the stored documents
  by the SDK version of their text. A document is parsed once. So a
  release reaches an old document only after
  `store:remove-document-rows`.

## 12. Measure 8: the model judge

**How it works.** The benchmark asks Jev if each listed heading change
is a heading. Jev is a model of TypeSafe that answers a fixed question
with a number. The report says how many changes the judge calls right.
The scoreboard says how often the judge agrees with the person who
ticked. The judge decides nothing.

**Limits:** it needs the secret `JEV_API_KEY`. Nothing proves its
answers yet. The share of agreement is the proof, and it needs ticks of
a person first.

## 13. Set-up that the owner does

The set-up of the loop and of the measures is **The owner's steps** in
`docs/improve-by-mcp-events.md`. Do the steps in their order.
`docs/pipeline-improve-run-book.md` has the steps to use the measures
after the set-up.

## 14. Open points

- A paper of the benchmark list can be one that a session saw before,
  in a fault report. Nothing keeps the two apart. A session also reads
  `benchmark.json` for the gate, and the gate copies the random papers
  of the list to the Mac.
- Some numbers stay in `parser-sdk`, by the owner's decision of 15
  December 2026, such as the time limit of each job. The README of
  `parser-sdk` lists them under "The numbers that the SDK holds".
- `readPassages` reads the markdown of a document only, so the words
  of a scanned page are in no passage. The MCP spec puts them in. The
  `embed` step must settle this.
- The bar of the gate for a small issue is not decided. Rule 7 of the
  gate asks that the faults of the check fall by `leastFaultDrop`, in
  `leastFaultDocuments` papers. When the papers of an issue have fewer
  faults or fewer papers than that, the bar is the smaller count. So
  the fix of a small issue must remove all of its faults. The fix of a
  large issue passes with a drop of `leastFaultDrop`.

## 15. Not tested yet

- No workflow has run.
- No Docker gate has run. Docker cannot run where the code was built,
  so only the parts of the Docker gate have tests.
- No call went to GitHub, D1, R2, Jev, Workers AI or OpenRouter. Unit
  tests with made-up replies check the tools.
- The replay time of the benchmark list on a GitHub runner is not
  measured. The `replay` job stops after 240 minutes.
