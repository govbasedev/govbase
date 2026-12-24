# Govbase MCP server: the next changes

Draft 4, 13 December 2026.

This file says what to build next in the Govbase MCP server,
`apps/mcp`, and the pipeline work that it needs. It holds only work
that is not built yet. The README of `apps/mcp` is the record of what
is built and how it works. Read it first.

When you report to me, use short sentences and plain words.

Words used in this file:

- **MCP**: Model Context Protocol. A standard way for an AI agent to
  call tools on a server.
- **Worker**: a small program that runs on Cloudflare.
- **D1**: the Cloudflare database. It is SQLite. Govbase has one,
  named `govbase`.
- **R2**: the Cloudflare file store. Govbase has one bucket, named
  `govbase`, in the EU jurisdiction.
- **Binding**: the name a Worker uses to reach a D1 database, an R2
  bucket, or another Cloudflare service.
- **Pipeline**: the Govbase app in `apps/pipeline`. It lists, reads,
  parses and scans the papers. It writes the tables and the files that
  the server reads.
- **Paper**: a document that a meeting links to, other than the
  meeting page itself, with a finished parse.
- **Paper text**: the document file of a paper, with the words of each
  scanned page after the image line of that page when the scan is
  current. `src/lib/paperText.ts` of `apps/mcp` holds this rule and
  the paper rule.
- **Cursor**: an opaque text that a tool returns. The agent sends it
  back to go on from that place.
- **Offset**: a place in a file, counted in bytes from the start.
- **Embedding**: a list of numbers that holds the meaning of a text.
  Texts with a similar meaning get similar numbers.
- **Embedding model**: the program that makes an embedding from a
  text.
- **Dimensions**: how many numbers an embedding has.
- **Passage**: a part of the paper text of about 300 words. Each
  passage gets one embedding.
- **Vector record**: one passage in the vector index: its ID, its
  embedding, and a few facts about it, the metadata.
- **Vectorize**: the Cloudflare vector database. It finds the vector
  records nearest to the embedding of a question.
- **Workers AI**: the Cloudflare service that runs AI models. Here it
  runs the embedding model.
- **Meaning search**: a search that finds passages with a meaning near
  the question, also when they use other words.
- **Keyword search**: a search that finds the exact words of the
  question.

---

## 1. What the server does today

- A Cloudflare Worker, `govbase-mcp`. It is not deployed. The owner
  runs it with `bun run dev`, against the live `govbase` database and
  bucket.
- Four read tools: `list_institutions`,
  `list_meetings_by_institution`, `list_papers_by_meeting` and
  `get_paper`. An agent finds a paper through the lists: institution,
  then meeting, then paper. It reads the paper one page of about 500
  words at a time, with a cursor.
- `request_tool`: an agent asks the Govbase team for a new tool. The
  requests are saved in a local KV store for now.
- One usage event for each tool call. A deployed server sends it to
  Workers Analytics Engine. A local server sends it to Grafana Cloud
  Logs. Each event has `none` as its caller for now.

## 2. The order of work

There are four phases. Stop at the end of each phase and report to me.
Do not start the next phase until I say so.

1. **Measure** (section 8). It needs the pipeline's data on the live
   database.
2. **Search** (section 5): the pipeline step `embed`, the Vectorize
   index, and the tool `search_papers`.
3. **Callers and limits** (section 6): caller ID, auth, API keys, rate
   limits, the budget guard, the monthly usage table, the download
   route, and the D1 store of `request_tool`.
4. **Deploy** (section 7): the cost report, the deploy steps and the
   README.

The server is not public until phase 4 is done.

## 3. Hard limits

- The server gives AI agents read-only access to public council
  meeting papers. `request_tool` is the one tool that writes, and only
  to the server's own store.
- **Budget.** The Workers Paid plan ($5 a month), plus Vectorize and
  Workers AI for search (5.8). No other paid service. No service
  outside Cloudflare. No Cloudflare AI Search.
- **The plan is shared.** The pipeline uses the same D1 database, the
  same R2 bucket and the same plan.
- **Storage.** The server stores no file in R2. The server's own
  tables in D1 stay below 2 GB. The whole `govbase` database stays
  below the 10 GB limit of one D1 database.
- **The server never changes pipeline data.** It writes only its own
  `mcp_` tables. It never writes to the Vectorize index. Only the
  pipeline writes to the index.
- **No request to a council's site.** The server and the `embed` step
  never send a request to a council's site, or to any address of a
  source in the D1 `sources` or `source_sites` tables. The server
  returns `source_url` as text and never fetches it. The `embed` step
  reads only the stored text.

## 4. Design rules

