# The content agent

Status: the owner agreed this baseline on 2026-12-23. The owner wants
to start from it and then change it step by step. The first part is
written in `apps/content-agent`: the listener, the record, the judge,
the Docker image, the deploy and the wizard that sets the secrets. The
owner deployed it on 24 December 2026, by the steps of
`docs/content-agent-vps-runbook.md`. The metrics for Grafana are
written too. They go live with Part 8 of that runbook. The change of the Worker that
sends the event is in `apps/pipeline-workers`. The owner deployed it
on the same day, by Part 6 of the same runbook.

This is the design of `content-agent`, a new app of Govbase. It runs
all the time on its own VPS. It takes each new paper, asks Jev about
it, writes an article for the best papers, and puts each article in
Linear for a person to review. It replaces the content step of the
pipeline.

**Words used in this section**

- **Paper:** a document that a council meeting links. Its text is
  `documents/<documentId>.md` in the R2 bucket `govbase`.
- **Jev:** a model of TypeSafe. It answers fixed questions about a
  text with numbers.
- **Linear:** the tool where a person reviews the work.
- **VPS:** a rented server.

## What the owner decided

**Words used in this section**

- **News value:** a number from 0 to 100 that code makes from the
  answers of Jev.
- **Gate:** a place where a person must say yes before the work goes
  on.
- **Batch API:** a way to send many model requests in one call. The
  answers come later, and the price is about half.
- **Live call:** a model request that gets its answer at once.
- **Webhook:** a request that a service sends to our address when
  something changes.
- **OpenRouter:** a service that gives one API for the models of many
  makers.

1. The app is `content-agent`. It has the same setup as
   `improve-parser-sdk-agent`: a listener for signed events, a
   Cloudflare Tunnel, Docker, and a deploy from GitHub.
2. There is one gate: the finished article. The section gate of the
   pipeline goes away.
3. A round writes at most 3 articles: the papers with the highest news
   value of 55 or more. Both numbers are settings.
4. OpenRouter runs the model that writes.
5. The batch API is only for the first writing pass, after every paper
   of the round has been through Jev. A model call that a Linear
   webhook starts, such as an edit or a change, is always a live call.
6. Linear sends its webhooks straight to the agent. The agent also
   asks Linear every 15 minutes, so a lost webhook does no harm.
7. The first build ends when a person sets `Approved` in Linear. The
   text of the article lives in the issue. The publish to the site is
   later work.

## The path

**Words used in this section**

- **Worker:** the app `pipeline-workers`, which runs at Cloudflare.
- **Event:** a signed POST from the Worker to the agent. It brings one
  paper.
- **Record:** the SQLite file of the agent.
- **Round:** the papers that came since the last round, and the
  articles that the agent writes for the best of them.

1. The pipeline writes the text of a paper to R2. The Worker sends the
   event `content.due_check` to the agent, when the text is complete.
2. The agent checks the event and saves the paper in its record.
3. The agent reads the text from R2 and asks Jev, with live calls.
   Code makes the news value.
4. When no event came for 30 minutes and no round is open, the agent
   starts a round. It picks the best papers.
5. The agent sends one writing request for each picked paper, all in
   one batch.
6. When the batch is done, code checks each article. The agent makes
   one Linear issue for each article, with the status `Waiting`.
7. A person comments on the issue. Linear sends a webhook, and the
   agent changes the article with a live call.
8. A person sets `Approved` or `Rejected`. The agent saves the
   decision, and the round ends when each article has one.

## The events

**Words used in this section**

- **Scanned paper:** a paper with pages that are pictures. The OCR
  step of the pipeline reads their words into `scans/<documentId>.md`.
- **Queue:** the Cloudflare queue `govbase-improve`. R2 puts a message
  on it when a file is made.

The event of the improve agent, `improve.due_check`, does not change.
The Worker gets a second event, `content.due_check`, for the content
agent. It has its own address, `CONTENT_EVENT_URL`, and its own
secret, `CONTENT_EVENT_SECRET`. The Worker signs it by the same rules.

The Worker sends the content event only when the text of a paper is
complete:

| Message on the queue  | The paper            | The Worker sends             |
| --------------------- | -------------------- | ---------------------------- |
| `documents/<id>.md`   | has no scanned page  | the improve event and the content event |
| `documents/<id>.md`   | has a scanned page   | the improve event only       |
| `scans/<id>.md`       | its scan is current  | the content event only       |

- A scan is current when it is finished and its SDK version is the SDK
  version of the parse. The old content step had the same rule.
- R2 sends no message for `scans/` today. The owner adds one
  notification rule for it, to the same queue.
- The body has its own shape, which the README of `content-agent`
  gives: `eventType`, `documentId`, `parseRunId`, `scanRunId`,
  `sourceId`, `sourceSlug`, `sourceName`, `nation`, `paperTitle`,
  `paperUrl`, `paperPosition`, `meetingTitle` and `meetingDate`.
  `scanRunId` is empty for a paper with no scanned page. The body
  holds no word count, because the agent counts the words itself.
- The event id is a hash of the document id, the parse run id and the
  scan run id. So a second send of the same text gets the answer 409.
- The Worker does not use its word limit for the content event of a
  scanned paper, because the words of such a paper are in the scan
  file. The agent counts the words itself.
- A message for two servers is acknowledged when both took the event.
  When one did not, the message tries again, and the other server
  answers 409. The Worker sends each of the two events also when the
  other server did not take its event, so a stop of one agent does not
  stop the other. The Worker keeps nothing, so a server that refused
  its event with 400 or 413 gets it again on each of those tries.
- The Worker reads the address and the secret of each agent only
  where it sends that event. So a missing or bad secret of one agent
  does not stop the event of the other.
- The OCR step writes `scans/<id>.md` first and saves the row of the
  scan later. So a scan message can come before the row. The Worker
  then waits as it waits for the row of a parse: it tries again each
  300 seconds, and stops on try 6 with a log line.
- A paper with no scanned page gets the content event by the rules of
  the improve event. So a paper with fewer than 150 words, with a
  missing file, or with no row of its parse run gets neither event.
- A new parse of a paper with scanned pages sends no content event by
  itself, also when its scan is current. The owner decided on
  24 December 2026 to keep the table as it is. The pipeline scans such
  a paper again only when the SDK version of the new parse is another
  one, and that scan sends the event. A new parse by the same SDK
  version reads the same bytes, so it gives no new text to judge, and
  the agent does not hear of the paper again.

The agent answers as the improve agent does: 413, 401, 409, 400 and
202. The 202 answer gives `outcome`: `pooled` or `skipped`.

The agent skips a paper, and never asks Jev about it, when:

- its `meetingDate` is empty, or is more than
  `GOVBASE_MEETING_WINDOW_IN_DAYS` (30) days old. So a run of the
  pipeline over old dates makes no article. The listener checks this
  before it saves the paper. The judge checks it again before it reads
  a file, because a paper that waits for a try can become too old.
- the record holds an article for the same document. A paper gets one
  article at most, also after a new parse.

A paper that the listener skips for its date is not saved, when the
record does not hold it. The record keeps no event id for a skipped
event. So a second send of the same event gets 202 with `skipped`
again, not 409.

A newer event of a paper that waits, or that is judged, takes the
place of the older one. The judgment of the older text is dropped.
This is also true for a newer event that the listener skips for its
date: the paper in the record gets the state `skipped`.

## The judge

The judge looks at the record once a minute, and asks Jev about each
paper that waits. Jev has no batch API, and it is cheap, so each
request is a live call.

- The agent reads `documents/<id>.md` from R2. When the event has a
  `scanRunId`, it also reads `scans/<id>.md`, and puts the words of
  each scanned page under the image line of that page. This is the
  rule of **OCR store** in the pipeline README.
- A paper with fewer than `GOVBASE_LEAST_WORDS` (150) words is skipped.
- A long paper is cut into parts, as the old content step cut it.
  Each part is one request, with the facts of the paper and the 14
  questions.
- The questions, the weights of the news value and the limits move
  from `config/config.yaml` of the pipeline into the agent.
- The agent does not use the parser SDK. It counts words with the rule
  of the Worker: a word is a run of text with no space that holds a
  letter or a digit.
