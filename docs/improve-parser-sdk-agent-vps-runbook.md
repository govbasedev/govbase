# Deploy the improve agent on the VPS-2

This guide moves the improve agent from the Mac to an OVH VPS-2. The app is `apps/improve-parser-sdk-agent`. Its old name was `mcp-internal`. Each step says where to work, what to type, and what a good result looks like. Do the steps in order.

**Where to work.** Each step starts with one of these words:
- **Mac:** a terminal on your Mac.
- **VPS:** a terminal on the VPS, after you log in with SSH.
- **Browser:** a web page.

Words to know:
- **SSH** logs you in to another computer, with a key and not a password.
- A **secret** is a password that a program needs.
- **Egress** means traffic that leaves the VPS.
- A **tunnel** is a Cloudflare connection that brings events to the VPS, with no open port.

## Part 1. What makes the VPS safe

Part 3 and the deploy build all of this.

| Risk | What stops it |
| --- | --- |
| Password guessing | SSH takes keys only. `fail2ban` blocks an address that keeps failing. |
| Root login | `PermitRootLogin no`. Only `deploy` and your admin user may log in. If `sshd` refuses the new settings, the script removes them, so it cannot lock you out. |
| Open ports | `ufw`, the firewall, lets in SSH only. The compose file has no `ports:` line. |
| Old software | Security updates install by themselves at 02:00 UK time. The VPS restarts at 03:30 UTC when an update needs it. The servers of the pipeline and the VPS of the content agent have the same two times, so none of them updates or restarts during the morning run of the pipeline at 06:00 UK time. A restart stops a run that is going on. A check run starts again at once and loses no try. A fix run starts again with one more of its tries. A systemd unit starts the services again after each restart. |
| Secrets on disk | Only `deploy` reads `.env`, which holds the secrets. The deploy key file belongs to root. In the container, the secret files are in memory only. Your admin user reads them only with `sudo`. |
| A hacked container | The egress filter drops all traffic that leaves, except DNS and ports 22, 443 and 7844 to the domains in `docker/egress/allowed.list`. IPv6 is off. If `dnsmasq` stops, it starts again. |
| A token that ends | The Claude token ends after one year. A weekly workflow fails, and GitHub emails you, when it is more than 330 days old. |
| A leaked backup | OVH backs up the whole disk, with the secret files. Two-step login protects the account. Part 7 says how to rotate the secrets. |

Two limits stay, and no code can remove them:
- **The deploy key.** `deploy` can start any container, so its key is a root key in effect. Keep it only in the GitHub secret. Step 5.1 protects `main`.
- **The egress filter.** It limits names and ports. It does not stop data that leaves through an allowed service, such as GitHub.

## Part 2. Before you start

### Step 2.1. The tools

**Mac.** You need `gh`, `cloudflared`, `claude`, `bun` and Docker.
```
brew install gh cloudflared
gh auth status
claude update
```
If `gh auth status` says you are not signed in, run `gh auth login`.

### Step 2.2. Put the VPS code on `main`

The VPS code is on the branch `improve/vps`. This step moves `main` to it on the Mac only. Nothing deploys until Step 6.2.

**Mac.**
```
cd ~/govbase/apps/improve-parser-sdk-agent
git status --short
git merge --ff-only improve/vps
ls deploy/prepare.sh
```
Good: `git status --short` prints nothing. The merge says `Fast-forward`. The last line prints the file name.

### Step 2.3. The values that the deploy needs

The deploy needs eleven secrets and one variable. They live in the GitHub Actions settings of `improve-parser-sdk-agent`. A wizard asks you for each one in Part 4. A wizard is a script that asks one question at a time. It saves no value in a file.

