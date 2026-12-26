# Govbase MCP server: the next changes

Draft 6, 26 December 2026.

This file says what to build next in the Govbase MCP server,
`apps/mcp`, and the pipeline work that it needs. It holds the design
of the parts that are built, and the work that is not built yet. The
README of `apps/mcp` is the record of what is built and how it works.
Read it first.

The decisions of the owner about the server are in
`docs/mcp-decisions.md`. When the owner decides something, write it
there on the same day, and change this file to match.

When you report to me, use short sentences and plain words.

Words used in this file:

- **MCP**: Model Context Protocol. A standard way for an AI agent to
  call tools on a server.
- **Worker**: a small program that runs on Cloudflare.
- **D1**: the Cloudflare database. It is SQLite. The papers are in
  the D1 database named `govbase`. The tool requests are in a D1
  database of their own, named `govbase-tool-requests`. The usage of
  each month is in a third D1 database, named `govbase-mcp-usage`.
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
  embedding, and the metadata. The metadata is a few facts about the
  passage, and its text.
- **Vectorize**: the Cloudflare vector database. It finds the vector
  records nearest to the embedding of a question.
- **Workers AI**: the Cloudflare service that runs AI models. Here it
  runs the embedding model.
- **Meaning search**: a search that finds passages with a meaning near
  the question, also when they use other words.
- **Keyword search**: a search that finds the exact words of the
  question.
- **Site**: the Govbase app in `apps/site`. It holds the accounts, the
  sign in of a person, the plans and the page `/allow/`.
- **Account**: one person who joined Govbase on the site.
- **Plan**: what an account may read. `full` is every paper. `free` is
  only the papers of meetings in 2023. `none` means that the person
  did not finish joining.
- **OAuth**: a standard way for an app to ask a person for access to
  their account in another app. The app never sees a password.
- **Token**: a long random text. A program sends it to prove what it
  may do.
- **Access token**: the token that an AI tool sends with each MCP
  request. It lives for 1 hour.
- **Authorization server**: the program that asks the person, and
  then gives the tokens. For Govbase it is the site.
- **Resource server**: the program that holds the data, and checks
  the token of each request. For Govbase it is the MCP server.
- **Check key**: a secret that the MCP server sends to the site, to
  prove that the question comes from the MCP server.

---

## 1. What the server does today

- A Cloudflare Worker. The test server, `govbase-mcp-dev`, is
  deployed at `https://mcp-dev.govbase.co.uk`. The live server,
  `govbase-mcp`, is not deployed (6.13). On the local computer, the
  owner runs the server with `bun run dev`, against the live `govbase`
  database and bucket.
- Four read tools: `list_institutions`,
  `list_meetings_by_institution`, `list_papers_by_meeting` and
  `get_paper`. An agent finds a paper through the lists: institution,
  then meeting, then paper. It reads the paper one page of about 500
  words at a time, with a cursor.
- `list_institutions` gives `total_count` on every page: how many
  institutions match, on all pages together. Its optional input
  `name_contains` gives only the institutions whose name holds each
  word of the text. A part of a word is enough, and upper and lower
  case are the same. Each word is also looked for in the slug of the
  institution, which holds the official name. So "Leeds City Council"
  finds the institution with the short name "Leeds". Each call reads
  the whole list in one statement, and the words are matched in
  TypeScript. So the text never reaches SQL, and no text makes a call
  read more rows.
- `request_tool`: an agent asks the Govbase team for a new tool. The
  requests are saved in the D1 database `govbase-tool-requests`
  (6.11).
- One usage event for each tool call. A deployed server sends it to
  Workers Analytics Engine. A local server sends it to Grafana Cloud
  Logs. Each event has the account ID and the plan of its caller.
- The sign in of AI tools (6.1 to 6.4) is built, on the branch `dev`
  of `apps/mcp`. Each caller is an account, and a free account gets
  only the papers of meetings in 2023.
- The limits (6.7 to 6.10) are built, on the branch `dev` of
  `apps/mcp`: the calls of an account in a minute, and the budget of
  database rows read in a month. The usage of each month is saved in
  the D1 database `govbase-mcp-usage`.

## 2. The order of work

There are four phases. Stop at the end of each phase and report to me.
Do not start the next phase until I say so.

1. **Measure** (section 8). It needs the pipeline's data on the live
   database.
2. **Search** (section 5): the pipeline step `embed`, the Vectorize
   index, the tool `search_papers`, and the tool `list_meetings`
   (5.10). This is item 4.3 of `docs/site-production-todo.md`. The
   order of work is in 5.14: a test by the owner first, then
   `apps/parser-sdk`, then `apps/pipeline`, then `apps/mcp`. Keyword
   search (5.9) is not a part of it.
3. **The download route and the limits that are left** (6.6 and 6.8):
   the `/documents/` route with its limit, the limit of `request_tool`
   in a minute, and the limit on the size of a request body.
4. **Deploy** (section 7): the cost report, the deploy steps and the
   README.

The server is not public until phase 4 is done.

The limits of item 4.5 of `docs/site-production-todo.md` were a part
of phase 3. They are built: the calls of an account in a minute (6.8),
the budget of a month (6.9) and the monthly usage table (6.10).

The sign in of AI tools (6.1 to 6.4 and 6.13 to 6.16) is a piece of
work of its own. It is not one of the four phases. The owner agreed to
its design on 26 December 2026. Its order of work is in 6.15.

## 3. Hard limits

- The server gives AI agents read-only access to public council
  meeting papers. `request_tool` is the one tool that writes, and only
  to the database `govbase-tool-requests`.
- **Budget.** The Workers Paid plan ($5 a month), plus Vectorize and
  Workers AI for search (5.8). No other paid service. No service
  outside Cloudflare. No Cloudflare AI Search.
- **The limits of Cloudflare are the source of truth.** A design
  starts from the real limits and prices of Cloudflare (5.16), not
  from a limit that this file set by its own opinion. The spend limit
  of Workers can go up when a design needs it.
- **The plan is shared.** The pipeline uses the same D1 database, the
  same R2 bucket and the same plan.
- **Storage.** The server stores no file in R2. The server's own
  tables in D1 stay below 2 GB. The whole `govbase` database stays
  below the 10 GB limit of one D1 database.
- **The server never changes pipeline data.** It writes only its own
  tables (6.5). It never writes to the Vectorize index. Only the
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
3. **Stateless.** Keep no memory between requests. No sessions. The
   one exception is the usage numbers of an account, which
   `src/lib/budget.ts` keeps for 60 seconds (6.9).
4. Use MCP specification version `2026-07-28`.
5. **Read the pipeline's data in place.** Do not copy paper text into
   D1 or into new R2 files. The vector index is the one copy: the
   pipeline saves the text of each passage in its vector record
   (5.4). Only the pipeline writes it. The server reads the snippet
   of a search result from the vector record.
6. **An index on a pipeline table is the pipeline's work.** The server
   never changes the tables of the pipeline. When a tool needs an
   index, the owner agrees to it, and the pipeline adds it to its own
   schema list. `events_by_date` is the one index of this kind
   (5.10).
7. **Every tool that gives a list** has the optional inputs `limit`
   (1 to 50, default 20), `cursor` and `sort`, and its answer has
   `next_cursor`. No tool uses an offset. The values of `sort` depend
   on the tool.

## 5. Search

Section 5 is item 4.3 of `docs/site-production-todo.md`, search by
topic. The owner agreed to this design on 26 December 2026. It is not
built.

- Meaning search, with the pipeline step `embed`, one Vectorize index
  and the tool `search_papers` (5.1 to 5.6).
- One tool that lists meetings, `list_meetings` (5.10). It uses no
  vectors. It takes the place of `list_meetings_by_institution`.
- Keyword search waits (5.9).

The other parts: change the model later (5.7), the cost (5.8), what
meaning search does not do (5.11), the budget rule (5.12), the texts
to approve (5.13), the order of work (5.14), what only a real deploy
can prove (5.15), the facts from Cloudflare's pages (5.16), and what
is not verified (5.17).

**One thing is not decided: the size of the model.** The size is the
number of dimensions of each embedding: 256 or 768. Step 0 of the
order of work (5.14) decides it with a test. Until then, this file
writes `<size>` where the number goes. Do not make the index, and do
not write a size into a config file, before the owner gives the
number.

### 5.1 How it works

1. In each daily run of the pipeline, the step `embed` finds each
   paper that is new or changed. It cuts the paper text into passages,
   gets an embedding of each passage from Workers AI, and saves the
   vector records in Vectorize. Each vector record holds the text of
   its passage.
2. An agent calls `search_papers` with a question in plain words. The
   Worker gets the embedding of the question from Workers AI, with the
   same model and size, and asks Vectorize for the 100 nearest vector
   records.
3. The Worker keeps the best passage of each paper, reads the passages
   of one page from Vectorize, checks each paper against D1, and
   returns the results. Each result has a `get_paper` cursor that
   opens the paper at the place of the passage.

A search reads no file from R2.

### 5.2 The model and the index

- The model is `@cf/google/embeddinggemma-2` of Workers AI. It gives
  768 dimensions. It can also give 128, 256 or 512. Cloudflare says
  that the short sizes have "a small quality cost" (5.16).
- **The size is 256 or 768. Step 0 decides (5.14).** If the search
  test finds the same papers at 256 as at 768, the size is 256. If
  not, the size is 768.
- The pipeline and the Worker use the same model and the same size.
  Both are config values: in the pipeline config, and in
  `wrangler.jsonc` (section 9).
- There is one Vectorize index for each model and size. Its name
  holds both: `govbase-papers-gemma2-<size>`. Metric: cosine. Cosine
  is a way to measure how near two embeddings are.
- There is one index for both servers. The test server and the live
  server read the same index, because both read the same live
  database (6.13).
- The index has four metadata indexes. A metadata index lets a query
  filter on one field of the metadata. Each one must exist before the
  first vector record is saved, or Vectorize does not filter on it.
  Vectorize allows 10 for one index.

| Field | Type | Use |
|---|---|---|
| `source_id` | string | The filter `institution_ids`, with the operator `$in`. An institution ID is 36 bytes. Vectorize indexes the first 64 bytes of a value. |
| `event_day` | number | The date filter. The date of the meeting as a number, for example `20261201`. A range with `$gte` and `$lte`. |
| `event_year` | number | The free plan: `event_year` equals 2023. An equal test is safer than a range (5.17). |
| `shard` | number | A number from 0 to 63. It splits one search into parts that do not overlap, for deep paging (5.6). It is in the index from the first run, because a field cannot be added later without a full run. |

- The owner makes the index and its four metadata indexes (5.14).
  Agents never run `wrangler deploy`, `wrangler dev` without
  `--local`, or a command with `--remote`.

### 5.3 Passages

The `embed` step cuts the paper text of each paper into passages.

- **The cutter is in the parser SDK.** `readPassages(markdown,
  { passageWords, passageLeastWords })` exists. It gives each passage
  with its `offset`, `tableHead`, `heading` and `text`. The SDK holds
  no size: the pipeline gives both numbers as arguments.
- **The gap for scanned papers.** `readPassages` reads the document
  file only. The document file of a scanned paper is a list of image
  lines with no words. So the SDK gets one new function (step S1 of
  5.14):
  - It takes the document file, the scan words, and the two sizes.
  - It puts the scan words of each page under the image line of that
    page. Then it cuts the passages.
  - It gives the same four values as `readPassages`.
  - Each `offset` is the start of a line of the document file. A
    passage inside the scan words of a page has the offset of the
    image line of that page.
  - The coder of S1 gives the function its name, by the rules of the
    SDK.
- **The sizes.** `embed.passageWords` is 300 and
  `embed.passageLeastWords` is 150. They are the start values. Step 0
  tests 200, 300 and 500 words (5.14). No limit of Cloudflare sets
  the size: the model takes 8,192 tokens. Smaller passages cost more:
  200 words make about 1.5 times the vector records.
- `offset` is a place in the document file, not in the paper text.
  `tableHead` is the offset of the header row of a table, when the
  passage starts inside a long table. A `get_paper` cursor uses the
  same two values.

**The embedded text.** The model's page gives one form for a document
and one for a question. Use them:

- A passage: `title: <institution name> · <paper title> · <heading> | text: <passage>`
- A question: `task: search result | query: <question>`

The paper title is the title of the link in the newest meeting of the
paper (5.4). The passage has its scan words.

### 5.4 The vector record

| Part | Value |
|---|---|
| `id` | The paper ID as base64url, which is 43 characters. Then a dot. Then the number of the passage, from 0. At most 50 bytes. The limit of Vectorize is 64 bytes. |
| `values` | The embedding: `<size>` numbers. |
| `metadata.source_id` | The `events.source_id` of the newest meeting. |
| `metadata.event_day` | The date of the newest meeting as a number, for example `20261201`. Left out when the meeting has no date. |
| `metadata.event_year` | The year of that date, for example `2026`. Left out when the meeting has no date. |
| `metadata.shard` | The first byte of the paper ID, modulo 64. So it is 0 to 63, and all passages of one paper have the same value. |
| `metadata.meeting_id` | The ID of the newest meeting of the paper. |
| `metadata.offset` | The offset of the first line of the passage in the document file. |
| `metadata.table_head` | The offset of the header row of the table, when the passage starts inside a long table. Left out otherwise. |
| `metadata.hash` | The `documents.hash` of the paper when the passage was made. |
| `metadata.heading` | The heading of the section of the passage. |
| `metadata.text` | The text of the passage, with the scan words. It is cut to 6,000 bytes, never inside a character. The limit of Vectorize is 10 KiB of metadata for each vector record. |

**The ID gives the paper.** The server reads the paper ID back from
the vector ID. So a query that returns 100 IDs with no metadata is
enough to group the passages by paper.

**The passage text is in the index.** Vectorize does not charge for
metadata. So a search needs no file read, and the agent gets the full
passage in one call.

**The newest meeting.** A paper of two meetings is found through its
newest meeting only. The result names that meeting, and `get_paper` is
called with it.

- The newest meeting is the one with the latest `event_date` of the
  meetings that link the paper.
