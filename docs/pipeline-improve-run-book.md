# Improve loop run book

These are the steps that a person follows to set up the improve loop,
to test it, to start it, and to use its measures. Do the sections in
order.

- The design of the loop is `docs/improve-by-mcp-events.md`.
- The measures are in `docs/pipeline-improve-step-measures.md`.

A clean `main` is a `main` branch with no change that is not committed.

## How the loop works

1. A parse run saves each parsed paper in R2. R2 puts a message on the
   queue `govbase-improve`.
2. The Worker `govbase-pipeline-workers` reads the message. It sends
   the signed event `improve.due_check` through the tunnel to the local
   server.
3. The local server runs in a Docker container on the Mac. It keeps
   each paper in a pool. 30 minutes after the last paper of a parse
   run, it makes a round: one paper for each council.
4. The check run checks the papers of the round, and ranks the faults.
   It is a `claude -p` run on Sonnet. `claude -p` is Claude Code with no
   person at the keyboard.
5. The fix run fixes the top 10 faults, tests them with the gate, and
   opens one pull request. It is a `claude -p` run on Opus. A fault
   with no fix gets an issue with the label `parser-fault`.
6. You review the pull request, and merge or close it. Then the next
   round can start.

## Read this first: the fix run is not ready

Steps 1 to 4 are ready. Step 5, the fix run, is not:

- The container has no Docker, so the gate cannot run. No fix can
  pass, so no pull request opens. Each fix run tries up to
  `GOVBASE_RUN_MOST_TRIES` (5) times, for up to 4 hours each time.
  Then each of its faults gets a `parser-fault` issue.
- The code of a fix runs as the same container user as the tools of
  the local server. The tools must read the secrets, so the code of a
  fix can read them too.
- Nobody has run the `make check` of the parser SDK in this image yet.
  The image can lack a tool that the SDK needs.

Until these are fixed, stop the local server when a round goes to
`fixing`. Section 3.3 says how.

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
   `gh auth login`. Install Bun.
   - When Homebrew says that `/usr/local/libexec` is not writable, run
     `sudo chown -R $(whoami) /usr/local/libexec`, then try again.
   - On macOS 12, Homebrew builds each tool from its source, which takes
     long. When the build fails, download `cloudflared-darwin-amd64.tgz`
     from the releases of `cloudflare/cloudflared` on GitHub, and move
     `cloudflared` into `/usr/local/bin`.
   - `gh` is only for the labels of 1.3. The GitHub web pages can do
     this too.
2. Install Docker Desktop, and start it. In its Settings, General, tick
   "Start Docker Desktop when you sign in". The local server and its
   tunnel run in Docker.
3. Install Node 22.12 or newer, because the wrangler of the Worker
   needs it: `nvm install 22`, then `nvm alias default 22`. Open a new
   terminal. Good: `node --version` shows `v22.12.0` or newer.
4. Install Claude Code, or update it: `claude update`. The Mac needs it
   only for `claude setup-token` in 1.6. The container has its own
   Claude Code.

### 1.2 The pipeline

Make the index of links. Without it, the Worker reads the whole table
`links` for each paper. The next list run makes it too.

```sh
bunx wrangler d1 execute govbase --remote --command "CREATE INDEX IF NOT EXISTS links_by_document ON links (document_id)"
```

### 1.3 The parser SDK

1. Make the benchmark list, because the gate needs its values.
   1. In `~/govbase/apps/pipeline`:
      `PIPELINE_ENV=development bun run store:read-paper-sample -- $HOME/benchmark.json`.
      Good: "The list holds N papers".
   2. In `~/govbase/apps/parser-sdk`:
      `bun run improve:data:save benchmark.json $HOME/benchmark.json`,
      then `git push origin improve-data`. "Join them first" means that
      the two copies of the branch differ: run the command that it
      prints.
2. Make the labels:

   ```sh
   gh label create parser-fault --repo govbasedev/parser-sdk
   gh label create undone --repo govbasedev/parser-sdk
   ```

### 1.4 The queue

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

```sh
cloudflared tunnel login
cloudflared tunnel create govbase-improve
cloudflared tunnel route dns govbase-improve improve.<domain>
```

The tunnel runs in a container next to the local server. Section 1.10
starts it.