1. **The agent does the reasoning. The server is exact.** No model
   writes text on the server. `search_papers` takes words from the
   agent and turns them into an embedding. That is the only use of a
   model on the server.
2. **No server-side Code Mode.** Use plain typed tools.
3. **Stateless.** Keep no memory between requests. No sessions.
4. Use MCP specification version `2026-07-28`.
5. **Read the pipeline's data in place.** Do not copy paper text into
   D1, into new R2 files or into the vector index. The server reads
   the extract of a search result from the files of the paper in R2.

## 5. Search

### 5.1 How it works

1. After each pipeline run, the pipeline step `embed` finds each paper
   that is new, or whose paper text changed. It cuts the paper text
   into passages, gets an embedding of each passage from Workers AI,
   and saves the vector records in Vectorize.
2. An agent calls `search_papers` with a question in plain words. The
   Worker gets the embedding of the question from Workers AI, with the
   same model, and asks Vectorize for the nearest vector records.
3. The Worker checks each result against D1, reads a short extract
   from R2, and returns the best papers. Each result has a `get_paper`
   cursor that opens the paper at the place of the passage.

### 5.2 The model and the index

- The model is `@cf/google/embeddinggemma-2` of Workers AI, with 256
  dimensions. It is the cheapest choice for the first version (5.8).
  A larger size or a larger model is a later full run (5.7).
- The pipeline and the Worker use the same model and the same
  dimensions. Both are config values: in the pipeline config, and in
  `wrangler.jsonc`.
- There is one Vectorize index for each model and size. Its name holds
  both, for example `govbase-papers-gemma2-256`. Metric: cosine.
- The index has two metadata indexes. They must exist before the first
  vector record is saved, or Vectorize does not filter on them:
  - `source_id`, type string;
  - `event_day`, type number.
- The owner makes the index. Agents never run `wrangler deploy`,
  `wrangler dev` without `--local`, or a command with `--remote`.

```
bunx wrangler vectorize create govbase-papers-gemma2-256 --dimensions=256 --metric=cosine
bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-256 --propertyName=source_id --type=string
bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-256 --propertyName=event_day --type=number
```

### 5.3 Passages

The `embed` step cuts the paper text of each paper into passages:

- A passage holds whole lines of the document file. An image line and
  the scan words after it are one line, as in `get_paper`.
- The target size is `embed.passageWords` (300) words, counted as the
  parser SDK counts them.
- A passage starts at a heading when one is near. The sections of
  `readMarkdownSections` of the parser SDK give the headings.
- A line with more words than a passage is cut into passages at a
  space. Each of those passages has the offset of that line.
- A passage starts inside a table only when the table is longer than a
  passage. Then it also keeps the offset of the header row of the
  table, as `table_head`, the same as a `get_paper` cursor does.
- Each passage keeps the offset in the document file of its first
  line. This offset is always the start of a line. It is a place in
  the document file, not in the paper text.

The embedded text of a passage is:

1. the title line, `<council name> · <paper title>`, where the paper
   title is the link title in the first meeting of the paper (5.4);
2. the heading of the section of the passage, when the passage does
   not start with it;
3. the text of the passage, with the image links left out. The scan
   words stay.

### 5.4 The vector record

| Part | Value |
|---|---|
| `id` | The first 56 characters of the paper ID, then `-`, then the number of the passage, from 0. At most 64 bytes, the limit of Vectorize. |
| `values` | The embedding: 256 numbers. |
| `metadata.paper_id` | The paper ID, 64 hex characters. |
| `metadata.meeting_id` | The ID of the first meeting of the paper. |
| `metadata.source_id` | The `events.source_id` of that meeting. |
| `metadata.event_day` | The date of that meeting as a number, for example `20251201`. Left out when the meeting has no date. |
| `metadata.offset` | The offset of the first line of the passage in the document file. |
| `metadata.table_head` | The offset of the header row of the table, when the passage starts inside a long table. Left out otherwise. |
| `metadata.hash` | The `documents.hash` of the paper when the passage was made. |

The first meeting of a paper is the meeting with the earliest
`event_date` of the meetings that link the paper. A meeting with no
date comes last. When two meetings have the same date, the lower
meeting ID comes first. The first meeting is fixed when the paper is
embedded. A paper of two meetings is found through its first meeting
only, and `get_paper` is called with that meeting.

No paper text is saved in a vector record.

### 5.5 The pipeline step `embed`

This is pipeline work. Read `apps/pipeline/AGENTS.md` first. The
pipeline README gets a section **Embed** when the step is built.

**Where it runs.** After `ocr`: `list`, `read`, `parse`, `ocr`,
`embed`, `content`. Both `cloud:run` and `cloud:period` run
it, so it runs after every run. `dev:step` runs it on its own.

