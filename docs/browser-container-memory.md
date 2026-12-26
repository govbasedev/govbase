# Browser container memory at the limit

This document records what the Govbase browser dashboard showed on
2026-12-26, what it means, and the work that is left.

## Words used here

- **Container:** the Docker box that holds the browser app and Chrome.
- **Context:** one private browser session inside Chrome.
- **Slot:** one place for a read that is in progress. The app has 4.
- **File cache:** memory that Linux uses to keep files ready. Linux
  takes it back when a program needs memory.
- **OOM kill:** "out of memory kill". Linux stops a process when the
  container has no memory left.
- **`anon`:** memory that programs really hold.
- **`shmem`:** shared memory. Chrome uses it.

## What the dashboard showed

The dashboard is `Govbase browser` in the `Govbase` folder at
`friendlymule476.grafana.net`. The time range was the last 24 hours.

| Item                    | Value                    |
| ----------------------- | ------------------------ |
| Container memory        | 99.8% of the 2 GiB limit |
| Slots in use            | 4 of 4                   |
| Pages open              | 5                        |
| Contexts open           | 28                       |
| Chrome starts, last 1 h | 9                        |
| Process memory (Bun)    | about 900 MiB            |

What the graphs showed:

- A run started at about 09:30. Container memory went from about
  1.2 GiB to the 2 GiB limit in a few minutes, and stayed there.
- The run of the day before, from about 11:00 to 14:00, peaked near
  1.9 GiB. It did not stay at the limit.
- When no run was active, container memory stayed flat at about
  1.15 GiB.
- The memory of the Bun process did not go down after the first run.
  It was at its highest point of the 24 hours.
- Most context closes had the reason `browser_restart`. No close with
  the reason `browser_lost` was seen in the panel.

## What the numbers mean

### The memory panel counts the file cache

The app reads `/sys/fs/cgroup/memory.current` and divides it by
`/sys/fs/cgroup/memory.max` (`apps/browser/src/readMemory.ts`).
`memory.current` includes the file cache. So 99.8% does not prove
that the container is out of memory. It does not prove that it is
safe. Step 3 changes this.

### The Chrome restarts look planned

Chrome restarts itself after 1,000 requests
(`apps/browser/src/createBrowserPool.ts`). At about 2 reads a second,
that gives about 7 restarts an hour. The dashboard showed 9. The
reason `browser_restart` is the planned restart. The reason
`browser_lost` is a crash.

### 28 contexts is normal

The app keeps one context for each host. There is no cap. A context
closes after 30 idle minutes or after 3 errors in a row. A run over
many councils holds many contexts at one time.

### The limit is tight

- The container limit is `2g`, with `1gb` of shared memory
  (`apps/browser/docker-compose.yml` and
  `apps/browser/cloud-init.yaml`).
- The README of the app says that 4 pages need about 1.5 GB for
  Chrome alone.
- The Bun process held about 900 MiB.
- 1.5 GB plus 0.9 GB is more than 2 GiB.

## Does it need attention

Yes, but it is not an emergency. The dashboard alone cannot show if
the pressure is real. The check below shows it.

## Step 1: check on the VPS

Run these commands on the browser VPS before any restart. A restart
of the container sets the kill count back to 0. All three commands
only read.

```
docker exec govbase-browser cat /sys/fs/cgroup/memory.events
docker exec govbase-browser grep -E '^(anon|file|shmem|inactive_file|active_file) ' /sys/fs/cgroup/memory.stat
free -m
```

State: done on 2026-12-26, during a run.

| Value                 | Result          |
| --------------------- | --------------- |
| `oom_kill`            | 0               |
| `max`                 | 18808           |
| `anon`                | about 1.34 GiB  |
| `shmem`               | about 0.06 GiB  |
| `file`                | about 0.38 GiB  |
| Host memory, total    | 3868 MB         |
| Host memory, available | 1766 MB        |
| Host swap in use      | 464 MB          |

What the result means:

- Linux killed nothing in the container.
- `max` counts how many times the container reached its limit. It
  reached the limit 18,808 times. Each time, Linux had to free
  memory before the programs could continue. This makes Chrome and
  the server slow.
- Programs really hold about 1.4 GiB of the 2 GiB. The file cache is
  about 0.4 GiB.
- The host has about 1.7 GB of memory that is not in use. So there
  is room to raise the container limit.
- The host uses swap. Swap is disk space that is used as slow
  memory.

On the same day the pipeline alert "The browser service cannot be
reached" fired. The cause is not proved. The memory limit can be the
cause, because it makes the service slow. The planned Chrome restart
after 1,000 requests can be the cause too, because Chrome started
about once a minute in the run.