### 1.6 The secrets file

A secret is a password that a program needs. The local server reads
five secrets from one file on the Mac, `~/.govbase/mcp-internal.env`.
Keep the file outside of every git repository. Never paste a secret
into a chat.

| Secret                         | What it is                                                                                                                               |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `GOVBASE_EVENT_SECRET`         | The event secret. The Worker signs each event with it, and the local server checks the signature, so a stranger cannot send fake events. |
| `GOVBASE_R2_ACCESS_KEY_ID`     | The key id of an R2 API token that can only read the bucket `govbase`.                                                                   |
| `GOVBASE_R2_SECRET_ACCESS_KEY` | The secret of that R2 token.                                                                                                             |
| `GOVBASE_GITHUB_TOKEN`         | A fine-grained GitHub token, for issues and pull requests of `parser-sdk`.                                                               |
| `CLAUDE_CODE_OAUTH_TOKEN`      | The token that lets a run use your Claude subscription.                                                                                  |

1. Make the file, or keep only its secret lines when it is there
   already. An older version of the loop also put settings in it.

   ```sh
   mkdir -p ~/.govbase && cd ~/.govbase
   touch mcp-internal.env
   (umask 077; grep -E '^(GOVBASE_EVENT_SECRET|GOVBASE_R2_ACCESS_KEY_ID|GOVBASE_R2_SECRET_ACCESS_KEY|GOVBASE_GITHUB_TOKEN|CLAUDE_CODE_OAUTH_TOKEN)=' mcp-internal.env > mcp-internal.env.new)
   mv mcp-internal.env.new mcp-internal.env
   cut -d= -f1 mcp-internal.env
   ```

   The last line shows the names of the secrets in the file, never the
   values. Do the next steps only for a name that is not there.

2. Make the event secret, when the file has none:

   ```sh
   printf 'GOVBASE_EVENT_SECRET=whsec_%s\n' "$(openssl rand -base64 32)" >> ~/.govbase/mcp-internal.env
   ```

3. Paste the other secrets with this helper. It reads the value with no
   echo, so the value is not on the screen and not in the history of
   the shell. It works in zsh, the shell of macOS. Define it once in
   the terminal:

   ```sh
   put_secret() { read -rs "value?$1: "; echo; sed -i '' "/^$1=/d" ~/.govbase/mcp-internal.env; printf '%s=%s\n' "$1" "$value" >> ~/.govbase/mcp-internal.env; unset value; }
   ```

   Then run `put_secret <name>`, and paste the value at the prompt.
   - R2: the Cloudflare dashboard, R2, Manage API tokens, Create API
     token, the permission "Object Read only", the bucket `govbase`.
     Then `put_secret GOVBASE_R2_ACCESS_KEY_ID` and
     `put_secret GOVBASE_R2_SECRET_ACCESS_KEY`.
   - GitHub: a fine-grained token, the owner `govbasedev`, only the
     repository `parser-sdk`, the permissions Issues read and write,
     Pull requests read and write, and Metadata read. When `govbasedev`
     is not offered as the owner, allow fine-grained tokens in the
     settings of the organization first. Then
     `put_secret GOVBASE_GITHUB_TOKEN`.
   - Claude: run `claude setup-token`, and sign in with your Pro, Max or
     Ultra plan. It prints a token that is good for one year. Then
     `put_secret CLAUDE_CODE_OAUTH_TOKEN`.

4. Check: `cut -d= -f1 ~/.govbase/mcp-internal.env`. Good: the five
   names, each once.

To change a secret later, run `put_secret` for it, then section 1.9
steps 3 and 6 again.

### 1.7 The Worker

Run these steps in `~/govbase/apps/pipeline-workers`.

1. Give the event secret to the Worker, from the file, with no copy and
   paste:

   ```sh
   grep '^GOVBASE_EVENT_SECRET=' ~/.govbase/mcp-internal.env | cut -d= -f2- | tr -d '\n' | bunx wrangler secret put IMPROVE_EVENT_SECRET
   ```

   Good: `✨ Success! Uploaded secret IMPROVE_EVENT_SECRET`. Run it
   again each time that you make a new event secret.

2. Check `IMPROVE_EVENT_URL` in `vars` of `wrangler.jsonc`. It must be
   `https://improve.<domain>`. When you change it, commit the change.