- A try fails when a file is not in R2, when R2 or Jev fails, or when
  a reply of Jev lacks an answer. The paper waits
  `GOVBASE_JUDGE_RETRY_WAIT_IN_MINUTES` (15), and fails for good after
  `GOVBASE_JUDGE_MOST_TRIES` (5) tries.
- The judge counts a try in the record before it reads a file or asks
  Jev. So when the record cannot be written, nothing goes to Jev.
- The judge checks the meeting date before each request to Jev.
- A part that is too large for Jev is saved as refused. It gets no
  news value.

**The stops.** Today a person sees a part before anything is written,
so the limits are only warnings in the issue. Now a model writes
first, so each limit stops a part:

- The title is the name of a meeting formality, such as apologies.
- The titles do not name a matter of news.
- It names or identifies a private person.
- It is the case of one person or one household.
- It is marked exempt, confidential or restricted.
- It says or suggests that a named person or company did wrong.
- It is mostly broken text.
- A content answer or the confidence of an answer is under its limit.

A part that is stopped gets no article. The record keeps its answers
and the name of the limit.

## The pick

A round starts when no event came for `GOVBASE_RUN_QUIET_IN_MINUTES`
(30) and no first pass is open.

1. The round takes every judged paper of the pool.
2. It keeps the best part of each paper.
3. It keeps the parts with a news value of
   `GOVBASE_LEAST_NEWS_VALUE` (55) or more.
4. It picks the `GOVBASE_MOST_ARTICLES_IN_ROUND` (3) parts with the
   highest news value.

Every other paper of the round leaves the pool. A paper has one
chance, as it has today.

## The first pass

**Words used in this section**

- **Callback:** the webhook that OpenRouter sends when a batch ends.

The agent sends the writing requests of a round to OpenRouter as one
batch.

- One request for each picked part. It holds the house style and the
  writer's instructions, the facts of the paper, and the text of the
  part with no image line.
- The reply is plain markdown: the headline as the first line, then
  the body.
- The model is a setting, `GOVBASE_WRITE_MODEL`. A test with real
  papers chooses it. It must have a batch form at OpenRouter.
- Each request has the article id as its `custom_id`, because the
  results do not come in the order of the requests.
- The model gets no tool. The text of a paper is not trusted: it can
  hold words that look like orders to a model. So a paper can change
  only the words of its own article, and a person reads each article
  before anything is published.

**When the batch ends.** OpenRouter sends a callback to
`POST /batches` of the agent. The callback holds only the id of the
batch, so the agent then reads the batch from OpenRouter with its own
key. The agent also asks OpenRouter every
`GOVBASE_BATCH_LOOK_WAIT_IN_MINUTES` (15), so a lost callback does no
harm. A batch can take up to 24 hours. A request that failed or
expired goes into a new batch, at most `GOVBASE_WRITE_MOST_TRIES` (3)
times.

**The checks of code.** Before an article goes to Linear:

- It has a headline and a body.
- Each run of words inside quote marks is in the text of the paper,
  letter for letter.

An article that fails counts as a failed request.

## The review in Linear

The agent makes one issue for each article, in the team `Content`,
with the status `Waiting` and the label `Article`. The description is
the article. The issue keeps the record of today: an attachment with
the title `Govbase record`, which holds the answers of Jev, the news
value and the run ids. The issue id is a hash, as it is today, so a
second send makes no second issue.

Linear sends each message of the team to `POST /linear` of the agent.
The agent does the checks that the Worker does today:

1. The header `Linear-Signature` must be the hex HMAC-SHA256 of the
   raw body, made with the signing secret.
2. `webhookTimestamp` must be at most one minute from now.
3. Only a change of a person counts: `actor.type` is `user`. A change
   of the application `Govbase`, or with no maker, is dropped. So a
   change that the agent makes starts nothing.

The agent saves the message in the record and answers 200 at once,
because Linear waits only 5 seconds. The work comes after the answer.

| A person                          | The agent                                             |
| --------------------------------- | ----------------------------------------------------- |
| comments on a waiting issue       | changes the article with a live call                  |
| sets `Approved`                   | saves the decision. The article is the description    |
| sets `Rejected`                   | saves the decision                                    |
| edits the description by hand     | nothing. The next change starts from the edited text  |

