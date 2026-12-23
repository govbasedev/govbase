# Deploy the pipeline on two servers

This guide moves the pipeline from Google Cloud Run to two OVH servers, each with 6 vCores and 24 GB. The app is `apps/pipeline`. Each step says where to work, what to type, and what a good result looks like. Do the steps in order.

**Where to work.** Each step starts with one of these words:
- **Mac:** a terminal on your Mac.
- **Leader** or **Worker:** a terminal on that server, after you log in with SSH.
- **Browser:** a web page.

Words to know:
- **SSH** logs you in to another computer, with a key and not a password.
- The **leader** is the server that starts every task. It has the timer, the scripts and the secrets.
- The **worker** is the server that only runs the tasks that the leader gives it.
- A **secret** is a password that a program needs.
- The **run guard** stops two runs of one step at the same time. It is one column in the table `runs` of the database.
- A **heartbeat** is a web address that the leader calls after a good morning run. No call means an alert.

## Part 1. What makes the servers safe

Part 3 and the deploy build all of this.

| Risk | What stops it |
| --- | --- |
| Password guessing | SSH takes keys only. `fail2ban` blocks an address that keeps failing. |
| Root login | Root cannot log in. Only `govbase` and your own user may. If the SSH server refuses the new settings, the script removes them, so it cannot lock you out. |
| Open ports | `ufw`, the firewall, lets in SSH only. |
| A stolen key of the leader | The worker takes that key from the address of the leader only. |
| Old software | Security updates install by themselves at 02:00 UK time. A server restarts at 03:30 UTC when an update needs it. The morning run starts at 06:00 UK time, because some councils block requests at night. |
| Secrets on disk | Only the user `govbase` on the leader reads them. The worker holds them only inside the container of a task, until the task ends. |
| A leaked backup | OVH can back up the whole disk, with the secret file. Two-step login protects the account. Part 7 says how to replace the secrets. |

Two limits stay:
- **The key of the deploy.** `govbase` can start any container, so its key is a root key in effect. Keep it only on your Mac and in the GitHub secret. Step 5.1 protects `main`.
- **Traffic that leaves.** Nothing filters it here. The improve agent has such a filter, because it runs code that a model writes. The pipeline does not run such code.

## Part 2. Before you start

### Step 2.1. The tools

**Mac.** You need `gh`, `bun` and `gcloud`. Sign in to both services.
```
gh auth status
gcloud auth login
```
If `gh auth status` says you are not signed in, run `gh auth login`.

### Step 2.2. Use `main`

The code for the servers is on `main` on your Mac. Nothing deploys until Step 6.2.

After this step, your folder has no `cloud:` commands any more. So finish each Cloud Run job first.

1. **Mac.**
   ```
   cd ~/govbase/apps/pipeline
   git status --short
   git switch main
   grep "guard: database" config/config.yaml
   ```
   Good: `git status --short` prints nothing. The last line prints `guard: database`.
2. **Mac.** Open your local config file in your editor. The old guard was a bucket, and the pipeline refuses its settings now.
   - In the part `secrets`, delete the part `bucket` with its two keys. Keep the part `r2`.
   - If there is a top-level part `bucket`, delete it.
   - If there is a top-level part `run`, delete the line `guardWaitInSeconds`, and change `guard: bucket` to `guard: database`.

### Step 2.3. Add the column of the run guard

The guard needs one new column in the table `runs`. It says when a run was last seen at work. The change is small: no row is written again, and older code still works.

**Mac.** `wrangler` is the Cloudflare tool. If it asks you to go on, answer `y`.
```
cd ~/govbase/apps/pipeline-workers
bunx wrangler whoami
bunx wrangler d1 execute govbase --remote --command "ALTER TABLE runs ADD COLUMN seen_at_unix_ms INTEGER"
bunx wrangler d1 execute govbase --remote --command "PRAGMA table_info(runs)"
```
Good: the last table has five rows, and the last row is `seen_at_unix_ms`.

If `whoami` says you are not signed in, run `bunx wrangler login`. If the `ALTER` line says `duplicate column name`, the column is there already.

Without this column every step stops, with a line that says `the run guard failed`.