3. Push: `git -C ~/govbase/apps/pipeline-workers push origin main`. The
   workflow `deploy` runs the checks, then deploys the Worker. Good: the
   workflow is green. When the deploy fails on a permission, the
   Cloudflare API token of the workflow must also be allowed to use D1,
   Queues and R2.

### 1.8 Git access for the fix run

The fix run pushes its branch `fix/round-<n>` with its own key. A
deploy key is an SSH key that works for one repository only.

1. Make the key on the Mac:

   ```sh
   ssh-keygen -t ed25519 -N '' -C govbase-improve -f ~/.govbase/improve-deploy-key
   ```

2. In GitHub, open `parser-sdk`, then Settings, Deploy keys, Add deploy
   key. The title is `govbase-improve`. The key is the output of
   `cat ~/.govbase/improve-deploy-key.pub`. Tick "Allow write access".
3. Protect `main`, because the deploy key can write to every branch. In
   Settings, Rules, Rulesets, New branch ruleset: the name
   `protect main`, the target `main`, the rules "Restrict deletions",
   "Block force pushes" and "Require a pull request before merging".
   Add the role "Repository admin" to the bypass list, so that you can
   still push `main` yourself.

### 1.9 The local server

The local server keeps all of its files in the Docker volume
`govbase-improve`: the record, the log, the work folder, a copy of the
secrets file, the deploy key and its own checkout of `parser-sdk`.

1. Build the image, on a clean `main` of `mcp-internal`:

   ```sh
   docker build -t govbase-mcp-internal ~/govbase/apps/mcp-internal
   ```

   Build it again after each new version of `mcp-internal`, then do
   step 6 again.

2. Make the volume: `docker volume create govbase-improve`.
3. Copy the secrets file into the volume:

   ```sh
   docker run --rm -i -v govbase-improve:/data govbase-mcp-internal sh -c 'umask 077 && cat > /data/secrets.env' < ~/.govbase/mcp-internal.env
   ```

4. Copy the deploy key into the volume, and save the host key of
   GitHub:

   ```sh
   docker run --rm -i -v govbase-improve:/data govbase-mcp-internal sh -c 'umask 077 && mkdir -p /data/ssh && cat > /data/ssh/deploy-key' < ~/.govbase/improve-deploy-key
   docker run --rm -v govbase-improve:/data govbase-mcp-internal sh -c 'ssh-keyscan -t ed25519 github.com > /data/ssh/known_hosts'
   ```

5. Clone `parser-sdk` into the volume, and give it a git name. The fix
   run makes its worktrees from this checkout:

   ```sh
   docker run --rm -v govbase-improve:/data govbase-mcp-internal sh -c 'export GIT_SSH_COMMAND="ssh -i /data/ssh/deploy-key -o IdentitiesOnly=yes -o UserKnownHostsFile=/data/ssh/known_hosts" && git clone git@github.com:govbasedev/parser-sdk.git /data/parser-sdk && git -C /data/parser-sdk config core.sshCommand "$GIT_SSH_COMMAND" && git -C /data/parser-sdk config user.name "Govbase improve" && git -C /data/parser-sdk config user.email "improve@govbase.co.uk"'
   docker run --rm -v govbase-improve:/data govbase-mcp-internal git -C /data/parser-sdk push --dry-run origin HEAD:refs/heads/fix/round-0
   ```

   Good: the second command ends with `* [new branch] HEAD ->
fix/round-0` and pushes nothing, because of `--dry-run`.