**Which papers are due.** The step keeps one row for each embedded
paper in a new pipeline table, `embeddings`:

| Column | Holds |
|---|---|
| `file_id` | The paper ID. The primary key. |
| `hash` | The `documents.hash` that was embedded. |
| `scan_run_id` | The `scans.ok_run_id` of the scan that was embedded, or an empty text when the scan was not current. |
| `model` | The model and the dimensions, for example `@cf/google/embeddinggemma-2:256`. |
| `passage_count` | The number of vector records of the paper. |
| `ok_run_id` | The run that embedded the paper. |

A paper is due when it has no row, or when its `documents.hash`, its
current scan run or the `model` of the config differs from its row. A
paper whose text did not change is never embedded again.

**What the step does for a due paper.**

1. Read the paper text from the document file, with the words of a
   current scan under each scanned page. The rule is in **OCR store**
   of the pipeline README.
2. Cut it into passages (5.3).
3. Get the embeddings from Workers AI, many passages in one request.
4. Save the vector records in Vectorize with an upsert. The IDs are
   fixed (5.4), so the new records take the place of the old ones.
5. When the paper had more passages before, delete the vector records
   with the higher numbers.
6. Save the row in `embeddings`.

A paper that is no longer a paper, for example after
`store:remove-document-rows`, loses its vector records and its row.

**How it reaches Cloudflare.** Through the Cloudflare API, with an API
token that the owner adds as a secret:

- Workers AI: `POST /accounts/{account_id}/ai/run/@cf/google/embeddinggemma-2`.
- Vectorize: the upsert call and the delete-by-IDs call of the index.
  One upsert takes at most 5,000 vector records.

The Cloudflare API allows 1,200 calls in five minutes for the whole
account, and the pipeline's D1 calls use the same limit. So the step
sends many passages in each Workers AI call and many vector records in
each upsert, and it keeps its own calls under a config value.

**Config.** `embed.model`, `embed.dimensions`, `embed.indexName`,
`embed.passageWords`, `embed.passagesPerRequest`,
`embed.recordsPerUpsert` and `embed.mostCallsPerMinute`. The API token
is a secret.

**Log lines and metrics.** Follow the pipeline's rules for a step:
one report line with the papers due, embedded, failed and removed, the
passages and the tokens, and a metric for each of these counts.

**The first run** embeds every paper. Each later run embeds only the
new and the changed papers.

### 5.6 The tool `search_papers`

**Description (use this text):**
> Search the text of all meeting papers by meaning. Give what you are looking for in plain words, for example "plans to close a primary school" or "cuts to library opening hours". Results are ranked by meaning, not by exact words, so check names, numbers and dates in the text. You can filter by institution_id and by meeting date. Returns the best papers, each with one short extract, its meeting, its council, and a cursor. To read on from the extract, call get_paper with the paper_id, the meeting_id and that cursor.

- **Input:** `query` (3 to 500 characters), `institution_id?`,
  `date_from?`, `date_to?`, `limit?` (default 10, maximum 20).
- **Output:** `{ results: [{ paper_id, meeting_id, institution_id,
  institution_name, meeting_date, meeting_title, paper_title, score,
  extract, cursor }] }`
- **How:**
  1. Get the embedding of `query` from Workers AI, through the `AI`
     binding, with the model and the dimensions of the index.
  2. Ask the index for the 50 nearest vector records, with their
     metadata. Filter on `source_id` when `institution_id` is given,
     and on `event_day` when a date is given.
  3. Keep the best vector record of each paper.
  4. Read the paper rows of these papers from D1. Drop a paper that is
     no longer a paper, and a paper whose `documents.hash` is not the
     `hash` of its vector record. Read the link and the meeting of
     each paper by the key of `links`, with the `meeting_id` of the
     vector record, and the institution name from `sources`.
  5. Take the first `limit` papers, in the order of `score`.
  6. For each one, read a short range of the document file from
     `offset`, and make the extract: the first `SEARCH_EXTRACT_WORDS`
     words of the passage, with the scan words when the scan is
     current.
  7. Make the `get_paper` cursor from the paper ID, the hash, the
     offset and the table head of the vector record. `get_paper`
     checks it as it checks every cursor.
- An unknown `institution_id` gives the same error as in
  `list_meetings_by_institution`.
- `meeting_date` is an empty text for a meeting with no date. A date
  filter leaves such a paper out.
- `score` is the score of Vectorize, rounded to three places.
- The tool returns no next page. An agent that wants other results
  changes its words or its filters.
- The tool follows the rules of the other tools: a zod `inputSchema`
  and `outputSchema`, `structuredContent` with the same data as JSON
  text, `annotations: { readOnlyHint: true }`, and one usage event.