### Step 2.4. The values that the deploy needs

The deploy reads twelve secrets from the GitHub Actions settings of `pipeline`. A wizard sets them in Part 4. A wizard is a script that asks one question at a time. It saves no value in a file.

| Name | What it is | Where the wizard gets it |
| --- | --- | --- |
| `VPS_LEADER_HOST` | The IP address of the leader | You type it. The OVH console shows it |
| `VPS_WORKER_HOST` | The IP address of the worker | You type it |
| `VPS_KNOWN_HOSTS` | The host keys of both servers | It reads them from the servers |
| `VPS_SSH_KEY` | The private key of the deploy | The file of Step 3.2 |
| `PARSER_SDK_DEPLOY_KEY` | The key that reads `parser-sdk` | GitHub has it already |
| `GOVBASE_RELAY_TOKEN` | The token of the relay | It copies it from Google |
| `GOVBASE_BROWSER_TOKEN` | The token of the browser service | It copies it from Google |
| `GOVBASE_D1_API_TOKEN` | The token of the database | It copies it from Google |
| `GOVBASE_GRAFANA_API_TOKEN` | The token that sends metrics | It copies it from Google |
| `GOVBASE_R2_ACCESS_KEY_ID` | The id of the new R2 key | You paste it from Cloudflare |
| `GOVBASE_R2_SECRET_ACCESS_KEY` | The secret of the new R2 key | You paste it from Cloudflare |
| `GOVBASE_HEARTBEAT_URL` | The heartbeat address. You can leave it out | You paste it from UptimeRobot |

Never paste a secret into a chat.

## Part 3. Make the servers ready

### Step 3.1. Get the addresses

1. **Browser.** Turn on two-step login in your OVH account, if it is off.
2. **Browser.** Open the OVH console: Bare Metal Cloud, then VPS. Both servers need Ubuntu 24.04. If one has another system, reinstall it there.
3. Choose which server is the leader. They are the same, so any one is fine.
4. **Mac.** Save both addresses. Replace the numbers. Set them again in each new terminal window.
   ```
   export LEADER=1.2.3.4
   export WORKER=5.6.7.8
   ```

### Step 3.2. Make the key of the deploy

GitHub logs in to the leader with this key. It has no passphrase.

**Mac.**
```
mkdir -p ~/.govbase
ssh-keygen -t ed25519 -N '' -C pipeline-deploy -f ~/.govbase/pipeline-actions-key
```
Good: two files, `pipeline-actions-key` and `pipeline-actions-key.pub`.

### Step 3.3. Put your own key on both servers

1. **Mac.** Log in to each server once, with the password from the OVH email. If OVH asks for a new password, set one. Then type `exit`.
   ```
   ssh ubuntu@$LEADER
   ssh ubuntu@$WORKER
   ```
2. **Mac.** Copy your public key to both. Replace `<your key>` with the file name of your key with no `.pub`, such as `~/.ssh/id_ed25519`. Use the same name in every later step.
   ```
   ssh-copy-id -i <your key> ubuntu@$LEADER
   ssh-copy-id -i <your key> ubuntu@$WORKER
   ```
   Good: each says `Number of key(s) added: 1`.
3. **Mac.** Check that the key works with no password, and check the system.
   ```
   ssh -i <your key> ubuntu@$LEADER 'lsb_release -rs'
   ssh -i <your key> ubuntu@$WORKER 'lsb_release -rs'
   ```
   Good: each prints `24.04`.

### Step 3.4. Copy the setup files

**Mac.**
```
cd ~/govbase/apps/pipeline
ssh -i <your key> ubuntu@$LEADER 'rm -rf govbase-vps'
ssh -i <your key> ubuntu@$WORKER 'rm -rf govbase-vps'
scp -r -i <your key> tools/vps ubuntu@$LEADER:govbase-vps
scp -r -i <your key> tools/vps ubuntu@$WORKER:govbase-vps
```
Good: the files are listed with a size, two times.

### Step 3.5. Set up the leader

1. **Mac.** Log in as `ubuntu`. Keep this window open until Step 3.7 is done. It is your way back in when something is wrong.
   ```
   ssh -i <your key> ubuntu@$LEADER
   ```
