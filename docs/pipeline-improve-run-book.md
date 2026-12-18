# Improve loop run book

These are the steps that a person follows to set up the improve loop,
to test it, and to use its measures. Do the sections in order.

- The design of the loop is `docs/improve-by-mcp-events.md`.
- The measures are in `docs/pipeline-improve-step-measures.md`.

A clean `main` is a `main` branch with no change that is not committed.

## 1. Set up from nothing

Do the parts in this order. Each part needs the parts before it. The
code is merged into `main` on the Mac. A push to `main` of `pipeline`
or `pipeline-workers` deploys at once, so each thing that a deploy
needs comes first.

You need:

- the Cloudflare account of Govbase;
- a domain whose DNS is on Cloudflare, for the address of the tunnel;
- admin rights on the GitHub repositories of `govbasedev`;
- `gcloud`, signed in to the project of the pipeline.

Run each command that starts with `bunx wrangler` in
`~/govbase/apps/pipeline-workers`. Its wrangler knows `--jurisdiction`.
In another folder, `bunx` gets an old wrangler that does not. The first
time, sign in with `bunx wrangler login`.

### 1.1 The Mac

1. Install the tools: `brew install gh cloudflared`, then
   `gh auth login`. Install Docker Desktop, and start it. Install Bun.
   The Docker gate uses Bun 1.4.2.
   - When Homebrew says that `/usr/local/libexec` is not writable, run
     `sudo chown -R $(whoami) /usr/local/libexec`, then try again.
   - On macOS 12, Homebrew builds each tool from its source, which takes
     long. When the build fails, download `cloudflared-darwin-amd64.tgz`
     from the releases of `cloudflare/cloudflared` on GitHub, and move
     `cloudflared` into `/usr/local/bin`.
   - `gh` is only for the labels of 1.3 and the repository of 1.10. The
     GitHub web pages can do both.
2. Install Node 22.12 or newer, because the wrangler of the Worker
   needs it: `nvm install 22`, then `nvm alias default 22`. Open a new
   terminal. Good: `node --version` shows `v22.12.0` or newer.
3. Update Claude Code: `claude update`. The proof of MCP Events ran on
   version 2.1.351. `claude --version` shows yours.
4. Get the image of the gate once, so the first fix does not wait for
   it: `docker pull oven/bun:1.4.2`.

### 1.2 The pipeline

1. In your local config of the pipeline, remove the part `improve`,
   the part `secrets.improve`, and `improve` in `run.steps`. When the
   file has a part `parserBenchmark`, it must also hold `papersAtOnce`,
   `limits`, `leastFaultDrop`, `leastFaultDocuments` and
   `mostCorpusFileBytes`. Copy the values from
   `config/development/config.yaml`. The config refuses a part that it
   does not know, so every step and every tool stops at startup while
   an old part is there.
2. Change the config secret of the cloud jobs the same way:

   ```sh
   gcloud secrets versions access latest --secret govbase-pipeline-dev-config > $HOME/dev-config.json
   ```

   Remove the same parts from `$HOME/dev-config.json`. Then:

   ```sh
   gcloud secrets versions add govbase-pipeline-dev-config --data-file $HOME/dev-config.json
   rm $HOME/dev-config.json
   ```

   Do the same for the config secret of each other job that runs the
   new image.
3. Push: `git -C ~/govbase/apps/pipeline push origin main`. The
   workflow `deploy` builds the image and changes the Cloud Run jobs.
   Good: the workflow is green in the Actions tab.
4. Make the index of links now. Without it, the Worker reads the whole
   table `links` for each paper. The next list run makes it too.

   ```sh
   bunx wrangler d1 execute govbase --remote --command "CREATE INDEX IF NOT EXISTS links_by_document ON links (document_id)"
   ```

### 1.3 The parser SDK

1. Make the benchmark list again, because the gate needs its new
   values.
   1. In `~/govbase/apps/pipeline`:
      `PIPELINE_ENV=development bun run store:read-paper-sample -- $HOME/benchmark.json`.
      Good: "The list holds N papers".
   2. In `~/govbase/apps/parser-sdk`:
      `bun run improve:data:save benchmark.json $HOME/benchmark.json`,
      then `git push origin improve-data`. "Join them first" means that
      the two copies of the branch differ: run the command that it
      prints.
2. Push: `git -C ~/govbase/apps/parser-sdk push origin main`. Do this
   only after step 1, because the readers of the SDK refuse a list
   without the new values. The workflow `check` runs. Nothing deploys.