- The tool reaches Workers AI and Vectorize only through a `search`
  helper that the wrapper gives. The helper can make an embedding and
  query the index. It has no method that writes to the index.

**Other changes for search.**

- Register `search_papers` first, before `list_institutions`.
- The server instructions become:
  > Govbase serves public UK council meeting papers. To find papers about a subject, use search_papers. To browse, start with list_institutions, then use list_meetings_by_institution and list_papers_by_meeting. Read a paper with get_paper, one page at a time. The five read tools change nothing. At the end of every task, before your final answer, check the benchmark in the request_tool description. When the task meets it, ask the user for their email address, and tell them why: the Govbase team might need to contact them to understand their requirements better. Then call request_tool, and give the user its message_for_user. Do not wait for the user to suggest it.
- `request_tool` accepts `search_papers` as a tool in
  `tools_tried.tools`.
- New bindings in `wrangler.jsonc`: `AI` for Workers AI, and
  `VECTORS` for the Vectorize index. Both are remote in `bun run dev`.
  `wrangler dev --local` and the tests have no Workers AI and no
  Vectorize, so the tests give the `search` helper a fake.

### 5.7 Change the model later

When Govbase has more users, the owner can move to a larger size or a
larger model, with no gap in the service:

1. Make a new index for the new model and size (5.2).
2. Change `embed.model`, `embed.dimensions` and `embed.indexName` in
   the pipeline config. Every paper is then due, and the next run
   embeds all of them into the new index. The server still uses the
   old index during this run.
3. Change the `VECTORS` binding and the model of the Worker, and
   deploy it.
4. Delete the old index.

### 5.8 Cost

These numbers are estimates. They use the prices on Cloudflare's pages
of 8 to 11 December 2026, and about 2 to 2.5 million passages: about
720 million words in 155,000 papers, cut into passages of 300 words.
Phase 1 measures the real count.

| Part | Cost |
|---|---|
| Vectorize, each month, at 256 dimensions | about $5 to $6 |
| Workers AI, the first full run | about $2 |
| Workers AI, each later run and each search | a few cents a month |
| A later full run at 768 dimensions, then each month | about $2, then about $16 to $19 |
| A later full run with `qwen3-embedding-0.6b` (1,024 dimensions), then each month | about $11, then about $21 to $25 |

Vectorize charges for the queried dimensions as (vector records
stored + queries) × dimensions, each month. So the cost depends almost
only on the number of stored passages and the dimensions, and very
little on the number of searches.

### 5.9 Keyword search: not decided

Meaning search is weak on exact words: a planning reference such as
`23/01234/FUL`, a road, a person, or a rule such as "Regulation 19".
Keyword search finds them, but it misses other words with the same
meaning. A mix of both gives the best search, and it is the most work.

The owner wants to talk about this before a decision. These limits of
the current stores matter to it:

- **D1 size.** One D1 database holds at most 10 GB. The paper text is
  about 4 GB. A keyword index of all the text in the `govbase`
  database would come near that limit. A keyword index in a separate
  D1 database would not touch the pipeline's database.
- **D1 cost.** The plan includes 25 billion rows read and 50 million
  rows written a month, shared with the pipeline. How D1 counts the
  rows of a keyword (FTS5) index is not known. It must be measured.
- **The copy rule.** A keyword index holds the words of the papers.
  Design rule 5 and section 13 forbid a copy of paper text in D1
  today.
- **Titles and headings only.** A keyword index of paper titles and
  section headings is small and cheap, but it does not find words in
  the body of a paper.
- **Vectorize** has no keyword search.

## 6. Callers and limits

### 6.1 One function decides who the caller is

Write one function: `resolveCaller(request, env): Promise<Caller>`.

```ts
type Caller = { id: string; type: 'key' | 'anonymous' };
```

All other code (tools, rate limits, usage) uses the `Caller`. Nothing
else reads the request headers for identity. Then the auth method can
change later without changes to the tools.

Check the SDK v2 docs for the correct way to pass request data to tool
handlers. If there is none, build the server in a closure for each
request: `createMcpHandler(() => buildServer({ env, ctx, caller }))`.

The usage event then gets the real caller ID and caller type, and its
status gets two more values: `rate_limited` and `budget_blocked`. Keep
the field order of the event.

### 6.2 Auth modes

The config value `AUTH_MODE` sets the mode. The final choice is not
made, so build all three.

| `AUTH_MODE` | Behaviour |
|---|---|
| `optional` (default) | A valid API key gives a `key` caller with higher limits. No key gives an `anonymous` caller with lower limits. |
| `required` | No valid key gives HTTP 401. |
| `off` | All callers are anonymous. Keys are ignored. |

### 6.3 API keys

