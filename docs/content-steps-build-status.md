# Content steps: build status and next actions

Status on 2 December 2026, 10:30 UTC. This file says where the build
of steps 1 to 4 of `docs/pipeline-content-step-design.md` stands, what
the owner must do next, and what Claude does after that.

## Update: 4 December 2026, about 01:30 CET

This part is newer than the rest of the file. Where they differ, this
part is correct.

### Done

- **B, step 4.** The Jev key, the Linear client id and the Linear
  client secret are in the cloud secret `govbase-pipeline-dev-config`.
  The key names were checked, not the values.
- **C, steps 5 to 12.** The GitHub workflow deployed the Worker
  `govbase-content-workers`. It answers at
  `https://govbase-content-workers.govbase.workers.dev/linear`. The
  Linear webhook for the team `Content` and the secret
  `LINEAR_WEBHOOK_SECRET` are set. A test issue gave
  `Table not there`, so the signature, time and maker checks pass.
- **What Claude does next, part 1, in part.** The `list` run
  `govbase-pipeline-dev-6vl67` listed 343 meetings and saved 3,744 new
  documents, with no relay 401. The `content` run
  `govbase-pipeline-dev-mzqgw` ran alone, on the parse runs of 23 and
  24 November.
- **What Claude does next, part 2.** The content run made the tables.
  It judged 1,971 papers: 4,430 sections, 4,995 parts, all answered.
  It used 25,163,378 input tokens and about 4,995 of the 5,000
  requests of the cap. It sent 30 issues to Linear: `CON-11` to
  `CON-40`, all `Waiting`. No issue scores above 19% on
  `alleges_wrongdoing`.
- **The content board.** On the pipeline branch `content/work-left`,
  the content step sends `govbase_pipeline_step_work_left`, and the
  board has "Documents left" as its first panel. "Jev requests" and
  "Linear requests" are now one panel, "Requests". Checks pass and the
  review is done. It is not committed.
- **Jev cost.** The content run cost about 1 euro in TypeSafe, for
  25.2 million input tokens and 1,971 papers.
- **Cloudflare.** Workers Builds is disconnected, and the Worker
  `content-workers` that it made is deleted. Only
  `govbase-content-workers` is left.

### What the owner does next

1. **A, step 2.** Add the `jev` and `linear` keys to your local config.
2. **A, step 3.** Add the R2 lifecycle rule for `section_parts/`.
3. **D, step 13.** Decide on the old production job
   `govwatch-pipeline`.
4. Commit, push and merge the pipeline branch `content/work-left`.
   Then import `grafana/dashboards/pipeline-content.json` again in
   Grafana, with Overwrite on.
5. Commit and push the workspace repository.

### Open, for the owner and Claude

- `read`, `parse`, `ocr` and `index` have not run on the new
  documents. Claude starts a cloud run only when the owner says yes.
- Test the gate on a real issue: set a status on one of `CON-11` to
  `CON-40`. The row in D1 must change some seconds later.
- Step 4, calibrate: review the sections in Linear, then run
  `bun run store:read-content-report`.

## Where the build stands

| Step of section 19 | State |
| --- | --- |
| 1. The folder names | Done. The section files are in `sections/` and `scan_sections/` |
| 2. The receiver `content-workers` | Built and pushed to `main` of `govbasedev/content-workers`. Not deployed yet: the deploy needs a Cloudflare token |
| 3. The content step: judge and section gate | Built, merged and pushed to `main` of `pipeline` as commit `ae86301`. The dev cloud job runs this image since 10:24 UTC. No real run yet: it needs three keys |
| 4. Calibrate | Starts after the first real run |

Checks:

- Pipeline: 649 tests pass, coverage 100%.
- Receiver: 53 tests pass.
- Each change had a review.

## What the owner does next, in this order

### A. Before or after the first run (any time)

1. **A new Jev key.** Get it from TypeSafe. The old key is turned off.
2. **Your local config.** In `apps/pipeline/config/local/config.yaml`,
   your `secrets` part replaces the whole committed one. Add these
   three keys to it, with `null` or the real values, and keep your
   other keys as they are:

   ```yaml
   secrets:
     jev:
       apiKey: null
     linear:
       clientId: null
       clientSecret: null
   ```

   Without this, every local run and every store tool stops at the
   start with "is missing".
3. **An R2 lifecycle rule.** In Cloudflare: R2, the bucket `govbase`,
   Settings, then Object lifecycle rules. Add a rule for the prefix
   `section_parts/` that deletes objects after 30 days. No code
   deletes these files.

### B. The keys for the first real run (needed now)

4. Add these three keys to the cloud job's `PIPELINE_CONFIG` secret:
   - `secrets.jev.apiKey`: the new Jev key
   - `secrets.linear.clientId`: the client id of the Linear application `Govbase`
   - `secrets.linear.clientSecret`: its client secret

   The new image is live, so the config accepts these keys now.
   Until they are in, the `content` task fails in each cloud run that
   has a due paper. That does no harm: it is the last step of the
   chain.

### C. The receiver deploy

5. In Cloudflare, check that the account has a workers.dev subdomain:
   Workers & Pages, then the subdomain setting.
6. Make an API token from the template "Edit Cloudflare Workers", for
   your account only.
7. In GitHub, `govbasedev/content-workers`: Settings, then Secrets and
   variables, then Actions. Add the token as `CLOUDFLARE_API_TOKEN`.
8. In the repository's Actions tab, open the failed "deploy" run, and
   click "Re-run all jobs".

After the deploy, the receiver answers at
`https://govbase-content-workers.<your subdomain>.workers.dev/linear`.
Do steps 9 to 11 together, with no change to an issue in between:

9. In Linear, as an admin: Settings, then API, then Webhooks. Make a
   webhook for the team `Content`, for Issues and Comments, with that
   address.
10. Copy its signing secret.
11. In Cloudflare, open the Worker `govbase-content-workers`, then
    Settings, then Variables and Secrets. Add the secret
    `LINEAR_WEBHOOK_SECRET` with that value.

Until step 11, the receiver answers 500 to every message, so Linear
keeps the message and sends it again later.

12. Change the status of an issue in the team `Content` by hand. Then
    read the Worker's log in Cloudflare. One of these lines means that
    the signature, time and maker checks passed: `Table not there`,
    `No row holds the issue` or `Status saved`. If the log says
    `Message dropped: the maker is not a person: <type>`, tell Claude:
    the check of the maker must change.

### D. Two points from the cloud

13. **Decide on the old production job `govwatch-pipeline`.** It still
    runs each night at 02:00 UTC, with an image from 28 September
    2026. It is outside this work. Keep it, pause it, or delete it.
14. **Say yes to a run of the whole chain.** No dev run has run since
    24 November, so the content step has few new papers to judge.
    Claude starts `bun run cloud:run` when the owner says yes. See
    "What Claude does next".

## What Claude does next

When the owner says that the keys of step 4 are in:

1. Run the whole chain in the cloud, with `bun run cloud:run`, so
   that `list`, `read`, `parse`, `ocr` and `index` bring in the papers
   since 24 November, and `content` then judges them. Read the log of
   each step. If the owner does not want the whole chain, start only
   the content step, with `bun run cloud:step:content`.
2. Check that it made the five tables, judged the due papers, and made
   the issues of the section gate in Linear.
3. When the receiver is live (step 11), test it with one section issue:
   the row must change some seconds after a person sets its status.
4. Then step 4 can start: the owner reviews sections in Linear, and
   `bun run store:read-content-report` prints the table for the
   calibration.

## Changes for the owner to check

- Two new verbs in the pipeline's lint list: `archive` and `delete`,
  with `archived` and `deleted`. No new numbers, words or state
  owners.
- Two config values that the design did not have:
  `jev.requestTimeoutInSeconds` and `linear.requestTimeoutInSeconds`,
  both 60.
- The receiver finds the gate of an issue only by its row. It does not
  use the `Article` label, because no decision needs a label.

## Open points for the owner

- On a night with no due paper, the content step does not run. So it
  also does not archive old issues, repair lost reviews, or delete old
  answers on that night. The design says this, but these jobs may need
  to run every night.
- The talk on steps 5 to 8 holds the open decisions 4, 9, 10, 11, 12,
  13, 16, 17, 19, 20, 29, 32, 34 and 37, and these points of the
  read-through of 2 December 2026:
  - which rows get `publish_run_id` (an `approved` row only, or a
    `withdrawn` row too)
  - how an article is taken down
  - whether a person can reject a whole story
  - which store readers the write step uses
  - two candidates approved at once
  - `gpt-6.2-astra` as process A or process B
  - examples for the writer from articles that the bypass approved
  - the size of the source in the Jev check of a draft
  - `content.mostArticlesForEachPaper`

## Push, deploy and SDK state

Checked on 2 December 2026 at about 10:40 UTC.

| Repository | Pushed to GitHub | Deployed | What is left |
| --- | --- | --- | --- |
| Workspace (`govbase`) | **No** | Not deployed | **Commit and push.** 8 commits are not on GitHub, and 9 files are not committed (see below) |
| `pipeline` | Yes, `ae86301` | Yes. The jobs `govbase-pipeline-dev`, `govbase-pipeline-dev-ocr` and `govbase-pipeline-dev-heavy` run `ae86301` since 10:24 UTC | Nothing. The first real content run waits for the keys of step 4 |
| `content-workers` | Yes, `5b1422e` | **No** | The Cloudflare token and the re-run of the deploy, steps 5 to 12 |
| `parser-sdk` | Yes. Tag `v0.24.0` is on GitHub | Not deployed. It is a library | Nothing |
| `site` | Yes | No deploy exists | Nothing now. The site has the frame only, and the host is not chosen (decision 10) |
| `mcp` | Yes | Not deployed | Nothing now. Its deploy is Phase 4 of its own spec |
| `browser`, `relay` | Yes | No change today | Nothing |

**The parser SDK needs no bump.** The pipeline pins
`govbase-parser-sdk` at `v0.24.0`. That is the newest tag, and the SDK
has no commit after it.

The workspace files that are not committed:

- `AGENTS.md`, `Makefile`
- `docs/CONTEXT.md`, `docs/mcp-server-spec.md`,
  `docs/pipeline-content-step-design.md`,
  `docs/pipeline-improve-step-design.md`, and this file
- `.claude/settings.json` and `.claude/hooks/block-claude-attribution.sh`

The owner pushes the workspace repository: GitHub refuses Claude's
SSH key for its address. Claude can make the commit first, when the
owner asks.

Two more points about the cloud:

- **No dev run since 24 November.** The newest runs of the dev jobs
  are from 23 and 24 November, so the parse and OCR runs did not run
  since the folder rename. The content step judges only papers of the
  most recent parse run and OCR run, with a meeting at most 30 days
  old. To bring in new papers, the chain must run: `bun run cloud:run`
  runs `list`, `read`, `parse`, `ocr`, `index` and `content`, one
  after the other. Claude can start it, as runs are by hand for now.
- **The old production job `govwatch-pipeline` still runs.** It uses
  an image from 28 September 2026, and it ran today at 02:00 UTC. It
  is outside this work. The owner decides whether to keep it.