- A meeting with a date comes before a meeting with no date.
- When two meetings have the same date, the higher meeting ID wins.
- This is the rule of `readListedPapers` in the pipeline,
  `src/domain/readListedPapers/readListedPapers.ts`. The `embed` step
  uses that function. It does not write the rule a second time.
- When a paper gets a newer meeting, the paper is due again (5.5).
- The cost of this rule: a paper of a meeting in 2023 and a meeting
  in 2024 is not found by a free account.

### 5.5 The pipeline step `embed`

This is pipeline work. Read `apps/pipeline/AGENTS.md` first. The
pipeline README gets a section **Embed** when the step is built.

**Where the pipeline runs.** The pipeline runs on two VPS servers. A
VPS is a rented server. A timer on the leader server starts
`tools/vps/runChain.sh` each day at 06:00 UK time. The chain today is
`list`, `read`, `parse`, `ocr`.

**Where `embed` runs.** The owner agreed that `embed` joins the daily
chain, after `ocr`: `list`, `read`, `parse`, `ocr`, `embed`.

- `STEPS` in `runChain.sh` gets `embed`. The structure test
  `tools/structure/vpsChainLeavesOutGatedSteps.test.mjs` allows it.
- `embed` runs as one task. It has no shares.
- `tools/vps/runStep.sh embed` runs the step alone on the VPS.
  `dev:step:embed` runs it on the Mac.
- `embed` calls the model of Cloudflare Workers AI directly. It does
  not go through OpenRouter, and it has no `dev:step:local` command.
  The rule of `apps/pipeline/AGENTS.md` about a step that uses a
  model is for models that write text. The coder of step P6 adds one
  sentence there for this case. The same coder changes the lines of
  that file that name the four steps of `STEPS`, that say that the
  servers hold no key of a model, and that list the tables that the
  MCP server reads.

**The table `embeddings`.** A new pipeline table, `WITHOUT ROWID`. It
is made with the other tables, in the schema list of
`createListStore`. It has one row for each embedded paper.

| Column | Holds |
|---|---|
| `file_id` | The paper ID. The primary key. |
| `run_id` | The newest run that tried the paper, as in `documents` and `scans`. |
| `ok_run_id` | The newest run that embedded the paper, as in `documents` and `scans`. |
| `hash` | The `documents.hash` that was embedded. |
| `scan_run_id` | The `scans.ok_run_id` of the scan that was embedded, or an empty text when the scan was not current. |
| `event_id` | The newest meeting of the paper, as in the metadata. |
| `event_date` | The date of that meeting, as it was sent to the index. |
| `model` | The model, the size and the passage size, in the form `@cf/google/embeddinggemma-2:<size>:<passage words>`. |
| `passage_count` | The number of vector records of the paper. |

`run_id` and `ok_run_id` give `embed` the same retry rule as `parse`
and `ocr`, with the same count of tries.

**Which papers are due.** A paper is due when:

- it has no row; or
- its `documents.hash` differs from the row; or
- its current scan differs from the row; or
- its newest meeting differs: the ID of the meeting or its date.
  The `list` step never changes the institution of a saved meeting,
  so the row holds no copy of it; or
- the `model` of the config differs from the row.

Every passage of a due paper is embedded again. That costs less than
a cent for a thousand papers. A paper with no change is never
embedded again.

**The work for one paper.**

1. Read the text through `ParseStoreReader.readDocumentText`. Read
   the scan words through a new `readScanText` on `OcrStoreReader`.
2. Cut the passages (5.3).
3. Ask Workers AI for the embeddings, 50 passages in one request.
4. Upsert the vector records to Vectorize, 1,000 records in one call.
   An upsert saves a record, and writes over a record with the same
   ID. The body is NDJSON: one JSON object on each line.
5. Delete the vector records with a number above the new passage
   count.
6. Save the row in `embeddings`.

A paper that is no longer a paper, for example after
`store:remove-document-rows`, loses its vector records and its row.

The step works in rounds. The papers of the newest meetings come
first.

**New code in `src/infrastructure/`.**

| Maker | What it does |
|---|---|
| `createEmbeddingClient` | `POST /accounts/{account_id}/ai/run/<model>` with `{ input, dimensions }`. The search test of the parser SDK uses this form already. |
| `createVectorIndex` | The upsert and the delete by IDs. It has no query. |
| `createEmbedStore` | The reader and the writer of `embeddings`. |
| `buildEmbedStep` | The step: the due rule, the work, the removal, the metrics and the report line. |

**How it reaches Cloudflare.** Through the Cloudflare API.

- **The token.** A new secret, `secrets.embed.apiToken`. The token
  that the pipeline has today can only edit D1. The new token needs
  write access to Workers AI and to Vectorize. The exact names of the
  two permissions are not verified (5.17). The secret goes in the
  deploy workflow, in `tools/vps/buildPipelineEnv.mjs` and in the
  wizard `tools/vps/setSecrets.sh`.
- **The API limit.** The Cloudflare API allows 1,200 calls in five
  minutes for each user. Past it, every call is blocked for five
  minutes. The D1 calls of the pipeline share this limit. So
  `embed.mostCallsPerMinute` is 120 in the daily chain. This design
  takes it that a Workers AI call counts in this limit. That is not
  verified (5.17).

**Config.** A new part `embed` in the pipeline config:

| Value | Start value |
|---|---|
| `embed.model` | `@cf/google/embeddinggemma-2` |
| `embed.dimensions` | `<size>`, after step 0 |
| `embed.indexName` | `govbase-papers-gemma2-<size>`, after step 0 |
| `embed.passageWords` | 300 |
| `embed.passageLeastWords` | 150 |
| `embed.passagesPerRequest` | 50 |
| `embed.recordsPerUpsert` | 1,000 |
| `embed.mostCallsPerMinute` | 120 |
| `secrets.embed.apiToken` | a secret |

**The first full run.** The owner starts it by hand, alone, outside
the 06:00 chain (5.14). These numbers are estimates for 3 million
passages:

- 3 million passages ÷ 50 = 60,000 model calls.
- About 3,000 upsert calls.
- About 3,000 D1 calls.
- In all about 66,000 calls. At 120 calls a minute that is about 9
  hours. At 200 calls a minute, when nothing else runs, it is about
  5.5 hours.
- The range is about 6 to 14 hours, one time. The cost is about $2
  (5.8).

**A failed run goes on where it stopped.**

- The row of a paper is saved only after its upsert.
- The IDs are fixed (5.4). So a second upsert writes over the first.
- The next run takes only the papers with no good row.

**The nightly run.** A few hundred papers: about 200 calls and about
2 minutes. The model cost is about $0, inside the 10,000 free neurons
of a day. A neuron is the unit that Workers AI charges by.

**Log lines and metrics.** Follow the pipeline's rules for a step:
one report line with the papers due, embedded, failed and removed, the
passages and the tokens, and a metric for each of these counts.

### 5.6 The tool `search_papers`

**Why it has these inputs and outputs.** A real request in
`govbase-tool-requests` asked for them. An agent looked for council
procurement papers. It made 23 calls and covered 8 of 357
institutions. It asked for a search across institutions, a sort by
date, a filter by a list of institutions, and `source_url` in each
result.

**The description** waits for the owner's yes (5.13).

**Input**

| Input | Rule |
|---|---|
| `query` | 3 to 500 characters, in plain words. |
| `institution_ids?` | A list of 1 to 50 institution IDs. Only the papers of these institutions are searched. The filter of Vectorize must be under 2,048 bytes, and one ID is 36 characters. So 50 is a real limit. |
| `date_from?`, `date_to?` | As in the other tools. |
| `sort?` | `relevance` or `newest`. The default is `relevance`: the best match comes first. The two words wait for the owner's yes (5.13). |
| `limit?` | 1 to 50. The default is 20. This is the rule of every tool that gives a list. |
| `cursor?` | The `next_cursor` of the page before. |

**Output**

`{ results: [{ paper_id, meeting_id, institution_id, institution_name,
meeting_date, meeting_title, paper_title, score, snippet, match_count,
cursor, source_url }], next_cursor, searched_passage_count }`

- `snippet` is the heading of the passage and the first
  `SEARCH_SNIPPET_WORDS` (100) words of the passage. Meaning search
  has no "matched word": the passage is the match.
- `match_count` is how many passages of this paper were among the
  passages that the search looked at.
- `searched_passage_count` is how many passages the search looked at.
  It tells the agent how deep the search went.
- `score` is the score of Vectorize, rounded to three places.
- `cursor` is a `get_paper` cursor. It opens the paper at the place
  of the passage.
- `source_url` is the `links.url` of the paper in its newest meeting:
  the address of the original paper on the site of the institution.
  The server returns it as text and never fetches it (section 3).
- `meeting_date` is an empty text for a meeting with no date.
- There is one result for each paper.

**How it works**

1. Get the embedding of `query` from Workers AI, through the `AI`
   binding, with the model and the size of the index.
2. Query Vectorize: `topK` 100 and `returnMetadata: "none"`. `topK`
   is the number of results that the query asks for. The filter has:
   - `source_id` with `$in`, when `institution_ids` is given;
   - a range on `event_day`, when a date is given;
   - `event_year` equal to 2023, for a free caller.
3. Read the paper ID from each vector ID. Keep the best passage of
   each paper, and count the others.
4. For `relevance`: order the papers by `score`, best first.
   For `newest`: read the meeting date of each of these papers from
   D1, through `embeddings.event_id` and then `open_events`. Order
   the papers by that date, newest first. A meeting with no date
   comes last. Papers with the same date are in the order of `score`.
5. Take the page.
6. Call `getByIds` for the passages of the page, at most 50. This
   gives the text, the heading, the offset, the hash and the meeting
   of each passage.
7. Run one D1 statement for the page. The IDs go in as one JSON value,
   read with `json_each`, because D1 allows 100 bound values in one
   statement and 50 pairs would be exactly 100. The statement reads:
   - `documents`, for the hash check;
   - `links`, for the title and the address, by the key of `links`
     with the `meeting_id` of the vector record;
   - `open_events`, for the title and the date of the meeting. This
     is also the check of the free plan a second time;
   - `sources`, for the name of the institution.
8. Drop a paper that is no longer a paper, a paper whose
   `documents.hash` is not the `hash` of its vector record, and a
   paper whose meeting is not in `open_events`.
9. Build the snippet, and the `get_paper` cursor from the paper ID,
   the hash, the offset and the table head. `get_paper` checks it as
   it checks every cursor.

**The next page**

- `next_cursor` holds a hash of the inputs, and the number of papers
  already shown. The server runs the query again and skips those
  papers. It keeps no state.
- A cursor works only with the same inputs. With other inputs it is
  refused.
- At the end, `next_cursor` is `null`.
- Step M3 of 5.14 builds the pages inside the best 100 passages.
- **Deep paging** goes past 100 passages. It is step M6 of 5.14, and
  it is for `relevance` only:
  - When the query came back full, with 100 passages, the server
    splits it into 2, then 4, then 8, up to 64 queries. Each query
    has one more filter: a range of `shard`.
  - The parts do not overlap, and Vectorize applies the filter before
    `topK`. So the answers, put together, are exact above a known
    score: the highest "100th score" of the parts that came back
    full.
  - The server gives only the results above that score. This reaches
    about 6,400 passages.
  - The owner has not decided if deep paging is built now or later
    (section 15). The `shard` field is in the index in both cases.
- `newest` stays inside the best 100 passages. A sort by date over a
  deeper list would put weak matches first.
- The results can move a little between two pages, when a pipeline
  run changes the index between the two calls. A page can repeat a
  paper or miss one. The description of `next_cursor` must not
  promise more.

**`sort: newest`**

- With a date range: the 100 best passages of those days, grouped by
  paper, newest first. With `limit` and the cursor, an agent can read
  all of them.
- With no date range: the 100 best passages of all dates, newest
  first. The description says this in plain words, and it tells the
  agent to give dates when it wants recent papers.
- The server adds no hidden date range.
- It is not a list of all papers by date. A newer paper that matches
  less well is not in the results.

**The free plan**

- The filter `event_year` equal to 2023 is inside the vector query.
  So a free account gets a full page of papers of 2023. It does not
  get a page that was cut down after the search.
- The D1 statement reads `open_events`, never `events`. So a wrong
  vector record cannot open a paper outside 2023.
- A free caller whose `date_from` or `date_to` leaves no day of 2023
  gets the plan text (6.4), by `assertDatesAreOpen`.
- The tool is in the list of the guard test
  `test/paperAccess.test.ts`.

**Other rules**

- A date filter leaves out a paper of a meeting with no date.
- An unknown ID in `institution_ids` gives the error that an unknown
  `institution_id` gives in the list of meetings today.
- A paper that changed is dropped from the results until the next
  `embed` run. So a page can have fewer results than `limit`.
- The tool follows the rules of the other tools: a zod `inputSchema`
  and `outputSchema`, `structuredContent` with the same data as JSON
  text, `annotations: { readOnlyHint: true }`, and one usage event.
- The tool reaches Workers AI and Vectorize only through a `search`
  helper, `src/lib/search.ts`, that `toolContext.ts` gives. The
  helper can make an embedding, query the index and get records by
  their IDs. It has no method that writes.
- `test/readOnly.test.ts` checks that no other file names `AI` or
  `VECTORS`.
- When `getByIds` takes fewer than 50 IDs in one call, the helper
  asks in groups (5.17).

**Other changes for search**

- Register `search_papers` first, before `list_institutions`.
- The server instructions change (5.13).
- `request_tool` accepts `search_papers` and `list_meetings` as tools
  in `tools_tried.tools`.
- New bindings in both parts of `wrangler.jsonc`: `AI` for Workers
  AI, and `VECTORS` for the Vectorize index. Then run
  `bun run types`. Both bindings are remote in `bun run dev`.
  `wrangler dev --local` and the tests have no Workers AI and no
  Vectorize, so the tests give the `search` helper a fake.

### 5.7 Change the model later

The owner can move to another size or another model, with no gap in
the service. It costs about $2 and one full run.

1. Make a new index for the new model and size, with its four
   metadata indexes (5.2).
2. Change `embed.model`, `embed.dimensions` and `embed.indexName` in
   the pipeline config. Every paper is then due, and the next run
   embeds all of them into the new index. The server still uses the
   old index during this run.