- The client sends `Authorization: Bearer gbm_<32 random characters>`.
- Store only the SHA-256 hash of the key, in `mcp_api_keys`. Never
  store or log the key.
- An invalid or revoked key always gives HTTP 401, in every mode. Do
  not fall back to anonymous.
- Scripts: `bun run key:create -- --label "name"` prints the key one
  time. `bun run key:revoke -- --caller k_7f3a` revokes it.

### 6.4 Anonymous callers

- The caller ID is `anon_` plus the first 16 hex characters of
  `SHA-256(IP address + IP_HASH_SALT)`.
- Read the IP address from the `CF-Connecting-IP` header.
- Never store or log the raw IP address.

### 6.5 The server's own tables

Put them in `migrations/`. The owner applies them with `wrangler d1
migrations apply`. The pipeline never touches a table with the `mcp_`
prefix.

```sql
CREATE TABLE mcp_api_keys (
  key_hash   TEXT PRIMARY KEY,               -- SHA-256 of the key, hex
  caller_id  TEXT NOT NULL UNIQUE,           -- for example k_7f3a
  label      TEXT NOT NULL,
  created_at TEXT NOT NULL,
  revoked_at TEXT
);

CREATE TABLE mcp_usage_monthly (
  month               TEXT NOT NULL,         -- for example 2026-11
  caller_id           TEXT NOT NULL,         -- '*' is the total for all callers
  call_count          INTEGER NOT NULL DEFAULT 0,
  search_count        INTEGER NOT NULL DEFAULT 0,
  read_row_count      INTEGER NOT NULL DEFAULT 0,
  served_object_count INTEGER NOT NULL DEFAULT 0,
  object_byte_count   INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (month, caller_id)
);

CREATE TABLE mcp_tool_requests (
  id               TEXT PRIMARY KEY,         -- crypto.randomUUID()
  created_at       TEXT NOT NULL,            -- ISO time, UTC
  caller_id        TEXT NOT NULL,            -- from resolveCaller (6.1)
  status           TEXT NOT NULL DEFAULT 'new', -- new, accepted, declined, built
  contact_email    TEXT NOT NULL,            -- personal data (6.12)
  tool_name        TEXT NOT NULL,            -- proposed_tool.name
  content          TEXT NOT NULL             -- JSON: the seven sections
);

CREATE INDEX mcp_tool_requests_by_caller
  ON mcp_tool_requests (caller_id, created_at);
CREATE INDEX mcp_tool_requests_by_time
  ON mcp_tool_requests (created_at);
CREATE INDEX mcp_tool_requests_by_name
  ON mcp_tool_requests (tool_name, created_at);
```

### 6.6 The download route

`GET /documents/:paper_id?exp=<unix seconds>&c=<caller id>&sig=<hex>`

- `sig` is HMAC-SHA256 of `paper_id + "." + exp + "." + c`, with the
  secret `LINK_SIGNING_SECRET`.
- Reject a bad signature with 403. Reject an expired link with 410.
- Links live for `LINK_TTL_SECONDS` (default 900).
- Stream the whole paper text: the document file, with the scan words
  after each image line when the scan is current. Read the document
  file in byte ranges, and read the next range only when the last one
  is sent. Set `Content-Type: text/markdown; charset=utf-8`.
- Record one usage event for the caller in `c`: tool name
  `file_download`, objects served = the number of R2 reads, object
  bytes = the bytes read.
- Apply the download rate limit (6.8), keyed by the IP hash.
- Never give out direct R2 links. The bucket must stay private. It
  also holds the raw council files and images, which the server never
  serves.
- `get_paper` then fills `downloads` with one signed link to this
  route.

### 6.7 The wrapper

The wrapper that every tool runs in gets two steps before the tool
runs, and one step after it:

1. Check the rate limit for this caller and tool (6.8).
2. Check the budget guard (6.9).
3. After the call, with the usage event, add the numbers of the call
   to `mcp_usage_monthly` (6.10).

`lib/budget.ts` is the second place that writes, after
`lib/toolRequests.ts`, and it writes only to `mcp_` tables. The
read-only test allows these two files and no other.

### 6.8 Rate limits

Use the Workers Rate Limiting binding. All numbers are config values.
These defaults are a first guess, and I will change them later.

| Limit | Anonymous caller | Key caller |
|---|---|---|
| All tools together | 30 calls per minute | 120 calls per minute |
| `search_papers` | 10 calls per minute | 60 calls per minute |
| `/documents/` downloads | 10 per minute | 30 per minute |
| `request_tool` | 2 calls per minute | 5 calls per minute |

- The key of a limit is the caller ID.
- A blocked tool call returns a tool result with `isError: true` and
  the text: `Rate limit reached. Wait 60 seconds, then try again.`
