# Deploy the content agent on its VPS

This guide puts the content agent on its own OVH VPS. The app is `apps/content-agent`. Each step says where to work, what to type, and what a good result looks like. Do the steps in order.

**Where to work.** Each step starts with one of these words:
- **Mac:** a terminal on your Mac.
- **VPS:** a terminal on the VPS, after you log in with SSH.
- **Browser:** a web page.

**What the agent does.** It listens for events, and asks Jev about each paper. After Part 9 it also writes articles for the best papers, and puts them in Linear for you to review. After Part 10 it puts an article on the test site when you set `On dev`, and on the live site when you set `Approved`. The Worker `pipeline-workers` sends the events only after Part 6, so the agent takes no event before that part.

**Where you are.** You did Parts 2 to 6, Part 9 and Steps 10.1 to 10.10 on 24 December 2026. The first article is on the test site. Step 10.11 is next, when the new design is complete. The live site has no articles and is not in search engines until its new design is complete.

## Part 1. What makes the VPS safe

**Words used in this section**
- **SSH** logs you in to another computer, with a key and not a password.
- A **secret** is a password that a program needs.
- **Egress** means traffic that leaves the VPS.
- A **tunnel** is a Cloudflare connection that brings events to the VPS, with no open port.

Part 3 and the deploy build all of this.

| Risk | What stops it |
| --- | --- |
| Password guessing | SSH takes keys only. `fail2ban` blocks an address that keeps failing. |
| Root login | Root cannot log in. Only `deploy` and your admin user may. If the SSH server refuses the new settings, the script removes them, so it cannot lock you out. |
| Open ports | `ufw`, the firewall, lets in SSH only. The compose file has no `ports:` line. |
| Old software | Security updates install by themselves at 02:00 UK time. The VPS restarts at 03:30 UTC when an update needs it. A systemd unit starts the services again after each restart. |
| Secrets on disk | Only `deploy` reads `.env`, which holds the secrets. Your admin user reads it only with `sudo`. |
| A hacked container | The egress filter drops all traffic that leaves, except DNS and ports 443 and 7844 to the domains in `docker/egress/allowed.list`: Jev, OpenRouter, Linear, R2, Bing, the tunnel and the metrics address of Grafana Cloud. IPv6 is off. The agent runs as the user `bun`, with no right of root. |
| A request to a council | No address of a council is in the list, so the agent cannot request one. |
| A leaked backup | OVH can back up the whole disk, with the secret file. Two-step login protects the account. Part 11 says how to replace the secrets. |
| A model that costs too much | The key of OpenRouter has a credit limit, which you set in Step 9.3. An article has at most 3 tries and 10 changes. |

The times are the same on every Govbase server:

| What | When |
| --- | --- |
| Security updates install | 02:00 UK time |
| A server restarts, if an update needs it | 03:30 UTC |
| The morning run of the pipeline starts | 06:00 UK time |

So no server updates or restarts during the morning run.

Two limits stay, and no code can remove them:
- **The deploy key.** `deploy` can start any container, so its key is a root key in effect. Keep it only on your Mac and in the GitHub secret. Step 6.1 protects `main`.
- **The egress filter.** It limits names and ports. It does not stop data that leaves through an allowed service.

## Part 2. Before you start

### Step 2.1. The tools

**Mac.** You need `gh`, `cloudflared` and `bun`.
```
gh auth status
cloudflared --version
bun --version
```
Good: `gh` says that you are signed in. The other two print a version. If `gh` says you are not signed in, run `gh auth login`.

**Mac.** Check that GitHub has the repository.
```
gh repo view govbasedev/content-agent --json name
```
Good: it prints `{"name":"content-agent"}`. If it prints an error, make the repository `govbasedev/content-agent` on GitHub first: private, with no README.

### Step 2.2. The values that the deploy needs

**Words used in this section**
- A **wizard** is a script that asks one question at a time.

The deploy needs sixteen secrets. They live in the GitHub Actions settings of `content-agent`. At each deploy, GitHub Actions writes them on the VPS. A wizard asks you for each one in Part 4. It saves no value in a file.

| Name | What it is | Where the wizard gets it |
| --- | --- | --- |
| `CONTENT_HOST` | The IP address of the VPS | You type it. The OVH console shows it |
| `CONTENT_KNOWN_HOSTS` | The host key of the VPS | It reads it from the VPS |
| `CONTENT_SSH_KEY` | The private key of the `deploy` user | The file of Step 3.2 |
| `CONTENT_TUNNEL_TOKEN` | The Cloudflare Tunnel token | It reads it with `cloudflared` |
| `GOVBASE_EVENT_SECRET` | The secret that signs events | It makes it, and gives it to the Worker too |
| `GOVBASE_R2_ACCESS_KEY_ID` | R2 key id, read only | You paste it from the Cloudflare dashboard |
| `GOVBASE_R2_SECRET_ACCESS_KEY` | R2 secret, read only | You paste it from the Cloudflare dashboard |
| `GOVBASE_JEV_API_KEY` | The key of Jev | You paste it from your TypeSafe account |
| `GOVBASE_GRAFANA_API_TOKEN` | The token that sends the metrics | You paste it from Grafana Cloud |
| `GOVBASE_OPENROUTER_API_KEY` | The key of OpenRouter, for the models that write | You paste it from your OpenRouter account |
| `GOVBASE_LINEAR_CLIENT_ID` | The id of the Linear application `Govbase` | You paste it from Linear |
| `GOVBASE_LINEAR_CLIENT_SECRET` | The secret of that application | You paste it from Linear |
| `GOVBASE_LINEAR_WEBHOOK_SECRET` | The signing secret of the webhook of the team `Content` | You paste it from Linear |
| `GOVBASE_ARTICLES_ACCESS_KEY_ID` | Key id for the bucket of the public articles | You paste it from the Cloudflare dashboard |
| `GOVBASE_ARTICLES_SECRET_ACCESS_KEY` | The secret of that key | You paste it from the Cloudflare dashboard |
| `GOVBASE_BING_API_KEY` | The key of Bing Webmaster Tools | You paste it from Bing Webmaster Tools |

Never paste a secret into a chat.

## Part 3. Make the VPS safe

### Step 3.1. Get the address and set two variables

1. **Browser.** Turn on two-step login in your OVH account, if it is off.
2. **Browser.** Open the OVH console: Bare Metal Cloud, then VPS. The VPS needs Ubuntu 24.04. If it has another system, reinstall it there. Copy its IPv4 address.
3. **Mac.** Save the address and your own key in two variables. Replace `1.2.3.4`. Set both again in each new terminal window.
   ```
   export VPS=1.2.3.4
   export KEY=~/.ssh/govbase_ed25519
   ```
   `KEY` is your own SSH key, the one that you use for the pipeline servers. If your key has another file name, put that name there. `ls ~/.ssh/*.pub` lists your keys. `KEY` is the name with no `.pub`.