| Name | What it is | Where the wizard gets it |
| --- | --- | --- |
| `IMPROVE_HOST` | The IP address of the VPS | You type it. The OVH console shows it |
| `IMPROVE_KNOWN_HOSTS` | The host key of the VPS | It reads it from the VPS |
| `IMPROVE_SSH_KEY` | The private key of the `deploy` user | The file of Step 3.2 |
| `IMPROVE_DEPLOY_KEY` | The key that pushes to `parser-sdk` | A file. It makes the key if you have none |
| `IMPROVE_TUNNEL_TOKEN` | The Cloudflare Tunnel token | It reads it with `cloudflared` |
| `GOVBASE_EVENT_SECRET` | The secret that signs events | It makes it, and gives it to the Worker too |
| `GOVBASE_R2_ACCESS_KEY_ID` | R2 key id, read only | You paste it from the Cloudflare dashboard |
| `GOVBASE_R2_SECRET_ACCESS_KEY` | R2 secret, read only | You paste it from the Cloudflare dashboard |
| `GOVBASE_GITHUB_TOKEN` | GitHub token for `parser-sdk` | You paste it from GitHub |
| `GOVBASE_GRAFANA_API_TOKEN` | Lets the agent send its metrics to Grafana Cloud | You paste it from Grafana Cloud |
| `CLAUDE_CODE_OAUTH_TOKEN` | Lets a run use your Claude plan | You paste it from `claude setup-token` |
| `CLAUDE_TOKEN_MADE_ON` | A variable. The day you made the Claude token | It uses today |

Never paste a secret into a chat.

## Part 3. Make the VPS and make it safe

### Step 3.1. Order the VPS and get its address

1. **Browser.** Turn on two-step login in your OVH account. Open the account menu, then Security. Use an authenticator app.
2. **Browser.** Order the VPS-2 yourself: VPS-2 2027, Europe (UK), Ubuntu 24.04, local NVMe, Automated Backup Standard. Claude does not order it.
3. **Browser.** Wait for the email that says the VPS is ready. It gives a link to the password of the user `ubuntu`. The OVH console shows the IP address: Bare Metal Cloud, then VPS.
4. **Mac.** Save the address in a variable. Replace `1.2.3.4`. Set it again in each new terminal window.
   ```
   export VPS=1.2.3.4
   ```

### Step 3.2. Make the deploy key

GitHub uses this key to deploy. It has no passphrase.

**Mac.**
```
mkdir -p ~/.govbase
ssh-keygen -t ed25519 -N '' -C improve-deploy -f ~/.govbase/improve-actions-key
```
Good: two files, `improve-actions-key` and `improve-actions-key.pub`.

### Step 3.3. Put your own key on the VPS

1. **Mac.** Log in once with the password from the OVH link. If OVH asks for a new password, set one. Then type `exit`.
   ```
   ssh ubuntu@$VPS
   ```
2. **Mac.** Find your public key. It is often `~/.ssh/id_ed25519.pub`. If you have none, make one with `ssh-keygen -t ed25519`.
   ```
   ls ~/.ssh/*.pub
   ```
3. **Mac.** Copy it to the VPS. Type the password when asked. Replace `<your key>` with the file name of step 2.
   ```
   ssh-copy-id -i <your key> ubuntu@$VPS
   ```
   Good: `Number of key(s) added: 1`.
4. **Mac.** Check that the key works with no password.
   ```
   ssh -i <your key> ubuntu@$VPS 'echo ok'
   ```
   Good: it prints `ok`.

### Step 3.4. Copy the setup files

**Mac.**
```
cd ~/govbase/apps/improve-parser-sdk-agent
scp -i <your key> deploy/prepare.sh ~/.govbase/improve-actions-key.pub ubuntu@$VPS:
```
Good: both files are listed with a size.

### Step 3.5. Run the setup once

1. **Mac.** Log in as `ubuntu`. Keep this window open until Step 3.6 is done.
   ```
   ssh -i <your key> ubuntu@$VPS
   ```
2. **VPS.**
   ```
   sudo sh prepare.sh "$(cat improve-actions-key.pub)"
   ```
   It takes a few minutes.

   Good: the last line starts with `prepare.sh: done`.

If it stops with a message, the message names the problem. Fix it, then run it again. It is safe to run twice.

### Step 3.6. Check each result

Use a second window. Keep the first window open.

**Mac.**
```
ssh -o IdentitiesOnly=yes -i <your key> ubuntu@$VPS 'echo admin ok'
ssh -o IdentitiesOnly=yes -i ~/.govbase/improve-actions-key deploy@$VPS 'docker ps'
ssh root@$VPS
ssh -o PubkeyAuthentication=no ubuntu@$VPS
```
Good:
- The first prints `admin ok`.
- The second prints a table header and no rows.
- The last two say `Permission denied`.

If one of the first two fails, use the first window to fix it.