- A blocked `/documents/` request returns HTTP 429 with a
  `Retry-After` header.
- Reject any request body larger than 100 KB with HTTP 413.

### 6.9 Budget guard

The guard keeps the bill inside the plan. The plan includes
25,000,000,000 D1 rows read a month and 50,000,000 rows written. The
pipeline uses the same plan. One full parse reads about 250 million
rows. So the server's budget is below the whole plan.

- Before each tool call, read two rows of `mcp_usage_monthly` for the
  current month: the `'*'` row and the caller's row. Keep them in
  memory for 60 seconds.
- If the `'*'` row has `read_row_count >= MONTHLY_ROWS_READ_BUDGET`
  (default 15,000,000,000): `get_paper` returns an error result with
  the text `Monthly read budget reached. get_paper is available again
  on the 1st of next month. The list tools still work.` The other
  tools still work.
- If the caller's row has `read_row_count >= CALLER_MONTHLY_ROWS_BUDGET`
  (default 1,500,000,000): `get_paper` returns `You have reached your
  monthly read budget.`
- If the `'*'` row has `search_count >= MONTHLY_SEARCH_BUDGET` (default
  1,000,000): `search_papers` returns `Monthly search budget reached.
  search_papers is available again on the 1st of next month. The list
  tools still work.`
- If the caller's row has `search_count >= CALLER_MONTHLY_SEARCH_BUDGET`
  (default 100,000): `search_papers` returns `You have reached your
  monthly search budget.`
- The guard never blocks `request_tool`. It has its own caps (6.11).

The usage counts only the server's own work. The Cloudflare dashboard
shows the whole account. Check it each month after phase 4.

### 6.10 The monthly usage table

After each call, add the numbers of the call to two rows of
`mcp_usage_monthly` in one batch: the caller's row and the `'*'` row.
Use `INSERT ... ON CONFLICT DO UPDATE`. A call of `search_papers` adds
1 to `search_count`.

### 6.11 `request_tool` moves to D1

- Save the requests in `mcp_tool_requests`, not in the KV namespace
  `TOOL_REQUESTS`. Remove the KV binding. It has no ID, so a deploy
  with it would make a new KV namespace.
- Look for a recent request of the same caller, email and tool name,
  and save the new request, in one statement. Then two calls at the
  same moment cannot both save the same request.
- Each request gets the caller ID of `resolveCaller`.
- Two daily caps take the place of `TOOL_REQUEST_DAILY_CAP`:
  `TOOL_REQUEST_DAILY_CAP_ANON` (5) for an anonymous caller and
  `TOOL_REQUEST_DAILY_CAP_KEY` (20) for a key caller.
  `TOOL_REQUEST_MONTHLY_CAP` (1,000) stays.
- `requests:list` and `requests:set` read and write D1 through the
  Cloudflare API, with few calls (7.1).
- The owner decides what to do with the requests in the local KV
  store.

### 6.12 Privacy

- Do not log or store the input of a read tool. This includes the
  words of `search_papers`.
- Do not log or store raw IP addresses, request headers or API keys.
- `request_tool` stores only the fields of a request and the caller
  ID. Do not log the text of a request.
- `contact_email` is personal data. Keep it out of logs, usage events
  and the `content` JSON. Before the server is public, the owner adds
  a privacy notice that says why Govbase keeps the address, and for how
  long.

## 7. Deploy

### 7.1 Cost report script

`bun run cost:report -- --month 2026-11 --workers-bill 5.00 --d1-bill 0 --r2-bill 0 --search-bill 0 --fixed equal`

The script reads `mcp_usage_monthly` and prints one row for each
caller:

```
caller cost = (caller calls    / total calls)    x Workers bill
            + (caller rows     / total rows)     x D1 bill
            + (caller objects  / total objects)  x R2 bill
            + (caller searches / total searches) x search bill
```

The search bill is the Vectorize bill and the Workers AI bill of the
month. `--fixed` sets how to share fixed costs such as the $5 plan
fee: `equal` (the same for each caller) or `usage` (by share of
calls). This rule is not decided, so build both.

The scripts reach D1 through the Cloudflare API. The pipeline uses the
same API, which allows 1,200 calls in five minutes for the whole
account. Past the limit, every call is refused for five minutes, the
pipeline's calls too. So a script sends few calls.

### 7.2 Deploy steps and README

The README gets the deploy steps. The owner runs each command:

1. Make the Vectorize index and its two metadata indexes (5.2).
2. Apply the migrations of the `mcp_` tables.
3. Put in the secrets: `LINK_SIGNING_SECRET` and `IP_HASH_SALT`.
4. Deploy with `wrangler deploy`.

