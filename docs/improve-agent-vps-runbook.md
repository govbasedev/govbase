# Deploy the improve agent on the VPS-2

This guide moves the improve agent from the Mac to an OVH VPS-2. The app is `apps/improve-agent`. Its old name was `mcp-internal`. Each step says where to work, what to type, and what a good result looks like. Do the steps in order.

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
| Old software | Security updates install by themselves. The VPS restarts at 05:00 when an update needs it. A restart stops a run that is going on. The round starts it again. A systemd unit starts the services again after each restart. |
| Secrets on disk | Only `deploy` reads `.env`, which holds the secrets. The deploy key file belongs to root. In the container, the secret files are in memory only. Your admin user reads them only with `sudo`. |
| A hacked container | The egress filter drops all traffic that leaves, except DNS and ports 22, 443 and 7844 to the domains in `docker/egress/allowed.list`. IPv6 is off. If `dnsmasq` stops, it starts again. |
| A token that ends | The Claude token ends after one year. A weekly workflow fails, and GitHub emails you, when it is more than 330 days old. |
| A leaked backup | OVH backs up the whole disk, with the secret files. Two-step login protects the account. Part 7 says how to rotate the secrets. |

Two limits stay, and no code can remove them:
- **The deploy key.** `deploy` can start any container, so its key is a root key in effect. Keep it only in the GitHub secret. Step 5.4 protects `main`.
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
cd ~/govbase/apps/improve-agent
git status --short
git merge --ff-only improve/vps
ls deploy/prepare.sh
```
Good: `git status --short` prints nothing. The merge says `Fast-forward`. The last line prints the file name.

### Step 2.3. Where each value comes from

The deploy needs ten secrets and one variable.

| Name | What it is | Where it comes from |
| --- | --- | --- |
| `IMPROVE_HOST` | The IP address of the VPS | OVH console (Step 3.1) |
| `IMPROVE_SSH_KEY` | The private key of the `deploy` user | You make it (Step 3.2) |
| `IMPROVE_KNOWN_HOSTS` | The host key of the VPS | `ssh-keyscan` (Step 5.2) |
| `IMPROVE_TUNNEL_TOKEN` | The Cloudflare Tunnel token | `cloudflared tunnel token` (Step 5.3) |
| `IMPROVE_DEPLOY_KEY` | The key that pushes to `parser-sdk` | `~/.govbase/improve-deploy-key` (Step 4.5) |
| `GOVBASE_EVENT_SECRET` | The secret that signs events | You make it (Step 4.2) |
| `GOVBASE_R2_ACCESS_KEY_ID` | R2 key id, read only | Cloudflare dashboard (Step 4.3) |
| `GOVBASE_R2_SECRET_ACCESS_KEY` | R2 secret, read only | Cloudflare dashboard (Step 4.3) |
| `GOVBASE_GITHUB_TOKEN` | GitHub token for `parser-sdk` | GitHub settings (Step 4.4) |
| `CLAUDE_CODE_OAUTH_TOKEN` | Lets a run use your Claude plan | `claude setup-token` (Step 4.5) |
| `CLAUDE_TOKEN_MADE_ON` | A variable. The day you made the Claude token | You type it (Step 5.5) |

Keep all values on the Mac, in `~/.govbase/`, outside every git repository. Never paste a secret into a chat.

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
cd ~/govbase/apps/improve-agent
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

## Part 4. Make the secrets on the Mac

The five app secrets live in one file, `~/.govbase/improve-agent.env`. Step 5.2 copies the values into GitHub.

### Step 4.1. Make the file

**Mac.** The first line gives your old file its new name. The rest keeps only the secret lines. It shows names and never values.
```
cd ~/.govbase
[ -f mcp-internal.env ] && mv mcp-internal.env improve-agent.env
touch improve-agent.env
(umask 077; grep -E '^(GOVBASE_EVENT_SECRET|GOVBASE_R2_ACCESS_KEY_ID|GOVBASE_R2_SECRET_ACCESS_KEY|GOVBASE_GITHUB_TOKEN|CLAUDE_CODE_OAUTH_TOKEN)=' improve-agent.env > improve-agent.env.new)
mv improve-agent.env.new improve-agent.env
cut -d= -f1 improve-agent.env
```
The last line lists the names that the file holds. Your Mac ran the agent before, so some names can be there already. Do Steps 4.2 to 4.5 only for a name that is not in the list.

### Step 4.2. The event secret

**Mac.**
```
printf 'GOVBASE_EVENT_SECRET=whsec_%s\n' "$(openssl rand -base64 32)" >> ~/.govbase/improve-agent.env
```

### Step 4.3. The R2 secrets

1. **Mac.** Define a helper. It reads a value with no echo, so the value is not on the screen and not in the shell history.
   ```
   put_secret() { read -rs "value?$1: "; echo; sed -i '' "/^$1=/d" ~/.govbase/improve-agent.env; printf '%s=%s\n' "$1" "$value" >> ~/.govbase/improve-agent.env; unset value; }
   ```
2. **Browser.** Open the Cloudflare dashboard. Go to R2, then Manage API tokens, then Create API token. Choose the permission **Object Read only** and the bucket `govbase`.
3. **Mac.** Run each line. Paste the value when it asks.
   ```
   put_secret GOVBASE_R2_ACCESS_KEY_ID
   put_secret GOVBASE_R2_SECRET_ACCESS_KEY
   ```

### Step 4.4. The GitHub token

1. **Browser.** In GitHub, go to your avatar, Settings, Developer settings, Personal access tokens, Fine-grained tokens, Generate new token.
2. Set the owner `govbasedev`. Choose **Only select repositories**, and pick `parser-sdk`. Set these permissions: Issues read and write, Pull requests read and write, Metadata read. If `govbasedev` is not offered as owner, allow fine-grained tokens in the organisation settings first.
3. **Mac.**
   ```
   put_secret GOVBASE_GITHUB_TOKEN
   ```

### Step 4.5. The Claude token and the push key

1. **Mac.** Make the Claude token. Sign in with your Claude plan when asked. The token lasts one year. Write down the day.
   ```
   claude setup-token
   put_secret CLAUDE_CODE_OAUTH_TOKEN
   ```
2. **Mac.** Make the key that pushes fix branches to `parser-sdk`. Skip steps 2 to 4 if `~/.govbase/improve-deploy-key` exists.
   ```
   ssh-keygen -t ed25519 -N '' -C govbase-improve -f ~/.govbase/improve-deploy-key
   ```
3. **Browser.** Open the GitHub repository `parser-sdk`. Go to Settings, Deploy keys, Add deploy key. The title is `govbase-improve`. Tick **Allow write access**. Paste the output of this command.
   ```
   cat ~/.govbase/improve-deploy-key.pub
   ```
4. **Browser.** Protect `main` of `parser-sdk`, because this key can write to every branch. Go to Settings, Rules, Rulesets, New branch ruleset. The name is `protect main`. The target is `main`. Tick Restrict deletions, Block force pushes and Require a pull request before merging. Add the role Repository admin to the bypass list.

### Step 4.6. Check the file

**Mac.**
```
cut -d= -f1 ~/.govbase/improve-agent.env
```
Good: five names, each once.

## Part 5. GitHub and Cloudflare

### Step 5.1. Rename the repository

1. **Browser.** Open the GitHub repository `govbasedev/mcp-internal`. Go to Settings, and change the name to `improve-agent`.
2. **Mac.**
   ```
   git -C ~/govbase/apps/improve-agent remote set-url origin git@github.com:govbasedev/improve-agent.git
   ```

### Step 5.2. Set nine secrets

**Mac.** The values never show on the screen.
```
R=govbasedev/improve-agent
printf '%s' "$VPS" | gh secret set IMPROVE_HOST --repo $R
gh secret set IMPROVE_SSH_KEY --repo $R < ~/.govbase/improve-actions-key
ssh-keyscan -t ed25519 $VPS | gh secret set IMPROVE_KNOWN_HOSTS --repo $R
gh secret set IMPROVE_DEPLOY_KEY --repo $R < ~/.govbase/improve-deploy-key
for name in GOVBASE_EVENT_SECRET GOVBASE_R2_ACCESS_KEY_ID GOVBASE_R2_SECRET_ACCESS_KEY GOVBASE_GITHUB_TOKEN CLAUDE_CODE_OAUTH_TOKEN; do
  grep "^$name=" ~/.govbase/improve-agent.env | cut -d= -f2- | tr -d '\n' | gh secret set "$name" --repo $R