## Part 4. Set the secrets

### Step 4.1. Rename the repository

1. **Browser.** Open the GitHub repository `govbasedev/mcp-internal`. Go to Settings, and change the name to `improve-parser-sdk-agent`.
2. **Mac.**
   ```
   git -C ~/govbase/apps/improve-parser-sdk-agent remote set-url origin git@github.com:govbasedev/improve-parser-sdk-agent.git
   ```

### Step 4.2. Check the tunnel

**Mac.**
```
cloudflared tunnel list
```
Good: a row named `govbase-improve`. If the command asks you to sign in, run `cloudflared tunnel login`. If there is no row, make the tunnel:
```
cloudflared tunnel create govbase-improve
cloudflared tunnel route dns govbase-improve improve.govbase.co.uk
```

### Step 4.3. Run the wizard

1. **Mac.** Sign in to wrangler, the Cloudflare tool. The wizard gives the event secret to the Worker with it.
   ```
   cd ~/govbase/apps/pipeline-workers
   bunx wrangler whoami
   ```
   If it says you are not signed in, run `bunx wrangler login`.
2. **Mac.**
   ```
   cd ~/govbase/apps/improve-parser-sdk-agent
   bash deploy/set-secrets.sh
   ```

The wizard has nine stages. Each stage shows one value, where to find it, and what to click. It opens the right web page for you. A pasted secret does not show on the screen.

- When GitHub already holds a value, the wizard asks before it replaces it. Answer `n` to keep it.
- A warning in yellow means that a stage set nothing. Do what it says.
- You can stop with Ctrl-C, and run it again later.
- The Claude stage needs a second terminal window for `claude setup-token`.
- The R2 stage: make the token for the bucket `govbase` (EU) only, with **Apply to specific buckets only**. Paste the two values under **S3 clients**, not **Token value**. The wizard refuses a value with the wrong length.

Good: the last screen says `GitHub holds the eleven secrets and the variable`. If it says `Not done`, it names each missing value. Fix the cause, then run the wizard again.

### Step 4.4. Delete the old secrets file

Your Mac ran the agent before, with its secrets in a file. The wizard made new values, so the file is not needed.

**Mac.**
```
rm -f ~/.govbase/mcp-internal.env
```

## Part 5. Protect the branches

A ruleset is a GitHub rule for a branch.

### Step 5.1. Protect `main` of `improve-parser-sdk-agent`

The deploy key is a root key in effect. This rule stops a deploy of code that no one reviewed.

**Browser.** Open `govbasedev/improve-parser-sdk-agent`. Go to Settings, Rules, Rulesets, New branch ruleset. The name is `protect main`. The target is `main`. Tick Restrict deletions, Block force pushes and Require a pull request before merging. Add the role Repository admin to the bypass list, so that you can still push `main` yourself.

### Step 5.2. Protect `main` of `parser-sdk`

The push key can write to every branch of `parser-sdk`. Skip this step if the ruleset `protect main` is there already.

**Browser.** Open `govbasedev/parser-sdk`. Make the same ruleset as in Step 5.1.

### Step 5.3. Check the Worker address

**Mac.**
```
grep IMPROVE_EVENT_URL ~/govbase/apps/pipeline-workers/wrangler.jsonc
```
Good: the address is `https://improve.govbase.co.uk`.

## Part 6. Deploy and check

### Step 6.1. Stop the old server on the Mac

Two tunnels with one name split the events between them.

**Mac.**
```
docker rm -f govbase-improve-tunnel govbase-mcp-internal
```
An error that says `No such container` is fine. Paper messages now wait on the queue. A message is lost after about 25 hours, so do Step 6.2 within a day.

### Step 6.2. Push and watch

1. **Mac.**
   ```
   cd ~/govbase/apps/improve-parser-sdk-agent
   git push origin main
   ```
2. **Browser.** Open the Actions tab of `govbasedev/improve-parser-sdk-agent`. Watch the run `deploy`.

   Good: all jobs are green. The last step shows `network`, `improve` and `tunnel` as `running`.

If the run fails, open the failed step. A line that starts with `deploy.sh:` says what is wrong. The usual cause is a secret that is not set.

