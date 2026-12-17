# Improve loop run book

These are the steps that a person follows to use the measures of the
improve loop. Do the sections in order.

- The set-up of the loop itself is **The owner's steps** in
  `docs/improve-by-mcp-events.md`. Do it first.
- The measures are in `docs/pipeline-improve-step-measures.md`.

A clean `main` is a `main` branch with no change that is not committed.

## 1. Tools

On the Mac:

- Install `gh`: `brew install gh`, then `gh auth login`.
- Install Docker Desktop, and start it. The gate of a fix runs in
  Docker.
- Install Bun. The workflows and the Docker gate use Bun 1.4.2.

## 2. GitHub settings of parser-sdk

In Settings, Secrets and variables, Actions, check that each secret
exists. Add each one that does not.

| Secret | What it is | Used by |
| --- | --- | --- |
| `R2_ENDPOINT`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | An R2 API token that can only read the bucket `govbase`. | `benchmark.yml`, `improve-gold.yml`, `improve-questions.yml` |
| `OPENROUTER_API_KEY` | An OpenRouter API key with a credit limit. | `improve-questions.yml` |
| `JEV_API_KEY` | A TypeSafe API key for the model Jev. With no key, the model judge does not run. | `benchmark.yml` |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | A Cloudflare account id, and an API token that can run Workers AI. With none, the search test does not run. | `benchmark.yml` |

`improve-scoreboard.yml` needs no secret. No workflow reads a variable.

Also:

- The labels `parser-fault`, `implement` and `undone` are step 5 of the
  owner's steps. The workflows make the labels `improve-gold` and
  `improve-ledger` themselves.
- The first run of `improve-scoreboard.yml`, or of the benchmark of a
  release, makes the issue "Improve ledger". Pin it. No workflow pins
  it.

## 3. Fill the measures

Do this after the owner's steps. Step 3 there puts the first benchmark
list on the data branch.

1. **The benchmark list.** Make it again after each change of
   `parserBenchmark` in the pipeline config.
   1. In `apps/pipeline`: `PIPELINE_ENV=development bun run
      store:read-paper-sample -- $HOME/benchmark.json`. Good: "The list
      holds N papers".
   2. In `apps/parser-sdk`: `bun run improve:data:save benchmark.json
      $HOME/benchmark.json`, then `git push origin improve-data`.
      "Join them first" means that the two copies of the branch
      differ: run the command that it prints.
2. **The gold set.** Run `improve-gold.yml` in the Actions tab. In each
   `improve-gold` issue, tick each real heading. Write each heading
   that the list does not have between the two marks of the sheet.
   Then tick the last box.
3. **The questions.** Run `improve-questions.yml`. Download and unzip
   the artifact `questions-<run id>`. Remove the poor questions. Then,
   in `apps/parser-sdk`: `bun run improve:data:save questions.json
   <file>`, then `git push origin improve-data`.
4. **A first benchmark run.** Run `benchmark.yml` by hand, with `base`
   the newest release tag and `head` `main`.

Good, in the Summary of the `report` job: a passed self-test, the rows
"Papers read" and "Papers that both versions read", and the lines of
the gold set, the model judge and the search test. A line that says
"Not run" means a missing secret or a missing data file. When no
reader of the SDK changed between the two versions, expect `same`.

## 4. Approve, measure and merge a fix

A session must be open on the Mac, as the owner's steps 14 and 15 say.

1. A fault report is an issue with the label `parser-fault`. Read it.
   To approve it, add the label `implement`. To decline it, close it as
   "not planned".
2. After an approval, a session writes the fix on the branch
   `fix/issue-<n>`. It tests the fix with the gate in Docker. When the
   gate passes, the session opens a pull request, and writes the result
   as a comment on the issue. When the gate fails, the comment gives
   the rules that failed, and no pull request opens.
3. `benchmark.yml` starts on the pull request when the fix changes
   `src/`, `package.json` or `bun.lock`. Otherwise, run it by hand,
   with `base` `main` and `head` the branch `fix/issue-<n>`.
4. Read the report comment.
   - `better`: no guard failed, and the faults or a share of words
     fell. The fix helped.
   - `same`: nothing moved.
   - `worse`: a guard failed or a number rose, and the job fails.
   - A failed self-test means that you cannot trust the result.
5. Tick each wrong heading change, then tick the last box. This builds
   the truth set. Tick the newest report: the benchmark deletes its
   older reports that have no tick.
6. Merge only on `better` with a passed self-test.
7. When a merged fix later proves wrong, add the label `undone` to its
   fault report.

## 5. Release and reach

1. In `apps/parser-sdk`, on a clean `main`: `make minor`, then
   `git push origin main`. The push carries the tag. When a fix
   changed the markdown of a document, the release is major: use
   `make major` in place of `make minor`. The `AGENTS.md` of
   `parser-sdk` has this rule. The tag starts `benchmark.yml`. It puts
   its report on the ledger issue, and then starts
   `improve-scoreboard.yml`.
2. In `apps/pipeline`, on a clean `main`, with `apps/parser-sdk` on the
   new tag: `make bump-sdk`, then `git push origin main`. A push to
   `main` of the pipeline deploys it.
3. After new parses, in `apps/pipeline`: `PIPELINE_ENV=development bun
   run store:read-release-reach`. A document is parsed once. So a
   release reaches an old document only after
   `store:remove-document-rows`.