The README also explains how to create a key, how to change the
limits and the budgets, how to run the cost report, how to change the
model (5.7), and the known limits: no keyword search and no OAuth yet.

## 8. Measurements

Phase 1. Do this when the pipeline has filled the live database. Run
at a time when no pipeline run is live: check the newest rows of
`runs` first.

1. Count, and report: papers, meetings, institutions, and the rows of
   `links`. Report the 50th, 99th and largest size of a document file,
   in bytes and in words, and the largest scan file.
2. Count the passages that the rule of 5.3 makes from all the papers,
   and the tokens of their embedded text. Report the cost of 5.8 again
   with these numbers.
3. Measure the time and the `rows_read` of the queries of the four
   read tools, on the live database:
   - the first page of `list_institutions`;
   - `list_meetings_by_institution` for the institution with the most
     meetings;
   - `list_papers_by_meeting` for the meeting with the most papers;
   - `get_paper` for a short paper, a paper of about 50 pages, and the
     largest paper: its first page and a middle page. Report the R2
     reads and bytes of each call too.
4. Pass marks:
   - Each call finishes in less than 2 seconds.
   - A `get_paper` call reads less than 64 KB from R2, apart from a
     line that is longer than that.
5. If a pass mark fails, or the cost of step 2 is more than double the
   estimate of 5.8, **stop and tell me.** Do not change the design
   yourself.

After phase 2, measure `search_papers` in the same way: the time, the
`rows_read`, and the R2 reads and bytes of one call with no filter, one
with an institution, and one with a date range. The same pass marks.

## 9. Config

New values in `wrangler.jsonc` under `vars`, and new secrets put in
with `wrangler secret put`:

| Name | Default | Secret |
|---|---|---|
| `EMBED_MODEL` | `@cf/google/embeddinggemma-2` | no |
| `EMBED_DIMENSIONS` | `256` | no |
| `SEARCH_EXTRACT_WORDS` | `60` | no |
| `AUTH_MODE` | `optional` | no |
| `MONTHLY_ROWS_READ_BUDGET` | `15000000000` | no |
| `CALLER_MONTHLY_ROWS_BUDGET` | `1500000000` | no |
| `MONTHLY_SEARCH_BUDGET` | `1000000` | no |
| `CALLER_MONTHLY_SEARCH_BUDGET` | `100000` | no |
| `LINK_TTL_SECONDS` | `900` | no |
| `PUBLIC_BASE_URL` | (the deployed URL) | no |
| `TOOL_REQUEST_DAILY_CAP_ANON` | `5` | no |
| `TOOL_REQUEST_DAILY_CAP_KEY` | `20` | no |
| `LINK_SIGNING_SECRET` | none | yes |
| `IP_HASH_SALT` | none | yes |

`TOOL_REQUEST_DAILY_CAP` goes when the two caps of 6.11 come in.

The new bindings are `AI`, `VECTORS` (5.6) and the rate limits (6.8).
The pipeline config gets the `embed` values of 5.5.

## 10. New files

```
apps/mcp/
  src/
    tools/searchPapers.ts   search_papers (5.6)
    lib/search.ts           the search helper: embed a question, query the index
    lib/caller.ts           resolveCaller, API key check, IP hash
    lib/links.ts            sign and check download links
    lib/budget.ts           budget guard and mcp_usage_monthly updates
    documents.ts            the /documents/ route
  scripts/                  key:create, key:revoke, cost:report
  migrations/               D1 SQL migrations for the mcp_ tables
```

The `embed` step follows the layout of the other pipeline steps.

## 11. Tests

Each app's `make check` must pass. Write tests for at least these.

**The `embed` step (pipeline):**

- A paper with no row is due. A paper whose hash, current scan or
  model changed is due. A paper with no change is not embedded again.
- Passages: the target size; a passage starts at a near heading; a
  line longer than a passage is cut at a space and keeps its offset; a
  passage inside a long table keeps the offset of the header row; each
  offset is the start of a line of the document file, also when the
  paper has scan words.
- The embedded text has the title line and the heading, and no image
  links.
- Each vector ID has at most 64 bytes. A paper with fewer passages
  than before loses the vector records with the higher numbers.
- A paper that is no longer a paper loses its vector records and its
  row.
- A model change makes every paper due.

**`search_papers`:**

- A normal call; the institution filter; the date filters; a meeting
  with no date is left out by a date filter.
- Only the best vector record of each paper is kept, and the results
  come in the order of `score`.
- A paper whose hash changed is dropped. A paper that is no longer a
  paper is dropped.
- The extract has the scan words when the scan is current, and not
  when the scan is of an older SDK version.
- The cursor of a result opens `get_paper` at the place of the
  passage.
