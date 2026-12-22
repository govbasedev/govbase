# Deploy the improve agent on the VPS-2

The VPS-2 is Ubuntu 24.04, 4 vCPU, 8 GB, London. The app is `apps/improve-agent`. Parts 1 and 2 make the VPS safe. Parts 3 to 5 deploy the agent. Commands say where to run them: **Mac** or **VPS**.

## Part 1. What makes the VPS safe

The setup script and the deploy build all of this in.

| Risk | What stops it |
| --- | --- |
| Password guessing | SSH takes keys only. `fail2ban` blocks an address that keeps failing. |
| Root login | `PermitRootLogin no`. Only `deploy` and your admin user may log in. If `sshd` refuses the new settings, the script removes them, so it cannot lock you out. |
| Open ports | `ufw`, the firewall, lets in SSH only. The compose file has no `ports:` line. |
| Old software | Security updates install by themselves. The VPS restarts at 05:00 when an update needs it. A restart stops a run that is going on. The round starts it again. |
| Secrets on disk | Only `deploy` reads `.env`, which holds the secrets. The deploy key file belongs to root. In the container, the secret files are in memory only. Your admin user reads none of them. |
| A hacked container | The egress filter drops all traffic that leaves, except DNS and ports 22, 443 and 7844 to the domains in `docker/egress/allowed.list`. IPv6 is off. If `dnsmasq` stops, it starts again. |
| A token that ends | The Claude token ends after one year. A weekly workflow fails, and GitHub emails you, when it is more than 330 days old. |
| A leaked backup | OVH backs up the whole disk, with the secret files. Two-step login protects the account. Part 5 says how to rotate the secrets. |

Two limits stay, and no code can remove them:
- **The deploy key.** `deploy` can start any container, so its key is a root key in effect. Keep it only in the GitHub secret. Protect `main` in the GitHub settings, so that no one deploys without a review.
- **The egress filter.** It limits names and ports. It does not stop data that leaves through an allowed service, such as GitHub.

## Part 2. Make the VPS safe

1. In the OVH account, turn on two-step login.
2. **Mac.** Make the key for GitHub. It has no passphrase, because a robot uses it.
   ```
   mkdir -p ~/.govbase
   ssh-keygen -t ed25519 -N '' -C improve-deploy -f ~/.govbase/improve-actions-key
   ```
3. **Mac.** OVH emails a password for `ubuntu`. Copy your own key to the VPS. Then copy the setup files.
   ```
   ssh-copy-id -i <your public key> ubuntu@<address>
   scp deploy/prepare.sh ~/.govbase/improve-actions-key.pub ubuntu@<address>:
   ```
4. **VPS.** Log in as `ubuntu`. Run the setup once. Keep this window open.
   ```
   sudo sh prepare.sh "$(cat improve-actions-key.pub)"
   ```
   It stops if `ubuntu` has no key. It installs Docker, the firewall, `fail2ban` and the updates. It adds 4 GB of swap, makes `deploy`, and writes the SSH rules.
5. **Mac.** In a second window, check each result.
   ```
   ssh -o IdentitiesOnly=yes -i <your key> ubuntu@<address>
   ssh -o IdentitiesOnly=yes -i ~/.govbase/improve-actions-key deploy@<address> docker ps
   ssh root@<address>
   ssh -o PubkeyAuthentication=no ubuntu@<address>
   ```
   The first two must work. The last two must say `Permission denied`.

## Part 3. Set the GitHub secrets and variable

The deploy reads ten secrets. Run book section 1.10 (`docs/pipeline-improve-run-book.md`) says how to make each one. `IMPROVE_SSH_KEY` is `~/.govbase/improve-actions-key`, and `IMPROVE_HOST` is the address. Set the variable to the day you made the Claude token:
```
gh variable set CLAUDE_TOKEN_MADE_ON --repo govbasedev/improve-agent --body 2026-12-22
```
Give the Worker the same event secret as `IMPROVE_EVENT_SECRET`.

## Part 4. Deploy and check

1. Rename the GitHub repository `mcp-internal` to `improve-agent`. Then run `git remote set-url origin git@github.com:govbasedev/improve-agent.git` in `apps/improve-agent`.
2. Merge `improve/vps` into `main`. Push `main`. Watch the run in the Actions tab. It checks the egress rules, builds both images, and sends them over SSH.
3. **VPS**, as `deploy`: three services must run, and `network` must be `healthy`.
   ```
   cd /opt/govbase-improve && docker compose ps
   ```
4. **VPS**, as `ubuntu`: only SSH may listen on a public address.
   ```
   sudo ss -tlnp
   sudo ufw status
   ```
5. **VPS**, as `deploy`, in `/opt/govbase-improve`. `resolv.conf` must name `127.0.0.1`. The first `fetch` must print a number. The second must fail.
   ```
   docker compose exec improve cat /etc/resolv.conf
   docker compose exec improve bun -e 'console.log((await fetch("https://api.anthropic.com")).status)'
   docker compose exec improve bun -e 'await fetch("https://example.com")'
   ```
6. Read the logs. A line that starts with `error:` needs a look. `docker compose logs network` shows each refused name. If the agent needs one, add it to `docker/egress/allowed.list` and deploy.
   ```
   docker compose exec improve tail -n 20 /data/improve-agent.log
   ```

## Part 5. Rotate and roll back

- **Rotate.** If your OVH account or a backup may be exposed, make new values for the ten secrets. Run `prepare.sh` again with a new deploy key. Deploy.
- **New Claude token.** Run `claude setup-token`. Set the secret and the variable. Deploy.
- **Roll back.** Set `IMAGE` in `/opt/govbase-improve/.env` to an older `govbase-improve-agent:<commit id>`. Run `docker compose up -d`.