3. Change the `VECTORS` binding, `EMBED_MODEL`, `EMBED_DIMENSIONS` and
   `VECTOR_QUERY_ROW_COUNT` of the Worker, and deploy it.
4. Delete the old index.

### 5.8 Cost

**Every monthly number here depends on a count that is not measured:
the number of passages.** The estimate is 2.4 to 3.6 million
passages, and 1.0 to 1.2 billion tokens for about 720 million words.
The token estimate uses 1.35 tokens for each word, plus a title line.
Step 0 measures both counts (5.14). The prices are from Cloudflare's
pages (5.16).

**The formulas.** P is the number of passages. T is the number of
tokens of all the embedded text. Q is the number of vector queries of
a month. D is the size.

- One time, the model:
  `T × the price of the model for a million tokens`.
- Each month, Vectorize:
  `((Q + P) × D × $0.01 ÷ 1,000,000) + (P × D × $0.05 ÷ 100,000,000)`.
  Workers Paid includes 50 million queried dimensions and 10 million
  stored dimensions each month.

| Size | One time | Each month, P = 2.4 million | Each month, P = 3.6 million |
|---|---|---|---|
| 256 | $1.70 to $2.00 | $5.95 | $9.17 |
| 768 | $1.70 to $2.00 | $18.85 | $28.53 |

- So the size 256 saves about $13 to $19 a month.
- 100,000 searches a month add about $0.77 at the size 768.
- The nightly run is inside the 10,000 free neurons of a day. With
  this model that is about 65 million tokens a day.
- The monthly cost grows with the number of stored passages.

**The cost of one search, at the size 768**

| Part | Cost |
|---|---|
| The embedding of the question | under $0.0000001 |
| One vector query (768 × $0.01 ÷ 1,000,000) | $0.0000077 |
| D1 rows, 200 to 400 | about $0.0000004 above the included rows |
| The Worker request | $0.0000003 |
| A normal search | about $0.00001 |
| A deep page with 64 split queries | about $0.0005 |

At the size 256, a vector query costs one third of that.

**What these costs do not touch**

- Vectorize and Workers AI are not inside the spend limit of Workers.
  That limit counts only Worker requests and CPU time.
- Search adds less than $1 a month to the Workers charges, also at 1
  million searches. So search needs no higher spend limit of Workers.
- Cloudflare has no hard spend limit for Vectorize. The guards are
  the budget rule (5.12) and a spend alert.
- **The spend alert.** The owner sets a budget alert for the
  Cloudflare account, for example at $40. It sends an email only. It
  stops nothing.

**D1.** The share of search:

- The table `embeddings`: about 155,000 rows written one time, which
  is 0.3 percent of the rows written that a month includes, and about
  40 MB.
- The index `events_by_date` (5.10): one row for each meeting.
- The `embed` step reads the rows of five tables once in each
  process, as the other steps do. That is far below 1 percent of the
  rows read that a month includes.
- No paper text goes into D1.

### 5.9 Keyword search: it waits

Keyword search is not a part of item 4.3. The owner decides about it
after meaning search is live, and after there are more rows in
`govbase-tool-requests`.

Meaning search is weak on exact words: a planning reference such as
`23/01234/FUL`, a road, a person, or a rule such as "Regulation 19".
Keyword search finds them, but it misses other words with the same
meaning.

These facts matter to the decision:

- **Vectorize** has no keyword search and no mix of the two (5.16).
- **D1** has FTS5, the full-text search of SQLite. The `embed` step
  makes each passage already. So a keyword index would be one more
  write of the passage text, into a D1 database of its own. One D1
  database holds at most 10 GB.
- **D1 cost.** How D1 counts the rows read of an FTS5 query is on no
  page. It must be measured.
- **The copy rule.** A keyword index in D1 holds the words of the
  papers. Design rule 5 and section 13 forbid a copy of paper text in
  D1 today.

### 5.10 The tool `list_meetings`

This is the one tool that lists meetings. It uses no vectors, no
Workers AI and no Vectorize. It reads only D1.

**It takes the place of `list_meetings_by_institution`.** That tool
is removed in the same step that builds `list_meetings` (M1 of 5.14):
its file, its tests, its name in the server instructions, in the tool
order and in `request_tool`. No old name is kept.

**Why.** The same request as in 5.6 said that no tool lists meetings
by date across all institutions. An agent had to make one call for
each institution.

**The description** waits for the owner's yes (5.13).

**Input.** Every input is optional.

| Input | Rule |
|---|---|
| `institution_ids?` | A list of 1 to 50 institution IDs. Only the meetings of these institutions are listed. With no list, the meetings of all institutions are listed. |
| `date_from?`, `date_to?` | As in the other tools. |
| `sort?` | `newest` or `oldest`. The default is `newest`. |
| `limit?` | 1 to 50. The default is 20. |
| `cursor?` | The `next_cursor` of the page before. |

**Output**

`{ meetings: [{ meeting_id, institution_id, institution_name, date,
title, paper_count }], next_cursor }`

- The order is by the date of the meeting, then by the meeting ID.
  A meeting with no date comes last with `newest`, and first with
  `oldest`. This is the rule of the list of meetings today.
- Only a meeting with one paper or more is in the list.
- The cursor holds the date and the ID of the last meeting of the
  page. The agent sends the same `sort` again with each cursor.
- An unknown ID in `institution_ids` gives the error that an unknown
  `institution_id` gives today.
- The maximum of 50 IDs is the same as in `search_papers`, so one
  list of IDs works in both tools.
- The tool follows the rules of the other tools: a zod `inputSchema`
  and `outputSchema`, `structuredContent` with the same data as JSON
  text, `annotations: { readOnlyHint: true }`, and one usage event.
- It runs in the wrapper, so the limits of 6.7 to 6.9 cover it.

**The SQL.** The same shape as `MEETINGS_SQL` in
`src/tools/listMeetingsByInstitution.ts`, with a join to `sources`
for the name of the institution. The IDs of `institution_ids` go in
as one JSON value, read with `json_each`.

**Two indexes serve the tool.**

| Call | Index |
|---|---|
| With `institution_ids` | `events_by_source (source_id, event_date, id)`. It exists. |
| With no `institution_ids` | `events_by_date (event_date, id)`. It is new. |

- **The new index.** The pipeline adds
  `CREATE INDEX IF NOT EXISTS events_by_date ON events (event_date, id)`
  to its own schema list, in
  `src/infrastructure/createListStore/createListStore.ts`. The next
  `list` run makes it. This is step P1 of 5.14.
- Without this index, a call with no `institution_ids` reads every
  row of `events` and sorts them. With it, a page of 20 reads about
  21 meetings and their links: a few hundred to about 1,500 rows.
  These numbers are from a query plan in an empty SQLite database,
  not from D1 (5.17).
- A test of step M1 checks that the query plan of each of the two
  cases uses its index.
- **The cost of the index.** One row written for each row of
  `events`, one time. The number of meetings is not known. Even 1
  million is 2 percent of the 50 million rows written that a month
  includes. Then one more row for each new or changed meeting. The
  storage is about 100 bytes for each meeting.

**The free plan.** The tool reads `open_events`, never `events`. A
free account gets only the meetings of 2023. It gets the plan text
only when "other meetings" exist (6.4). The tool is in the list of
the guard test `test/paperAccess.test.ts`, and its plan checks are in
`src/lib/planAccess.ts`.

### 5.11 What meaning search does not do

- **It does not find exact words.** A code, a name or a short phrase,
  such as "PPAR", can be missed. The search matches the meaning of a
  text, not its letters. `contract award OR procurement OR tender` is
  read as one text: `OR` and `AND` are not operators.
- **It never gives a complete list.** It returns the best matches. So
  it can never say "these are all the papers of a kind".
- **"Newest first" orders only the 100 best passages.** It is not a
  list of all papers in date order (5.6).
- **It finds a paper of two meetings through its newest meeting
  only** (5.4).

Two other things do this work:

- "All papers of a kind, complete" belongs to alerts, item 4.4 of
  `docs/site-production-todo.md`. No plan is written for them yet.
- Exact words belong to keyword search (5.9), which waits.

**Not a part of this work**

- **A reranker.** A reranker is a second model that puts the top
  results in a better order. It is not built. The real request was
  short of reach across institutions and of a sort by date, not of a
  better order. The caller is an AI agent, and it judges the passages
  itself. The passage text is in the index, so a reranker can be
  added later with no new run.
- **Cloudflare AI Search.** It is not used. It would cost about $750
  to $900 one time, against about $2. It gives at most 50 results.
  It cuts its own parts of a paper, so the `get_paper` cursor would
  be lost.

### 5.12 The budget rule for search

**The calls of a minute.** A search is one call. It counts with the
other tools: 120 for a full account and 30 for a free account (6.8).
`search_papers` has no limit of its own.

**The budget of the month.** There is one budget, the budget of rows
read (6.9). A search counts against it by its real price.

- A vector query reads no D1 row. So the count of rows alone does not
  see it.
- One dimension of a vector query costs $0.01 for a million. One row
  read of D1 costs $0.001 for a million. So one dimension counts as
  10 rows.
- One vector query counts as `VECTOR_QUERY_ROW_COUNT` rows. The value
  is the size × 10: 7,680 at the size 768, and 2,560 at the size 256.
  It is a config value (section 9). The owner fixes it with the size,
  after step 0.
- A deep page with 64 split queries counts as 64 vector queries.
- `getByIds` is not counted. If Cloudflare bills it as a query
  (5.17), stop and tell me.
- The D1 rows that a search reads count as the rows of every tool do.

**What the budget allows.** The budget of a full account is
1,500,000,000 rows. At the size 768 that is at most about 195,000
vector queries a month, or about $1.50. A free account has a tenth:
about 19,500 vector queries, or about $0.15.

**Why.** Without this rule, one full account at 120 calls a minute,
on deep pages only, could cost about $2,500 a month: 5.2 million
calls × $0.0005.

**In the code** (step M5 of 5.14)

- A new column `vector_query_count` in `mcp_usage_monthly` (6.10).
- After each call, the server adds the vector queries of the call to
  the row of the account and to the `*` row.
- The check of each budget uses
  `read_row_count + vector_query_count × VECTOR_QUERY_ROW_COUNT`
  (6.9).
- The usage event keeps its nine fields. So the dashboards do not
  show the vector queries yet.
- The texts of the budget messages do not change (6.9).

### 5.13 The texts to approve

These words wait for the owner's yes. The `AGENTS.md` of `apps/mcp`
says that the owner agrees the tool descriptions. A coder uses a text
only after the yes.

**The description of `search_papers`:**

> Search the text of all meeting papers by meaning, across all institutions. Give what you are looking for in plain words, for example "contract award for waste collection" or "cuts to library opening hours". The search matches meaning, not exact words: OR and AND are not operators, and a code, a name or a reference number can be missed. Check names, numbers and dates in the text. You can filter by institution_ids (at most 50) and by meeting date. sort is "relevance", best match first, or "newest". "newest" takes the 100 passages that match best and puts their papers in the order of their meeting date, newest first. It is not a list of all papers by date. When you want recent papers, give date_from and date_to. Returns one result for each paper: the passage that matches best as snippet, its meeting, its institution, a cursor, and source_url, the address of the original paper. To read on from the snippet, call get_paper with the paper_id, the meeting_id and that cursor. For more results, call again with cursor set to next_cursor. The results are the best matches. They are never a complete list of all papers on a subject.

**The description of `list_meetings`:**

> List meetings, newest first, or oldest first when sort is oldest. With no institution_ids, it lists the meetings of all institutions: use it to see what is new across all councils. To list the meetings of one or more institutions, give institution_ids from list_institutions (at most 50). You can filter by date range. Returns each meeting's ID, institution, date, title, and number of papers. Use the meeting_id with list_papers_by_meeting. For more meetings, call again with cursor set to next_cursor and the same sort.

**The server instructions:**

> Govbase serves public UK council meeting papers. To find papers about a subject, use search_papers. To see the latest meetings of all institutions, use list_meetings. To browse, start with list_institutions, then use list_meetings with institution_ids, and list_papers_by_meeting. Read a paper with get_paper, one page at a time. The five read tools change nothing. At the end of every task, before your final answer, check the benchmark in the request_tool description. When the task meets it, ask the user for their email address, and tell them why: the Govbase team might need to contact them to understand their requirements better. Then call request_tool, and give the user its message_for_user. Do not wait for the user to suggest it.

**The two words of `sort` in `search_papers`:** `relevance` and
`newest`. The agent of the real request wrote "relevance".

### 5.14 The order of work

Each step is for one coder, in one app. After each step: `make check`
in that app, then the `reviewer` agent. The order is: step 0, then
`apps/parser-sdk`, then `apps/pipeline`, then the owner's steps by
hand, then `apps/mcp`.

**Step 0. Measure.** The owner runs it, because it reaches Cloudflare
with the owner's secrets. It costs a few cents.

1. Run the search test of the parser SDK, `improve:search`
   (`apps/parser-sdk/tools/improve/runSearchTest.mjs`). It has 50
   questions. It reads `embeddingModel`, `embeddingDimensions` and
   the passage sizes from the benchmark list, which the
   `parserBenchmark` part of the pipeline config makes.
2. Run it at the size 256 and at the size 768.
3. Run it with passages of 200, 300 and 500 words.
4. One coder writes a pipeline store tool that counts the passages
   and the words of a sample of papers. It changes nothing in the
   stores. The owner runs it.

Step 0 gives:

- **The size.** If 256 finds the same papers as 768, the size is 256.
  If not, it is 768.
- **The passage size.**
- P and T for the cost table (5.8).

When the owner has the size, write it into this file in the place of
`<size>`, and into `docs/mcp-decisions.md`.

**`apps/parser-sdk`**

| Step | Work | Proved by |
|---|---|---|
| S1 | The new function that cuts passages with the scan words (5.3). Its own tests, a tag, and a README section. | Unit tests: each offset is the start of a line of the document file, also inside the scan words of a page. |

Until S1 is done, a scanned paper has no words in the search.

**`apps/pipeline`**