### What the logs of the VPS showed

The logs cover 3 hours of 2026-12-26. Times are UTC.

| Time           | Log                                                                 | Meaning                                                                 |
| -------------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| 09:06 to 09:13 | Tunnel: `Incoming request ended abruptly: context canceled`         | The pipeline stopped waiting for a reply. The service was too slow.     |
| 09:31:01       | 3 times `fetch.failed`, status 503, `launch: ... has been closed`   | Chrome did not start. Chrome said that it found no X server (screen).   |
| Up to 09:13:43 | 139 times `fetch.refused` with `"inFlight":4`                       | All 4 slots were full, so the service said "busy". The pipeline tries a busy read again. |
| 3 hours        | 16 times `trace.failed`, `TypeError` on `traceName`                 | A bug in the trace code. The read is not stopped.                       |
| After 09:31    | No failed read except one certificate fault of a council site       | The service was healthy.                                                |

Other facts from the logs:

- Chrome restarts after 100 requests on the VPS (`"served":100`),
  not after the default of 1,000. One restart takes about 1 second.
- The pipeline counts a read as "unreachable" when the connection
  fails, when the service refuses with a status that is not a page
  fault (such as 503), or when it cannot read the reply
  (`apps/pipeline/src/infrastructure/createBrowserClient/createBrowserClient.ts`).
  So the first two rows of the table are causes of the alert.

Not known:

- Why Chrome did not find the X server at 09:31.
- How many of the 139 busy refusals the pipeline gave up on. Only
  those count as "unreachable".

## Step 2: read the result

| Result                                                 | Meaning                                       | Action                                                                                              |
| ------------------------------------------------------ | --------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `oom_kill 0`, and `file` is large                      | Mostly file cache. No harm now.               | No change to the server. Do step 3.                                                                 |
| `oom_kill` above 0, or `anon` plus `shmem` near 2 GiB  | Real pressure. Linux kills Chrome under load. | Raise the container limit if `free -m` shows room, or lower `MAX_CONCURRENCY` from 4 to 3. Do step 3. |

A change of the container limit goes in `docker-compose.yml` and
`cloud-init.yaml` in the same piece of work.

### State of the limit

- The limit is `2500m` in `main` of `apps/browser` (commit
  `9105047`). It was pushed on 2026-12-26.
- The value is `2500m` and not `3g`, because the host itself uses
  about 600 MB of its 3,868 MB.
- A push to `main` now puts `docker-compose.yml` on the VPS (commit
  `fb86480`). The owner did step 8 of "Set up a VPS" in the README of
  the app on 2026-12-26, and the `compose` job is green.
- The new file is on the VPS. The container uses the old limit of
  `2g` until the nightly update at 04:17 UTC on 2026-12-27.
- To check the limit after that, run this on the VPS. It must print
  `2621440000`.

  ```
  docker inspect --format '{{.HostConfig.Memory}}' govbase-browser
  ```

## Step 3: fix the measure

This work is in `apps/browser`.

1. Subtract `inactive_file` from the container memory metric, so the
   panel and the alert show real pressure and not file cache. The
   owner said yes on 2026-12-26. The change is pushed (commit
   `22418f5`). The nightly update at 04:17 UTC on 2026-12-27 starts it
   on the VPS.
   - Only the inactive file cache comes off. Linux takes that part back
     first. The active file cache still counts, so the number can be a
     little higher than what programs hold.
   - The name of the metric is the same, so the panel and the alert
     need no new query.
   - The line in the panel drops when the new version starts. That is
     the new way to count, and not a drop in the memory that is used.
     Do not compare values from before and after that moment.
2. Find why the Bun process holds about 900 MiB and does not give it
   back. This can be a leak. It is not started. It needs a yes from
   the owner.

## Open items

- The alert `browser-container-memory` in
  `apps/browser/grafana/alerts.yaml` did not send an email, because it
  was not in Grafana. All 9 rules of that file went into Grafana on
  the evening of 2026-12-26. The rules of the folder `Govbase` send
  their emails to the contact point `Govbase email`.
- The dashboard is not in the `apps/browser` repository. Only
  `alerts.yaml` is there. The panel queries can only be read in
  Grafana.
- `browser_lost` counts the contexts that a crash closed. A crash
  with no open context adds 0. So compare it with the count of
  Chrome starts.
- Nothing in the app reacts to memory use.
- The new limit is not checked on the running container. Do the check
  in "State of the limit" after the nightly update of 2026-12-27.