2. **Mac**, in a second window.
   ```
   ssh -t -i <your key> ubuntu@$LEADER "sudo bash govbase-vps/installHost.sh leader '$(cat ~/.govbase/pipeline-actions-key.pub)'"
   ```
   Good: the last line starts with `installHost.sh: the leader is done`.

If it stops with a message, the message names the problem. Fix it, then run it again. It is safe to run twice.

### Step 3.6. Set up the worker

The leader made a key of its own in Step 3.5. The worker must know it.

1. **Mac.** Log in as `ubuntu`, and keep this window open too.
   ```
   ssh -i <your key> ubuntu@$WORKER
   ```
2. **Mac**, in the second window.
   ```
   ssh -i <your key> ubuntu@$LEADER 'sudo cat /home/govbase/.ssh/id_ed25519.pub' > ~/.govbase/pipeline-leader.pub
   ssh -t -i <your key> ubuntu@$WORKER "sudo bash govbase-vps/installHost.sh worker '$(cat ~/.govbase/pipeline-leader.pub)' $LEADER"
   ```
   Good: the last line starts with `installHost.sh: the worker is done`.

### Step 3.7. Check each result

**Mac**, in the second window.
```
ssh -o IdentitiesOnly=yes -i <your key> ubuntu@$LEADER 'echo leader ok'
ssh -o IdentitiesOnly=yes -i <your key> ubuntu@$WORKER 'echo worker ok'
ssh -o IdentitiesOnly=yes -i ~/.govbase/pipeline-actions-key govbase@$LEADER 'docker ps'
ssh -o IdentitiesOnly=yes -i ~/.govbase/pipeline-actions-key govbase@$WORKER 'docker ps'
ssh -o IdentitiesOnly=yes -i <your key> root@$LEADER
ssh -o PubkeyAuthentication=no ubuntu@$WORKER
```
Good:
- The first two print `leader ok` and `worker ok`.
- The third prints a table header and no rows.
- The last three say `Permission denied`.

If one of the first three fails, use the open windows to fix it.

Then check the time of the updates:
```
ssh -i <your key> ubuntu@$LEADER 'systemctl list-timers --no-pager apt-daily-upgrade.timer'
ssh -i <your key> ubuntu@$WORKER 'systemctl list-timers --no-pager apt-daily-upgrade.timer'
```
Good: the column `NEXT` shows a time from 02:00 to 02:10 UTC in winter, and one hour earlier in summer.

Run the first block one time only. `fail2ban` blocks an address after some failed logins. If a server stops answering, that is the block. It ends by itself after about 10 minutes.

## Part 4. Set the secrets

### Step 4.1. Run the wizard

**Mac.**
```
cd ~/govbase/apps/pipeline
bash tools/vps/setSecrets.sh
```

The wizard has seven stages. Each stage says what the value is and where to find it. A pasted secret does not show on the screen.

- When GitHub already holds a value, the wizard asks before it replaces it. Answer `n` to keep it.
- A line that starts with `!` means that something is not set. Do what it says.
- You can stop with Ctrl-C, and run it again later.
- **Stage 5, the R2 key:** the servers get a key of their own. Your Mac keeps the key that it has.

Good: the last line says `GitHub holds the eleven secrets`. The heartbeat is the twelfth, and it may be missing.

## Part 5. Protect the branch

### Step 5.1. Protect `main` of `pipeline`

The key of the deploy is a root key in effect. This rule stops a deploy of code that no one reviewed.

**Browser.** Open `govbasedev/pipeline`. Go to Settings, Rules, Rulesets, New branch ruleset. The name is `protect main`. The target is `main`. Tick Restrict deletions, Block force pushes and Require a pull request before merging. Add the role Repository admin to the bypass list, so that you can still push `main` yourself.

## Part 6. Deploy and check

Nobody has run these scripts on a real server. This part is the first test. If a step fails, send its output to Claude. The output holds no secret.

### Step 6.1. Stop the other starters

Only the leader may start the morning run.

