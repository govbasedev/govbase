# Improve loop run book

These are the steps that a person follows to test the improve loop and
to use its measures. Do the sections in order.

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

## 3. Test the loop

Do this once after the owner's steps. Do it again after a change of
the Worker, the local server or the tunnel. Each part needs the part
before it. Stop at the first part that fails, and read its log.

- The log of the Worker: the Cloudflare dashboard, Workers & Pages,
  `govbase-pipeline-workers`, Logs.
- The log of the local server: the file in `GOVBASE_LOG_FILE`. Follow
  it with `tail -f ~/.govbase/mcp-internal.log`.

No step here sends a request to a council. The session reads each
paper from R2, never from the address of the council.

In the commands, `<port>` is `GOVBASE_EVENT_PORT` (`8788` in the
example env file), and `<tunnel>` is the address of the tunnel.

### 3.1 The apps

In each of `apps/pipeline`, `apps/parser-sdk`,
`apps/pipeline-workers` and `apps/mcp-internal`, run `make check`.
Good: exit 0.

### 3.2 The local server

1. Start Docker Desktop.
2. Start a session in a plain terminal, not in agent view, and not
   with `-p`:
   `CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1 CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0 claude`.
   Do not use a permission mode that skips prompts.
3. Type `/mcp`. Good: `govbase-internal` is connected.
4. Ask if the server is ready:
   `curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:<port>/ready?eventType=improve.report_due'`.
   Good: `503`, because no session listens yet.
5. In the session, type:
   `Subscribe to the events improve.report_due and improve.fix_approved of govbase-internal.`
6. Ask again, once for each event type. Good: `200` for
   `improve.report_due` and for `improve.fix_approved`.
7. The log has `listener open`, and `stream opened` for each event. A
   line `setting problem` names a setting that is wrong, and the event
   type that needs it is off.

### 3.3 The tunnel

1. `curl -s -o /dev/null -w '%{http_code}\n' 'https://<tunnel>/ready?eventType=improve.report_due'`.
   Good: `200`.
2. `curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'content-type: application/json' -d '{}' https://<tunnel>/events`.
   Good: `401`. The tunnel reaches the listener, and the listener
   refuses an event with no signature.

### 3.4 A fault report

This part tests the queue, the picker, the signed event, the session
and the GitHub issue.

1. Find a paper of a recent meeting. In `apps/pipeline-workers`:

   ```sh
   bunx wrangler d1 execute govbase --remote --command "SELECT s.slug, l.document_id, e.event_date FROM links AS l JOIN events AS e ON e.id = l.event_id JOIN sources AS s ON s.id = e.source_id JOIN documents AS d ON d.file_id = l.document_id WHERE l.position >= 1 AND d.ok_run_id <> '' AND e.event_date >= date('now', '-30 days') ORDER BY e.event_date DESC LIMIT 5"
   ```

   Choose one `document_id`. Its council must have no check in the
   last 30 days. Before the first test, no council has one.
2. Put a message on the queue by hand. In the Cloudflare dashboard,
   open Queues, then `govbase-improve`, then Messages, then Send
   message. Send this JSON, with the document id in it:

   ```json
   {"action":"PutObject","bucket":"govbase","object":{"key":"documents/<document id>.md"},"eventTime":"2026-12-17T10:00:00Z"}
   ```

   This is the form of a message from R2. The Worker reads only the
   key. You can also wait for the next parse run: each paper that it
   parses puts a message on the queue.
3. Watch the log of the Worker. Good:
   `Check sent: <council slug>: <document id>: <event id>`. The document
   id can be another paper of the same council, because the Worker
   picks from the pile of the council, not the paper of the message.
   Other lines:

   | Line | What to do |
   | --- | --- |
   | `Check waits: the local server is not ready` | Go back to 3.2. |
   | `Check waits: the local server did not take the event` | Go back to 3.3. A `401` in the reason means that the event secret of the Worker and of the env file differ. |
   | `Paper skipped: the council is not due` | The council has a check in the window. Choose a paper of another council. |
   | `Pile is empty` | No paper of the council is left: each one has a check, has fewer than 150 words, or is not in R2. Choose another council. |
   | `Paper skipped: no meeting links it as a paper` | Choose another paper. |
   | `Improve not ready: <setting names> missing or bad` | Fix that setting in `wrangler.jsonc` or in the Worker secrets. |