You can push at any time. A deploy waits while a fix run works, at most 250 minutes, so `deploy` can stay yellow for hours. A deploy stops a check run, and the agent starts it again at once, for the papers that have no result yet. To deploy at once and stop a fix run: in the Actions tab, choose `deploy`, then **Run workflow**, and tick `deploy_now`.

### Step 6.3. Check the services

Nobody has tested the network setup on a real VPS. Steps 6.3 to 6.9 are the first test. If a step fails, run `docker compose logs network tunnel` and send the output to Claude. The output holds no secret.

**Mac.**
```
ssh -i ~/.govbase/improve-actions-key deploy@$VPS
cd /opt/govbase-improve
docker compose ps
```
Good: three services run. `network` says `healthy`. Stay in this window for the next steps.

### Step 6.4. Check the egress filter

**VPS**, as `deploy`, in `/opt/govbase-improve`.
```
docker compose exec improve cat /etc/resolv.conf
docker compose exec improve bun -e 'console.log((await fetch("https://api.anthropic.com")).status)'
docker compose exec improve bun -e 'await fetch("https://example.com")'
```
Good:
- `resolv.conf` names `127.0.0.1`.
- The first `fetch` prints a number.
- The second `fetch` fails.

### Step 6.5. Check the logs

**VPS**, as `deploy`.
```
docker compose exec improve tail -n 5 /data/improve-parser-sdk-agent.log
docker compose logs tunnel | grep -c "Registered tunnel connection"
```
Good:
- The log shows `listener process started`, then `listener open`.
- The count is 1 or more.

If something is wrong:
- A line that starts with `error:` needs a look.
- `docker compose logs network` shows each name that the filter refused. If the agent needs one, add it to `docker/egress/allowed.list`, and deploy again.
- If `improve` is `restarting`, a setting is wrong. Each `setting problem` line in `docker compose logs improve` names one setting.

### Step 6.6. Check the event path

1. **VPS**, as `deploy`. Send an event with no signature, inside the container.
   ```
   docker compose exec improve bun -e 'const answer = await fetch("http://127.0.0.1:8788/events", { method: "POST", body: "{}" }); console.log(answer.status)'
   ```
   Good: `401`.
2. **Mac.** Send the same through the tunnel.
   ```
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'content-type: application/json' -d '{}' https://improve.govbase.co.uk/events
   ```
   Good: `401`. A `502` or `530` means that the tunnel does not reach the server. Read `docker compose logs tunnel`. Then run `docker compose up -d --force-recreate tunnel`.

### Step 6.7. Check the push key

This pushes nothing, because of `--dry-run`.

**VPS**, as `deploy`.
```
docker compose exec --user improve-run improve git -C /data/parser-sdk push --dry-run origin HEAD:refs/heads/fix/round-0
```
Good: `* [new branch] HEAD -> fix/round-0`.

### Step 6.8. Check the open ports

**VPS**, as `ubuntu`. Use a window with your own key.
```
sudo ss -tlnp
sudo ufw status
```
Good: only SSH listens on a public address. `ufw` is `active` and allows only SSH.

### Step 6.9. Check a restart

Do this when no run is going on.

**VPS**, as `ubuntu`.
```
sudo reboot
```
Wait two minutes. Then do Step 6.3 again.

Good: three services run, and `network` says `healthy`. If not, run `systemctl status govbase-improve.service` and send the output to Claude.

## Part 7. Later work

### Clean up the Mac

Do this after Part 6 passes.

**Mac.**
```
cd ~/.govbase/work && claude mcp remove govbase-internal
cd ~ && rm -rf ~/.govbase/work ~/.govbase/mcp-internal.log ~/.govbase/tunnel
rm -f ~/.cloudflared/config.yml
```
Keep `~/.cloudflared/cert.pem` and the file `<tunnel id>.json`. The command `cloudflared tunnel token` needs them.

When you no longer need the old record of the Mac:
```
docker volume rm govbase-improve && docker image rm govbase-mcp-internal
```

### Stop the agent

**VPS.** As `deploy`, in `/opt/govbase-improve`, run `docker compose stop`. To keep it off after a restart of the VPS, run `sudo systemctl disable govbase-improve.service` as `ubuntu`.

### If the agent loses the network

**VPS**, as `deploy`, in `/opt/govbase-improve`: `docker compose up -d --force-recreate`.

### If the agent cannot read R2