### Step 3.2. Make the deploy key

GitHub uses this key to deploy. It has no passphrase.

**Mac.**
```
mkdir -p ~/.govbase
ssh-keygen -t ed25519 -N '' -C content-deploy -f ~/.govbase/content-actions-key
```
Good: two files, `content-actions-key` and `content-actions-key.pub`.

### Step 3.3. Put your own key on the VPS

1. **Mac.** Log in once with the password from the OVH email. If OVH asks for a new password, set one. Then type `exit`.
   ```
   ssh ubuntu@$VPS
   ```
2. **Mac.** Copy your key to the VPS. Type the password when asked.
   ```
   ssh-copy-id -i $KEY ubuntu@$VPS
   ```
   Good: `Number of key(s) added: 1`.
3. **Mac.** Check that the key works with no password.
   ```
   ssh -i $KEY ubuntu@$VPS 'lsb_release -rs'
   ```
   Good: it prints `24.04`.

### Step 3.4. Copy the setup files

**Mac.**
```
cd ~/govbase/apps/content-agent
scp -i $KEY deploy/prepare.sh ~/.govbase/content-actions-key.pub ubuntu@$VPS:
```
Good: both files are listed with a size.

### Step 3.5. Run the setup once

1. **Mac.** Log in as `ubuntu`. Keep this window open until Step 3.6 is done.
   ```
   ssh -i $KEY ubuntu@$VPS
   ```
2. **VPS.**
   ```
   sudo sh prepare.sh "$(cat content-actions-key.pub)"
   ```
   It takes a few minutes.

   Good: the last line starts with `prepare.sh: done`.

If it stops with a message, the message names the problem. Fix it, then run it again. It is safe to run twice.

### Step 3.6. Check each result

Use a second window. Keep the first window open. Set `VPS` and `KEY` again in the second window, as in Step 3.1.

1. **Mac.** Check the logins.
   ```
   ssh -o IdentitiesOnly=yes -i $KEY ubuntu@$VPS 'echo admin ok'
   ssh -o IdentitiesOnly=yes -i ~/.govbase/content-actions-key deploy@$VPS 'docker ps'
   ssh root@$VPS
   ssh -o PubkeyAuthentication=no ubuntu@$VPS
   ```
   Good:
   - The first prints `admin ok`.
   - The second prints a table header and no rows.
   - The last two say `Permission denied`.

   If one of the first two fails, use the first window to fix it.
2. **Mac.** Check the times.
   ```
   ssh -i $KEY ubuntu@$VPS 'timedatectl show --property=Timezone --value; grep Reboot-Time /etc/apt/apt.conf.d/52govbase-upgrades; systemctl list-timers apt-daily-upgrade.timer --no-pager'
   ```
   Good:
   - The first line is `UTC`.
   - The second line has `"03:30"`.
   - The table shows the next time under `NEXT`. In winter it is between `02:00` and `02:10 UTC`. In summer it is between `01:00` and `01:10 UTC`, which is 02:00 UK time.

## Part 4. Set the secrets

### Step 4.1. Make the tunnel

**Mac.**
```
cloudflared tunnel list
```
If the command asks you to sign in, run `cloudflared tunnel login`.

If there is no row named `govbase-content`, make the tunnel and its address:
```
cloudflared tunnel create govbase-content
```
Good: the last line is `Created tunnel govbase-content with id <id>`. Copy the id.

Then give the tunnel its address. Put the id in place of `<id>`. Use the id and not the name: with the name, `cloudflared` gave the address to another tunnel on 23 December 2026.
```
cloudflared tunnel route dns --overwrite-dns <id> content.govbase.co.uk
```
Good: the line ends with `tunnelID=` and the id of `govbase-content`. If it shows another id, the address leads to another server: run the command again with the right id.

### Step 4.2. Run the wizard

1. **Mac.** Sign in to wrangler, the Cloudflare tool. The wizard gives the event secret to the Worker with it.
   ```
   cd ~/govbase/apps/pipeline-workers
   bunx wrangler whoami
   ```
   If it says you are not signed in, run `bunx wrangler login`.
2. **Mac.**
   ```
   cd ~/govbase/apps/content-agent
   bash deploy/set-secrets.sh
   ```

The wizard has twelve stages. Each stage shows one value, where to find it, and what to click. It opens the right web page for you. A pasted secret does not show on the screen.

| Stage | Value | What you do |
| --- | --- | --- |
| 1 | The address of the VPS | Type the IP address |
| 2 | The key of the deploy user | Nothing. It reads the file of Step 3.2 |
| 3 | The tunnel token | Nothing. It reads it with `cloudflared` |
| 4 | The event secret | Nothing. It makes it, for GitHub and for the Worker |
| 5 | The R2 key | Make a token in the Cloudflare dashboard. Paste two values |
| 6 | The Jev key | Copy the key from your TypeSafe account. Paste it |
| 7 | The Grafana token | Make an access policy token in Grafana Cloud. Paste it |
| 8 | The OpenRouter key | Make a key with a credit limit. Paste it |
| 9 | The Linear app | Copy the two values of the application `Govbase`. Paste them |
| 10 | The Linear webhook secret | Copy the signing secret of the webhook. Paste it |
| 11 | The R2 key of the articles | Make a second token in the Cloudflare dashboard. Paste two values. Step 10.8 says how |
| 12 | The Bing key | Copy the key from Bing Webmaster Tools. Paste it. Step 10.8 says how |

- When GitHub already holds a value, the wizard asks before it replaces it. Answer `n` to keep it.
- A warning in yellow means that a stage set nothing. Do what it says.
- You can stop with Ctrl-C, and run it again later.
- The R2 stage: make the token for the bucket `govbase` (EU) only, with **Apply to specific buckets only** and **Object Read only**. Paste the two values under **S3 clients**, not **Token value**. The wizard refuses a value with the wrong length.
- The Jev stage: the wizard opens the TypeSafe site. Open the page of your API keys there.
- The Grafana stage: make an access policy named `govbase-content-agent`, for the stack that the pipeline uses, with the scope **Write** for metrics and nothing more. Then add a token to it. The token starts with `glc_`.

Good: the last screen says `GitHub holds the sixteen secrets`. Under that line it names each value that this run sent.

If it says `Not done`, it names each value that is missing, and each value that it did not replace. Fix the cause, then run the wizard again.

The VPS gets a new value only at the next deploy. The first deploy is Step 5.1.

## Part 5. Deploy and check

### Step 5.1. Push and watch