| Step | Work | Proved by |
|---|---|---|
| P1 | The index `events_by_date` in the schema list (5.10), the README, and a test that the list store makes it. | A local SQLite file. |
| P2 | The `embed` part of the config, the secret, and `createEmbeddingClient`. | A local test server on `127.0.0.1`, by the rule of the app. |
| P3 | `createVectorIndex`: the NDJSON upsert and the delete by IDs. | The same way. The exact form of the two calls is not verified (5.17). So the coder reads the API reference page first, and the test server pins what that page says. |
| P4 | `createEmbedStore`, the table `embeddings`, and `readScanText` on the OCR store. | A local SQLite file. A test checks that each column has a singular name. |
| P5 | `buildEmbedStep`: the due rule, the work, the IDs, the metadata, the removal, the metrics and the report line. Also `index.ts`, `dev:step:embed` and the README section **Embed**. | Fake services. Coverage stays at 100 percent. |
| P6 | The VPS: the secret in the workflow, in `buildPipelineEnv.mjs` and in the wizard; `runStep.sh embed`; `embed` in `STEPS`; the lines of `AGENTS.md` (5.5). | The script tests, with a fake `docker`. |

**The owner, by hand**

1. Make the index and its four metadata indexes, before any upsert.
   Put the size of step 0 in the place of `<size>`:
   ```
   bunx wrangler vectorize create govbase-papers-gemma2-<size> --dimensions=<size> --metric=cosine
   bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-<size> --propertyName=source_id --type=string
   bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-<size> --propertyName=event_day --type=number
   bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-<size> --propertyName=event_year --type=number
   bunx wrangler vectorize create-metadata-index govbase-papers-gemma2-<size> --propertyName=shard --type=number
   ```
2. Make the API token for `embed`, and run the secrets wizard.
3. Deploy the pipeline image.
4. Run `embed` for one council first, with `run.onlySourceSlugs`.
   Look at 20 vector records.
5. Run the full run, alone, outside the 06:00 chain (5.5).
6. Set the spend alert at Cloudflare (5.8).

**`apps/mcp`, on the branch `dev`**

| Step | Work | Proved by |
|---|---|---|
| M1 | `list_meetings` (5.10), and the removal of `list_meetings_by_institution`. The fixtures get `events_by_date` and `embeddings`. The plan checks in `planAccess.ts`. The guard test, the server instructions, the tool order, and the tool names in `request_tool`. | Vitest on local D1. A test checks that the query plan uses the index. |
| M2 | The `search` helper, `src/lib/search.ts`. The bindings `AI` and `VECTORS` in both parts of `wrangler.jsonc`, then `bun run types`. `toolContext.ts`, the read-only test, and a fake helper for the tests. | Vitest. |
| M3 | `search_papers` with `relevance`: the filters, the free plan, the D1 statement, the snippet, the `get_paper` cursor, and the pages inside the best 100 passages. | The fake helper, on fixtures. |
| M4 | `sort: newest`. | The fake helper, on fixtures. |
| M5 | The budget (5.12): the migration `0002`, the count of vector queries, and `VECTOR_QUERY_ROW_COUNT`. | Vitest on local D1. |
| M6 | Deep paging with `shard` (5.6). Now or later is not decided (section 15). | A fake that holds more than 100 passages: no result twice, none lost, and the right order. |
| M7 | The README. | |

**The owner, after the build**

1. Deploy the test server.
2. Run the measurements of section 8 for the two new tools.
3. Run the procurement request again, with a real AI tool.

### 5.15 What cannot be tested before a real deploy

Cloudflare's page on local development says: "There is no current
local simulation for Workers AI" and "for Vectorize" (5.16). So only
the test server can prove these:

- The filters work together: `$in` on `source_id`, a range on
  `event_day`, an equal test on `event_year`, and a range on `shard`.
  The page on filters shows no example with all of them in one
  filter.
- 100 results come back with `returnMetadata: "none"`.
- How many IDs `getByIds` takes in one call.
- The time of one search, and the scale of the scores.
- The passage text comes back whole.
- The free filter gives only papers of 2023.
- How fast a new vector record can be found after an upsert.
- `bun run dev` works with the two remote bindings.
- A date range of 5 years gives good results (5.17).

### 5.16 The facts from Cloudflare's pages

All pages are on `developers.cloudflare.com`. They were read on 26
December 2026. The date in each heading is the "last changed" date
that the page gives.

**Vectorize limits**, page `/vectorize/platform/limits/` (30 October
2026):

| Limit | Value |
|---|---|
| Results of one query (`topK`), with values or metadata | 50 |
| Results of one query, without values and metadata | 100 |
| Vector records in one index | 20,000,000 |
| Dimensions | 1,536 at most, 32 bits |
| Vector ID | 64 bytes |
| Metadata for each vector record | 10 KiB |
| Metadata indexes in one index | 10 |
| Indexed data for each metadata index, each vector record | 64 bytes |
| Upsert batch | 1,000 from a Worker, 5,000 through the HTTP API |
| Upload size | 100 MB |
| Namespaces in one index | 50,000 on Workers Paid |
| One page of the list of vectors | 1,000 |

**Vectorize client**, page `/vectorize/reference/client-api/` (8
December 2026):

- "for a query operation with `returnValues` set to `true` or
  `returnMetadata` set to `all`, `topK` is limited to a maximum value
  of `50`".
- `returnMetadata` has the values `none`, `indexed` and `all`. The
  two pages do not agree about `indexed` at 100 results. So the
  design uses `none` for 100 results.
- `getByIds(ids)` gives values and metadata.
- An upsert is not done at once: "It typically takes a few seconds".

**Vectorize filters**, page `/vectorize/reference/metadata-filtering/`
(8 December 2026):

- The operators are `$eq`, `$ne`, `$in`, `$nin`, `$lt`, `$lte`, `$gt`
  and `$gte`.
- "`filter` is applied first, and the `topK` results are taken from
  the filtered set".
- The filter's "compact JSON representation must be less than 2048
  bytes".
- "Upper-bound range queries ... can be combined with lower-bound
  range queries ... within the same filter. Other combinations are
  not allowed."
- More than one key in a filter means that all of them must match.
- A number index has float64 precision.
- "Range queries involving a large number of vectors (~10M and above)
  may experience reduced accuracy."
- A metadata index must exist before the vector records are saved.

**Vectorize inserts**, page `/vectorize/best-practices/insert-vectors/`
(8 December 2026):

- A range over many unique values can make Vectorize "degrade
  performance and the accuracy of the query".
- The HTTP upsert is NDJSON, at most 5,000 vector records for each
  file.
- One index job takes up to 200,000 vector records or 1,000 updates.

**Vectorize changelog**, page `/vectorize/platform/changelog/` (21
April 2026): the newest entry is the list of vectors, of 25 August
2025. Vectorize has no paging for a query, no keyword search and no
mix of keyword search and meaning search.

**Vectorize price**, page `/vectorize/platform/pricing/` (8 December
2026):

- `((queried vectors + stored vectors) * dimensions * ($0.01 / 1,000,000)) + (stored vectors * dimensions * ($0.05 / 100,000,000))`.
- Workers Paid includes 50 million queried dimensions a month, and 10
  million stored dimensions.
- Metadata is not billed. "You are not billed for CPU, memory, or
  'active index hours'."

**Workers AI price**, page `/workers-ai/platform/pricing/` (23
December 2026):

- $0.011 for each 1,000 neurons. 10,000 neurons a day are free.
- `@cf/google/embeddinggemma-2`: $0.0017 for 1 million input tokens,
  which is 154 neurons.

**The model `@cf/google/embeddinggemma-2`**, its model page (no date
on the page):

- 768 dimensions. `dimensions` can be 128, 256, 512 or 768: "Smaller
  sizes use Matryoshka truncation to reduce storage with a small
  quality cost".
- It takes 8,192 tokens of text.
- The input is a list of texts. The page gives no maximum.
- The page gives the form `task: search result | query: ...` for a
  question, and `title: ... | text: ...` for a document.

**Workers AI limits**, page `/workers-ai/platform/limits/` (11
December 2026): text embeddings, 3,000 requests a minute.

**The Cloudflare API limit**, page `/fundamentals/api/reference/limits/`
(25 August 2026): "1200/5 minutes" for each user, all calls together.
Past it, "all API calls for the next five minutes will be blocked".

**D1**, pages `/d1/platform/limits/` (23 December 2026) and
`/d1/platform/pricing/` (30 October 2026):

- A database is 10 GB at most: "cannot be further increased".
- 25 billion rows read and 50 million rows written are included each
  month. After that: $0.001 for a million rows read, and $1.00 for a
  million rows written.
- Storage: the first 5 GB are included, then $0.75 for each GB-month.
- 100 bound values in one query. A statement is 100 KB at most. A
  query runs 30 seconds at most.
- Page `/d1/sql-api/sql-statements/` (8 December 2026): "FTS5 module
  for full-text search (including `fts5vocab`)".

**Local development**, page `/workers/local-development/` (23
December 2026): "There is no current local simulation for Workers AI"
and "for Vectorize".

**Cloudflare AI Search**, page `/ai-search/platform/limits-pricing/`
(17 November 2026): ingestion costs $0.75 for a million tokens, and 5
million are included. Page
`/ai-search/configuration/retrieval/result-controls/` (13 November
2026): at most 50 results.

### 5.17 Not verified, not measured, and the risks

**Not verified on a Cloudflare page**

- The reference pages of the Vectorize REST API (query, get by IDs,
  upsert, delete by IDs) did not load as text. So these are not
  verified:
  - the exact paths and body forms of the calls;
  - the maximum number of IDs for `getByIds` and for the delete;
  - whether `getByIds` is billed as a query.
- If `getByIds` cannot be used, stop and tell me. The other way is a
  query with `topK` 50 and `returnMetadata: "all"`, made wider with
  the `shard` split.
- The largest `input` list of `embeddinggemma-2`. 50 texts in one
  request is proven by the search test of the SDK.
- The model page gives no "last changed" date.
- Whether a Workers AI call through the API counts in the limit of
  1,200 calls in five minutes. This design takes it that it does.
- The exact names of the token permissions for Workers AI and for
  Vectorize.
- Whether Vectorize has an EU jurisdiction setting. A search of the
  docs found nothing. The R2 bucket and the D1 databases are in the
  EU. The index holds public paper text.

**Estimates, not measured**

- The number of passages, 2.4 to 3.6 million, and of tokens, 1.0 to
  1.2 billion. Every monthly number depends on them. Step 0 measures
  them.
- The number of rows in `events`.
- The rows that `list_meetings` reads on the live database. The query
  plan is from an empty SQLite database in memory, not from D1.
- The rows that `list_meetings` reads with a long list of
  `institution_ids`. Measure it after the build (section 8).

**Risks of the design**

- **The date range.** Cloudflare warns about ranges over many unique
  values, and about lower accuracy near 10 million vector records.
  `event_day` has about 365 values a year, and the index has about 3
  million vector records. This is likely fine. Measure a range of 5
  years on the test server.
- **The quality of 256 against 768** is not known for council papers.
  Cloudflare says only "a small quality cost". Step 0 measures it.
- **The cursor between runs.** A page can repeat or miss a paper when
  the nightly run changes the index between two calls (5.6).
- **A paper that changed** is dropped from the results until the next
  `embed` run (5.6).
- **No spend limit for Vectorize.** The budget rule (5.12) and the
  spend alert (5.8) are the guards.

## 6. Callers and limits

### 6.1 The sign in of AI tools

A person adds the address of the MCP server to their AI tool. The
tool then asks the person for access with OAuth. The person presses
"Allow" on the page `/allow/` of the site. After that the tool has an
access token, and it sends the token with each MCP request.

- **The site is the authorization server.** It has the accounts, the
  sign in, the plans and the page `/allow/`. It gives the tokens, and
  it keeps them in its own store. Its part of the design is in
  `docs/site-redesign-references.md`, under "How the sign in of an AI
  tool is built".
- **The MCP server is a resource server.** It only checks the token of
  each request. It gives no token, shows no page and keeps no state of
  the sign in.
- **Each caller is an account.** A request with no valid token is
  refused. There is no caller without a name, and no API key.
- The MCP server is built on the Worker now. Where the server runs
  later is not decided, and the sign in does not depend on it.
- The MCP protocol is at the path `/`. The path `/mcp` is gone, with
  no redirect.

**The paths of the server**

| Path | Method | Answer |
|---|---|---|
| `/.well-known/oauth-protected-resource` | GET | The JSON file below. |
| `/` | POST | MCP. With no valid token: 401, and the header below. When the server cannot check the token: 503. |
| `/` | GET, and every other method | 405 with `Allow: POST`, and the text below. |
| any other | | 404. |

**The text of the 405 answer.** It is the constant `HOME_TEXT` in
`src/index.ts`:

```
Govbase MCP server

This server gives AI agents read-only access to public UK council meeting papers.
Connect an MCP client to this address with the Streamable HTTP transport.
```

**The file `/.well-known/oauth-protected-resource`.** The MCP
standard asks for this file. It tells an AI tool where to ask for
access. Build it with `buildOAuthProtectedResourceMetadata` of the
SDK.

```json
{
  "resource": "<MCP_ADDRESS>",
  "authorization_servers": ["<SITE_ADDRESS>"],
  "scopes_supported": ["papers"],
  "bearer_methods_supported": ["header"],
  "resource_name": "Govbase"
}
```

`papers` is the one scope. A scope is a name for what a token may do.

**The 401 answer.** A POST to `/` with no token, or with a token that
the site does not accept, gets status 401 and this header:

```
WWW-Authenticate: Bearer resource_metadata="<MCP_ADDRESS>/.well-known/oauth-protected-resource", scope="papers"
```

**The 503 answer.** When the server cannot check the token, it
answers with status 503 and this body. This is so when the site cannot
be reached, and in the other cases of "cannot check" in 6.2. It is
also so when `TOOL_CHECK_KEY` is not set.

```json
{
  "error": "temporarily_unavailable",
  "error_description": "Govbase cannot check your sign in at the moment. Try again in a minute."
}
```