The log shows `error: paper store failed` with a reason, such as `AccessDenied`. The run saves no result, so no paper is lost. The agent tries the check again after 60 minutes, five times at most.

1. **Mac.** Run the wizard, and answer `y` only at stage 6, the R2 key.
2. **Mac.** Deploy again: push to `main`, or run the newest `deploy` run again.

### Roll back

**VPS**, as `deploy`, in `/opt/govbase-improve`. List the last three images.
```
docker image ls govbase-improve-parser-sdk-agent
```
Edit `.env`. Set `IMAGE=` to an older `govbase-improve-parser-sdk-agent:<commit id>`. Then run `docker compose up -d`.

### See the agent in Grafana

The agent sends metrics to Grafana Cloud each minute. A metric is a number about the agent, such as the count of events.

1. **Browser.** Open Grafana, then **Dashboards**, then **New**, then **Import**. Upload `apps/improve-parser-sdk-agent/grafana/dashboards/improve-agent.json`. Choose the folder **Govbase**.
2. Import the alert rules of `apps/improve-parser-sdk-agent/grafana/alerts.yaml` the same way as the alert rules of the pipeline. Give them the contact point `Govbase email`.

Good: the dashboard **Govbase improve agent** shows the memory of the listener within two minutes of a deploy.

If it stays empty: **VPS**, as `deploy`, in `/opt/govbase-improve`:
```
docker compose exec improve grep "metrics" /data/improve-parser-sdk-agent.log | tail -3
```
- `status 401` means that the Grafana token is wrong. Run the wizard again for that token.
- `time limit` or another reason means that the egress filter may refuse the address. Run `docker compose logs network | tail`.

### Change one secret

1. **Mac.** Run the wizard of Step 4.3. Answer `y` only for the secret that you change.
2. **Browser.** In the Actions tab, open the newest `deploy` run on `main`. Click **Re-run all jobs**.
3. Only for `IMPROVE_DEPLOY_KEY`: **VPS**, as `deploy`, run `docker compose restart improve` after the deploy.

### Rotate everything

Do this if your OVH account or a backup may be exposed.
1. **Mac.** Make a new tunnel. The wizard reads the token of the tunnel that exists. So a new token needs a new tunnel.
   ```
   cloudflared tunnel delete -f govbase-improve
   cloudflared tunnel create govbase-improve
   cloudflared tunnel route dns --overwrite-dns govbase-improve improve.govbase.co.uk
   ```
   From the first command until the deploy of step 4, no event reaches the agent.
2. Run the wizard of Step 4.3. Answer `y` for each secret.
3. Make a new deploy key as in Step 3.2. Run `prepare.sh` again with the new public key. Set `IMPROVE_SSH_KEY` again.
4. Deploy.

### Set the update time and the restart time again

The two times are the same as on the servers of the pipeline and on the VPS of the content agent: updates at 02:00 UK time, and a restart at 03:30 UTC. `deploy/prepare.sh` sets them. A VPS that was set up before 24 December 2026 still has the old times: updates from 06:00 UTC, and a restart at 05:00. To give it the new times, run the setup again. It stops no run and no service.

1. Do Step 3.4 and Step 3.5 again. They copy the new `prepare.sh` and run it.
2. **Mac.** Check the times. Replace `<your key>` with the file name of your own key.
   ```
   ssh -i <your key> ubuntu@$VPS 'timedatectl show --property=Timezone --value; grep Reboot-Time /etc/apt/apt.conf.d/52govbase-upgrades; systemctl list-timers apt-daily-upgrade.timer --no-pager'
   ```
   Good:
   - The first line is `UTC`.
   - The second line has `"03:30"`.
   - The table shows the next time under `NEXT`. In winter it is between `02:00` and `02:10 UTC`. In summer it is between `01:00` and `01:10 UTC`, which is 02:00 UK time.

To change a time, change it in three files in one piece of work: `tools/vps/installHost.sh` of the pipeline, and `deploy/prepare.sh` of `improve-parser-sdk-agent` and of `content-agent`. Then run each setup script again on its server.

### Make a new Claude token

The weekly workflow fails after 330 days, and GitHub emails you. Run the wizard of Step 4.3. Answer `y` only for `CLAUDE_CODE_OAUTH_TOKEN`. Then deploy.