1. **Mac.**
   ```
   cd ~/govbase/apps/content-agent
   git push -u origin main
   ```
2. **Browser.** Open the Actions tab of `govbasedev/content-agent`. Watch the run `deploy`.

   Good: all jobs are green. The last step shows `network`, `content` and `tunnel` as `running`.

If the run fails, open the failed step. A line that starts with `deploy.sh:` says what is wrong. The usual cause is a secret that is not set.

The deploy checks the listener itself. It sends one request with no signature, inside the container, and waits for the answer `401`. So a green run means that the agent started with its settings.

### Step 5.2. Check the services

Nobody has tested these files on a real VPS. Steps 5.2 to 5.7 are the first test. If a step fails, run these two commands on the VPS and send the output to Claude. The output holds no secret.
```
docker compose logs --tail 50 network content tunnel
docker compose exec content tail -n 50 /data/content-agent.log
```
The agent writes its own lines to the file `/data/content-agent.log`. Only a problem at its start goes to `docker compose logs content`.

**Mac.**
```
ssh -i ~/.govbase/content-actions-key deploy@$VPS
cd /opt/govbase-content
docker compose ps
```
Good: three services run. `network` says `healthy`. Stay in this window for the next steps.

### Step 5.3. Check the egress filter

**VPS**, as `deploy`, in `/opt/govbase-content`.
```
docker compose exec content cat /etc/resolv.conf
docker compose exec content bun -e 'console.log((await fetch("https://api.typesafe.ai")).status)'
docker compose exec content bun -e 'await fetch("https://example.com")'
```
Good:
- `resolv.conf` names `127.0.0.1`.
- The first `fetch` prints a number.
- The second `fetch` fails.

### Step 5.4. Check the logs

**VPS**, as `deploy`.
```
docker compose exec content tail -n 5 /data/content-agent.log
docker compose logs tunnel | grep -c "Registered tunnel connection"
```
Good:
- The log shows `listener process started`, then `listener open`, then one `event refused` with the status 401. That last line is the check of the deploy.
- The count is 1 or more.

If something is wrong:
- `docker compose logs network` shows each name that the filter refused. If the agent needs one, tell Claude.
- If `content` is `restarting`, a setting is wrong. Each `setting problem` line in `docker compose logs content` names one setting. The `tail` command does not work while the service restarts.

### Step 5.5. Check the event path

1. **VPS**, as `deploy`. Send an event with no signature, inside the container.
   ```
   docker compose exec content bun -e 'const answer = await fetch("http://127.0.0.1:8789/events", { method: "POST", body: "{}" }); console.log(answer.status)'
   ```
   Good: `401`.
2. **Mac.** Send the same through the tunnel.
   ```
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'content-type: application/json' -d '{}' https://content.govbase.co.uk/events
   ```
   Good: `401`. A `502` or `530` means that the tunnel does not reach the listener. Read `docker compose logs tunnel`. Then run `docker compose up -d --force-recreate tunnel`.

### Step 5.6. Check the open ports

**VPS**, as `ubuntu`. Use a window with your own key.
```
sudo ss -tlnp
sudo ufw status
```
Good: only SSH listens on a public address. `ufw` is `active` and allows only SSH.

### Step 5.7. Check a restart

**VPS**, as `ubuntu`.
```
sudo reboot
```
Wait two minutes. Then do Step 5.2 again.

Good: three services run, and `network` says `healthy`. If not, run `systemctl status govbase-content.service` and send the output to Claude.

## Part 6. Turn on the events

**Words used in this section**
- The **Worker** is the app `pipeline-workers`, which runs at Cloudflare. It sends one event to the agent for each paper whose text is complete.
- A **notification rule** tells R2, the file store, to put a message on a queue each time a file is made in one folder.
- A **scan** is the words that the OCR step of the pipeline reads from the pages of a paper that are pictures.

Do this part only after Part 5 is good. Before that, the Worker has no server to send to, and each paper message tries again for about 25 hours and is then lost.

Do it when no run of the pipeline is going, so the first events come from a run that you watch.

### Step 6.1. Check that the Worker has the secret

**Mac.**
```
cd ~/govbase/apps/pipeline-workers
bunx wrangler secret list
```
Good: the list has `CONTENT_EVENT_SECRET`. The wizard of Step 4.2 put it there. If it is missing, run the wizard again and answer `y` for the event secret. Then deploy the agent again, as in "Change one secret" in Part 11.

### Step 6.2. Add the notification rule for scans

**Mac.**
```
cd ~/govbase/apps/pipeline-workers
bunx wrangler r2 bucket notification create govbase --event-type object-create --queue govbase-improve --prefix scans/ --suffix .md --jurisdiction eu
bunx wrangler r2 bucket notification list govbase --jurisdiction eu
```
Good: the list shows two rules for the queue `govbase-improve`: one with the prefix `documents/` and one with the prefix `scans/`.

The Worker that runs today does nothing with a scan message, so this step is safe before the next one.

### Step 6.3. Deploy the Worker

**Mac.**
```
cd ~/govbase/apps/pipeline-workers
git push
```
**Browser.** Open `https://github.com/govbasedev/pipeline-workers/actions` and watch the run `deploy`.

Good: the run is green.

### Step 6.4. Check the first events

The Worker sends an event only for a paper that the pipeline parses or scans after Step 6.3. So wait for the next run of the pipeline, or start one.

1. **Browser.** Open the Cloudflare dashboard: Workers & Pages, then `govbase-pipeline-workers`, then Logs.

   Good: lines that start with `Content event sent`. A line `Content event waits` with `answered 401` means that the Worker and the agent hold different secrets: do "Change one secret" in Part 11 for the event secret. A line `Content not ready` means that the Worker has no secret: do Step 6.1.
2. **VPS**, as `deploy`, in `/opt/govbase-content`. Count the papers that the agent holds.
   ```
   docker compose exec content bun -e 'import { Database } from "bun:sqlite"; const record = new Database("/data/content.sqlite", { readonly: true }); console.table(record.query("SELECT state, count(*) AS paper_count FROM papers GROUP BY state").all());'
   ```
   Good: the table has one row or more. A paper of a meeting that is more than 30 days old is not in the table, because the agent skips it.

To stop the events again, ask Claude to take the Worker change back in `pipeline-workers`, and push that commit. The agent keeps what it has.

## Part 7. Protect the branch

**Words used in this section**
- A **ruleset** is a GitHub rule for a branch.

### Step 7.1. Protect `main` of `content-agent`

The deploy key is a root key in effect. This rule stops a deploy of code that no one reviewed.

**Browser.** Open `govbasedev/content-agent`. Go to Settings, Rules, Rulesets, New branch ruleset. The name is `protect main`. The target is `main`. Tick Restrict deletions, Block force pushes and Require a pull request before merging. Add the role Repository admin to the bypass list, so that you can still push `main` yourself.