6. Start the local server:

   ```sh
   docker run -d --name govbase-mcp-internal --restart unless-stopped \
     -v govbase-improve:/data \
     --env-file ~/.govbase/mcp-internal.env \
     -e GOVBASE_SECRETS_FILE=/data/secrets.env \
     -e GOVBASE_WORK_FOLDER=/data/work \
     -e GOVBASE_DATABASE_FILE=/data/rounds.sqlite \
     -e GOVBASE_LOG_FILE=/data/mcp-internal.log \
     -e GOVBASE_PARSER_SDK_FOLDER=/data/parser-sdk \
     -e GOVBASE_EVENT_PORT=8788 \
     -e GOVBASE_R2_ENDPOINT=https://fae90dec988549c6e6dda27112bdcc17.eu.r2.cloudflarestorage.com \
     -e GOVBASE_R2_BUCKET=govbase \
     -e GOVBASE_GITHUB_REPOSITORY=govbasedev/parser-sdk \
     -e GOVBASE_FAULT_LABEL=parser-fault \
     -e GOVBASE_RUN_QUIET_IN_MINUTES=30 -e GOVBASE_MOST_FAULTS_IN_PR=10 \
     -e GOVBASE_CHECK_MODEL=sonnet -e GOVBASE_CHECK_EFFORT=low \
     -e GOVBASE_FIX_MODEL=opus -e GOVBASE_FIX_EFFORT=medium \
     -e GOVBASE_PAPERS_A_CHECKER=5 -e GOVBASE_CHECKERS_AT_ONCE=4 \
     -e GOVBASE_CHECK_RUN_MOST_TURNS=300 -e GOVBASE_FIX_RUN_MOST_TURNS=200 \
     -e GOVBASE_CHECK_RUN_TIME_LIMIT_IN_MINUTES=360 \
     -e GOVBASE_FIX_RUN_TIME_LIMIT_IN_MINUTES=240 \
     -e GOVBASE_RUN_RETRY_WAIT_IN_MINUTES=60 -e GOVBASE_RUN_MOST_TRIES=5 \
     -e GOVBASE_PULL_REQUEST_WAIT_IN_MINUTES=15 \
     -e GOVBASE_TOOL_TIME_LIMIT_IN_SECONDS=120 \
     govbase-mcp-internal
   ```

   To start a new version, first remove the old container:
   `docker rm -f govbase-mcp-internal`. The volume keeps all the files.

7. Read the log: `docker exec govbase-mcp-internal tail -n 5 /data/mcp-internal.log`.
   Each line is JSON, and `event` names what happened. Good:
   `listener process started`, then `listener open`.

   When `docker ps` shows the container as `Restarting`, a setting is
   wrong. Read the log with
   `docker run --rm -v govbase-improve:/data govbase-mcp-internal tail -n 20 /data/mcp-internal.log`.
   Each `setting problem` line names one wrong setting.

### 1.10 The tunnel container

The local server listens only inside its container. So the tunnel runs
in a second container that shares the network of the first.

1. Stop each tunnel that still runs on the Mac: press Ctrl+C in its
   terminal. A tunnel on the Mac would get part of the traffic, and
   find nothing on port 8788.
2. Write the config of the tunnel. It sends all traffic to the port of
   the local server:

   ```sh
   mkdir -p ~/.govbase/tunnel
   printf 'ingress:\n  - service: http://127.0.0.1:8788\n' > ~/.govbase/tunnel/config.yml
   ```

3. Start the tunnel container. `cloudflared tunnel token` reads the
   token of the tunnel from your Cloudflare sign-in of 1.5:

   ```sh
   docker run -d --name govbase-improve-tunnel --restart unless-stopped \
     --network container:govbase-mcp-internal \
     -v ~/.govbase/tunnel/config.yml:/etc/cloudflared/config.yml:ro \
     -e TUNNEL_TOKEN="$(cloudflared tunnel token govbase-improve)" \
     cloudflare/cloudflared:latest tunnel --no-autoupdate --config /etc/cloudflared/config.yml run
   ```

4. Good: `docker logs govbase-improve-tunnel 2>&1 | grep -c "Registered tunnel connection"`
   prints 1 or more.

Each time that `govbase-mcp-internal` starts again, or is made again,
the tunnel loses its network. Then run
`docker restart govbase-improve-tunnel`.

## 2. Test the loop

Run these tests once, after section 1. Run them again after you change
the Worker, the local server or the tunnel. Do them in order, because
each one needs the one before it. When a test fails, stop there and
read the logs:

- The log of the local server:
  `docker exec govbase-mcp-internal tail -f /data/mcp-internal.log`.
- The log of the Worker: the Cloudflare dashboard, then Workers & Pages,
  then `govbase-pipeline-workers`, then Logs.

The tests never send a request to the site of a council. The runs read
each paper from R2.

### 2.1 The apps