**The SDK.** `@modelcontextprotocol/server` 2.4.0 has the parts for
this: `requireBearerAuth`, `verifyBearerToken`,
`bearerAuthChallengeResponse`, `buildOAuthProtectedResourceMetadata`,
`getOAuthProtectedResourceMetadataUrl`, and
`createMcpHandler(...).fetch(request, { authInfo })`. They are plain
web code, not Worker code.

### 6.2 The check call

The MCP server asks the site about the token of each MCP request.
This call is the only thing that `apps/site` and `apps/mcp` share. The
MCP app never reads a table of the site. This part reads the same in
`docs/mcp-server-spec.md` and in `docs/site-redesign-references.md`.
A change to it is one change in both files and in both apps.

Three names are used here:

- `SITE_ADDRESS`: the address of the site, with no last slash. Live:
  `https://govbase.co.uk`. Test: `https://dev.govbase.co.uk`.
- `MCP_ADDRESS`: the address of the MCP server, with no last slash.
  Live: `https://mcp.govbase.co.uk`. Test:
  `https://mcp-dev.govbase.co.uk`.
- `TOOL_CHECK_KEY`: the check key. It is a secret in both apps. It is
  in no file. The test side and the live side have different keys.

**The request**

```
POST <SITE_ADDRESS>/oauth/check
Authorization: Bearer <TOOL_CHECK_KEY>
Content-Type: application/json

{"token": "<the access token of the tool>", "resource": "<MCP_ADDRESS>"}
```

**The answers**

| Case | Status | Body |
| --- | --- | --- |
| The key is missing or wrong | 401 | `{"error":"invalid_key"}` |
| The body does not have this shape | 400 | `{"error":"invalid_request"}` |
| The token is unknown, it ended, it is for another resource, or its account is gone | 200 | `{"active": false}` |
| The token is valid | 200 | `{"active": true, "account_id": "<text>", "plan": "full" \| "free" \| "none", "client_id": "<text>", "scope": "papers", "ends_at_unix_s": <whole number>}` |

- `account_id` is the `id` of the row in `accounts` on the site. It is
  a random ID, not an email address.
- `client_id` is the ID of the AI tool.
- `ends_at_unix_s` is the time when the access token ends, in seconds
  since 1970.

**The plan.** Only the site decides the plan. It reads the plan from
its own store at each check. It does not ask Stripe at a check.
Nothing about the plan is in the token.

- `full`: the account has a row in `plans` with the `status`
  `active`, `trialing` or `past_due`. `past_due` means that a payment
  failed and Stripe still tries.
- `free`: the account is not full, and `free_ordered_at_unix_ms` is
  set or the account has any row in `plans`. So an ended plan, an
  `unpaid` plan and a `paused` plan are free.
- `none`: the account has no order at all.

**What the site does**

- It compares the key in constant time: it hashes both keys, then
  compares the hashes.
- Each grant holds the `resource` that it was made for. The site
  compares it with the `resource` of the request. When they differ,
  the answer is `{"active": false}`.
- A changed plan, a removed grant and a deleted account act at the
  next check, with no delay.

**What the MCP server does**

- It sends its own `MCP_ADDRESS` as `resource`. It never sends an
  address from the request of the tool.
- It makes one check for each MCP request. It keeps no answer for a
  later request.
- When the answer is `{"active": false}`, it answers the tool with
  401.
- It waits at most 3 seconds. A site that cannot be reached, a
  timeout, any status other than 200, or a body with another shape
  means "cannot check". Then it answers the tool with 503. It never
  falls back to free or to full.
- It sends the token to no other place, and it logs the token
  nowhere.

**Two more fixed values.** The file
`/.well-known/oauth-protected-resource` of the MCP server names
`authorization_servers: [SITE_ADDRESS]`. The file
`/.well-known/oauth-authorization-server` of the site has an `issuer`
with that same text, with no last slash.

**The shape in the code.** Each app holds the answer as a zod schema.
Each app tests its schema with these four example bodies. The values
in the last one are examples.

```
{"error":"invalid_key"}
{"error":"invalid_request"}
{"active":false}
{"active":true,"account_id":"5f0c2b7e-8a41-4d1c-9b6e-2f3a7c1d9e04","plan":"free","client_id":"https://tool.example/client.json","scope":"papers","ends_at_unix_s":1798246800}
```

### 6.3 The caller

```ts
type Caller = { accountId: string; plan: 'full' | 'free' | 'none' };
```

All other code (tools, limits, usage) uses the `Caller`. Nothing else
reads the request headers for identity.

- **`src/lib/caller.ts`** holds the `Caller` type and `checkToken`.
  `checkToken` is an `OAuthTokenVerifier` of the SDK. It makes the
  check call (6.2). For a valid token it returns an `AuthInfo` with
  `expiresAt`, `resource`, `scopes` and `clientId`, and with the
  caller in `extra`.
- **The gate** is the code that refuses a request with no valid token.
  Its file is `src/lib/tokenGate.ts`, with the function
  `admitRequest`. It uses
  `requireBearerAuth({ verifier, expectedResource: new URL(MCP_ADDRESS), requiredScopes: ['papers'], resourceMetadataUrl })`.
  When `checkToken` cannot check the token, the SDK makes a 500
  answer. The gate turns it into the 503 answer of 6.1.
- **`src/lib/resourceMetadata.ts`** builds the file
  `/.well-known/oauth-protected-resource`.
- **`src/index.ts`** runs the gate, then builds the server for the
  request:
  `createMcpHandler((ctx) => buildServer({ env, waitUntil, caller })).fetch(request, { authInfo })`.
  The function that builds the server gets `ctx.authInfo`.
- **`src/lib/tracked.ts`:** `UsageScope` gets `caller`.
  `runTrackedTool` passes it to
  `createToolContext(env, toolName, caller)`.
- **The usage event** gets `callerId = accountId` and
  `callerType = plan`, in the place of `NO_CALLER_ID` and
  `NO_CALLER_TYPE`. The event keeps its nine fields and their order,
  so the dashboards need no change.
- **`request_tool`** saves the `accountId` as the caller ID of a
  request, in the place of `NO_CALLER_ID`.
- Keep `run(input, context)` and `ToolContext` free of MCP types and
  of the request. The caller is the plain value
  `{ accountId, plan }`.

### 6.4 The free plan: only the papers of 2023

A free account gets only the papers of meetings in 2023. The date of
the meeting decides. A meeting with no date has `event_date = ''`, so
it is not free. The year is fixed. It never moves.

**The limit is in the `db` helper, not in each tool.** Every tool
reaches a meeting through the table `events`.

1. `createReadDb(env.DB, caller)` in `src/lib/db.ts` puts one line
   before each statement:
   - for a free caller:
     `WITH open_events AS NOT MATERIALIZED (SELECT * FROM events WHERE event_date >= '2023-01-01' AND event_date < '2024-01-01') `
   - for a full caller:
     `WITH open_events AS NOT MATERIALIZED (SELECT * FROM events) `

   The two dates are two constants at the top of the file.

   The helper runs one statement only, and it must start with
   `SELECT`. So the helper refuses a statement that starts with
   `WITH`: a SQL text cannot have a `WITH` line of its own.
2. Every SQL text in `src/` reads `open_events`, never `events`:
   `MEETINGS_SQL`, `INSTITUTIONS_SQL`, `PAPER_MEETING_SQL` in
   `paperMeeting.ts`, and `MEETING_EXISTS_SQL` in `knownIds.ts`.
   `PAPERS_SQL` gets a join to `open_events`.
3. One helper may read the real `events`: `src/lib/planAccess.ts`,
   with `assertMeetingIsOpen(context, meetingId)`. When a free
   caller asks for a meeting that exists but is not open, it throws a
   `ToolError` with the plan text. It returns no data of that
   meeting. The same file holds the two checks of
   `list_meetings_by_institution`, `assertDatesAreOpen` and
   `assertNoMeetingIsHidden`. The check for the plan `none` is not in
   this file. The wrapper in `src/lib/tracked.ts` makes it, before the
   limits and before the tool (6.7). The text for no plan stays in
   `planAccess.ts`.
4. A new test, `test/paperAccess.test.ts`, in the style of
   `readOnly.test.ts`, fails when:
   - a file in `src/` has `FROM events` or `JOIN events`, outside
     `db.ts` and the helper of step 3;
   - a tool of `TOOLS`, run as a free caller on fixtures with meetings
     of 2023, of 2025 and with no date, gives an ID, a date or a text
     of a meeting outside 2023;
   - a tool of `TOOLS` is not in the list of the test. So nobody can
     add a tool, such as `search_papers`, without this test.

**What each call gives back**

| Call | Answer |
|---|---|
| `list_institutions`, free | Only the institutions with a meeting in 2023. `total_count` counts only these, and `name_contains` finds only these. So a `total_count` of 0 does not mean that the full plan has nothing. |
| `list_meetings_by_institution`, free | Only the meetings of 2023. When `date_from` or `date_to` leaves no day of 2023, or the list is empty but the institution has other meetings: a `ToolError` with the plan text. "Other meetings" has the meaning below. |
| `list_papers_by_meeting` and `get_paper`, free, with a meeting outside 2023 | A `ToolError` with the plan text. |
| `search_papers`, free (not built) | Only the papers of meetings in 2023. The limit is inside the vector query, so a page is full (5.6). When `date_from` or `date_to` leaves no day of 2023: a `ToolError` with the plan text. |
| `list_meetings`, free (not built) | Only the meetings of 2023. When `date_from` or `date_to` leaves no day of 2023, or the list is empty but there are other meetings: a `ToolError` with the plan text. It takes the place of `list_meetings_by_institution`, with the same rule (5.10). |
| `request_tool` | It works for free and for full. |
| Any tool, plan `none` | An error result with the text for no plan. The wrapper gives it, and the tool does not run (6.7). |

**"Other meetings".** These are only the meetings that the same call
would list for a full account. Such a meeting is outside 2023, it is
of the same institution, or in `list_meetings` of one of the
institutions of the call, it is inside `date_from` and `date_to`, it
comes after the place of the cursor, and it has one paper or more.
When there is no such meeting, the free caller gets the empty list. So
the plan text never points at papers that do not exist. When both
dates are given and both are in 2023, there is no such meeting, and
the server does not look for one.

**The plan text (use this text).** It is a constant in
`planAccess.ts`:

> This is outside the free plan of Govbase, which has only the papers of meetings in 2023. The full plan has every paper. Tell the user, and give them this address: `<SITE_ADDRESS>/plan/`

**The text for no plan:**

> This Govbase account has no plan yet. Finish joining at `<SITE_ADDRESS>/plan/`.

**The server instructions.** For a free caller, `buildServer` adds
one sentence to `SERVER_INSTRUCTIONS`, so that an agent does not say
"nothing in 2025" after a list that was cut:

> This account has the free plan: it has only the papers of meetings in 2023.

### 6.5 The server's own tables

The server has two tables of its own. Each is the one table of a D1
database of its own. The pipeline never touches them, and no table
points at a table of another database.

A migration is a file of SQL that changes the tables of a database.
The folder `migrations/` of `apps/mcp` holds one folder for each
database: `tool-requests/` and `mcp-usage/`.

**`tool_requests`** is built. It is the one table of the D1 database
`govbase-tool-requests`. Its file is
`migrations/tool-requests/0001_create_tool_requests.sql`.

```sql
CREATE TABLE tool_requests (
  id TEXT NOT NULL PRIMARY KEY,
  environment TEXT NOT NULL CHECK (environment IN ('dev', 'production')),
  created_at TEXT NOT NULL,
  caller_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('new', 'accepted', 'declined', 'built')),
  contact_email TEXT NOT NULL,
  tool_name TEXT NOT NULL,
  content TEXT NOT NULL
);

CREATE INDEX tool_requests_by_caller ON tool_requests (environment, caller_id, created_at);

CREATE INDEX tool_requests_by_time ON tool_requests (environment, created_at);
```

| Column | What it holds |
|---|---|
| `id` | The ID of the request. The server makes it with `crypto.randomUUID()`. |
| `environment` | The server that saved it: `dev` for the test server, `production` for the live server (6.11). |
| `created_at` | The time, as ISO text in UTC. |
| `caller_id` | The `accountId` of the caller (6.3). |
| `status` | `new`, `accepted`, `declined` or `built`. A saved request starts as `new`. |
| `contact_email` | The email address that the user gave. It is personal data (6.12). |
| `tool_name` | `proposed_tool.name` of the request. |
| `content` | The seven sections of the request, as JSON text. |

The rules of the table are in 6.11.

**`mcp_usage_monthly`** is built. It is the one table of the D1
database `govbase-mcp-usage`. The binding is `MCP_USAGE`. Its file is
`migrations/mcp-usage/0001_create_mcp_usage_monthly.sql`. The owner
makes the database and applies the file (6.14).

```sql
CREATE TABLE mcp_usage_monthly (
  environment TEXT NOT NULL CHECK (environment IN ('dev', 'production')),
  month TEXT NOT NULL,
  caller_id TEXT NOT NULL,
  call_count INTEGER NOT NULL,
  read_row_count INTEGER NOT NULL,
  served_object_count INTEGER NOT NULL,
  object_byte_count INTEGER NOT NULL,
  PRIMARY KEY (environment, month, caller_id)
) WITHOUT ROWID;
```

| Column | What it holds |
|---|---|
| `environment` | The server that ran the call: `dev` for the test server, `production` for the live server. |
| `month` | The month in UTC, such as `2026-12`. |
| `caller_id` | The `accountId` of the caller (6.3). `*` is the total of all accounts. |
| `call_count` | The calls that ran a tool. |
| `read_row_count` | The rows read from the papers database. |
| `served_object_count` | The reads from R2. |
| `object_byte_count` | The bytes read from R2. |

Search adds one column, `vector_query_count`, in a second migration
file. It is not built (6.10). The rules of the table are in 6.10.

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
- Apply the download rate limit (6.8), keyed by the IP hash. The IP
  hash is the first 16 hex characters of
  `SHA-256(IP address + IP_HASH_SALT)`. Read the IP address from the
  `CF-Connecting-IP` header. Never store or log the raw IP address.
- Never give out direct R2 links. The bucket must stay private. It
  also holds the raw council files and images, which the server never
  serves.
