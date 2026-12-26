# Run a past period by hand

Use this to collect old papers, one period at a time. The run goes on after you close the terminal.

Words used here:
- **Mac:** a terminal on your Mac.
- **Leader:** the server that starts every task, `51.89.138.112`. You type there after you log in with step 3.
- **Morning run:** the run that starts by itself at 06:00 UK time each day.

## Steps

**1. Mac: check that the morning run has ended.** It starts at 06:00 UK time.
```
ssh -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'systemctl status govbase-pipeline.service --no-pager | head -n 5'
```
If it says `activating`, the run is still going. Wait until it ends.

**2. Mac: turn off the morning run.** Do this if your run could still be going at 06:00 tomorrow.
```
ssh -t -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'sudo systemctl disable --now govbase-pipeline.timer'
```

**3. Mac: log in to the leader.**
```
ssh -i ~/.govbase/pipeline-actions-key govbase@51.89.138.112
```

**4. Leader: open `tmux`.** This tool keeps the run going after you close the terminal. If a `govbase` session is already open, this command takes you back to it.
```
tmux new -A -s govbase
```

**5. Leader: go to the folder of the scripts.**
```
cd /opt/govbase/pipeline/tools/vps/
```

**6. Leader: check which period to run next.** Each period run writes its dates to a file. This command shows the last lines of it.
```
tail ~/period-runs.log
```
You see lines like these. The newest is at the bottom.
```
2026-12-26 08:41:33 UTC  started   2023-01-01 to 2023-01-31
2026-12-26 11:02:10 UTC  finished  2023-01-01 to 2023-01-31
```
Look at the last line:

| The last line says | What it means | What to run in step 7 |
| --- | --- | --- |
| `finished` | That period is done | The next period. After the lines above, that is `bash runPeriod.sh 2023-02-01 2023-02-28` |
| `failed` | The run stopped early, or the server restarted | Wait 10 minutes, then the same period again |
| `started` | The run is still going, or the server stopped suddenly | If step 4 shows a run that is going, leave it and go to step 8. If not, wait 10 minutes, then the same period again |

After `failed`, first read the last lines on the screen that step 4 opened:
- If they name a wrong date or a wrong council, correct it in step 7.
- If they say `Every step ran: list read parse ocr`, the period is done, so run the next one. Only the heartbeat failed, which is the web call that says the run went well.

If the command says `No such file or directory`, no period run has written to the file yet.

**7. Leader: start the period run.** Change the two dates to the period that you found in step 6.
```
bash runPeriod.sh 2023-01-01 2023-01-31
```
You can also press the up arrow on the keyboard to get the last command back, and change its dates. A restart of the server can clear that. The file of step 6 stays.

**8. Leave it running.** Press `Ctrl-b`, let go, then press `d`. Now you can type `exit` and close the terminal. Do not press `Ctrl-C`, because that stops the run.

**9. Come back later.** Do step 3 again, then:
```
tmux attach -t govbase
```
The run is done when the last line says `Every step ran: list read parse ocr`.

**10. Mac: turn the morning run on again.** Do this after your run ends, if you did step 2.
```
ssh -t -i ~/.ssh/govbase_ed25519 ubuntu@51.89.138.112 'sudo systemctl enable --now govbase-pipeline.timer'
```

## If the run goes past 02:00 UK time

Updates install at 02:00 UK time, and they can stop the run. If that happens, wait 10 minutes. Then do steps 3 to 7 again with the same dates. It does only the work that is left.

## Do not push the pipeline during a run

A push to `main` of `apps/pipeline` starts a deploy. The deploy replaces the folder of step 5, so a run that is going fails at its next step. Push before you start a run, or after it ends. If a `tmux` session was open during a deploy, do step 5 again before step 7.