In each of `apps/pipeline`, `apps/parser-sdk`,
`apps/pipeline-workers` and `apps/mcp-internal`, run `make check`.
Good: exit 0.

### 2.2 The local server and the tunnel

1. Send an event with no signature, inside the container:

   ```sh
   docker exec govbase-mcp-internal bun -e 'const answer = await fetch("http://127.0.0.1:8788/events", { method: "POST", body: "{}" }); console.log(answer.status)'
   ```

   Good: `401`. The server refuses an event that it cannot verify.

2. Send the same through the tunnel:

   ```sh
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'content-type: application/json' -d '{}' https://improve.<domain>/events
   ```

   Good: `401`. A `502` or `530` means that the tunnel does not reach
   the server: read `docker logs govbase-improve-tunnel`, and do the
   last step of 1.10.

3. Good, in the log of the local server: two `event refused` lines,
   each with `"status":401`.

### 2.3 A paper event

This part tests the queue, the Worker, the signed event and the pool.

1. Find a paper of a recent meeting:

   ```sh
   bunx wrangler d1 execute govbase --remote --command "SELECT s.slug, l.document_id, e.event_date FROM links AS l JOIN events AS e ON e.id = l.event_id JOIN sources AS s ON s.id = e.source_id JOIN documents AS d ON d.file_id = l.document_id JOIN runs AS r ON r.id = d.ok_run_id WHERE l.position >= 1 AND e.event_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' ORDER BY e.event_date DESC LIMIT 5"
   ```

   Choose one `document_id`.

2. Put a message on the queue by hand. In the Cloudflare dashboard,
   open Queues, then `govbase-improve`, then Messages, then Send
   message. Send this JSON, with the document id in it:

   ```json
   {
     "action": "PutObject",
     "bucket": "govbase",
     "object": { "key": "documents/<document id>.md" },
     "eventTime": "2026-12-18T10:00:00Z"
   }
   ```

   This is the form of a message from R2. The Worker reads only the
   key.

3. Watch the log of the Worker. Good:
   `Paper sent: <council slug>: <document id>: <event id>`. Other lines:

   | Line                                                   | What to do                                                                                                                           |
   | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
   | `Paper waits: the local server did not take the event` | Go back to 2.2. A `401` in the reason means that the event secret of the Worker and of the secrets file differ: do 1.7 step 1 again. |
   | `Paper waits: its parse has no finished row yet`       | Wait. The Worker tries again after 5 minutes.                                                                                        |
   | `Paper skipped`                                        | The line gives the reason. Choose another paper.                                                                                     |
   | `Improve not ready: <setting names> missing or bad`    | Fix that setting in `wrangler.jsonc` or in the Worker secrets.                                                                       |

4. Good, in the log of the local server: `event taken`, with the
   document id.
5. Send the same message again. Good: the Worker logs `Paper sent`
   again, and the local server logs `event refused` with
   `"status":409`. The server takes each paper of a parse run once.

### 2.4 A round

The paper of 2.3 starts a round of one paper, 30 minutes after its
event. This tests the check run on your Claude subscription.

1. Watch the log of the local server, and wait. Good, in this order:
   - `round made`, with `"paperCount":1`;
   - `run started`, with `"runKind":"check"`;
   - `paper read`, then `paper result saved`;
   - `ranking saved`;
   - `run ended`;
   - `round ended` with `no fault`, or `round fixing` when the paper
     had a fault.
2. On `round fixing`, do section 3.3 now.
3. A line `error: run did not succeed` gives the reason of the run.
   The run tries again after 60 minutes.

### 2.5 Read the record

The record is a SQLite file in the volume. This command shows the last
rounds:

```sh
docker run --rm -v govbase-improve:/data govbase-mcp-internal bun -e 'import { Database } from "bun:sqlite"; const db = new Database("/data/rounds.sqlite", { readonly: true }); console.table(db.query("SELECT round_number, state, end_reason, check_try_count, fix_try_count, pull_request_number FROM rounds ORDER BY round_number DESC LIMIT 5").all())'
```

This one shows the faults, best rank first:

```sh
docker run --rm -v govbase-improve:/data govbase-mcp-internal bun -e 'import { Database } from "bun:sqlite"; const db = new Database("/data/rounds.sqlite", { readonly: true }); console.table(db.query("SELECT fault_id, rank, impact, state, title FROM faults ORDER BY state, rank LIMIT 20").all())'
```