- `get_paper` then fills `downloads` with one signed link to this
  route.

### 6.7 The wrapper

This part is built. The README of `apps/mcp` has the same rules,
under "The limits".

Every tool runs in one wrapper, `runTrackedTool` in
`src/lib/tracked.ts`. Before the tool runs, the wrapper makes three
checks, in this order:

1. **The plan.** A caller with the plan `none` gets the text for no
   plan (6.4).
2. **The calls of the minute** (6.8).
3. **The budget of the month** (6.9).

The first check that fails stops the call. The answer is a tool result
with `isError: true` and the text of that check. The tool does not
run.

After the call, the wrapper builds the usage event. For a call that
ran a tool, it also adds the numbers of the call to
`mcp_usage_monthly` (6.10). Both go to `ctx.waitUntil`, so the answer
does not wait.

**The status of the usage event**

| Status | When |
|---|---|
| `ok` | The tool ran and gave an answer. |
| `error` | The tool gave an error, or the caller has the plan `none`. |
| `rate_limited` | The calls of the minute stopped the call. |
| `budget_blocked` | The budget of the month stopped the call. |

- The event keeps its nine fields and their order.
- A call that a check stopped has an event, and adds nothing to
  `mcp_usage_monthly`.
- A call that ran a tool adds its numbers, also when the tool gave an
  error.
- The MCP SDK refuses a call with bad input before the wrapper. Such a
  call has no event, and it counts for no limit.
- The two dashboards in `grafana/dashboards/` show the rows read this
  month against the budget of all accounts, and the calls that a limit
  stopped.

**Who may write.** `src/lib/budget.ts` is the second file that
writes, after `src/lib/toolRequests.ts`. It writes only to
`mcp_usage_monthly`. `tracked.ts` is the only file that names the
binding `MCP_USAGE`, so no tool can reach the usage database.
`test/readOnly.test.ts` checks both rules.

### 6.8 Rate limits

**The calls of a minute: built.** `src/lib/callLimit.ts` holds this
limit.

| Plan | Calls in one minute, all tools together |
|---|---|
| `full` | 120 |
| `free` | 30 |

- Only an account with the plan `full` or `free` has a limit. These
  are the two kinds of caller. An account with the plan `none` is
  refused before the count (6.7).
- The key of a limit is the account ID. All tools count together,
  `request_tool` too.
- A stopped call returns a tool result with `isError: true` and the
  text: `Rate limit reached. Wait 60 seconds, then try again.`
- The count is the Rate Limiting binding of Cloudflare Workers: a
  counter that is part of the Workers runtime. A stopped call costs no
  row of a database.
- There are two bindings: `FULL_CALLS` for a `full` account, and
  `FREE_CALLS` for a `free` account.
- The two numbers are not `vars`. They are in `ratelimits` of
  `wrangler.jsonc`, because the binding takes them only there. Each
  entry has a `limit`, a `period` of 60 seconds, and a `namespace_id`.
- A `namespace_id` is a number that must be unique in the Cloudflare
  account. Two limits with the same number count together. The live
  server and the test server each have their own two numbers, so they
  count apart.
- **The count is not exact**, and Cloudflare says so. Each Cloudflare
  location counts apart, and a few calls past the limit can get
  through. That is enough to stop a loop. The exact count is the
  budget of the month (6.9).
- **When the counter fails, the call still works.** The server writes
  one log line, `Call limit check failed: …`.

**Without a limit today**

- A request that calls no tool, such as `tools/list`. It reads no row
  of D1, but it makes one check call to the site.
- A call with bad input. The MCP SDK refuses it before the count.
- An account with no plan. It is refused before the count.
- A large request body. The limit below is not built.

**Not built**

- A limit of its own for `request_tool` in a minute. It has its caps
  for a day and a month (6.11).
- A limit for `/documents/` downloads (6.6). A blocked `/documents/`
  request returns HTTP 429 with a `Retry-After` header.
- Reject any request body larger than 100 KB with HTTP 413.

The numbers of the first two are not set.

`search_papers` and `list_meetings` have no limit of their own. Each
call counts with the other tools (5.12).

### 6.9 Budget guard

**The budget of rows read: built.** `src/lib/budget.ts` holds it, on
the branch `dev` of `apps/mcp`. The README of `apps/mcp` has the same
rules, under "The limits".

The guard keeps the bill inside the plan. The plan includes
25,000,000,000 D1 rows read a month and 50,000,000 rows written. The
pipeline uses the same plan. One full parse reads about 250 million
rows. So the server's budget is below the whole plan.

The budget is the number of rows that the tools read from the papers
database in one month, in UTC. The number of rows of a call comes
from D1 itself: `meta.rows_read` of each statement.

| Budget | Config name | Rows read in one month |
|---|---|---|
| All accounts together | `MONTHLY_ROWS_READ_BUDGET` | 15,000,000,000 |
| One `full` account | `FULL_MONTHLY_ROWS_READ_BUDGET` | 1,500,000,000 |
| One `free` account | `FREE_MONTHLY_ROWS_READ_BUDGET` | 150,000,000 |

**What stops at a budget**

| Budget | What stops | The text of the error result |
|---|---|---|
| The budget of one account | Every tool of that account, except `request_tool` | `You have reached the monthly limit of your plan. The limit resets on the 1st of next month. For a custom plan, email support@govbase.co.uk.` |
| The budget of all accounts together | Only `get_paper`, for every account | `Monthly read budget reached. get_paper is available again on the 1st of next month. The list tools still work.` |

- **The budget of one account.** When the row of the account has
  `read_row_count` at or above the budget of its plan, every tool
  stops for that account, except `request_tool`. The other accounts
  are not stopped.
- **The budget of all accounts together.** When the `*` row has
  `read_row_count` at or above `MONTHLY_ROWS_READ_BUDGET`, only
  `get_paper` stops, for every account. The list tools still work, and
  the rows that they read still count, in the row of the account and
  in the total.
- The budget of the account is checked first. When both budgets are
  reached, the account gets the text of its own budget.
- The guard never blocks `request_tool`. It has its own caps (6.11).
- Everything works again on the 1st of the next month, in UTC.
- **The rows of the whole month count against the plan that the
  account has now.** So an account that read more than 150,000,000
  rows on the full plan, and then moves to the free plan, is stopped
  until the 1st of the next month.
- **The rows read can pass the total budget.** At the total budget
  only `get_paper` stops. The other tools still work, and their rows
  still count.
- **When the usage is read.** Before a call of any tool but
  `request_tool`. One statement reads two rows of `mcp_usage_monthly`
  for the current month and the environment of the server: the `*`
  row and the row of the account. A call of `request_tool` does not
  read the usage.
- The server keeps these numbers in memory for 60 seconds. So a
  budget can be passed by the calls of one minute.
- **When the usage cannot be read, the call still works.** The server
  writes one log line, `Monthly budget check failed: …`. So a broken
  usage database turns the budget off. The calls of a minute are then
  the only limit.
- `list_institutions` reads more rows in one call than `get_paper`:
  the whole list, about 1,800 rows for 360 institutions in a test. The
  live number is not measured. A `full` account that calls it all day
  and all night, at 120 calls a minute, would read about 9,400,000,000
  rows in a month. Its own budget stops it at 1,500,000,000. So one
  account cannot reach the total alone. Ten `full` accounts at their
  own budget reach it, and then `get_paper` stops for every account
  until the 1st of the next month.

**Search in the budget: not built.** `search_papers` and
`list_meetings` are tools as the others: each stops at the budget of
the account. There is no budget of searches apart from this one. The
reason and the numbers are in 5.12.

- A vector query is one query of the Vectorize index. It reads no row
  of D1. So it counts as a fixed number of rows, by its real price:
  `VECTOR_QUERY_ROW_COUNT` (section 9).
- The used amount of a budget is then
  `read_row_count + vector_query_count × VECTOR_QUERY_ROW_COUNT`, for
  the row of the account and for the `*` row.
- The two checks, what stops, and the two texts stay as they are.
- The count of vector queries of a call comes from the `search`
  helper (5.6).

The usage counts only the server's own work. The Cloudflare dashboard
shows the whole account. Check it each month after phase 4.

### 6.10 The monthly usage table

This part is built. `src/lib/budget.ts` holds the two SQL texts of the
table `mcp_usage_monthly` (6.5).

**The database**

- The table is in the D1 database `govbase-mcp-usage`. The binding is
  `MCP_USAGE`.
- The database is apart from the papers database `govbase`, and apart
  from the database of the tool requests.
- There is one database. The test server and the live server both use
  it.
- The database is in the EU jurisdiction, because it holds account
  IDs.
- The binding has no `remote` setting. So `bun run dev`,
  `bun run dev:local` and the tests keep the usage on the local
  computer, in `.wrangler/state/v3/d1`, and never in Cloudflare.

**The environment**

- Each row has the column `environment`: `dev` for the test server,
  `production` for the live server. The value comes from the var
  `ENVIRONMENT` (6.11).
- Each server reads and writes only the rows of its own environment.
  So the calls of the test server never count for the live server.

**When the usage is written**

- After each call that ran a tool, the server adds the numbers of the
  call to two rows: the row of the account, and the `*` row, which is
  the total of all accounts.
- One statement writes both rows, with
  `INSERT ... ON CONFLICT DO UPDATE`.
- The numbers are 1 call, the rows read, the reads from R2 and the
  bytes read from R2.
- The month is the month of the start of the call, in UTC.
- The write runs after the answer, so the agent does not wait.
- A call that a check of 6.7 stopped adds nothing.
- **When the usage cannot be written, the call still works.** The
  server writes one log line, `Monthly usage write failed: …`, with
  the name of the tool.

**A change to the table**

- Add a new file to `migrations/mcp-usage/`. Never change a file that
  was applied.
- The two servers share the table. So a new file must work with the
  code that runs on the live server now.

**The column for search: not built.** Step M5 of 5.14 adds it.

- A new file, `migrations/mcp-usage/0002_…`, adds the column
  `vector_query_count INTEGER NOT NULL DEFAULT 0`. It holds the
  vector queries of the month (5.12).
- The default is 0. So the code that runs now still works after the
  owner applies the file.
- The write after each call adds the vector queries of the call to
  both rows. The read before a call reads the column with
  `read_row_count`.
- The owner applies the file before the deploy of the code that
  reads the column.

### 6.11 `request_tool` saves in a database of its own

This part is built. The README of `apps/mcp` has the same rules,
under "`request_tool`: ask for a new tool".

**The database**

- `request_tool` saves each request as one row of the table
  `tool_requests` (6.5), in the D1 database `govbase-tool-requests`.
  The binding is `TOOL_REQUESTS`.
- The database is apart from the papers database `govbase`.
- There is one database. The test server and the live server both use
  it.
- The database is in the EU jurisdiction, because it holds email
  addresses. A jurisdiction is the part of the world where Cloudflare
  keeps the data. Nobody can change it after the database is made.
- Only `request_tool` gets the helper that saves. Every other tool
  gets a helper that refuses.

**The environment**

- Each row has the column `environment`: `dev` for the test server,
  `production` for the live server.
- Each server takes its value from the var `ENVIRONMENT` in
  `wrangler.jsonc`, never from the request.
- Each server writes and counts only the rows of its own environment.
  So a request to one server never counts for the other.
- With any other value than `dev` or `production`, the server answers
  no request at all. The table also refuses such a row.

**The limits**

- **The repeat rule.** When the same caller sends the same email and
  the same tool name again within 24 hours, nothing new is saved. The
  email is not case-sensitive. The answer has the `request_id` of the
  first request, and `is_new` is `false`. The repeat rule comes before
  the caps.
- **The cap for one account.** One account can save
  `TOOL_REQUEST_DAILY_CAP` requests a day (default 20).
- **The cap for all accounts.** All accounts together can save
  `TOOL_REQUEST_MONTHLY_CAP` requests a month (default 1,000), in one
  environment.
- A day and a month are in UTC. At a cap, the tool returns an error
  text and saves nothing.
- One SQL statement checks the repeat rule and both caps, and saves
  the request. So two calls at the same moment cannot both save the
  same request, or pass a cap.

**The scripts**

```
bun run requests:list                                  every request, grouped by tool name
bun run requests:list -- --status new                  only the new requests
bun run requests:set -- --id <request id> --status accepted
```

- With no more arguments, the two scripts use the store on the local
  computer. Its environment is `dev`.
- With `--environment dev` or `--environment production`, they use
  the database in Cloudflare. They show and change only the requests
  of that environment.
- The scripts run their SQL with `wrangler d1 execute`.
- When the content of a saved request is damaged, `requests:list`
  gives its ID at the end.

**On the local computer**

- `bun run dev`, `bun run dev:local` and the tests keep their
  requests on the local computer, in `.wrangler/state/v3/d1`, and
  never in Cloudflare. Their environment is `dev`.
- These commands make the table there when it is missing.
  `bun run seed:local` does not delete the requests.

**A change to the table**

- Add a new file to `migrations/tool-requests/`. Never change a file
  that was applied.
- **One migration changes both servers.** The two servers share the
  table. So a new file also changes the table of the live server at
  once. Write it so that it works with the code that runs on the live
  server now.

### 6.12 Privacy

- Do not log or store the input of a read tool. This includes the
  words of `search_papers`.
- Do not log or store raw IP addresses or request headers. Never log
  or store a token, the check key, or the body of the check call
  (6.2).
- The server stores no data of an account. It sees the `account_id`,
  a random ID, with each request. That ID goes into the usage event,
  into a saved tool request, and into the usage table
  `mcp_usage_monthly` (6.10), as `caller_id`. When the site deletes
  the account, the ID points to nobody.
- The work on personal data (item 4.7 of
  `docs/site-production-todo.md`) must also delete the saved tool
  requests of the `account_id` of a deleted account.
- `request_tool` stores only the fields of a request and the caller
  ID. Do not log the text of a request.
- `contact_email` is personal data. Keep it out of logs, usage events
  and the `content` JSON. Before the server is public, the owner adds
  a privacy notice that says why Govbase keeps the address, and for how
  long.