## Part 8. Turn on the metrics

**Words used in this section**
- A **metric** is a number that the agent measures, such as the count of events.
- A **dashboard** is a page in Grafana that shows metrics as charts. A **panel** is one chart.
- An **alert rule** is a check that Grafana runs each minute. It sends an email when the check fails.

The agent sends its metrics to Grafana Cloud each minute. The code for this came after the first deploy, so the VPS of 24 December 2026 does not have the Grafana token. Do this part once.

Do Steps 8.1 and 8.2 in this order. A deploy with no Grafana token fails before it changes the VPS, and the old agent keeps running.

### Step 8.1. Set the Grafana token

1. **Mac.**
   ```
   cd ~/govbase/apps/content-agent
   bash deploy/set-secrets.sh
   ```
2. At stages 1 to 6, answer `n`. GitHub holds those values already.
3. At stage 7, the wizard opens Grafana Cloud. Make an access policy named `govbase-content-agent`, for the stack that the pipeline uses. Tick the scope **Write** for metrics, and nothing more. Add a token with the same name and no expiration. Paste the token. It starts with `glc_`.
4. At stages 8 to 10, do what Step 9.3 says. At stages 11 and 12, do what Step 10.8 says. The deploy needs those values too.

Good: the last screen says `GitHub holds the sixteen secrets`, and names the values that this run sent.

### Step 8.2. Deploy

1. **Browser.** Do Step 10.7, and point 1 of Step 10.9. `main` also holds the part that puts articles on the sites, so an issue that is `Approved` goes live after this push.
2. **Mac.** Push the commit with the metrics to `main` of `content-agent`.
3. **Browser.** Open the Actions tab of `govbasedev/content-agent`. Wait for the `deploy` run.

Good: the run is green.

If the deploy stops with `GOVBASE_GRAFANA_API_TOKEN is not set`, do Step 8.1, then click **Re-run all jobs**.

### Step 8.3. Check the log

**VPS**, as `deploy`, in `/opt/govbase-content`. Wait two minutes after the deploy.
```
docker compose exec content sh -c 'grep -E "metrics (not sent|sent again)" /data/content-agent.log | tail -n 1'
docker compose logs --tail 20 content
```
The first command shows the newest line about the metrics. The log file stays across deploys, so an old line can still be there.

Good: the first command prints nothing, or a line with `metrics sent again`. The second shows no `setting problem` line.

If the newest line is `error: metrics not sent, the next sends are tried`, look at its reason. A line `error: metrics not sent at the stop` is from the stop of the old container: look at its time, and read the reason in the same way.

| Reason | Cause |
| --- | --- |
| `status 401` | The token is wrong, or it is for another stack. Do Step 8.1 with `y` at stage 7, then deploy again |
| `status 403` | The access policy has no **Write** scope for metrics |
| `time limit` or an error name | The egress filter refuses the address. Run `docker compose logs --tail 30 network`, and check that `otlp-gateway-prod-gb-south-1.grafana.net` is in `docker/egress/allowed.list` |

### Step 8.4. Import the dashboard

**Browser.** Open Grafana, then **Dashboards**, then **New**, then **Import**. Upload `apps/content-agent/grafana/dashboards/content-agent.json`. Choose the folder **Govbase**.

Good: the dashboard **Govbase content agent** shows the papers in the record within two minutes.

The dashboard has five panels, which is the most that a Govbase dashboard may have: events by result, papers by state, judged papers by result, requests to Jev by result, and the time since the last event with the age of the oldest waiting paper. The line for the last event is empty after each deploy, until the next event comes.

### Step 8.5. Send the alert rules

The Grafana pages cannot import the file of the alert rules. The rules go in with the provisioning API of Grafana, which is a way for a program to make rules. The rules of the pipeline went in the same way.

1. **Browser.** Sign in to Grafana in Chrome. Open **Connections**, then **Data sources**. Check that the Prometheus data source has the uid `grafanacloud-prom`: the address of its page ends with it.
2. **Mac.** Open Claude Code in `~/govbase`. Ask: "Send the alert rules of `apps/content-agent/grafana/alerts.yaml` to Grafana from my browser, into the folder Govbase."
3. **Browser.** Open **Alerting**, then **Alert rules**. Open the group `govbase-content-agent`. Give its rules the contact point `Govbase email`, if they do not have it.

Good: the group `govbase-content-agent` shows seven rules, and each has the state **Normal**.

| Alert | What it means |
| --- | --- |
| The content agent sends no metrics | Grafana got no metric for 15 minutes |
| A paper of the content agent failed | A paper used all its tries |
| Tries of the content agent fail | More than 5 tries failed in 15 minutes. A wrong R2 key or Jev key shows here first |
| A paper waits for the judge for 6 hours | The judge is stopped, or each try fails |
| The listener of the content agent fails | The listener answered 500 to an event, after it read the body |
| Many events of the content agent have no good signature | More than 10 in 15 minutes. The Worker and the agent may hold different event secrets |
| The content agent refuses the body of events | A signed event had wrong fields, or a body was over 64 KiB |

## Part 9. Turn on the writing

**Words used in this section**
- A **round** is one pick of the best papers, at most three, with one article for each.
- A **stage** is one kind of writing: the first draft, an edit, or the final draft.
- A **webhook** is a request that Linear sends to the agent when something changes.
- **OpenRouter** is a service that gives one API for the models of many makers.

Do the steps in this order. A deploy without the four new secrets fails before it changes the VPS, and the old agent keeps running.

The first round starts about a minute after the deploy, when two things are true: no paper waits for Jev, and no event came for 30 minutes. It picks from all papers that are judged at that time.

### Step 9.1. Add the status `Final draft` in Linear

**Browser.** Open Linear, then **Settings**, then the team **Content**, then **Issue statuses**. Add a status under **Started** with the name `Final draft`. Write the name exactly like this.

Good: the team has the statuses `Waiting`, `Final draft`, `Approved` and `Rejected`. The agent makes no issue when one of them is missing. Step 10.7 adds one more, `On dev`.

### Step 9.2. Check the models

`apps/content-agent/deploy/settings.list` names the models. Each stage has two, with a comma between them:
```
GOVBASE_DRAFT_MODELS=google/gemini-4-neon,openai/gpt-6.2-sol
GOVBASE_EDIT_MODELS=google/gemini-4-neon,openai/gpt-6.2-sol
GOVBASE_FINAL_MODELS=google/gemini-4-neon,openai/gpt-6.2-sol
```
To change one, edit its line before the push. The name is the model id on `openrouter.ai/models`. A draft model must have a batch form at OpenRouter. One model means no test for that stage. Three models are refused.