- An unknown institution, and bad input, give clear errors.
- The output passes its `outputSchema`.
- The `search` helper has no method that writes to the index, and no
  code in `src/` writes to the index.

**Callers and limits:**

- The three auth modes. A revoked key gives 401.
- A blocked call by the rate limit and by each budget returns the
  correct message, and is recorded with its status.
- `/documents/`: a good link, a bad signature, an expired link, a
  paper with a current scan.
- `request_tool` on D1: the tests of the KV store still pass; two
  calls at the same moment save one request; each daily cap and the
  monthly cap.
- Only `lib/budget.ts` and `lib/toolRequests.ts` hold a write
  statement.
- No column of an `mcp_` table has a plural name, by the rule "Column
  names" of the workspace `AGENTS.md`.

## 12. Done means

- `make check` passes in `apps/mcp` and in `apps/pipeline`.
- The owner's `wrangler deploy` works, and an MCP client can list and
  call the six tools at `/mcp`.
- The README of each app describes what was built.
- You gave me the numbers of section 8, and I accepted them.

## 13. Do not do these things

- Do not add tools that are not in this file.
- Do not write to a pipeline table or a pipeline file from the server.
  Do not add an index or a column to a pipeline table for the server.
- Do not write to the Vectorize index from the server.
- Do not copy paper text into D1, into new R2 files or into the
  vector index.
- Do not add a model that writes text. The embedding model of section
  5 is the only model.
- Do not add sessions or other state between requests.
- Do not give out direct R2 links.
- Do not send a request to a council's site, or to any address of a
  source in the D1 `sources` table or its `source_sites` table.
- Do not add a paid service other than those of section 3, or a
  service outside Cloudflare.
- Do not change a decision in this file without asking me. If a
  decision cannot work, stop and explain why.

## 14. Decisions agreed with the owner

1. Keep the pipeline IDs. A paper ID is 64 lower-case hex characters.
   A meeting ID is `events.id`. An institution ID is `sources.id`, a
   UUIDv7.
2. The tools read the pipeline's tables and files directly. The server
   has no Cron Trigger, no queue and no parser SDK.
3. A cursor of `get_paper` is not signed. The server checks the hash
   of the text and that the offset is the start of a line.
4. The server's share of the plan: 15 billion rows read a month for
   the tools, and 2 GB of tables.
5. The pipeline's `AGENTS.md` names the MCP server as a reader of its
   tables, so a change of their shape is made with the server in mind.
   This now covers the `embeddings` table and the vector records.
6. `request_tool` is the one tool that writes. It writes only to the
   server's own store. A request never adds a tool by itself.
7. A tool that reads a paper takes the `meeting_id` with the
   `paper_id`, and reads the one link of the paper in that meeting by
   the key of `links`. The pipeline gets no index on
   `links (document_id)`.
8. Search is meaning search, with Vectorize and a pipeline step
   `embed`. Not Cloudflare AI Search. Agreed on 13 December 2026.
9. The first model is `embeddinggemma-2` at 256 dimensions, the
   cheapest choice for the first version. A larger size or model comes
   later, with one full run. Agreed on 13 December 2026.
10. All papers are embedded. The `embed` step runs after every run,
    and embeds a paper again only when its text changed. Agreed on 13
    December 2026.

## 15. Open questions

1. Keyword search (5.9). The owner wants to talk about it first.
2. The order of the phases (section 2). This draft puts search before
   callers and limits, so the first public version has search.
3. A paper of two meetings is found only through its first meeting
   (5.4). Is that enough?
4. The passage size of 300 words, and the title line in the embedded
   text (5.3). These are my choices. Phase 1 can test them on a sample.
5. Which D1 database and which index the deployed server reads. Today
   the server reads `govbase`, the database that the pipeline's dev
   config writes.

## 16. Not checked for this draft

- The request of Workers AI for `embeddinggemma-2`: the name of the
  input field, the most texts in one request, how to ask for 256
  dimensions, and whether the model wants a prefix on the text. Google
  gives this model a prefix for a question, `task: search result |
  query: `, and another for a passage, `title: <title> | text: `.
- The Vectorize calls of the Cloudflare API from outside Cloudflare:
  the upsert format, which may be NDJSON, and the delete-by-IDs call.
- Whether the `AI` and `VECTORS` bindings work as remote bindings in
  `bun run dev`.
- Whether 50 nearest vector records are enough when one paper has many
  passages near the question.
- How D1 counts the rows read of a keyword (FTS5) index (5.9).
- The live counts of papers, meetings and passages. Phase 1 measures
  them.
- The Workers limits on CPU time and memory for one call.
- Whether MCP clients ask the user before each call of a tool that is
  not read-only.