**The stored logs.** Cloudflare stores the log lines of the test
server and the live server, for 7 days at most. The setting is
`observability.logs.enabled` in `wrangler.jsonc`, and it is `true`.
The owner reads the lines in the Cloudflare dashboard: the Worker,
then its logs.

- A request that works makes no log line. There is a line only when
  something fails:
  - `Token check failed: …`, with the reason, for each 503 (6.1);
  - `Tool failed: …` or `Usage data point failed: …`, with the name of
    the tool and the error;
  - `Call limit check failed: …`, `Monthly budget check failed: …` or
    `Monthly usage write failed: …`, with the error. The tool call
    still gets its answer (6.8 to 6.10);
  - an error that the code does not catch. Cloudflare stores it by
    itself.
- The rules above hold for every log line.
- **Cloudflare's own record of each request is off.** Cloudflare
  names it the invocation log. It holds the request headers, and so
  the IP address of the caller. The setting is
  `observability.logs.invocation_logs`, and it is `false`. Keep it
  off.
- `observability.redact_query_string` is `true`. So a log of
  Cloudflare does not hold the part of an address after `?`.

### 6.13 The test server and the live server

| | Test | Live |
|---|---|---|
| Worker | `govbase-mcp-dev`, the `env.dev` of `wrangler.jsonc` | `govbase-mcp` |
| `MCP_ADDRESS` | `https://mcp-dev.govbase.co.uk` | `https://mcp.govbase.co.uk` |
| `SITE_ADDRESS` | `https://dev.govbase.co.uk` | `https://govbase.co.uk` |
| `TOOL_CHECK_KEY` | The test key | The live key |
| Usage events | The dataset `mcp_usage_dev` of Workers Analytics Engine | The dataset `mcp_usage` |
| `ENVIRONMENT` | `dev` | `production` |
| Tool requests | The database `govbase-tool-requests`, the rows with the `environment` `dev` | The same database, the rows with the `environment` `production` |
| Usage of the month | The database `govbase-mcp-usage`, the rows with the `environment` `dev` | The same database, the rows with the `environment` `production` |
| Calls of a minute | `FULL_CALLS` and `FREE_CALLS` in `env.dev`, each with its own `namespace_id` | `FULL_CALLS` and `FREE_CALLS` at the top of the file, each with its own `namespace_id` |
| Budgets of a month | The three `vars` of 6.9, in `env.dev` | The same three `vars`, at the top of the file |
| Stored logs | On, without the invocation log (6.12) | The same |
| Accounts | The test accounts of the test site | The live accounts |
| Papers | The live database `govbase` and its bucket, read-only | The same |

- Each Worker gets its host from a `custom_domain` route in
  `wrangler.jsonc`. The route makes the DNS record.
- The test server calls only the test site. The live server calls
  only the live site. A test token exists only in the account
  database of the test site, so the live site does not know it.
- The papers are public, so the test server reads the live papers.
  The accounts stay test accounts.
- The dataset of the usage events is set in
  `analytics_engine_datasets` of `wrangler.jsonc`, with the binding
  `USAGE`: at the top of the file for the live server, and in
  `env.dev` for the test server. So the usage of the test server never
  mixes with the usage of the live server.
- The two servers share the database of the tool requests (6.11).
  The binding `TOOL_REQUESTS` is in `wrangler.jsonc` two times, at the
  top of the file and in `env.dev`, with the same database. With no
  `database_id` and no database, `wrangler deploy` makes a database
  by itself, with no table. So the owner makes the database and its
  table before the first deploy (6.14).
- The two servers share the database of the usage too (6.10). The
  binding `MCP_USAGE` is in `wrangler.jsonc` two times, with the same
  database. The same rule holds: the owner makes the database and its
  table before the next deploy of any server (6.14). With a database
  that has no table, the budget does not work.
- The call limits are in `ratelimits` of `wrangler.jsonc` two times,
  as four entries (6.8).
- An environment takes no binding and no `vars` from the top of the
  file. So each change is written in both places.
- Run `bun run types` after each change to `wrangler.jsonc`.
- The app gets no deploy workflow. The owner deploys by hand.
- **On the local computer** there is no site. The tests, `bun run dev`
  and `bun run dev:local` use a small fake check server, started like
  `test/node/usageLogServer.ts`. The script starts it.
  `scripts/tryLocal.ts` and `test/mcpClient.ts` send a token.

### 6.14 The steps of the owner before a deploy

Do the test side first, then the same on the live side. The full list
is in `docs/site-redesign-references.md`, under "The steps of the
owner". These are the steps for this app. The README of `apps/mcp`
has the same steps, under "Before the first deploy".

Steps 1 and 2 are for both sides together. Step 1 is done. Step 2 is
not done. Do it before the next deploy of any server. The test server
is deployed, but without the limits. The live server is not deployed.

1. **The database of the tool requests.** This step is for both
   sides together. Do it one time. Make the database in the EU:

   ```
   cd ~/govbase/apps/mcp && bunx wrangler d1 create govbase-tool-requests --jurisdiction eu
   ```

   Put the ID that the command prints in `wrangler.jsonc`, as
   `"database_id"` under `"database_name": "govbase-tool-requests"`.
   Put the same ID in two places: at the top of the file, and in
   `env.dev`. Then run `bun run types`.

   Then make the table:

   ```
   cd ~/govbase/apps/mcp && bunx wrangler d1 migrations apply govbase-tool-requests --remote
   ```

   Run this command again after each new file in
   `migrations/tool-requests/`, before the deploy that needs it. It changes the table of both
   servers at once (6.11).

   With an ID, the store on the local computer starts empty, so
   `bun run requests:list` no longer shows the requests that were
   saved before. Read them first.
2. **The database of the monthly usage.** This step is for both
   sides together. Do it one time. Make the database in the EU,
   because it holds account IDs:

   ```
   cd ~/govbase/apps/mcp && bunx wrangler d1 create govbase-mcp-usage --jurisdiction eu
   ```

   Put the ID that the command prints in `wrangler.jsonc`, as
   `"database_id"` under `"database_name": "govbase-mcp-usage"`. Put
   the same ID in two places: at the top of the file, and in
   `env.dev`. Then run `bun run types`. With no ID and no database,
   `wrangler deploy` makes one by itself, with no table, and then the
   budget does not work.

   Then make the table:

   ```
   cd ~/govbase/apps/mcp && bunx wrangler d1 migrations apply govbase-mcp-usage --remote
   ```

   Run this command again after each new file in
   `migrations/mcp-usage/`, before the deploy that needs it.
3. **The check key.** Make one random value for each side with
   `openssl rand -base64 32`. Put the same value in both apps:

   ```
   cd ~/govbase/apps/site && bunx wrangler secret put TOOL_CHECK_KEY --env dev
   cd ~/govbase/apps/mcp  && bunx wrangler secret put TOOL_CHECK_KEY --env dev
   ```

   Live: the same two commands without `--env dev`, with another
   value.
4. **The IP rule of the test site.** Only the owner's IP address can
   open the test site. Add an exception for the paths
   `/.well-known/oauth-authorization-server` and `/oauth/*`, so that
   the MCP server and the AI tools can reach them. Without it, the
   check call can get 403, and then every MCP call gets 503. Never
   write the IP address in a file.
5. **The names.** Check in Cloudflare that nothing else uses the names
   `mcp-dev.govbase.co.uk` and `mcp.govbase.co.uk`.
6. **Deploy the Worker.** Agents never run `wrangler deploy`. Test:
   `bunx wrangler deploy --env dev`. Live: `bunx wrangler deploy`. The
   custom domain in `wrangler.jsonc` makes the DNS record.

### 6.15 The order of the sign in work

The site is built first, because the MCP
server needs a real `/oauth/check` to prove anything outside the
tests. Then this app, on the branch `dev`:

| Step | What the coder builds | Proved by |
|---|---|---|
| M1 | In one change: `caller.ts`, the gate, MCP at `/`, the metadata path, 405 on GET, `planAccess.ts`, `open_events` in `db.ts` and in every SQL text, `paperAccess.test.ts`, the caller in the usage event and in `request_tool`, `SITE_ADDRESS` and `MCP_ADDRESS` in `vars`, `env.dev` in `wrangler.jsonc`, then `bun run types`. The fake check server. `scripts/tryLocal.ts` and `test/mcpClient.ts` send a token. | `make check`, with the tests of section 11 |
| M2 | `AGENTS.md` and `README.md` of the app. The rules "the only outgoing request is the log post" and "`POST /mcp`" change. | `make check` |

M1 stops two things: the path `/mcp`, and every call with no token.
The owner said yes to this on 26 December 2026. At that time no
server was deployed, so the only users of both were the local scripts
`bun run dev:local` and `bun run try:local`.

**What the tests cannot prove.** These need the real deploy:

- that the MCP Worker reaches `/oauth/check` of the test site, through
  the exception to the IP rule;
- the two custom domains;
- what each of the seven AI tools sends. The owner tests this with the
  real tools (item 7.4 of `docs/site-production-todo.md`).

### 6.16 Not in the sign in work

- The limits of 6.7 to 6.10 (item 4.5 of
  `docs/site-production-todo.md`). They are a piece of work of their
  own, and they are built. The sign in gives them what they need: a
  real account ID and a real plan for every call.
- The work on personal data (item 4.7): a way to delete the data of a
  person, and the email address in the answer of `request_tool`.
- A stream that stays open, for alerts (item 4.4). The rule for it is
  agreed, and the check answer already has what it needs,
  `ends_at_unix_s` and `plan`: the server closes a stream at
  `ends_at_unix_s`. While a stream is open, the server makes the check
  call again every 5 minutes, and closes the stream when the answer
  is `{"active": false}` or the `plan` changed.

## 7. Deploy

### 7.1 Cost report script

`bun run cost:report -- --month 2026-11 --workers-bill 5.00 --d1-bill 0 --r2-bill 0 --search-bill 0 --fixed equal`

The script is not built. It reads `mcp_usage_monthly` (6.5), the rows
of one `environment`, and prints one row for each caller:

```
caller cost = (caller calls    / total calls)    x Workers bill
            + (caller rows     / total rows)     x D1 bill
            + (caller objects  / total objects)  x R2 bill
            + (caller searches / total searches) x search bill
```

The table holds the calls, the rows and the objects of each caller,
and their totals in the `*` row. The searches of the last line are
the vector queries, `vector_query_count`. The table gets that column
with search (6.10).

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

1. Make the Vectorize index and its four metadata indexes (5.14).
2. Make the database `govbase-mcp-usage` and its table. The README
   has this step already (6.14).
3. Put in the secrets: `LINK_SIGNING_SECRET` and `IP_HASH_SALT`.
4. Deploy with `wrangler deploy`.

The README also explains how to run the cost report, how to change
the model (5.7), and the known limit: no keyword search. It explains
already how to change the limits and the budgets, under "Change a
limit".

## 8. Measurements

Phase 1. Do this when the pipeline has filled the live database. Run
at a time when no pipeline run is live: check the newest rows of
`runs` first.

1. Count, and report: papers, meetings, institutions, and the rows of
   `links`. Report the 50th, 99th and largest size of a document file,
   in bytes and in words, and the largest scan file.
2. Count the passages that the rule of 5.3 makes, and the tokens of
   their embedded text. This is a part of step 0 of 5.14. Report the
   cost of 5.8 again with these numbers.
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
`rows_read` and the vector queries of one call with no filter, one
with a list of institutions, one with a date range, one with the sort
`newest`, and one as a free caller. A search reads nothing from R2.
Measure the first page of `list_meetings` too: with no input, with a
date range, with one institution, and with 50 institutions. The same
pass marks. 5.15 lists what else only the test server can prove.

## 9. Config

New values in `wrangler.jsonc` under `vars`, and new secrets put in
with `wrangler secret put`:

| Name | Default | Secret |
|---|---|---|
| `EMBED_MODEL` | `@cf/google/embeddinggemma-2` | no |
| `EMBED_DIMENSIONS` | the size, `256` or `768`. Not decided (5.2). | no |
| `VECTOR_QUERY_ROW_COUNT` | the size × 10: `2560` or `7680` (5.12) | no |
| `SEARCH_SNIPPET_WORDS` | `100` | no |
| `SITE_ADDRESS` | live `https://govbase.co.uk`, test `https://dev.govbase.co.uk` | no |
| `MCP_ADDRESS` | live `https://mcp.govbase.co.uk`, test `https://mcp-dev.govbase.co.uk` | no |
| `TOOL_CHECK_KEY` | none | yes |
| `LINK_TTL_SECONDS` | `900` | no |
| `PUBLIC_BASE_URL` | (the deployed URL) | no |
| `ENVIRONMENT` | live `production`, test `dev` | no |
| `LINK_SIGNING_SECRET` | none | yes |
| `IP_HASH_SALT` | none | yes |

`ENVIRONMENT` says which server this is (6.11). The two caps of
`request_tool`, `TOOL_REQUEST_DAILY_CAP` and
`TOOL_REQUEST_MONTHLY_CAP`, are in `vars` already.

The three budgets of rows read (6.9) are in `vars` already:

| Name | Value |
|---|---|
| `MONTHLY_ROWS_READ_BUDGET` | `15000000000` |
| `FULL_MONTHLY_ROWS_READ_BUDGET` | `1500000000` |
| `FREE_MONTHLY_ROWS_READ_BUDGET` | `150000000` |

Each has the same value at the top of `wrangler.jsonc` and in
`env.dev`. When a value is missing or is not a whole number above 0,
`src/lib/config.ts` uses the value of this table.

The calls of a minute (6.8) are not `vars`. They are in `ratelimits`
of `wrangler.jsonc`: `FULL_CALLS` with the `limit` 120, and
`FREE_CALLS` with the `limit` 30.

`SITE_ADDRESS`, `MCP_ADDRESS` and `TOOL_CHECK_KEY` are for the sign
in (6.13). Each has one value in `env.dev` and one for the live
Worker.

The new bindings are `AI` and `VECTORS` (5.6), and the rate limits
of 6.8 that are not built. `VECTORS` names the index
`govbase-papers-gemma2-<size>` (5.2). The bindings `MCP_USAGE`,
`FULL_CALLS` and `FREE_CALLS` are in `wrangler.jsonc` already.