### Step 9.3. Set the four new secrets

1. **Mac.**
   ```
   cd ~/govbase/apps/content-agent
   bash deploy/set-secrets.sh
   ```
2. Answer `n` at each stage whose value GitHub holds already.
3. At stage 8, make a key in OpenRouter with the name `govbase-content-agent`. Give it a credit limit. The account must have credit.
4. At stage 9, copy the Client ID and the Client secret of the application `Govbase` in Linear.
5. At stage 10, copy the signing secret of the webhook of the team `Content`. Do not change the address of the webhook yet.
6. At stages 11 and 12, do what Step 10.8 says.

Good: the last screen says `GitHub holds the sixteen secrets`.

### Step 9.4. Deploy

1. **Mac.** Push the commit with the writing to `main` of `content-agent`.
2. **Browser.** Open the Actions tab of `govbasedev/content-agent`. Wait for the `deploy` run.

Good: the run is green.

### Step 9.5. Move the webhook of Linear

1. **Browser.** Open Linear, then **Settings**, then **API**, then the webhook of the team `Content`. Change its address to:
   ```
   https://content.govbase.co.uk/linear
   ```
   Keep the events **Issues** and **Comments**. The signing secret stays the same.
2. **Mac.** Check that the path answers.
   ```
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -d '{}' https://content.govbase.co.uk/linear
   ```
   Good: `401`, because this request has no signature.

If you forget this step, the agent still works, but it answers a comment only at its next look, at most 15 minutes later.

### Step 9.6. Watch the first round

**VPS**, as `deploy`, in `/opt/govbase-content`.
```
docker compose exec content sh -c 'grep -E "round|batch|draft|issue|writer step|Linear" /data/content-agent.log | tail -n 20'
```
Good, in this order:
- `round started` with an `articleCount` from 1 to 3.
- `batch sent`, one line for each model.
- `draft written`, then `issue made`, one for each article. A batch can take up to 24 hours.

| Line | Cause |
| --- | --- |
| `draft failed` with `openrouter: status 401` | The key of OpenRouter is wrong. Do "If a key is wrong" in Part 11, stage 8 |
| `draft failed` with `openrouter: status 402` | The OpenRouter account has no credit, or the key is at its limit |
| `draft failed` with `openrouter: status 400` | A draft model has no batch form, or its name is wrong. Change `GOVBASE_DRAFT_MODELS` |
| `draft failed` with `wrong_number` or another check | The check stopped the text. The agent tries again after an hour, and names the fault to the model |
| `draft not checked, a later check comes` | Jev did not answer. The agent checks the same text again after an hour, and buys no new text |
| `writer step failed` with `linear sign-in: status 400` or `401` | The client id or the client secret is wrong. Stage 9 |
| `writer step failed` with `linear: the team has no Final draft` | Do Step 9.1 |
| `look at Linear failed` | The agent cannot read its issues, so it sees no comment and no status. The reason is on the line |
| `Linear message refused` after a comment | The signing secret is wrong. Stage 10 |

A failed draft has three tries, an hour apart. So fix a wrong key within two hours of the first `draft failed` line. After the last try the article is `failed`, and its paper is not picked again.

### Step 9.7. Review an article

**Browser.** Open the team `Content` in Linear. Each article is one issue with the label `Article`.

| You | The agent |
| --- | --- |
| write a comment | changes the article, and lists only the changed sentences in a comment |
| set `Final draft` | writes the last version, and sets `Waiting` again |
| set `On dev` | shows the article on the test site only, after Step 10.9 |
| set `Approved` or `Rejected` | saves your decision |
| edit the text yourself | nothing. The next change starts from your text |

You do not need a final draft. A good first draft can go to the site as it is.

**Do not set `Approved` before Step 10.12.** It puts the article on the live site.

### Step 9.8. Import the dashboard of the models

**Browser.** Open Grafana, then **Dashboards**, then **New**, then **Import**. Upload `apps/content-agent/grafana/dashboards/content-models.json`. Choose the folder **Govbase**.

Good: the dashboard **Govbase content models** shows one table. It is empty until the first article is in Linear. Each row is one stage and one model: how many articles, approved, rejected, changes asked for, and failed checks.

With three articles in a day, wait some weeks before you choose a model from it.

## Part 10. Put the articles on the site

**Words used in this section**
- A **bucket** is a folder for files at Cloudflare R2.
- A **sitemap** is a file that lists our pages for a search engine.
- **Bing Webmaster Tools** is the free tool in which Bing shows how people find a site. Copilot finds its sources with Bing.
- **Google Search Console** is the same kind of tool for Google Search.
- To **list** a page means that a search engine shows it in its results.
- The **test site** is a second copy of the site, at `https://dev.govbase.co.uk`. You try the new design there, and read articles there before they go public.
- The **live site** is `https://govbase.co.uk`. Everyone can open it.
- To **promote** an article means to move it from the test site to the live site.
- An **IP address** is the number of your internet connection.
- The **place** of a page is where it stands in the results of a search. Place 1 is the top.

Do the steps in this order:

| Steps | When | What |
| --- | --- | --- |
| 10.1 to 10.7 | Done | The site is online with no articles, and hidden from search engines. The test site is open for your IP address only. Bing and Google know that you own the site. Linear has the status `On dev` |
| 10.8 to 10.10 | Done | The agent puts each article that is `On dev` on the test site. Do Step 10.10 again for each new article |
| 10.11 to 10.13 | When the new design is complete | Put the design live, promote the articles, let search engines list the site |
| 10.14 and 10.15 | After that | Daily use |

The status of an issue in Linear says where its article is:

| Status in Linear | On the test site | On the live site |
| --- | --- | --- |
| `Waiting`, `Final draft` or `Rejected` | No | No |
| `On dev` | Yes | No |
| `Approved` | Yes | Yes |

There is one exception. While you change an article that is live, the live site keeps its old text until you set `Approved` again.

**Do not set `Approved` before Step 10.12.** After Step 10.9, each article that has the status `Approved` goes on the live site about a minute later. The live site is hidden from search engines, but everyone who has the address can open it.

### Step 10.1. Make the bucket

**Mac.**
```
cd ~/govbase/apps/pipeline-workers
bunx wrangler r2 bucket create govbase-articles --jurisdiction eu
bunx wrangler r2 bucket list --jurisdiction eu
```
Good: the list has `govbase` and `govbase-articles`. Keep `--jurisdiction eu`: it keeps the files in the EU, and nobody can change it later.

### Step 10.2. Give GitHub a key that deploys the site

The site is a Worker, as `pipeline-workers` is. GitHub needs a Cloudflare token to deploy it.

