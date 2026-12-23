# To do: check the first morning run

For Thursday 24 December 2026. The full guide is `docs/pipeline-vps-runbook.md`.

Words used here:
- The **leader** is the server that starts every task: `51.89.138.112`.
- The **worker** is the server that only runs tasks: `51.89.138.123`.
- A **heartbeat** is a web address that the leader calls after a good run. No call means an alert.

## What happens by itself

| Time | What |
| --- | --- |
| About 02:00 UTC | Both servers install updates |
| 03:30 UTC | A server restarts, if an update needs it |
| 06:00 UK time | The first morning run starts, for all councils |

Do not start a run on the Mac while the morning run is going.

## Thursday: check these

All commands run on the Mac.

- [ ] **Both servers came back.**
  ```
  ssh -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'uptime'
  ssh -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.123 'uptime'
  ```
  Good: both answer. A few hours of `up` means that the server restarted in the night.

- [ ] **The morning run ended well.**
  ```
  ssh -t -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'sudo journalctl -u govbase-pipeline.service --since today --no-pager | grep -v "{" | tail -n 20'
  ```
  Good: one line says `Every step ran: list read parse ocr`. If the line is not there, the run is still going, or it failed. The next check shows which one.

- [ ] **If that line is missing, look at the state of the run.**
  ```
  ssh -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'systemctl status govbase-pipeline.service --no-pager | head -n 5'
  ```
  `activating` means that it is still going. Look again later. `failed` means that it stopped: send the last 20 lines of the check above to Claude.

- [ ] **The next run is planned.**
  ```
  ssh -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'systemctl list-timers --no-pager govbase-pipeline.timer'
  ```
  Good: `NEXT` shows 06:00 UTC on Friday.

- [ ] **The boards in Grafana show the run.** Open the boards `list`, `read`, `parse` and `ocr`. Good: `Documents left` and `Scans left` end at 0.

## Soon after

Three servers still have their old update time and restart time. Do these after the first morning run, not during a run.

- [ ] **The relay server.** Push `main` of `apps/relay`. The deploy sets the two times.
  ```
  cd ~/govbase/apps/relay && git push
  ```
  Good: the `deploy` run on GitHub is green, and step 5 of its log says `updates install at 02:00:00 Europe/London`.

- [ ] **The browser server.** Run the script from the Mac. If your key for this server has another name, change the name.
  ```
  cd ~/govbase/apps/browser && ssh -i ~/.ssh/id_ed25519_vm6 root@78.129.208.173 bash -s < set-server-times.sh
  ```
  Good: the last line says `Updates install at 02:00:00 Europe/London. The VPS restarts at 03:30 UTC when an update needs it.`

- [ ] **Check one restart of the relay server and of the browser server.** These two servers never restarted by themselves before. Do this when no run is going, and one server at a time. If your key has another name, change the name.
  ```
  ssh -i ~/.ssh/id_ed25519_vm6 root@195.58.134.177 reboot
  ```
  Wait two minutes. Then:
  ```
  curl -s https://relay.govbase.co.uk/health
  ```
  Good: the reply has `"ok":true`. Then do the same for the browser server:
  ```
  ssh -i ~/.ssh/id_ed25519_vm6 root@78.129.208.173 reboot
  ```
  Wait three minutes. Then:
  ```
  curl -s https://browser.govbase.co.uk/health
  ```
  Good: the reply has `"ok":true`. If a server does not come back, send the reply to Claude before the next morning run.

- [ ] **The server of the improve agent.** Run its setup again. The steps are in `docs/improve-parser-sdk-agent-vps-runbook.md`, Part 7, under "Set the update time and the restart time again".

Until these boxes are ticked, the sentence "every Govbase server has these two times" in the other documents is true for the setup files only, not for these three servers.

- [ ] Make a heartbeat in UptimeRobot, then run `bash tools/vps/setSecrets.sh` in `apps/pipeline`, and run the deploy again. Until then, no heartbeat warns you when a run fails.

- [ ] Close the Google billing account, if it is still open: `https://console.cloud.google.com/billing`. Both Google projects were deleted on 23 December 2026.

Delete this file when every box is ticked.
