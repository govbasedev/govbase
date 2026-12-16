# Improve loop run book

Do the sections in order.

## What changed since run mbnn8 (13 Dec 2026, 11:35 UTC)

Pushed:

- Workspace: column rule, MCP spec plan, hooks for the MCP secrets file.
- Pipeline: singular column names. You changed the D1 tables.
- mcp: agent hooks, CI check, column names.
- All eight repositories: reworded commit messages.

On `main`: one squash commit in the pipeline (`1e8d090`, benchmark
config, three store tools), pushed, and one in parser-sdk (`a29fc38`,
the ten measures), not pushed. Branch `improve-data` in parser-sdk,
empty, not pushed.

The squash commits hold my review fixes. Each has unit tests, and the
section named tests it in a real run:

1. Benchmark numbers count only papers that both versions read, so a
   timeout on one side cannot flip the result. Section 6.
2. The question drafter stops on a bad key, skips a flagged paper, and
   keeps its drafts. It and the search test retry a lost connection.
   Section 6.
3. `improve:data:save` saves on the newer copy of `improve-data` and
   prints git's error. Section 5.
4. A seeded run record names the commit on GitHub. A later
   `improve-seeded.yml` run.
5. Workflows read issues with no search delay, re-run failed jobs,
   keep manual benchmark runs apart, and stop the agent if it can read
   the event file. Section 7.
6. The paper sample stops on a bucket outage. Four store tools explain
   a missing or broken config. Section 5.

## 1. Tools

Install `gh` (`brew install gh`, `gh auth login`). Start Docker
Desktop. `gcloud config list` must show the project and region.

## 2. Check

Run `make check` on `main` in `apps/pipeline`, then in
`apps/parser-sdk`. Good: all tests pass (pipeline 729, SDK 707).

Then `make check` in the workspace root. It also tests the column
rename and the MCP hooks.

## 3. Start checks

With `startChecks: []`, as in both configs, the agent never starts.
Each improve run marks every current paper as checked, even when it
starts nothing, so set the checks first. Use one path: cloud and local
share the dev D1.

**Cloud.** Add to the secret `govbase-pipeline-dev-config`:

```
improve:
  startChecks: [stack, repeat, long, thin, oversize, unsplit, shred]
secrets:
  improve:
    startToken: <GitHub token, Actions write on parser-sdk>
```

```
gcloud secrets versions access latest --secret=govbase-pipeline-dev-config > ~/c.yaml
gcloud secrets versions add govbase-pipeline-dev-config --data-file=$HOME/c.yaml
rm ~/c.yaml
```

Edit the file between the first two commands.

**Local.** Copy the whole `improve:` part of
`config/development/config.yaml` into `config/local/config.yaml`, then
set `startChecks`. A local part replaces the committed part.

## 4. GitHub settings of parser-sdk

In Settings, Secrets and variables, Actions:

- Add secrets `JEV_API_KEY` (model judge), `CLOUDFLARE_ACCOUNT_ID` and
  `CLOUDFLARE_API_TOKEN` (search test), `IMPROVE_APP_PRIVATE_KEY`.
- Check that the `R2_*` secrets and `OPENROUTER_API_KEY` exist.
- Add variables `IMPROVE_WRITES_ISSUES` = `true` (else no proposal
  issue opens) and `IMPROVE_APP_ID`.

Also:

- Install a GitHub App on parser-sdk with Contents and Pull requests
  write. It opens the pull requests.
- Make the label `implement`.
- Close each open `sdk-improvement` issue as "not planned".

## 5. Push, in this order

1. Pipeline: pushed. Check that the deploy job of `check.yml` is green:
   the new SDK refuses lists from old jobs.
2. Pipeline: `PIPELINE_ENV=development bun run store:read-paper-sample
   -- $HOME/benchmark.json`. Good: "The list holds N papers".
3. parser-sdk: `bun run improve:data:save benchmark.json
   $HOME/benchmark.json`, then `git push origin improve-data`. "Join
   them" means the two copies differ: run the command it prints.
4. parser-sdk: `git push origin main`.

## 6. Test the chain and fill the measures

1. Pipeline: `bun run cloud:run` (list, read, parse, OCR). It tests the
   column rename in the cloud and gives the improve step new papers.
   Each step must end with no error.
2. Run `improve-gold.yml` in the Actions tab. In each `improve-gold`
   issue, tick the real headings, then the last box.
3. Run `improve-questions.yml`. Download and unzip the artifact
   `questions-<run id>`. Remove poor questions. Then `bun run
   improve:data:save questions.json <file>` and
   `git push origin improve-data`.
4. Run `benchmark.yml`, base `a896dca`, head `main`.

Good, in the `report` job Summary: "Benchmark: `same`" (no parser
change), a passed self-test, the rows "Papers read" and "Papers that
both versions read", and gold, judge and search lines. A missing line
means a missing secret or data file.

## 7. Run the improve step

Pipeline: `bun run cloud:step:improve`. One agent run can spend up to
20 US dollars.

Good: the log line "Improve agent started for the checks: …", then an
`improve-propose` run with a green agent job, one comment on the one
issue "Improve ledger" (pin it), and one `sdk-improvement` issue for
each proposal that passed the gate.

"Improve agent not started" means no start token. No agent line means
no start check (section 3) or no new paper (section 6 step 1).

## 8. Accept and measure a change

1. Accept a proposal with the label `implement`. Decline it by closing
   it as "not planned".
2. `improve-implement.yml` opens a pull request. `benchmark.yml` starts
   on it when the patch touches `src`, `package.json` or `bun.lock`.
   Otherwise run it by hand, with the pull request branch as head.
3. Read the report comment. `better` means no guard failed, and the
   faults or a share of words fell: the change helped. `same` means
   nothing moved. `worse` means a guard failed or a number rose, and
   the job fails. A failed self-test makes the result worthless.
4. Tick each wrong heading change, then the last box. This builds the
   truth set.
5. Merge only on `better` with a passed self-test.

## 9. Release and reach

1. parser-sdk, clean `main`: `make minor`, `git push origin main`. The
   benchmark report of the tag goes on the ledger.
2. Pipeline, clean `main`, parser-sdk at the tag: `make bump-sdk`,
   `git push origin main`.
3. After new parses: `PIPELINE_ENV=development bun run
   store:read-release-reach`.
4. Grafana board "pipeline-improve", panel "Fault rate by SDK version".
   If it is missing, import `grafana/dashboards/pipeline-improve.json`.