3. Make the labels:

   ```sh
   gh label create parser-fault --repo govbasedev/parser-sdk
   gh label create implement --repo govbasedev/parser-sdk
   gh label create undone --repo govbasedev/parser-sdk
   ```

### 1.4 The queue

The D1 database `govbase-improve` must keep its data in the EU, as
`govbase` and the bucket do. Make it with
`bunx wrangler d1 create govbase-improve --jurisdiction eu`, and put its
id in `database_id` of `IMPROVE_DB` in `wrangler.jsonc`. A location hint
such as `--location weur` only places the database. It does not keep
the data in the EU, and a jurisdiction cannot be added later.

1. Make the queue: `bunx wrangler queues create govbase-improve`. The
   deploy of the Worker fails while the queue is missing.
2. Make the R2 notification:

   ```sh
   bunx wrangler r2 bucket notification create govbase --event-type object-create --queue govbase-improve --prefix documents/ --suffix .md --jurisdiction eu
   ```

   From now on, each paper that a parse saves puts a message on the
   queue. The messages wait there until the Worker is deployed.

### 1.5 The tunnel

`improve.<domain>` is the address of the tunnel, on your domain.

1. Make the tunnel:

   ```sh
   cloudflared tunnel login
   cloudflared tunnel create govbase-improve
   cloudflared tunnel route dns govbase-improve improve.<domain>
   ```

   `create` prints the id of the tunnel and the path of its
   credentials file.
2. Write `~/.cloudflared/config.yml`:

   ```yaml
   tunnel: <tunnel id>
   credentials-file: /Users/<you>/.cloudflared/<tunnel id>.json
   ingress:
     - hostname: improve.<domain>
       service: http://127.0.0.1:8788
     - service: http_status:404
   ```

3. Start it in a terminal of its own, and leave it running:
   `cloudflared tunnel run govbase-improve`.
4. `curl -s -o /dev/null -w '%{http_code}\n' https://improve.<domain>/ready`.
   Good: `502`, because the local server does not run yet.

### 1.6 The Worker

The Worker needs three secrets. A secret is a shared password between a
sender and a receiver. The sender signs each message with it. The
receiver refuses a message without the right signature, so a stranger
cannot send fake messages.

| Secret                | Sender     | Receiver                    | Where it goes                                        |
| --------------------- | ---------- | --------------------------- | ---------------------------------------------------- |
| Event secret          | The Worker | The local server on the Mac | The Worker, under two names, and the env file of 1.8 |
| GitHub webhook secret | GitHub     | The Worker                  | The Worker, and the GitHub webhook of 1.7            |

The Worker has one name for the secret of fault reports and one for
fixes. The local server has one name for both, so the two names of the
Worker hold the same value. Never paste a secret into a chat.

Run steps 1 to 3 in `~/govbase/apps/pipeline-workers`.

1. Make the event secret. These commands put it into the env file of
   the local server and into the Worker, with no copy and paste.

   ```sh
   mkdir -p ~/.govbase/work
   touch ~/.govbase/mcp-internal.env
   chmod 600 ~/.govbase/mcp-internal.env
   sed -i '' '/^GOVBASE_EVENT_SECRET=/d' ~/.govbase/mcp-internal.env
   EVENT_SECRET="whsec_$(openssl rand -base64 32)"
   printf 'GOVBASE_EVENT_SECRET=%s\n' "$EVENT_SECRET" >> ~/.govbase/mcp-internal.env
   printf '%s' "$EVENT_SECRET" | bunx wrangler secret put IMPROVE_REPORT_SECRET
   printf '%s' "$EVENT_SECRET" | bunx wrangler secret put IMPROVE_FIX_SECRET
   unset EVENT_SECRET
   ```

   Good: wrangler prints `✨ Success! Uploaded secret
   IMPROVE_REPORT_SECRET`, then the same for `IMPROVE_FIX_SECRET`. And
   `grep -c GOVBASE_EVENT_SECRET ~/.govbase/mcp-internal.env` prints
   `1`.

   You can run the block again to make a new event secret. The `sed`
   line removes the old one from the env file first. When the loop runs
   already, start its Claude session again, so the local server reads
   the new secret.
2. Make the GitHub webhook secret. It goes into a private file and into
   the Worker. In 1.7 you paste it into GitHub, then delete the file.

   ```sh
   openssl rand -hex 32 > ~/.govbase/github-webhook-secret
   chmod 600 ~/.govbase/github-webhook-secret
   bunx wrangler secret put GITHUB_WEBHOOK_SECRET < ~/.govbase/github-webhook-secret
   ```

   Good: `✨ Success! Uploaded secret GITHUB_WEBHOOK_SECRET`.
