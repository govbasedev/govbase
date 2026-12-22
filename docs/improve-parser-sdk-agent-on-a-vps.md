# The improve agent on a VPS

Status: built on the branch `improve/vps` of `improve-parser-sdk-agent`, 19
December 2026, not deployed. This design then goes into
`improve-by-mcp-events.md`, and this file is deleted.

## Goal

The improve agent runs all the time as one Docker image on a VPS. A
push to `main` of `improve-parser-sdk-agent` builds the image and deploys it, with
no step by the owner. The agent takes the `improve.due_check` events
that wait on the queue `govbase-improve`, checks the papers with
Sonnet, fixes the top faults with Opus, and opens one pull request on
`parser-sdk`. Each run is `claude -p` (Claude Code with no screen)
inside the container. Nobody stops the server at `round fixing`.

## What does not change

- The Worker, the queue, the signed POST and its contract.
- The pool, the rounds, the record in SQLite, the nine tools, the two
  skills and the subagent `paper-checker`.
- The tool server ships in the image and starts on stdio for each run.

## The image

`govbase-improve-parser-sdk-agent:<commit id>`, for `linux/amd64`. It holds Bun,
Claude Code at a fixed version, git, make, unzip, ssh, sudo and the
app. No registry holds it: only GitHub's build machine and the VPS have
a copy.

Two users keep the secrets away from the code that a model writes:

| User          | Runs                                                            | Reads the secrets |
| ------------- | --------------------------------------------------------------- | ----------------- |
| `bun`         | the listener and the tool server                                | yes               |
| `improve-run` | `claude -p` and all code it starts: git, `make check`, the gate | no                |

- The listener starts a run with `sudo -u improve-run`. The run gets
  only `CLAUDE_CODE_OAUTH_TOKEN`.
- The MCP config of a run starts the tool server with
  `sudo -u bun /usr/local/bin/govbase-tool-server <kind> <round>`. This
  fixed script takes no other input. It reads the settings from a file
  that only `bun` can read. Each tool refuses a round that is not in
  its state.
- The work folder belongs to a group of both users. `bun` writes there
  only a new file that it renames into place, so a symlink cannot
  turn a write to another file. Only `bun` reads the record and log.
- An entry script runs as root at start. It sets the owners on the
  volume, clones `parser-sdk` when it is missing, and then starts the
  listener as `bun`.

## When the agent gets the parser SDK

The fix run fetches `origin/main` and makes a new worktree from it when
it starts, after the Sonnet checks. The check run does not need the
SDK: it compares the Markdown in R2 with the original file in R2. A
late fetch gives Opus the newest code, so its pull request gets fewer
conflicts.

## The gate

The fix run runs `improve:gate`, not `improve:gate:docker`, as
`improve-run`. Docker inside the container needs the Docker socket of
the VPS, and that socket gives full control of the VPS. The code of a
fix can read only what the run has: the Claude token and the deploy
key. It gets the same network as `make check`, which already runs it.

## The VPS

`/opt/govbase-improve/docker-compose.yml` runs three services:

- `network`: the egress container. It holds the network, so the other
  two can each restart, and it drops all traffic that leaves, except
  DNS and ports 22, 443 and 7844 to the domains of
  `docker/egress/allowed.list`.
- `improve`: the image, the volume at `/data`, the secrets file, and
  `restart: unless-stopped`.
- `tunnel`: `cloudflared` with the token of the tunnel
  `govbase-improve`. The listener stays on `127.0.0.1:8788`.

The VPS has no open port but SSH, as the browser VPS.

## The deploy

One workflow in `improve-parser-sdk-agent`:

1. `check`: `make install` and `make check`. A pull request also
   builds the image.
2. `deploy`: build the image, then over SSH send it with
   `docker save | docker load`, write the secrets file and the deploy
   key from the GitHub secrets, set the image in the compose file, and
   run `docker compose up -d`. The VPS keeps the last 3 images, so a
   roll back points the compose file at an older one.

`prepare.sh` runs once, by hand, as the admin user with sudo. It installs
Docker, `ufw`, `fail2ban` and the automatic updates, adds swap, makes
the user `deploy`, and turns off password login and root login. The
deploy logs in as `deploy`. The runbook `improve-parser-sdk-agent-vps-runbook.md`
has the steps. A deploy stops a run that is going on. The round starts
the run again, and that uses one of its 5 tries.

The GitHub secrets of `improve-parser-sdk-agent`: `IMPROVE_SSH_KEY`,
`IMPROVE_KNOWN_HOSTS`, `IMPROVE_HOST`, `IMPROVE_TUNNEL_TOKEN`,
`IMPROVE_DEPLOY_KEY`, `GOVBASE_EVENT_SECRET`,
`GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY`,
`GOVBASE_GITHUB_TOKEN` and `CLAUDE_CODE_OAUTH_TOKEN`.

## The move from the Mac

The VPS starts with an empty record. The 1001 papers that the Mac took
miss this round.

1. Stop the Mac containers. Two `cloudflared` on one tunnel split the
   events between them.
2. From then on, the messages wait on the queue for up to about 25
   hours. When the VPS tunnel connects, the Worker sends each one at its
   next try, within 15 minutes.

## The size of the VPS

4 vCPU, 8 GB memory with 4 GB swap, 80 GB SSD, amd64, Ubuntu 24.04.

- The gate parses one paper at a time. A large paper needs up to 4 GiB,
  the memory of a Cloud Run parse task.
- `make check` of the SDK took 166 seconds, with 136 seconds of CPU, on
  a 2-core Mac. A fix run runs it once for each fault and once in each
  gate.
- Claude Code is one process for each run. The subagents run inside it.
- Each try makes two checkouts of about 300 MB.

The browser VPS has 2 vCPU and 4 GB. Do not share it: a parse of 4 GiB
would push Chrome out of memory.

## The work

Built in `improve-parser-sdk-agent`, with patches for its README and `AGENTS.md`,
the `parser-sdk` README and the design. The owner buys
the VPS, sets the GitHub secrets, stops the Mac containers, and merges.

## Not in this scope

- A limit on the network of `improve-run`.
- Grafana metrics and alerts for the agent.
- A dead letter queue.