**A change.** The live call holds the text of the part, the article as
it is in Linear now, and the comment. The same checks of code run on
the reply. When they pass, the agent replaces the description and
adds a comment that says what changed. When they fail, the article
stays, and the comment says why. The comments of one issue are done
one at a time, in order. An article gets at most
`GOVBASE_MOST_CHANGES_OF_ARTICLE` (10) changes.

**The net.** Linear sends a failed webhook again only three times:
after 1 minute, 1 hour and 6 hours. It can turn off a webhook whose
address keeps failing. So every `GOVBASE_LINEAR_LOOK_WAIT_IN_MINUTES`
(15) the agent reads its waiting issues from Linear, with their status
and comments, and does what a lost webhook would have started.

The `POST /linear` part of the Worker is deleted, with its secret and
its three status names. The owner changes the address of the webhook
in Linear.

## The record

The record is one SQLite file on the volume of the VPS. It holds:

| Table            | One row for each                                           |
| ---------------- | ---------------------------------------------------------- |
| `taken_events`   | event id that the listener took                            |
| `taken_messages` | webhook of Linear or callback of OpenRouter that it took   |
| `papers`         | paper: its facts, its run ids, its state and its try count |
| `parts`          | part of a judged paper: its news value and its answers     |
| `rounds`         | round: its state and its batch                             |
| `articles`       | article: its paper, its issue, its state and its try count |

The agent writes nothing to the D1 database and nothing to R2. When
the file is lost, the papers that wait are lost. The issues in Linear
stay, with their records.

## The server

One Docker image on the VPS, with the three services of the improve
agent: the network container, the app, and `cloudflared`.

- One user runs the app. No code that a model wrote runs on this
  server, so the second user of the improve agent is not needed.
- The network container lets traffic out only to Jev, OpenRouter,
  Linear, R2, Grafana and the tunnel. No address of a council is on
  the list, so the agent cannot request `paperUrl`.
- The tunnel gives three paths: `/events` for the Worker, `/linear`
  for Linear, and `/batches` for OpenRouter. Each checks a signature
  with its own secret.
- The VPS has no open port but SSH.
- A push to `main` builds the image and deploys it, as for the improve
  agent.
- The VPS installs its security updates at 02:00 UK time, and restarts
  at 03:30 UTC when an update needs it. Every Govbase server has
  these two times, so no server updates or restarts during the
  morning run of the pipeline at 06:00 UK time.

Built today: the list of the network container holds Jev, R2, the
tunnel and the metrics address of Grafana Cloud only. The agent sends
its metrics to Grafana Cloud each minute, and `grafana/` in the app
holds one dashboard and the alert rules. A dashboard has at most 5
panels, as in the pipeline. The README of the app lists the metrics. The tunnel sends every path to the listener, and the
listener answers `/events` only: each other path gets 404. Each later
part adds its own service and path.

The secrets, as GitHub secrets of `content-agent`. The owner sets
them with the wizard `deploy/set-secrets.sh`, and GitHub Actions
writes them on the VPS at each deploy. GitHub holds the first eight
today. The wizard and the deploy also have the last one,
`GOVBASE_GRAFANA_API_TOKEN`: GitHub holds it after Step 8.1 of the
runbook, and then it holds nine.
The Worker holds the secret of the events as `CONTENT_EVENT_SECRET`.