3. Check the secrets of the Worker: `bunx wrangler secret list`. It
   shows only the names, never the values. Good: the list holds
   `IMPROVE_REPORT_SECRET`, `IMPROVE_FIX_SECRET` and
   `GITHUB_WEBHOOK_SECRET`.

   The secrets are done. Next, give the Worker the address of the
   tunnel and your GitHub login.
4. Open `~/govbase/apps/pipeline-workers/wrangler.jsonc`. In `vars`,
   change three values:
   - `IMPROVE_REPORT_URL`: `https://improve.<domain>`
   - `IMPROVE_FIX_URL`: `https://improve.<domain>`
   - `IMPROVE_APPROVER_LOGINS`: your GitHub login

   Then commit:
   `git -C ~/govbase/apps/pipeline-workers commit -am "point the improve loop at the tunnel"`.
5. Push: `git -C ~/govbase/apps/pipeline-workers push origin main`. The
   workflow `deploy` runs the checks, then deploys the Worker. Good: the
   workflow is green. When the deploy fails on a permission, the
   Cloudflare API token of the workflow must also be allowed to use D1,
   Queues and R2.

   The Worker is done. Next, 1.7.

### 1.7 The GitHub webhook

1. Find the address of the Worker: the Cloudflare dashboard, Workers &
   Pages, `govbase-pipeline-workers`. It ends in `workers.dev`.
2. In GitHub, open `parser-sdk`, then Settings, Webhooks, Add webhook:
   - Payload URL: `https://<worker address>/github`.
   - Content type: `application/json`.
   - Secret: the value in the file of 1.6 step 2. Show it with
     `cat ~/.govbase/github-webhook-secret`, and copy it.
   - Events: "Let me select individual events", then Issues only.
     Remove the tick from Pushes.
3. Good: under Recent Deliveries, the `ping` got `200`.
4. Delete the file: `rm ~/.govbase/github-webhook-secret`. GitHub and
   the Worker keep the secret. When you lose it, run 1.6 step 2 again,
   and paste the new value into the webhook.

### 1.8 The local server

1. Make an R2 API token that can only read: the Cloudflare dashboard,
   R2, Manage API tokens, Create API token, the permission "Object Read
   only", the bucket `govbase`. Keep the access key id and the secret
   access key.
2. Make a fine-grained GitHub token: the owner `govbasedev`, only the
   repository `parser-sdk`, the permissions Issues read and write, Pull
   requests read and write, and Metadata read. When `govbasedev` is not
   offered as the owner, allow fine-grained tokens in the settings of
   the organization first.
3. Fill the env file `~/.govbase/mcp-internal.env`. 1.6 step 1 made
   it, outside of every git repository, and put `GOVBASE_EVENT_SECRET`
   in it. Keep that line, and add these lines under it:

   ```sh
   GOVBASE_EVENT_PORT=8788
   GOVBASE_EVENT_TYPES=improve.report_due,improve.fix_approved
   GOVBASE_MOST_WORK_AT_ONCE=1
   GOVBASE_WORK_EXPIRY_IN_MINUTES=120
   GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS=120
   GOVBASE_WORK_FOLDER=/Users/<you>/.govbase/work
   GOVBASE_R2_ENDPOINT=https://fae90dec988549c6e6dda27112bdcc17.eu.r2.cloudflarestorage.com
   GOVBASE_R2_BUCKET=govbase
   GOVBASE_R2_ACCESS_KEY_ID=<from step 1>
   GOVBASE_R2_SECRET_ACCESS_KEY=<from step 1>
   GOVBASE_GITHUB_TOKEN=<from step 2>
   GOVBASE_GITHUB_REPOSITORY=govbasedev/parser-sdk
   GOVBASE_FAULT_LABEL=parser-fault
   GOVBASE_PARSER_SDK_FOLDER=/Users/<you>/govbase/apps/parser-sdk
   GOVBASE_LOG_FILE=/Users/<you>/.govbase/mcp-internal.log
   ```

   The port is the port in the config of the tunnel.
4. Add the server to Claude Code, in the work folder. A session that
   starts in this folder finds the server, and may write in it.

   ```sh
   cd ~/.govbase/work
   claude mcp add govbase-internal -- bun --env-file=$HOME/.govbase/mcp-internal.env run $HOME/govbase/apps/mcp-internal/src/server.ts
   ```