The fault reports of round `<n>`, with the quotes, are in
`/data/work/round-<n>/check/ranking-input.json` of the volume.

### 2.6 Clean up after a test

- Close a test issue that is not a real fault as "not planned".
- Close a test pull request that you do not want. Then delete its
  branch on GitHub: `git -C ~/govbase/apps/parser-sdk push origin --delete fix/round-<n>`.
- The record keeps each event id. So the same paper of the same parse
  run never goes in the pool again. A new parse run of the paper sends
  it again.
- To start the record from nothing, first delete each branch
  `fix/round-<n>` on GitHub, because round numbers start again at 1.
  Then:

  ```sh
  docker stop govbase-improve-tunnel govbase-mcp-internal
  docker run --rm -v govbase-improve:/data govbase-mcp-internal sh -c 'rm -rf /data/rounds.sqlite /data/rounds.sqlite-wal /data/rounds.sqlite-shm /data/work'
  docker start govbase-mcp-internal && docker restart govbase-improve-tunnel
  ```

## 3. Start the loop

### 3.1 Each time

1. Start Docker Desktop, when it does not run.
2. `docker ps`. Good: `govbase-mcp-internal` and
   `govbase-improve-tunnel` are both `Up`. When they are not:
   `docker start govbase-mcp-internal && docker restart govbase-improve-tunnel`.
3. Keep the Mac awake while a run goes on: System Preferences, Energy
   Saver, Power Adapter, tick "Prevent computer from sleeping
   automatically when the display is off". A run stops when the Mac
   sleeps, and tries again later.

### 3.2 Start the parse step

Run these commands in `~/govbase/apps/pipeline`. Each one runs in the
cloud, so the Mac can sleep while it runs. The local server needs the
Mac to be awake, but the paper messages wait for it on the queue.

- To parse the papers that wait, such as after a run that you ended
  early: `bun run cloud:step:parse`.
- To get new papers of one council, then parse them:
  `bun run cloud:run -- <council slug>`.
- To get new papers of every council, then parse them:
  `bun run cloud:run`.

Then watch:

1. The log of the Worker: one `Paper sent` line for each paper that the
   parse saved. Some papers are skipped, such as a paper with fewer
   than 150 words.
2. The log of the local server: one `event taken` line for each paper.
3. 30 minutes after the last paper of the run: `round made`. Its
   `paperCount` is the number of councils that had a paper in the run.
   Its `runGroupCount` is the number of parse runs in the round.
4. `run started` with `"runKind":"check"`. A check run of many papers
   takes hours. Its time limit is 6 hours. Then `ranking saved`, and
   `round fixing` or `round ended`.

A new round starts only after the round before it ended.

### 3.3 Hold the fix run

Do this while the fix run is not ready. See "Read this first" at the
top.

1. When the log shows `round fixing`, stop the local server and its
   tunnel:

   ```sh
   docker stop govbase-improve-tunnel govbase-mcp-internal
   ```

2. Read the ranked faults with the second command of 2.5. They wait in
   the record.
3. While the server is stopped, the paper messages wait on the queue,
   and the Worker tries again every 15 minutes. After about 25 hours, a
   message is lost, and the Worker logs `Paper lost`. A new parse run
   sends the paper again.
4. Start the server again only when the fix run is ready, or when you
   accept the risks at the top: `docker start govbase-mcp-internal && docker restart govbase-improve-tunnel`.
   The round goes on with its fix run.

## 4. GitHub settings of parser-sdk

These settings are for the measures. The test of section 2 does not
need them.

In Settings, Secrets and variables, Actions, check that each secret
exists. Add each one that does not.