done
```

### Step 5.3. The tunnel token

1. **Mac.** Check that the tunnel exists.
   ```
   cloudflared tunnel list
   ```
   Good: a row named `govbase-improve`. If the command asks you to sign in, run `cloudflared tunnel login`. If there is no row, make the tunnel:
   ```
   cloudflared tunnel create govbase-improve
   cloudflared tunnel route dns govbase-improve improve.govbase.co.uk
   ```
2. **Mac.** Copy the token into GitHub.
   ```
   cloudflared tunnel token govbase-improve | tr -d '\n' | gh secret set IMPROVE_TUNNEL_TOKEN --repo govbasedev/improve-agent
   ```

### Step 5.4. Protect `main` of `improve-agent`

**Browser.** Open `govbasedev/improve-agent`. Go to Settings, Rules, Rulesets, New branch ruleset. The name is `protect main`. The target is `main`. Tick Restrict deletions, Block force pushes and Require a pull request before merging. Add the role Repository admin to the bypass list, so that you can still push `main` yourself.

### Step 5.5. Set the token day

**Mac.** Use the day you made the Claude token. The format is `YYYY-MM-DD`. Use a real date.
```
gh variable set CLAUDE_TOKEN_MADE_ON --repo govbasedev/improve-agent --body 2026-12-22
gh secret list --repo govbasedev/improve-agent
```
Good: the list shows ten names. It never shows a value.

### Step 5.6. Check the Worker

The Worker `pipeline-workers` signs each event and sends it to the tunnel.

**Mac.**
```
cd ~/govbase/apps/pipeline-workers
grep IMPROVE_EVENT_URL wrangler.jsonc
grep '^GOVBASE_EVENT_SECRET=' ~/.govbase/improve-agent.env | cut -d= -f2- | tr -d '\n' | bunx wrangler secret put IMPROVE_EVENT_SECRET
```
Good: the address is `https://improve.govbase.co.uk`. The last line says `Success! Uploaded secret IMPROVE_EVENT_SECRET`. If wrangler asks you to sign in, run `bunx wrangler login`.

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
   cd ~/govbase/apps/improve-agent
   git push origin main
   ```
2. **Browser.** Open the Actions tab of `govbasedev/improve-agent`. Watch the run `deploy`.

   Good: all jobs are green. The last step shows `network`, `improve` and `tunnel` as `running`.

If the run fails, open the failed step. A line that starts with `deploy.sh:` says what is wrong. The usual cause is a secret that is not set.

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
docker compose exec improve tail -n 5 /data/improve-agent.log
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

### Roll back

**VPS**, as `deploy`, in `/opt/govbase-improve`. List the last three images.
```
docker image ls govbase-improve-agent
```
Edit `.env`. Set `IMAGE=` to an older `govbase-improve-agent:<commit id>`. Then run `docker compose up -d`.

### Change one secret

1. **Mac.** Run `put_secret <name>`. Then run the loop of Step 5.2 again.
2. **Browser.** In the Actions tab, open the newest `deploy` run on `main`. Click **Re-run all jobs**.
3. Only for `IMPROVE_DEPLOY_KEY`: **VPS**, as `deploy`, run `docker compose restart improve` after the deploy.
4. Only for `GOVBASE_EVENT_SECRET`: do Step 5.6 again.

### Rotate everything

Do this if your OVH account or a backup may be exposed.
1. Make new values for all ten secrets.
2. Make a new deploy key as in Step 3.2. Run `prepare.sh` again with the new public key. Set `IMPROVE_SSH_KEY` again.
3. Deploy.

### Make a new Claude token

**Mac.**
```
claude setup-token
put_secret CLAUDE_CODE_OAUTH_TOKEN
gh variable set CLAUDE_TOKEN_MADE_ON --repo govbasedev/improve-agent --body <today>
```
Then run the loop of Step 5.2, and deploy.