The pipeline config gets the `embed` part and the secret
`secrets.embed.apiToken` (5.5).

## 10. New files

```
apps/mcp/
  src/
    tools/searchPapers.ts   search_papers (5.6)
    tools/listMeetings.ts   list_meetings (5.10). It takes the place of
                            tools/listMeetingsByInstitution.ts
    lib/search.ts           the search helper: embed a question, query the
                            index, get records by their IDs
    lib/caller.ts           the Caller type and checkToken (6.3)
    lib/tokenGate.ts        the gate (6.3)
    lib/resourceMetadata.ts the file of 6.1
    lib/planAccess.ts       the plan texts and assertMeetingIsOpen (6.4)
    lib/links.ts            sign and check download links
    lib/callLimit.ts        the calls of a minute (6.8), built
    lib/budget.ts           the budget of a month and the SQL of
                            mcp_usage_monthly (6.9, 6.10), built
    documents.ts            the /documents/ route
  scripts/                  cost:report
  migrations/tool-requests/ the table tool_requests (6.5), built
  migrations/mcp-usage/     the table mcp_usage_monthly (6.5), built, and
                            the file 0002 for vector_query_count (6.10)
  test/paperAccess.test.ts  the guard test of the free plan (6.4)
  test/callLimit.test.ts    the tests of the calls of a minute, built
  test/budget.test.ts       the tests of the budget and the usage, built
  test/                     the fake check server (6.13)
```

```
apps/pipeline/
  src/infrastructure/
    createEmbeddingClient/  the Workers AI call (5.5)
    createVectorIndex/      the upsert and the delete by IDs (5.5)
    createEmbedStore/       the table embeddings (5.5)
  the step buildEmbedStep, in the layout of the other steps (5.5)
  a store tool that counts passages and words (step 0 of 5.14)

apps/parser-sdk/
  the function that cuts passages with the scan words (5.3)
```

Each new file follows the layout and the names of its app.

## 11. Tests

Each app's `make check` must pass. Write tests for at least these.

**The passages with scan words (parser SDK):**

- Each offset is the start of a line of the document file, also for a
  passage inside the scan words of a page.
- A scanned paper gives passages with words.
- The function gives the same four values as `readPassages`.
- The sizes come from the arguments. The SDK holds no size.

**The index by date (pipeline):**

- The list store makes `events_by_date`.

**The `embed` step (pipeline):**

- A paper with no row is due. A paper whose hash, current scan,
  newest meeting or model changed is due. A change of the date or of
  the institution of the newest meeting makes it due. A paper with no
  change is not embedded again.
- The newest meeting is the one that `readListedPapers` gives.
- The embedded text has the form of 5.3.
- Each vector ID is the paper ID as base64url, a dot and the passage
  number, and the paper ID can be read back from it.
- The metadata has each field of 5.4. `event_day` and `event_year`
  are left out for a meeting with no date. `shard` is 0 to 63, and
  the same for all passages of a paper. `text` is at most 6,000
  bytes, and is never cut inside a character.
- A paper with fewer passages than before loses the vector records
  with the higher numbers.
- A paper that is no longer a paper loses its vector records and its
  row.
- A model change makes every paper due.
- The row of a paper is saved only after its upsert. A run after a
  failed run takes only the papers with no good row.
- The retry rule counts the tries as `parse` does.
- The step keeps its calls under `embed.mostCallsPerMinute`.
- The table `embeddings` has the columns of 5.5, each with a singular
  name.
- The chain of the VPS runs `embed` after `ocr`.

**`search_papers`:**

- A normal call; the filter with one institution and with a list of
  institutions; a list of more than 50 is refused; the date filters;
  a meeting with no date is left out by a date filter.
- The query asks for 100 results with no metadata. The filter of a
  free caller has `event_year` equal to 2023.
- Only the best passage of each paper is kept. `match_count` counts
  the passages of the paper. The results come in the order of
  `score`.
- With the sort `newest`, the same papers come in the order of their
  meeting date, newest first. A meeting with no date comes last.
- The default `limit` is 20, and the maximum is 50.
- `next_cursor` gives the next page with no paper twice. It is `null`
  at the end. A cursor with other inputs is refused.
- Each result has the `source_url` of the paper in its newest
  meeting.
- A free caller gets only papers of meetings in 2023, also when a
  vector record is wrong. A free caller whose dates leave no day of
  2023 gets the plan text.
- A paper whose hash changed is dropped. A paper that is no longer a
  paper is dropped.
- The snippet has the heading and the first 100 words of the passage.
- The cursor of a result opens `get_paper` at the place of the
  passage.
- An unknown institution, and bad input, give clear errors.
- The output passes its `outputSchema`.
- The `search` helper has no method that writes to the index, and no
  file in `src/` but the helper names `AI` or `VECTORS`.
- A search reads no file from R2.
- Deep paging (step M6), with a fake that holds more than 100
  passages: no result twice, none lost, and the right order.

**`list_meetings`:**

- With no `institution_ids`, the meetings of all institutions come
  newest first, each with its institution, its title, its date and
  its paper count. A meeting with no paper is left out.
- With `institution_ids`, only the meetings of those institutions
  come. A list of more than 50 is refused. An unknown ID gives a
  clear error.
- `sort: oldest` gives the oldest first. A meeting with no date comes
  last with `newest`, and first with `oldest`.
- The date filters, the limit, and a cursor that reads on from the
  last meeting of a page.
- The query plan uses `events_by_date` with no `institution_ids`, and
  `events_by_source` with them.
- A free caller gets only the meetings of 2023, and the plan text by
  the rule of 6.4.
- Bad input gives a clear error, and the output passes its
  `outputSchema`.
- `list_meetings_by_institution` is gone: no tool, no name in the
  server instructions or in `request_tool`.

**Search in the budget (5.12):**

- A call adds its vector queries to `vector_query_count`, in the row
  of the account and in the total row.
- An account stops when its rows read, plus its vector queries ×
  `VECTOR_QUERY_ROW_COUNT`, reach its budget.
- The migration file `0002` works on a table that has rows.

**The sign in of AI tools:**

- A POST to `/` with no token gives 401 with the header of 6.1.
- A token for another resource gives 401.
- When the site cannot be reached, is slow, or answers with another
  status or another shape, the server gives 503.
- A full caller, a free caller and a caller with the plan `none`: the
  table of 6.4.
- The file `/.well-known/oauth-protected-resource`.
- A GET of `/` gives 405 with the text of 6.1. The path `/mcp` gives
  404.
- The `db` helper refuses a statement that starts with `WITH`.
- A free caller gets an empty list of meetings, and not the plan text,
  when a full account would get an empty list too (6.4).
- The schema of the check answer passes the four example bodies of
  6.2.
- The usage event has the `accountId` and the plan of the caller.
- `test/paperAccess.test.ts`, with its three rules (6.4).

**`list_institutions`.** These tests are built, in
`test/tools/listInstitutions.test.ts`:

- `name_contains` finds an institution by a part of its name, in any
  case, and by the official name in the slug.
- `total_count` is 0 when nothing matches. It is the total of the
  matches on each page.
- A free caller finds only what its plan can read.
- An empty text and a very long text are refused. `%`, `_`, a quote
  and SQL are plain text.
- A call reads no more rows for many words, for a page or for a total
  than for the plain list.

**The limits (6.7 to 6.10).** These tests are built, in
`test/callLimit.test.ts`, `test/budget.test.ts` and
`test/readOnly.test.ts`:

- A full account can make 120 calls in a minute and a free account
  30, on both servers. The next call is stopped, and the limit opens
  again after the minute.
- Each limit of each server counts apart. All tools count together,
  `request_tool` too.
- A stopped call is recorded as `rate_limited`, and it reads no row
  of D1. An account with no plan is not counted.
- When the count fails, the call goes through with one log line.
- Each call adds its numbers to the row of the account and to the
  total row, also when the tool gave an error.
- At the budget of an account, every tool but `request_tool` stops
  for that account, and no other account is stopped. At the total
  budget, `get_paper` stops for every account, and no other tool
  stops. When both are reached, the account gets the text of its own
  budget. Just below a budget, the tools work. They open again in the
  next month.
- A call that the budget stopped is recorded as `budget_blocked`, and
  adds nothing to the usage.
- The rows of the test server never count for the live server, and
  the other way.
- The three budgets come from the settings.
- The usage of an account is read once a minute, and never for
  `request_tool`.
- When the usage cannot be read or written, the call works, with one
  log line.
- The table `mcp_usage_monthly` has the columns of the README, each
  with a singular name. It refuses an `environment` that is not a
  known one. It is read and written by its key.
- Only `lib/budget.ts` and `lib/toolRequests.ts` hold a write
  statement, and only `tracked.ts` names `MCP_USAGE`.

**The limits that are not built:**

- `/documents/`: a good link, a bad signature, an expired link, a
  paper with a current scan, and a blocked download.
- A request body larger than 100 KB gets HTTP 413.

**The tool requests (6.11).** These tests are built:

- A new request is saved with the status `new`. The repeat rule gives
  the first `request_id` back, and it comes before the daily cap.
- The daily cap counts one caller and today only. The monthly cap
  counts all callers and this month only.
- Many calls at the same moment save one request, and never pass a
  cap.
- The requests of the test server stay out of the limits of the live
  server, and the other way.
- The table refuses an `environment` and a `status` that are not
  known ones. A wrong `ENVIRONMENT` stops the server: it answers no
  request at all.
- The table has the columns of the README, each with a singular name.
  Each part of the save uses an index.
- The source holds one SQL text that writes, and it writes only to
  `tool_requests`. The requests helper works for `request_tool` and
  refuses every other tool.
- The scripts use the store on the local computer unless an
  environment is given. They list and set only the requests of one
  environment, and name a damaged request by its ID.

## 12. Done means

- `make check` passes in `apps/mcp`, in `apps/pipeline` and in
  `apps/parser-sdk`.
- The owner's `wrangler deploy` works, and an MCP client can list and
  call the six tools at `/`, with a token: `search_papers`,
  `list_institutions`, `list_meetings`, `list_papers_by_meeting`,
  `get_paper` and `request_tool`.
- The README of each app describes what was built.
- You gave me the numbers of section 8, and I accepted them.

## 13. Do not do these things

- Do not add tools that are not in this file.
- Do not write to a pipeline table or a pipeline file from the server.
- Do not add an index or a column to a pipeline table without a yes
  from the owner. The pipeline adds it, in its own schema list. The
  owner agreed to one index, `events_by_date`, and to one table,
  `embeddings`.
- Do not write to the Vectorize index from the server.
- Do not copy paper text into D1 or into new R2 files. The one copy
  is the text of each passage in its vector record, which the
  pipeline writes (5.4).
- Do not make the Vectorize index, and do not write a size into a
  config file, before the owner gives the size (5.2).
- Do not add a reranker, and do not use Cloudflare AI Search (5.11).
- Do not keep `list_meetings_by_institution`, or its name, beside
  `list_meetings` (5.10).
- Do not add a model that writes text. The embedding model of section
  5 is the only model.
- Do not add sessions or other state between requests. The usage
  numbers that `budget.ts` keeps for 60 seconds are the one exception
  (6.9).
- Do not answer an MCP request that has no valid token.
- Do not guess a plan. When the check call fails, answer 503.
- Do not read a table of the site, and do not give, make or store a
  token on the server.
- Do not build a deploy workflow for `apps/mcp`.
- Do not give out direct R2 links.
- Do not send a request to a council's site, or to any address of a
  source in the D1 `sources` table or its `source_sites` table.
- Do not add a paid service other than those of section 3, or a
  service outside Cloudflare.
- Do not change a decision of `docs/mcp-decisions.md` without asking
  me. If a decision cannot work, stop and explain why.

## 14. Decisions agreed with the owner

The decisions of the owner are in `docs/mcp-decisions.md`. That file
is the one list: what is decided, on which date, and what is not
decided yet. This file holds no list of its own. When the owner
decides something about the server, add it to that file on the same
day, and change this file to match.

## 15. Open questions

`docs/mcp-decisions.md` has the same questions, under "Not decided
yet". When the owner answers one, remove it here and there, and write
the answer in both files.

1. On the free plan, a name search for a council with no meeting in
   2023 gives a `total_count` of 0, with no word about the full plan.
   Is that right?
2. Keyword search (5.9). It waits. The owner decides after meaning
   search is live, and after more rows in `govbase-tool-requests`.
3. The order of the phases (section 2). This draft puts search before
   the download route and the last limits, so the first public
   version has search.
4. The size of the model: 256 or 768 (5.2). It waits for the test of
   step 0 (5.14). If 256 finds the same papers, the size is 256. If
   not, it is 768.
5. The passage size, and the title line in the embedded text (5.3).
   The start is 300 words. Step 0 tests 200, 300 and 500 words.
6. Deep paging, step M6 (5.6 and 5.14): build it now, with the rest
   of `search_papers`, or later? The `shard` field is in the index in
   both cases.
7. The numbers of the limits that are not built: the limit of
   `request_tool` in a minute, and the limit of downloads (6.8).
8. Where the server runs later, if not on the Worker (6.1).
9. How the cost report shares fixed costs: `equal` or `usage` (7.1).
10. The description of `list_meetings`, and the new sentences of the
    server instructions (5.13).
11. The description of `search_papers` (5.13).
12. The two words of `sort` in `search_papers`: `relevance` and
    `newest` (5.13).

## 16. Not checked for this draft

For search, the list is in 5.17, and 5.15 has what only a real deploy
can prove.

- The live counts of papers and meetings. Phase 1 measures them.
- The Workers limits on CPU time and memory for one call.
- Whether MCP clients ask the user before each call of a tool that is
  not read-only.
- The limits on a deployed server. The test server is deployed
  without them. No real AI tool has met a limit, and the Rate Limiting
  binding has run only in the local Workers runtime.

For the sign in of AI tools, only a real deploy can prove these:

- Whether a call from the MCP Worker to the custom domain of the test
  site meets the IP rule of the test site at all (6.14).
- Which of the seven AI tools sends `resource`, and what each one
  sends as its name and its return address. Nobody has tested this.