4. Watch the log of the local server: `event taken`, then
   `paper read`, then `fault report saved`, or a `tool called` line of
   `mark_paper_clean` when the paper has no fault.
5. Watch the session. It can ask your permission for a tool: answer
   it. When it is done:
   - With a fault, a new issue is in `parser-sdk`, with the label
     `parser-fault`. Read it beside the real paper, by the link in the
     issue.
   - With no fault, no issue opens. To test the issue, send a message
     for a paper of another council.
6. Read the row of the check:

   ```sh
   bunx wrangler d1 execute govbase-improve --remote --command "SELECT id, document_id, file_type, size_type, place_type FROM improve_checks ORDER BY created_at_unix_ms DESC LIMIT 5"
   ```

   Good: one row for the paper.
7. Send the same message again. Good:
   `Paper skipped: the council is not due`, and no second issue.

### 3.5 A fix

This part needs an issue from 3.4, Docker, and `benchmark.json` on the
data branch `improve-data` (step 3 of the owner's steps).

1. Add the label `implement` to the issue. Your GitHub login must be
   in `IMPROVE_APPROVER_LOGINS`.
2. Watch the log of the Worker. Good: `Fix queued: <n>`, then
   `Fix sent: <n>: <event id>`. A line `GitHub message ignored:
   <reason>` names the rule that failed. In `parser-sdk`, Settings,
   Webhooks, Recent Deliveries shows the answer of the Worker. Good:
   `200`.
3. Watch the log of the local server: `event taken`, then
   `fix request read`, then `fix finished`.
4. The session makes the branch `fix/issue-<n>`, runs `make check`,
   and runs the gate in Docker. The gate replays the base and the fix,
   so this part takes the longest.
5. Good: a comment on the issue. When the gate passed, a pull request
   that says "Closes #<n>" is open, and the comment links it. When the
   gate failed, the comment lists the rules that failed, and no pull
   request opens. Both results show that the path works. The file
   `<GOVBASE_WORK_FOLDER>/try-<n>/out/gate.json` holds the result of
   the gate.
6. Go on with step 3 of section 5.

### 3.6 A Mac that is off

1. Close the session. Good: `/ready` answers `503`.
2. Send a queue message as in 3.4, for a paper of a council with no
   check. Good: `Check waits: the local server is not ready`.
3. Start a session and subscribe again, as in 3.2. Good: within
   `IMPROVE_RETRY_WAIT_IN_SECONDS` (15 minutes), the log shows
   `Check sent`.

### 3.7 Clean up after a test

- Close a test issue that is not a real fault as "not planned".
- Close a test pull request that you do not want. Then delete its
  worktree and its branch, on the Mac and on GitHub:

  ```sh
  git -C ~/govbase/apps/parser-sdk worktree remove --force <GOVBASE_WORK_FOLDER>/try-<n>/worktree
  git -C ~/govbase/apps/parser-sdk branch -D fix/issue-<n>
  git -C ~/govbase/apps/parser-sdk push origin --delete fix/issue-<n>
  ```

  The first command fails when the session removed the worktree
  already. Go on with the next one.
- The row of a test check stays. It is a real check of its council. To
  check the council again at once, delete the row:

  ```sh
  bunx wrangler d1 execute govbase-improve --remote --command "DELETE FROM improve_checks WHERE document_id = '<document id>'"
  ```

  The local server keeps each event id for 24 hours, so it answers
  `409` to the same paper until then. A restart of the session clears
  it.

## 4. Fill the measures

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

## 5. Approve, measure and merge a fix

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

## 6. Release and reach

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
