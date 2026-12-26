# Infrastructure agent design

This document is the design of the infrastructure agent. The agent
is not built. The owner agreed the decisions in "Decisions of the
owner" on 2026-12-26. The points in "Open decisions" are not agreed.

## The goal

Zero errors and zero failures that are ours, across the relay and the
browser service.

The agent reads the logs and the measurements of the two services. It
finds the cause of each failure. It makes the fix, or it asks the
owner to make it.

## Words used here

- **Agent:** a program that uses an AI model to do a task by itself.
- **Relay:** the Govbase service that passes plain HTTP requests to
  council sites.
- **Browser service:** the Govbase service that reads council pages
  with Chrome.
- **Log store:** a program that keeps log lines and lets you search
  them.
- **Log shipper:** a small program on a server that sends its log
  lines to the log store.
- **Pull request:** a proposed change to a repository on GitHub. A
  person reads it and merges it.
- **Issue:** a task on GitHub.
- **Prompt injection:** text in the data that tries to give orders to
  the AI model.
- **Scale up:** give a server more memory or more CPU.
- **Scale out:** add a second server.

## Which failures count

The agent puts each failure into one of two groups.

| Group  | Examples                                                                                                                                  | Target                 |
| ------ | ----------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| Ours   | A read that cannot reach the service. A busy refusal that the pipeline gave up on. Chrome that does not start. A relay error. Memory at the limit. | Zero                   |
| Theirs | A council site that is down. A council site that blocks us. A bad certificate on a council site.                                           | The agent only reports |

## What the agent does

The agent works in a loop of four steps.

1. **Observe.** Read the measurements, the alerts and the logs of the
   relay and the browser service.
2. **Diagnose.** Find the cause of each failure of the group "ours".
3. **Act.** Make one of two outputs:
   - a pull request, when the fix is code or config in a repository,
   - an issue assigned to the owner, when the agent cannot make the
     fix. Scale up and scale out are of this type.
4. **Verify.** When a fix is live, compare the numbers before and
   after. Write the result on the pull request or the issue.

## When the agent runs

- A Grafana alert of the relay or of the browser service starts a
  run.
- One review runs each day. It looks for slow trends that no alert
  shows.

## Where the agent runs

- The agent is a new app, `apps/infrastructure-agent`, with its own
  GitHub repository. It follows "Adding an app" in the workspace
  `AGENTS.md`.
- It runs on its own VPS, so it is always on. Nothing depends on the
  owner's computer.
- The VPS installs security updates at 02:00 UK time, and restarts at
  03:30 UTC when an update needs it. One setup file in the app sets
  the two times, as the workspace `AGENTS.md` says.

## Logs

The log store runs on the VPS of the agent. The logs do not go to
Grafana Cloud, so the log volume has no cost there.

- A log shipper on the relay server and on the browser server sends
  each log line to the log store.
- The log shipper keeps the lines on disk when the log store cannot
  be reached, and sends them later.
- The log store keeps the logs after a container starts again.
- The agent searches the log store on its own VPS.

## What the agent sends to Grafana

The agent sends only what has value, so the cost stays low.

- Counts of failures by cause, as measurements. An example is the
  count of reads that the pipeline gave up on.
- A mark on the dashboards when a fix goes live.

## Access to the servers

The agent has read-only access to the relay server and to the browser
server.

- It logs in with a limited SSH user.
- The user can only read: logs, container state, and memory and disk
  values.
- The user cannot start, stop or change anything.

Reasons:

- The logs hold text from council sites. This text can hold a prompt
  injection. An agent with full control of a live server makes that
  dangerous.
- A wrong action on a server can stop a run of the pipeline.

## Repositories the agent can change

The agent can open pull requests in three repositories:

- `relay`
- `browser`
- `pipeline`. Part of a failure can be on this side, such as how long
  the pipeline waits for the browser service and how many times it
  tries again.

The owner merges. The deploy goes through the workflow of each
repository after the merge.

## Limits

- The agent does not merge, and does not push to `main`.
- The agent does not read or change secrets.
- The agent makes no HTTP request to an address of a source in the
  Govbase D1 database. The strict rule of the workspace applies.
- The agent does not change the update time or the restart time of a
  server.
- The agent has a spend limit for each day.
- The agent keeps one open pull request or one open issue for each
  problem, with the evidence in it.
- The agent treats log text as data. It does not follow orders that
  it finds in a log line.

## Phases

| Phase       | What the agent can do                                                     |
| ----------- | ------------------------------------------------------------------------- |
| 1. Reporter | Read. Write issues. This proves that its diagnoses are correct.           |
| 2. Fixer    | Open pull requests in the three repositories.                             |
| 3. Operator | Do a short list of safe actions on the servers. The owner agrees the list. |

A phase starts when the owner says yes.

## How we know that it works

- The count of failures of the group "ours" for each day, for the
  relay and for the browser service. The target is zero.
- The part of the agent's diagnoses that the owner confirms as
  correct.
- The time from the first failure to an issue or a pull request.

## Decisions of the owner

| Date       | Decision                                                                             |
| ---------- | ------------------------------------------------------------------------------------ |
| 2026-12-26 | The goal is zero errors and failures across the relay and the browser service.       |
| 2026-12-26 | The agent runs on its own VPS. Nothing depends on the owner's computer.              |
| 2026-12-26 | The agent has read-only access to the two servers first.                             |
| 2026-12-26 | The agent can change `relay`, `browser` and `pipeline`.                              |
| 2026-12-26 | The log store is on the VPS of the agent. The agent sends only what has value to Grafana. |
| 2026-12-26 | What the agent cannot do becomes a GitHub issue assigned to the owner.               |

## Open decisions

1. Which log store and which log shipper to use.
2. How the logs travel from the two servers to the VPS of the agent,
   so that no log port is open to the internet.
3. How many days the log store keeps the logs.
4. The size of the VPS. The log store needs disk space.
5. Which AI model the agent uses, and the spend limit for each day.
6. Which GitHub identity the agent uses to open pull requests and
   issues.
7. If the agent also reads the logs of the pipeline runs. Those logs
   hold the reason of each read that could not reach the browser
   service.
8. How a Grafana alert starts a run of the agent.
9. Who looks after the agent when its own VPS or its log store
   fails.