1. **Mac.**
   ```
   launchctl list | grep govbase
   ```
   Good: it prints nothing. If it prints `uk.co.govbase.pipeline`, run `launchctl unload ~/Library/LaunchAgents/uk.co.govbase.pipeline.plist`.
2. **Browser.** Open Cloud Run in the Google console. Check that no job runs, and that no schedule starts one.

### Step 6.2. Push and watch

1. **Mac.**
   ```
   cd ~/govbase/apps/pipeline
   git push origin main
   ```
2. **Browser.** Open the Actions tab of `govbasedev/pipeline`. Watch the run `check`.

   Good: the jobs `check` and `deploy` are green. The last line of `deploy` starts with `The servers have govbase-pipeline:`.

If `deploy` fails, open the failed step. The message names the secret or the server. Fix it, then click **Re-run failed jobs**.

### Step 6.3. Check that both servers have the image

**Mac.** Log in to the leader as `govbase`. Stay in this window for the next steps.
```
ssh -i ~/.govbase/pipeline-actions-key govbase@$LEADER
```
**Leader.**
```
cat /etc/govbase/docker-hosts
docker image ls govbase-pipeline
DOCKER_HOST=$(tail -n 1 /etc/govbase/docker-hosts) docker image ls govbase-pipeline
```
Good:
- The first command prints `local`, then `ssh://govbase@` and the address of the worker.
- The two lists show the same long commit id.

### Step 6.4. Make a small first run

This run lists and reads one council. Then `parse` and `ocr` take every document that waits, from any council. It writes to the live database.

1. **Leader.** `tmux` keeps the run alive when your connection drops. To come back to it, log in again and type `tmux attach`.
   ```
   tmux new -s govbase
   bash /opt/govbase/pipeline/tools/vps/runChain.sh adur-district-council
   ```
2. **Leader**, in another window, while `parse` runs.
   ```
   docker ps --format '{{.Names}}'
   DOCKER_HOST=$(tail -n 1 /etc/govbase/docker-hosts) docker ps --format '{{.Names}}'
   ```
   Good: up to five names on each server. With few documents, `parse` can end before you look.

Good: the last line of the run is `Every step ran: list read parse ocr`.

If something is wrong:
- `run skipped` means that another run holds the step, or that one was killed in the last 10 minutes. Wait 10 minutes, and start again.
- `The host ... cannot be reached` means that the leader does not reach the worker. Do Step 6.3 again.
- `the run guard failed` with `seen_at_unix_ms` in the same line means that the column is missing. Do Step 2.3.
- `The database cannot be used` or a bucket with no keys means that a secret is wrong. See **Change one secret** in Part 7.

### Step 6.5. Check Grafana

**Browser.** Open the boards of the steps in Grafana.

Good: the parse board shows the instances 0 to 9 at the time of your run.

### Step 6.6. Turn on the morning run

Do this only after Step 6.4 ended well.

**Mac.**
```
ssh -t -i <your key> ubuntu@$LEADER 'sudo systemctl enable --now govbase-pipeline.timer && systemctl list-timers --no-pager govbase-pipeline.timer'
```
Good: the column `NEXT` shows 06:00 UTC in winter, and 05:00 UTC in summer. Both are 06:00 UK time.

### Step 6.7. Check the open ports

**Mac.**
```
ssh -t -i <your key> ubuntu@$LEADER 'sudo ss -tlnp; sudo ufw status'
ssh -t -i <your key> ubuntu@$WORKER 'sudo ss -tlnp; sudo ufw status'
```
Good: only SSH listens on a public address. `ufw` is `active` and allows only SSH.

### Step 6.8. Check a restart

Do this when no run is going on.

**Mac.**
```
ssh -t -i <your key> ubuntu@$WORKER 'sudo reboot'
ssh -t -i <your key> ubuntu@$LEADER 'sudo reboot'
```
Wait two minutes. Then do Step 6.3 again, and look at the timer:
```
ssh -i <your key> ubuntu@$LEADER 'systemctl list-timers --no-pager govbase-pipeline.timer'
```
Good: both servers answer, and `NEXT` shows the same time as in Step 6.6.

### Step 6.9. Check the first morning run