1. **Browser.** Open the Cloudflare dashboard, then **Manage account**, then **Account API tokens**, then **Create Token**. Choose the template **Edit Cloudflare Workers**. Remove the two lines **Workers KV Storage** and **Workers R2 Storage**: with them the token could change every file of the pipeline. Add the line **Account**, **D1**, **Edit**: the deploy makes the tables of the accounts with it. Choose your account, and the zone `govbase.co.uk` only. Give it the name `govbase-site-deploy`. Create it and copy it.
2. **Mac.** This command asks for the token. Paste it there.
   ```
   gh secret set CLOUDFLARE_API_TOKEN --repo govbasedev/site
   ```

Good: it prints `Set Actions secret CLOUDFLARE_API_TOKEN for govbasedev/site`.

### Step 10.3. Deploy the site

1. **Browser.** In the Cloudflare dashboard, open the zone `govbase.co.uk`, then **DNS**. Look for a record with the name `govbase.co.uk` itself and the type `A`, `AAAA` or `CNAME`. The deploy puts its own record there, and can replace an old one without a question. If there is one, stop and check that nothing uses it. Records of other types, such as `MX` and `TXT`, can stay.
2. **Mac.** Bring the list of packages up to date. The site has new packages, and its deploy fails without this.
   ```
   cd ~/govbase/apps/site
   bun install
   make check
   ```
3. **Mac.** Commit the change, with `bun.lock`, and push it to `main` of `site`.
4. **Browser.** Open the Actions tab of `govbasedev/site`. Wait for the `deploy` run.
5. **Browser.** Open `https://govbase.co.uk/articles/`.

Good: the run is green, and the page says "There are no articles yet". The address `https://govbase.co.uk/` still shows the 404 page.

If the deploy fails with an error about permission, the token of Step 10.2 needs one more right. Cloudflare does not say which rights are the least. Copy the error line into Claude Code.

### Step 10.4. Hide the site from search engines

The site has a switch, `IS_LISTED_IN_SEARCH` in `apps/site/src/lib/siteAddress.ts`. While it is `false`, each page tells search engines not to list it.

1. **Mac.** Commit the change of the site, and push it to `main` of `site`. Wait for the `deploy` run.
2. **Mac.** Look for the tag in the live page:
   ```
   curl -s https://govbase.co.uk/articles/ | grep -o '<meta name="robots"[^>]*>'
   ```

Good: it prints `<meta name="robots" content="noindex"/>`. A person with the link can still open the site.

### Step 10.5. Open the test site for your IP address only

Make the rule first. Then the test site is never open to other people.

1. **Mac.** Find your two addresses. The second command prints nothing when your connection has no IPv6, the newer kind of address.
   ```
   curl -4 -s https://www.cloudflare.com/cdn-cgi/trace | grep '^ip='
   curl -6 -s https://www.cloudflare.com/cdn-cgi/trace | grep '^ip='
   ```
2. **Mac.** Shorten the IPv6 address, because your Mac changes its second half often. Keep the first four groups, and end with `::/64`. So `2001:db8:1:2:aaaa:bbbb:cccc:dddd` becomes `2001:db8:1:2::/64`.
3. **Browser.** In the Cloudflare dashboard, open the zone `govbase.co.uk`, then **Security**, then **Security rules**. Click **Create rule**, then **Custom rules**. Give it the name `dev only for the owner`.
4. Click **Edit expression**. Paste this line, with your two addresses in place of the examples. Leave out the second one if you have none.
   ```
   (http.host eq "dev.govbase.co.uk" and not ip.src in {203.0.113.7 2001:db8:1:2::/64})
   ```
5. Choose the action **Block**, and click **Deploy**. The Free plan has five rules of this kind for a zone. This uses one.
6. **Mac.** Make the branch `dev`. Its push deploys the test site, and makes the DNS record `dev`. No record with that name existed on 24 December 2026.
   ```
   cd ~/govbase/apps/site
   git switch -c dev
   git push -u origin dev
   ```
7. **Browser.** Wait for the `deploy` run of `dev` in the Actions tab of `govbasedev/site`. Then open `https://dev.govbase.co.uk/articles/`.
8. **Phone.** Turn Wi-Fi off, and open the same address.

Good: your Mac shows the site, and your phone shows a page of Cloudflare that says that you are blocked.

If your phone shows the site, the rule does not work. In the dashboard, open the Worker `govbase-site-dev`, and remove its domain. Then copy the rule into Claude Code, without your addresses.

- When your Mac is blocked later, your internet connection has a new address. Do points 1 and 2 again, and change the rule.
- A VPN gives you another address too. So does iCloud Private Relay in Safari. Turn them off for the test site.
- Never write your address in a file of a repository.
- To change the design, push to `dev`. The live site does not change.

### Step 10.6. Add the site to Bing and Google

This step only proves that you own the site. The site stays hidden, because of Step 10.4. Do not submit a sitemap yet.

1. **Browser.** Google: open `https://search.google.com/search-console`, and sign in with a Google account. Add a property of the type **Domain**, with the name `govbase.co.uk`. Google shows a text for a `TXT` record.
2. In the Cloudflare dashboard, open the zone `govbase.co.uk`, then **DNS**. Add a record of the type `TXT` with the name `@` and that text. Go back to Google, and click **Verify**.
3. Bing: open `https://www.bing.com/webmasters`, and sign in with a Microsoft account. Add the site `https://govbase.co.uk`. Choose the way with a DNS record, and add the record that Bing shows, with the proxy off. Then click **Verify**.

Good: both tools have the site in their list, with no request to verify it. Keep both DNS records: without them the proof ends. A new record can take some hours before a tool finds it.

Both tools can say later that a page is not listed because of `noindex`. That is right until Step 10.13.

On 24 December 2026 both DNS records were added, and the public DNS shows them. Google added its record itself, after you authorised it in Cloudflare, and Google shows you as a verified owner. If Google says that you have no access, change to the Google account that you verified with. In Bing, **Verify** gave `Unexpected error occurred` three times. Bing then took the site from Google Search Console, with its import, and says that the site needs no code of its own. If **Verify** fails again one day, use that import.

Step 10.12 needs this. The agent reads the numbers of the live site from Bing, and Bing gives them only to an owner it has verified. The test site does not need it.

### Step 10.7. Add the status `On dev` and the second bucket

1. **Browser.** Open Linear, then **Settings**, then the team **Content**, then **Issue statuses**. Add a status under **Started** with the name `On dev`. Write the name exactly like this.
2. **Mac.** Look for the bucket of the test site, and make it if it is not there:
   ```
   cd ~/govbase/apps/site
   bunx wrangler r2 bucket list --jurisdiction eu
   bunx wrangler r2 bucket create govbase-articles-dev --jurisdiction eu
   ```
   Leave out the last line when the list has the name already.