| Secret                                                    | What it is                                                                                                  | Used by                                                      |
| --------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| `R2_ENDPOINT`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | An R2 API token that can only read the bucket `govbase`.                                                    | `benchmark.yml`, `improve-gold.yml`, `improve-questions.yml` |
| `OPENROUTER_API_KEY`                                      | An OpenRouter API key with a credit limit.                                                                  | `improve-questions.yml`                                      |
| `JEV_API_KEY`                                             | A TypeSafe API key for the model Jev. With no key, the model judge does not run.                            | `benchmark.yml`                                              |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`           | A Cloudflare account id, and an API token that can run Workers AI. With none, the search test does not run. | `benchmark.yml`                                              |

`improve-scoreboard.yml` needs no secret. No workflow reads a variable.

Also:

- The labels `parser-fault` and `undone` are made in section 1.3. The
  workflows make the labels `improve-gold` and `improve-ledger`
  themselves.
- The first run of `improve-scoreboard.yml`, or of the benchmark of a
  release, makes the issue "Improve ledger". Pin it. No workflow pins
  it.

## 5. Fill the measures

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

## 6. Review and merge a fix

1. A fix is one pull request from the branch `fix/round-<n>` to
   `main`. It holds up to 10 faults, one commit for each. Its body
   gives each fault, its fault reports and the result of the gate.
2. `benchmark.yml` starts on the pull request when the fix changes
   `src/`, `package.json` or `bun.lock`. Otherwise, run it by hand,
   with `base` `main` and `head` the branch `fix/round-<n>`.
3. Read the report comment.
   - `better`: no guard failed, and the faults or a share of words
     fell. The fix helped.
   - `same`: nothing moved.
   - `worse`: a guard failed or a number rose, and the job fails.
   - A failed self-test means that you cannot trust the result.
4. Tick each wrong heading change, then tick the last box. This builds
   the truth set. Tick the newest report: the benchmark deletes its
   older reports that have no tick.
5. Merge only on `better` with a passed self-test. Otherwise close the
   pull request. Within 15 minutes, the local server sees it. On a
   close, each of its faults gets a `parser-fault` issue. Then the next
   round can start.
6. A `parser-fault` issue is a fault with no fix. Fix it by hand, or
   close it as "not planned".
7. When a merged fix later proves wrong, add the label `undone` to its
   pull request.

## 7. Release and reach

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

## 8. Clean up the old loop

Older versions of the loop left these parts. The new loop does not use
them. The test does not need this section.

1. In Linear, delete the webhook to `/linear/improve`, and the team
   `Improve`.
2. Delete the old secrets of the Worker:

   ```sh
   bunx wrangler secret delete LINEAR_IMPROVE_WEBHOOK_SECRET
   bunx wrangler secret delete LINEAR_CLIENT_ID
   bunx wrangler secret delete LINEAR_CLIENT_SECRET
   bunx wrangler secret delete GITHUB_ISSUE_TOKEN
   bunx wrangler secret delete IMPROVE_REPORT_SECRET
   bunx wrangler secret delete IMPROVE_FIX_SECRET
   bunx wrangler secret delete GITHUB_WEBHOOK_SECRET
   ```

   A secret that is not there gives an error. Go on with the next one.
   Good: `bunx wrangler secret list` shows only `LINEAR_WEBHOOK_SECRET`
   and `IMPROVE_EVENT_SECRET`.

3. In GitHub, open `parser-sdk`, then Settings, Webhooks. Delete the
   webhook to `/github`. Then delete the label `implement`:
   `gh label delete implement --repo govbasedev/parser-sdk`.
4. The D1 database `govbase-improve` holds the rows of the old checks,
   and nothing reads it. To delete it:
   `bunx wrangler d1 delete govbase-improve`.
5. On the Mac, remove the old local server from Claude Code, then its
   old work folder, and the config of the old tunnel on the Mac:

   ```sh
   cd ~/.govbase/work && claude mcp remove govbase-internal
   cd ~ && rm -rf ~/.govbase/work ~/.govbase/mcp-internal.log
   rm -f ~/.cloudflared/config.yml
   ```

   Keep `~/.cloudflared/cert.pem` and the file `<tunnel id>.json`. The
   command `cloudflared tunnel token` of 1.10 needs the sign-in.

6. In Grafana, delete the dashboard `pipeline-improve` and the alerts
   `pipeline-improve-start-failing` and
   `pipeline-improve-escalation-lost`.
7. In `parser-sdk`, delete the secret `IMPROVE_APP_PRIVATE_KEY`, the
   variables `IMPROVE_WRITES_ISSUES` and `IMPROVE_APP_ID`, and the
   GitHub App that they name.

The `improve` rows of the D1 table `runs` stay as old data.