**Mac**, on the day that `NEXT` showed in Step 6.6, when the run has ended.
```
ssh -t -i <your key> ubuntu@$LEADER 'sudo journalctl -u govbase-pipeline.service --since today --no-pager | grep -v "{" | tail -n 20'
```
Good: one line says `Every step ran: list read parse ocr`.

## Part 7. Later work

### Run by hand

**Leader**, as `govbase`.
```
tmux new -s govbase
cd /opt/govbase/pipeline/tools/vps
```

| What you want | Command |
| --- | --- |
| The whole chain | `bash runChain.sh` |
| The chain for some councils | `bash runChain.sh <slug> <slug>` |
| The chain for a period | `bash runPeriod.sh 2025-12-01 2025-12-31` |
| One step | `bash runStep.sh parse` |

Press Ctrl-C to stop a run. It removes the containers of the run on both servers. Wait 10 minutes before you start the same step again. Before that, the run guard still sees the old run, and the new one says `run skipped`.

Two times of the day matter for a long run:
- **02:00 UK time to 03:30 UTC:** updates install, and then a server can restart. A restart of the leader stops the run. Wait 10 minutes, then start it again. It does only the work that is left. After a restart of the worker, the leader starts the stopped tasks again by itself.
- **06:00 UK time:** the morning run starts, and it fails while your run holds a step. So turn the morning run off first, as the next part says.

### Stop the morning run

**Mac.**
```
ssh -t -i <your key> ubuntu@$LEADER 'sudo systemctl disable --now govbase-pipeline.timer'
```
To stop a run that is going on, run `sudo systemctl stop govbase-pipeline.service` on the leader.

To turn it on again, use the command of Step 6.6. The run then starts at the next 06:00. A run that was missed is not made up, so nothing starts at night. To make it up, start the chain by hand.

### Change one secret

1. **Mac.** Run the wizard of Step 4.1. Answer `y` only for the secret that you change, and paste the new value. The wizard copies from Google only when GitHub holds no value.
2. **Browser.** In the Actions tab, choose `check`, then **Run workflow**, with the branch `main`. The next task uses the new value.

### Work without the worker

**Mac.** Delete its address, then run the deploy again as in **Change one secret**. The leader then runs five tasks.
```
gh secret delete VPS_WORKER_HOST --repo govbasedev/pipeline
```
To bring it back, run the wizard, and type both addresses at stage 1. Then run the deploy again.

### Go back to the image before

**Leader**, as `govbase`. List the images, then give the older commit the name `current`.
```
docker image ls govbase-pipeline
docker tag govbase-pipeline:<older commit> govbase-pipeline:current
```
The next run uses it on both servers. The next deploy puts the newest one back.

### Change the timer or the setup

A deploy does not change the timer, the firewall or the SSH settings. After a change to `installHost.sh`, `govbase-pipeline.service` or `govbase-pipeline.timer`, do Step 3.4 and Step 3.5 again. Do Step 3.6 too when `installHost.sh` changed. Do this when no step runs.

### Remove Cloud Run

Do this after a week of good morning runs.

1. **Browser.** In the Google console, delete the Cloud Run jobs of the pipeline, their images, the secrets `govbase-pipeline-dev-config` and `govbase-pipeline-dev-heavy-config`, and the old guard bucket.
2. **Browser.** In the GitHub Actions settings of `pipeline`, delete the secrets that only the Google deploy used. Keep the twelve of Step 2.4.

After this, the wizard cannot copy the four tokens any more. It asks you to paste each one.

### Replace everything

Do this if your OVH account or a backup may be exposed.

1. Make a new relay token, browser token, D1 token, Grafana token and R2 key, and set the first two on their own servers.
2. Make a new key as in Step 3.2, and do Step 3.5 again.
3. **Leader**, as `ubuntu`: run `sudo rm /home/govbase/.ssh/id_ed25519*`. Then do Step 3.5 and Step 3.6 again.
4. Run the wizard. Answer `y` at each stage, and paste the new values.
5. Run the deploy again, as in **Change one secret**.
6. Put the new values in your local config file on the Mac too.
7. **Browser.** Delete the old D1 token, the old Grafana token and the old R2 key. Until you do, a person with the backup can still use them.