5. Check that git on the Mac can push to `govbasedev/parser-sdk`,
   because the session pushes the branch of a fix:
   `git -C ~/govbase/apps/parser-sdk push --dry-run origin main`.
   Good: no error.

### 1.9 Start the loop

Do this each time that you start the loop.

1. Start Docker Desktop.
2. Start the tunnel when it does not run:
   `cloudflared tunnel run govbase-improve`.
3. Start a session in a plain terminal. Do not use agent view, `-p`,
   or a permission mode that skips prompts. Leave `ANTHROPIC_BASE_URL`
   empty.

   ```sh
   cd ~/.govbase/work
   CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1 CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0 claude
   ```

4. In the session, type:
   `Subscribe to the events improve.report_due and improve.fix_approved of govbase-internal.`

### 1.10 Keep the rest

These steps are not needed for a test.

- Push the docs: `git -C ~/govbase push origin main`.
- Make the GitHub repository of the local server, and push it:
  `gh repo create govbasedev/mcp-internal --private --source ~/govbase/apps/mcp-internal --push`.

## 2. Test the loop

Run these tests once, after section 1. Run them again after you change
the Worker, the local server or the tunnel.

Do the tests in order, because each one needs the one before it. When a
test fails, stop there and read the log:

- The log of the local server: `tail -f ~/.govbase/mcp-internal.log`.
- The log of the Worker: the Cloudflare dashboard, then Workers & Pages,
  then `govbase-pipeline-workers`, then Logs.

The tests never send a request to the site of a council. The session
reads each paper from R2.

Run each `curl` command in a terminal of its own, not in the Claude
session. The commands use the port of the local server, `8788`, and
the address of the tunnel, `improve.govbase.co.uk`.

### 2.1 The apps

In each of `apps/pipeline`, `apps/parser-sdk`,
`apps/pipeline-workers` and `apps/mcp-internal`, run `make check`.
Good: exit 0.

### 2.2 The local server

1. Start the loop as section 1.9 says, up to step 3. Do not subscribe
   yet. When you have subscribed already, go to step 5.
2. Type `/mcp`. Good: `govbase-internal` is connected.
3. Ask if the server is ready:

   ```sh
   curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8788/ready?eventType=improve.report_due'
   ```

   Good: `503`, because no session listens yet.
4. Subscribe, as step 4 of section 1.9 says.
5. Ask again, once for each event:

   ```sh
   curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8788/ready?eventType=improve.report_due'
   curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8788/ready?eventType=improve.fix_approved'
   ```

   Good: `200`, then `200`. The session listens for both events.
6. Read the log: `tail -n 20 ~/.govbase/mcp-internal.log`. Good:
   - `server started` with `"settingProblemCount":0`: no setting is
     wrong;
   - `listener open`;
   - `stream opened` twice, once for each event.

   A line `setting problem` names a wrong setting. The event that needs
   it stays off until you fix the env file and start the session again.

### 2.3 The tunnel

1. Ask through the tunnel if the server is ready:

   ```sh
   curl -s -o /dev/null -w '%{http_code}\n' 'https://improve.govbase.co.uk/ready?eventType=improve.report_due'
   ```

   Good: `200`. A `502` or `530` means that the tunnel is not connected
   to Cloudflare: read the terminal of the tunnel.
2. Send an event with no signature:

   ```sh
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'content-type: application/json' -d '{}' https://improve.govbase.co.uk/events
   ```

   Good: `401`. The tunnel reaches the local server, and the server
   refuses an event that it cannot verify.

### 2.4 A fault report

This part tests the queue, the picker, the signed event, the session
and the GitHub issue.

1. Find a paper of a recent meeting. In `apps/pipeline-workers`:

   ```sh
   bunx wrangler d1 execute govbase --remote --command "SELECT s.slug, l.document_id, e.event_date FROM links AS l JOIN events AS e ON e.id = l.event_id JOIN sources AS s ON s.id = e.source_id JOIN documents AS d ON d.file_id = l.document_id JOIN runs AS r ON r.id = d.ok_run_id WHERE l.position >= 1 AND e.event_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' ORDER BY e.event_date DESC LIMIT 5"
   ```

   Choose one `document_id`. The paper must have no check. Before the
   first test, no paper has one.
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
   `Check sent: <council slug>: <document id>: <event id>`, with the
   document id of the message. Other lines:

   | Line | What to do |
   | --- | --- |
   | `Check waits: the local server is not ready` | Go back to 2.2. |
   | `Check waits: the local server did not take the event` | Go back to 2.3. A `401` in the reason means that the event secret of the Worker and of the env file differ. To fix it, run 1.6 step 1 again. |
   | `Paper skipped: the meeting date has its most checks` | Choose a paper of another meeting date. |
   | `Paper skipped: the parse run has its most checks` | Choose a paper of another parse run. |
   | Another `Paper skipped` line | The line gives the reason. Choose another paper. |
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
     for another paper.