Good: the team has the five statuses `Waiting`, `Final draft`, `On dev`, `Approved` and `Rejected`, and the list has `govbase-articles` and `govbase-articles-dev`. The agent makes no issue when a status is missing. The bucket and the status were made on 24 December 2026.

### Step 10.8. Set the three new secrets

1. **Mac.**
   ```
   cd ~/govbase/apps/content-agent
   bash deploy/set-secrets.sh
   ```
2. Answer `n` at stages 1 to 10. GitHub holds those values already.
3. At stage 11, make a new R2 token with the name `govbase-articles`. Choose **Object Read & Write**, and **Apply to specific buckets only** with the two buckets `govbase-articles` and `govbase-articles-dev`, and no other. Paste the two values under **S3 clients**.
4. At stage 12, open Bing Webmaster Tools, then **Settings**, then **API access**. Accept the terms if Bing asks. Open **API Key**, and click **Generate API Key**. Paste the key.
5. If Bing gives no key because it has not verified the site yet, type `not-ready` at stage 12. The test site works without Bing, and the agent asks Bing nothing while no article is live. Step 10.12 has the point where you set the real key.

Good: the last screen says `GitHub holds the sixteen secrets`.

### Step 10.9. Deploy the test site and the agent

1. **Browser.** Open the team `Content` in Linear. No issue may have the status `Approved` yet. Set each one that has it to `Waiting`.
2. **Mac.** Push the commits to `dev` of `site`. The test site then reads its own bucket.
3. **Mac.** Push the commits to `main` of `content-agent`.
4. **Browser.** Open the Actions tab of `govbasedev/site` and of `govbasedev/content-agent`. Wait for the two `deploy` runs.

Good: both runs are green. If the run of `content-agent` stops with a name and `is not set`, do Step 10.8, then click **Re-run all jobs**.

### Step 10.10. Read articles on the test site

1. **Browser.** In Linear, open an issue with the label `Article`, and set `On dev`.
2. **Browser.** Open `https://dev.govbase.co.uk/articles/` after 5 minutes. Open the article, and check its link to the paper.
3. To change the article, set `Waiting` and write a comment, or edit the text. The article leaves the test site. Set `On dev` again to see the new text there.

Good: the article is on the test site, and `https://govbase.co.uk/articles/` still says that there are no articles yet.

If the article does not come, look at the log. **VPS**, as `deploy`, in `/opt/govbase-content`.
```
docker compose exec content sh -c 'grep -E "article decided|has no text|holds the page|dev pages|Linear|linear|tick failed" /data/content-agent.log | tail -n 20'
```
A good log has one line `article decided`, then one line `dev pages saved`.

| Line | Cause |
| --- | --- |
| `dev pages not saved, a later try comes` with `AccessDenied` | The R2 key is wrong, or it is not for both buckets. Do "If a key is wrong" in Part 11, stage 11. The agent tries again each 15 minutes |
| `dev pages not saved, a later try comes` with `NoSuchBucket` | Do Step 10.7 |
| A line with `linear: the team has no On dev` | Do Step 10.7 |
| `article on dev has no text` | The issue has no title or no text. Write them, set `Waiting`, then `On dev` |
| `later decision holds the page on dev` | No fault. Another article on the same matter got its status after this one, so the page shows that one |

**Stop here until the new design is complete.**

### Step 10.11. Put the new design live

**Mac.** Merge the branch `dev` into `main`, and push it.
```
cd ~/govbase/apps/site
git switch main
git merge --ff-only dev
git push origin main
```
Good: the `deploy` run of `main` is green, and `https://govbase.co.uk/articles/` has the new design.

If the merge says `Not possible to fast-forward`, `main` has a commit that `dev` does not have. Copy the message into Claude Code.

### Step 10.12. Promote the first articles

1. **Mac.** Only if you typed `not-ready` for the Bing key: do Step 10.6, then run the wizard of Step 10.8 again. Answer `y` only at stage 12, and paste the real key. Then open the newest `deploy` run of `content-agent` on `main`, and click **Re-run all jobs**.
2. **Browser.** In Linear, set `Approved` on each article that you read on the test site and that can go public.
3. **VPS**, as `deploy`, in `/opt/govbase-content`.
   ```
   docker compose exec content sh -c 'grep -E "article published|article taken down|has no text|page|matter read|Bing|tick failed" /data/content-agent.log | tail -n 20'
   ```
4. **Browser.** Open `https://govbase.co.uk/articles/` after 5 minutes. Open an article, and check its link to the paper.

Good: the log has one line `article published` for each approved article, then one line `pages saved`. The live site shows the same text as the test site, at the same address.

| Line | Cause |
| --- | --- |
| `pages not saved, a later try comes` with `AccessDenied` | The R2 key is wrong, or it is not for both buckets. Do "If a key is wrong" in Part 11, stage 11. The agent tries again each 15 minutes |
| `pages not saved, a later try comes` with `NoSuchBucket` | Do Step 10.1 |
| `approved article has no text` | The issue has no title or no text, so it gets no page. Write them, set `Waiting`, then `Approved` |
| `later approval holds the page` | No fault. Another article on the same matter was approved after this one, so the page shows that one |
| `look at Bing failed` with `bing: status` and a number | The key of Bing is wrong, or the site is not verified. Do Step 10.6, then stage 12 of Step 10.8. The agent looks again a day later |
| `draft failed` with `jev: no answer on an article of the same matter` | Jev did not answer. The agent tries again after an hour |

### Step 10.13. Let search engines list the site

Do this when the design is live and the first articles look right.

1. **Mac.** On `main` of `site`, set `IS_LISTED_IN_SEARCH` to `true` in `src/lib/siteAddress.ts`. Commit it and push it. Wait for the `deploy` run.
2. **Mac.** Look for the tag again:
   ```
   curl -s https://govbase.co.uk/articles/ | grep -oE '<title>[^<]*|content="noindex"'
   ```
3. **Browser.** In Google Search Console, open **Sitemaps**. Submit `https://govbase.co.uk/sitemap.xml`.
4. **Browser.** In Bing Webmaster Tools, open **Sitemaps**. Submit the same address.
5. **Mac.** Bring `dev` level with `main`, so that you can merge the next design:
   ```
   cd ~/govbase/apps/site
   git switch dev
   git merge --ff-only main
   git push origin dev
   ```

Good: point 2 prints only the title of the page, and both tools accept the sitemap. When point 2 prints nothing, the page did not load. It can take days or weeks before a page shows in the results. The test site stays hidden.

### Step 10.14. Change or remove a public article

**Browser.** In Linear, on the issue of the article:

| You | What happens |
| --- | --- |
| set `Waiting` | The review opens again. Both sites keep the old text |
| set `On dev` after your change | The test site shows the new text. The live site keeps the old text until you set `Approved` |
| set `Approved` | Both sites show the new text |
| set `Rejected` | The page goes off both sites. If the article was an update of an older one, the older one comes back |
| set `Approved` on a rejected article, in 30 days | The page is public again |
| edit the text and leave it `Approved` | Nothing. Set `Waiting`, then `On dev` or `Approved` |

A reader can see an old page for 5 minutes more, because the browser keeps it for that time.

Once a week the agent can add a comment that proposes a change of one page. To use it, set `Waiting` on or before the day that the comment names, 14 days later. To leave the page as it is, do nothing.

### Step 10.15. See how the pages do

**VPS**, as `deploy`, in `/opt/govbase-content`. This shows the views, the clicks and the place of each page in Bing in the last 28 days:
```
docker compose exec content bun -e 'import { Database } from "bun:sqlite"; const record = new Database("/data/content.sqlite", { readonly: true }); console.table(record.query("SELECT page_key, sum(view_count) AS views, sum(click_count) AS clicks, round(sum(view_position * view_count) / max(1, sum(view_count)), 1) AS place FROM page_results WHERE day >= date(\"now\", \"-28 days\") GROUP BY page_key ORDER BY views DESC").all());'
```
The table is empty until Bing has shown a page. That can take some weeks.

**Browser.** For Copilot, open Bing Webmaster Tools, then **AI Performance**. It shows how often Copilot names our pages, and which pages. Bing gives these numbers to a person only, so the agent cannot read them.

**Browser.** For Google, open Google Search Console, then **Performance**. The agent does not read these numbers.

## Part 11. Later work

### Change a model

1. If Step 10.9 is not done yet, do Step 10.7 and point 1 of Step 10.9 first. An issue that is `Approved` goes live after the push.
2. **Mac.** Edit the line of the stage in `apps/content-agent/deploy/settings.list`. Commit it and push it to `main`.
3. An article that was picked before keeps its old models. The old model stays in the table of the dashboard.

### Look at the news values

The agent has papers only after the Worker sends events. Then these two commands show what it judged.

**VPS**, as `deploy`, in `/opt/govbase-content`. The count of papers in each state:
```
docker compose exec content bun -e 'import { Database } from "bun:sqlite"; const record = new Database("/data/content.sqlite", { readonly: true }); console.table(record.query("SELECT state, state_reason, count(*) AS paper_count FROM papers GROUP BY state, state_reason ORDER BY paper_count DESC").all());'
```
The 20 papers with the highest news value, from the parts that no limit stopped:
```
docker compose exec content bun -e 'import { Database } from "bun:sqlite"; const record = new Database("/data/content.sqlite", { readonly: true }); console.table(record.query("SELECT round(max(parts.news_value)) AS news_value, papers.source_slug, substr(papers.paper_title, 1, 60) AS paper_title FROM parts JOIN papers ON papers.document_id = parts.document_id WHERE parts.is_stopped = 0 GROUP BY parts.document_id ORDER BY news_value DESC LIMIT 20").all());'
```

### Stop the agent

**VPS.** As `deploy`, in `/opt/govbase-content`, run `docker compose stop`. To keep it off after a restart of the VPS, run `sudo systemctl disable govbase-content.service` as `ubuntu`.

### If the agent loses the network

**VPS**, as `deploy`, in `/opt/govbase-content`: `docker compose up -d --force-recreate`.

### If a key is wrong

The log shows `paper try failed` with a reason. For R2 the reason has an error code, such as `AccessDenied`. The agent tries a paper 5 times, 60 minutes apart. After that the paper is `failed`, and only a new parse or scan brings it back. So fix a wrong key within 4 hours.

1. **Mac.** Run the wizard of Step 4.2. Answer `y` only at the stage of that key: stage 5 for R2, stage 6 for Jev, stage 7 for Grafana, stage 8 for OpenRouter, stages 9 and 10 for Linear, stage 11 for the bucket of the articles, stage 12 for Bing.
2. **Browser.** In the Actions tab, open the newest `deploy` run on `main`. Click **Re-run all jobs**.

### Roll back

**VPS**, as `deploy`, in `/opt/govbase-content`. List the last three images.
```
docker image ls govbase-content-agent
```
Edit `.env`. Set `IMAGE=` to an older `govbase-content-agent:<commit id>`. Then run `docker compose up -d`.

### Change one secret

1. **Mac.** Run the wizard of Step 4.2. Answer `y` only for the secret that you change.
2. **Browser.** In the Actions tab, open the newest `deploy` run on `main`. Click **Re-run all jobs**.

Do step 2 at once. The VPS keeps the old value until the deploy. For the event secret this matters most: the Worker uses the new secret from the moment the wizard sets it, so the agent refuses each event until the deploy.

### Replace every secret

Do this if your OVH account or a backup may be exposed.
1. **Mac.** Make a new deploy key as in Step 3.2. Answer `y` when `ssh-keygen` asks to overwrite the file. Then do Steps 3.4 and 3.5 again. The setup replaces the old key of `deploy` with the new one.
2. **Mac.** Make a new tunnel. The wizard reads the token of the tunnel that exists. So a new token needs a new tunnel.
   ```
   cloudflared tunnel delete -f govbase-content
   cloudflared tunnel create govbase-content
   cloudflared tunnel route dns --overwrite-dns govbase-content content.govbase.co.uk
   ```
   Good: `cloudflared tunnel list` shows one row named `govbase-content`, with a new id. From the first command until the deploy of step 4, no event reaches the agent.
3. **Mac.** Run the wizard of Step 4.2. Answer `y` at each stage. At stage 5, make a new R2 token. At stage 6, make a new Jev key. At stage 7, make a new Grafana token. At stage 8, make a new OpenRouter key. At stages 9 and 10, make a new client secret and a new signing secret in Linear. At stage 11, make a new R2 token for the two buckets `govbase-articles` and `govbase-articles-dev`. At stage 12, make a new key in Bing Webmaster Tools.
4. **Browser.** Deploy at once: in the Actions tab, open the newest `deploy` run on `main`, and click **Re-run all jobs**.
5. **Browser.** When the deploy is green, delete the two old R2 tokens in the Cloudflare dashboard, the old Jev key in your TypeSafe account, the old token of the access policy `govbase-content-agent` in Grafana Cloud, and the old key in OpenRouter. In Bing Webmaster Tools, look at **API access**. If the old key is still there, delete it.

### Change the update time or the restart time

The two times are the same on every Govbase server. To change one, change it in the setup file of every app in one piece of work. The workspace `AGENTS.md` lists the files. Then set up each server again. For this VPS, that is Steps 3.4 to 3.6.