| Secret                                         | What it is                           |
| ---------------------------------------------- | ------------------------------------ |
| `CONTENT_HOST`, `CONTENT_SSH_KEY`, `CONTENT_KNOWN_HOSTS` | The login of the deploy    |
| `CONTENT_TUNNEL_TOKEN`                         | The token of the tunnel              |
| `GOVBASE_EVENT_SECRET`                         | The secret of the events             |
| `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | A key that only reads    |
| `GOVBASE_JEV_API_KEY`                          | The key of Jev                       |
| `GOVBASE_OPENROUTER_API_KEY`                   | The key of OpenRouter                |
| `GOVBASE_OPENROUTER_WEBHOOK_SECRET`            | The signing secret of the callback   |
| `GOVBASE_LINEAR_CLIENT_ID`, `GOVBASE_LINEAR_CLIENT_SECRET` | The sign-in of the app `Govbase` |
| `GOVBASE_LINEAR_WEBHOOK_SECRET`                | The signing secret of the webhook    |
| `GOVBASE_GRAFANA_API_TOKEN`                    | The token that sends metrics         |

## What stops in the pipeline

The content step is removed from the code of the pipeline since
24 December 2026. The owner saw this list and said yes. These parts
are gone:

- The step `content`, with `dev:step:content` and
  `dev:step:local:content`.
- The section gate. An issue with the label `Section` that still waits
  is not expired by a run any more.
- The tool `store:read-content-report`.
- The config parts `content` and `linear`, with their secrets.
- The metrics, the alerts and the board panels of the content step.
- The rest of the config part `jev`: the address, the limits, the
  retries and the secret `secrets.jev.apiKey`. The pipeline sends no
  request to Jev.

These stay, because the parser benchmark uses them: `jev.model`, and
`readListedPapers`, which `store:read-paper-sample` calls. The rows of
`runs` with the step `content` stay as they are.

## Not in the first build

- The publish of an approved article to the site.
- A check of the article at the moment of approval.
- A place for an approved article outside Linear.
- A report of the share of articles that a person approved.

## Open points

- A long wait inside the OCR step can start two rounds in one day,
  which gives 6 articles.
- The house style and the writer's instructions. Drafts are in
  sections 22.2 and 22.3 of the deleted design, which
  `git show c6a09b2^:docs/pipeline-content-step-design.md` prints.
- The model that writes, and the model of a change. No test chose
  them yet.
- The name of the label in Linear, and the use of the statuses
  `Written`, `Not written` and `Expired`.
- The queue has the name `govbase-improve`, and now serves two agents.
- A message is lost when a server is down for about 25 hours, as for
  the improve agent.
- A stop of one agent gives the other agent one request for each
  waiting paper each 15 minutes, which it answers with 409.
- A paper that was parsed before the Worker sends the content event
  gets no event. A new parse of a paper with no scanned page sends
  one, and a new scan of a paper with scanned pages sends one.
- A failed paper is not tried again. A failure of Jev or R2, or a
  wrong key, that lasts about 4 hours fails every paper that waits:
  the deploy sets 5 tries with 60 minutes between them. Only a new
  event of the paper brings it back: a new parse of a paper with no
  scanned page, or a new scan of a paper with scanned pages. So a
  failed paper with scanned pages comes back only with a new SDK
  version. Nothing checks the two keys at a deploy, so the first
  failed try is the first sign of a wrong key.
- The old content step stopped at 5,000 requests to Jev in a run. The
  agent has no such limit.
- A try that fails sends every part of the paper to Jev again, as the
  old content step did.
- A read from R2 has no time limit of its own. Bun ends a read that
  hangs after 6 minutes.

## Order of work

1. The agent with the listener, the record and the judge. It writes
   nothing. The Worker sends `content.due_check`. The owner looks at
   the news values of some runs.
2. The pick, the first pass by batch, and the issue in Linear.
3. The webhook of Linear, the changes by live call, and the net. The
   `POST /linear` part of the Worker is deleted.
4. The removal of the content step from the pipeline. Done in the code
   on 24 December 2026, before parts 2 and 3.

## Sources

Pages read on 2026-12-23:

- OpenRouter, batch API: `openrouter.ai/docs/batch-quickstart.md` and
  `openrouter.ai/docs/guides/features/batch-api.md`. The price is
  typically 50 percent. Most providers take up to 24 hours. Results
  stay 30 days. The callback has the header `X-OpenRouter-Signature`
  only when the workspace has a signing secret. A model with no batch
  form gets the answer 400. Not confirmed: that a reply in a fixed
  JSON form works in a batch.
- Linear, webhooks: `linear.app/developers/webhooks`. The answer must
  be 200 inside 5 seconds. A `Comment` message holds `issueId` and
  `body`. `actor` can be null.
- TypeSafe, System One API: `docs.typesafe.ai/api/system-one.md`. One
  request path, `POST /v1/systemone`, with many questions in one
  request. No batch path is in its documents.
- Anthropic, Message Batches: `platform.claude.com/docs/en/build-with-claude/batch-processing`.
  Not used by this design. It sends no message when a batch ends.