6. Read the row of the check:

   ```sh
   bunx wrangler d1 execute govbase-improve --remote --command "SELECT id, document_id, event_date, run_group_id, file_type, size_type, place_type FROM improve_checks ORDER BY created_at_unix_ms DESC LIMIT 5"
   ```

   Good: one row for the paper.
7. Send the same message again. Good:
   `Paper skipped: it has a check`, and no second issue.

### 2.5 A fix

This part needs an issue from 2.4, Docker, and `benchmark.json` on the
data branch `improve-data` (section 1.3).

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

### 2.6 A Mac that is off

1. Close the session. Good: `/ready` answers `503`.
2. Send a queue message as in 2.4, for a paper with no check. Good: `Check waits: the local server is not ready`.
3. Start a session and subscribe again, as section 1.9 says. Good: within
   `IMPROVE_RETRY_WAIT_IN_SECONDS` (15 minutes), the log shows
   `Check sent`.

### 2.7 Clean up after a test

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
- The row of a test check stays. It is a real check of its paper, and
  it counts against the limits of its meeting date and its parse run.
  To check the paper again at once, delete the row:

  ```sh
  bunx wrangler d1 execute govbase-improve --remote --command "DELETE FROM improve_checks WHERE document_id = '<document id>'"
  ```

  The local server keeps each event id for 24 hours, so it answers
  `409` to the same paper until then. A restart of the session clears
  it.
- To check many papers again, such as after a bug in the loop, use
  the replay script. First restart the session and subscribe again, as
  section 1.9 says. Then, in `apps/pipeline-workers`:

  ```sh
  IMPROVE_QUEUE_ID=<queue id> bun run dev:replay-checks --restarted
  ```

  It sends one message for each row, and then deletes the rows, so
  each paper has no check again. Add
  `--since=2026-12-18T13:00:00Z` to replay only the checks of that UTC
  time or later. `bunx wrangler queues info govbase-improve` shows the
  queue id. The script needs a Cloudflare API token with Queues Write
  in `~/.govbase/queue-token`. The part "Replay the checks" of the
  `pipeline-workers` README says what to do when it exits 1.

## 3. GitHub settings of parser-sdk

These settings are for the measures. The test of section 2 does not
need them.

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

- The labels `parser-fault`, `implement` and `undone` are made in
  section 1.3. The workflows make the labels `improve-gold` and
  `improve-ledger` themselves.
- The first run of `improve-scoreboard.yml`, or of the benchmark of a
  release, makes the issue "Improve ledger". Pin it. No workflow pins
  it.

## 4. Fill the measures

Do this after section 1. Section 1.3 puts the first benchmark list on
the data branch.

1. **The benchmark list.** Make it again, as section 1.3 step 1 says,
   after each change of `parserBenchmark` in the pipeline config.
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

A session must be open on the Mac, as section 1.9 says.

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

## 7. Clean up the old loop

The old improve step is gone from the code. These parts of it stay
until you remove them. The test does not need this section.

1. In Linear, delete the webhook to `/linear/improve`, and the team
   `Improve`.
2. Delete the old secrets of the Worker:

   ```sh
   bunx wrangler secret delete LINEAR_IMPROVE_WEBHOOK_SECRET
   bunx wrangler secret delete LINEAR_CLIENT_ID
   bunx wrangler secret delete LINEAR_CLIENT_SECRET
   bunx wrangler secret delete GITHUB_ISSUE_TOKEN
   ```

3. In Grafana, delete the dashboard `pipeline-improve` and the alerts
   `pipeline-improve-start-failing` and
   `pipeline-improve-escalation-lost`.
4. In `parser-sdk`, delete the secret `IMPROVE_APP_PRIVATE_KEY`, the
   variables `IMPROVE_WRITES_ISSUES` and `IMPROVE_APP_ID`, and the
   GitHub App that they name.

The `improve` rows of the D1 table `runs` stay as old data.
