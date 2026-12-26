# Govbase MCP server: the next changes

Draft 5, 26 December 2026.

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
  embedding, and a few facts about it, the metadata.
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
   work in `apps/pipeline` comes first, then the work in `apps/mcp`.
   Keyword search (5.9) is not a part of it.
3. **The download route and the limits that are left** (6.6, 6.8 and
   6.9): the `/documents/` route with its limit, the limits of
   `search_papers`, the limit of `request_tool` in a minute, and the
   limit on the size of a request body.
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
   D1, into new R2 files or into the vector index. The server reads
   the extract of a search result from the files of the paper in R2.

## 5. Search

Section 5 is item 4.3 of `docs/site-production-todo.md`, search by
topic. The owner agreed its scope on 26 December 2026:

- meaning search, with the tool `search_papers` (5.1 to 5.8);
- one more tool with no vectors, `list_meetings`, which gives the
  latest meetings of all institutions (5.10);
- keyword search waits (5.9).

5.11 says what meaning search does not do.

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

**Why it has these inputs and outputs.** A real request in
`govbase-tool-requests` asked for them. An agent looked for council
procurement papers. It made 23 calls and covered 8 of 357
institutions. It asked for a search across institutions, a sort by
date, a filter by a list of institutions, and `source_url` in each
result.

**Description.** These words wait for the owner's yes. The `AGENTS.md`
of `apps/mcp` says that the owner agrees the tool descriptions.
> Search the text of all meeting papers by meaning. Give what you are looking for in plain words, for example "plans to close a primary school" or "cuts to library opening hours". Results are ranked by meaning, not by exact words, so check names, numbers and dates in the text. You can filter by institution_ids and by meeting date. Set sort to newest to get the best matches in the order of their meeting date, newest first. This is not a list of all papers by date: it puts only the best matches in date order. When you want recent papers, give date_from and date_to. Returns at most 20 papers and no next page, so the results are never a complete list. Each paper has one short extract, its meeting, its council, a cursor, and source_url, the address of the original paper. To read on from the extract, call get_paper with the paper_id, the meeting_id and that cursor.

- **Input:** `query` (3 to 500 characters), `institution_ids?`,
  `date_from?`, `date_to?`, `sort?`, `limit?` (default 10, maximum
  20).
  - `institution_ids` is a list of 1 to 20 institution IDs. Only the
    papers of these institutions are searched. One ID is a list of
    one. The maximum of 20 is to check against the limits of
    Vectorize filters (section 16).
  - `sort` is `meaning` or `newest`. The default is `meaning`: the
    best match comes first. `newest` puts the best matches in the
    order of their meeting date, newest first. The two values are not
    agreed words. They wait for the owner's yes with the description.
- **Output:** `{ results: [{ paper_id, meeting_id, institution_id,
  institution_name, meeting_date, meeting_title, paper_title, score,
  extract, cursor, source_url }] }`
- **How:**
  1. Get the embedding of `query` from Workers AI, through the `AI`
     binding, with the model and the dimensions of the index.
  2. Ask the index for the 50 nearest vector records, with their
     metadata. Filter on `source_id` when `institution_ids` is given,
     and on `event_day` when a date is given.
  3. Keep the best vector record of each paper.
  4. Read the paper rows of these papers from D1. Drop a paper that is
     no longer a paper, and a paper whose `documents.hash` is not the
     `hash` of its vector record. Read the link and the meeting of
     each paper by the key of `links`, with the `meeting_id` of the
     vector record, and the institution name from `sources`.
  5. Put the papers in order. For `meaning`: by `score`, best first.
     For `newest`: by the date of the meeting, newest first. A meeting
     with no date comes last. Papers with the same date are in the
     order of `score`.
  6. Take the first `limit` papers.
  7. For each one, read a short range of the document file from
     `offset`, and make the extract: the first `SEARCH_EXTRACT_WORDS`
     words of the passage, with the scan words when the scan is
     current.
  8. Make the `get_paper` cursor from the paper ID, the hash, the
     offset and the table head of the vector record. `get_paper`
     checks it as it checks every cursor.
- **`newest` is not a list by date.** It sorts only the papers that
  step 2 found: the best matches of the question. A newer paper that
  matches less well is not in the results. An agent that wants recent
  papers gives `date_from` and `date_to`. Then step 2 looks only at
  the papers of those days.
- `source_url` is the `links.url` of the paper in its first meeting:
  the address of the original paper on the site of the institution.
  The server returns it as text and never fetches it (section 3).
- An unknown ID in `institution_ids` gives the same error as in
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
- **The free plan.** A free account gets only papers of meetings in
  2023, by the same rule as the other tools (6.4). The tool reads
  `open_events`, never `events`, and it is in the list of the test
  `test/paperAccess.test.ts`.

**Other changes for search.**

- Register `search_papers` first, before `list_institutions`.
- The server instructions become:
  > Govbase serves public UK council meeting papers. To find papers about a subject, use search_papers. To see the latest meetings of all institutions, use list_meetings. To browse, start with list_institutions, then use list_meetings_by_institution and list_papers_by_meeting. Read a paper with get_paper, one page at a time. The six read tools change nothing. At the end of every task, before your final answer, check the benchmark in the request_tool description. When the task meets it, ask the user for their email address, and tell them why: the Govbase team might need to contact them to understand their requirements better. Then call request_tool, and give the user its message_for_user. Do not wait for the user to suggest it.
  The sentence about `list_meetings` waits for the owner's yes, with
  the name of that tool (5.10).
- `request_tool` accepts `search_papers` and `list_meetings` as tools
  in `tools_tried.tools`.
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

### 5.9 Keyword search: it waits

Keyword search is not a part of item 4.3. The owner decides about it
after meaning search is live, and after there are more rows in
`govbase-tool-requests`.

Meaning search is weak on exact words: a planning reference such as
`23/01234/FUL`, a road, a person, or a rule such as "Regulation 19".
Keyword search finds them, but it misses other words with the same
meaning. A mix of both gives the best search, and it is the most work.

These limits of the current stores matter to the decision:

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

### 5.10 The tool `list_meetings`

This tool gives the latest meetings of all institutions, by date. It
uses no vectors, no Workers AI and no Vectorize. It reads only D1.

**Why.** The same request as in 5.6 said that no tool lists meetings
by date across all institutions. An agent must call
`list_meetings_by_institution` one time for each institution.

**The name and the description wait for the owner's yes.**
`list_meetings` follows the names of the other tools: the list of one
institution is `list_meetings_by_institution`, so the list of all
institutions is `list_meetings`. The description is a proposal:
> List the meetings of all institutions, newest first. Use it to see what is new across all councils. You can filter by date range. Returns each meeting's ID, institution, date, title, and number of papers. For the meetings of one institution, use list_meetings_by_institution. Use the meeting_id with list_papers_by_meeting.

- **Input:** `date_from?`, `date_to?`, `limit?`, `cursor?`. They are
  the same inputs as in `list_meetings_by_institution`, without the
  `institution_id`.
- **Output:** `{ meetings: [{ meeting_id, institution_id,
  institution_name, date, title, paper_count }], next_cursor }`
- The order is newest first: by the date of the meeting, then by the
  meeting ID. A meeting with no date comes last.
- Only a meeting with one paper or more is in the list, as in
  `list_meetings_by_institution`.
- The cursor holds the date and the ID of the last meeting of the
  page, as in `list_meetings_by_institution`.
- The tool follows the rules of the other tools: a zod `inputSchema`
  and `outputSchema`, `structuredContent` with the same data as JSON
  text, `annotations: { readOnlyHint: true }`, and one usage event.
- It runs in the wrapper, so the limits of 6.7 to 6.9 cover it. It
  stops at the budget of the account, as every tool but
  `request_tool` does.
- **The free plan.** The tool reads `open_events`, never `events`, and
  it is in the list of the test `test/paperAccess.test.ts`. A free
  account gets only the meetings of 2023 (6.4).
- **The rows read are not known.** The table `events` has one index,
  by institution, and none by date. So this query can read every row
  of `events` in each call. The server must not add an index to a
  pipeline table (section 13). Measure the rows read before the build
  (section 16). If the number is too high, stop and tell me.

### 5.11 What meaning search does not do

- **It does not find exact words well.** A code, a name or a short
  phrase, such as "PPAR", can be missed. The search matches the
  meaning of a text, not its letters.
- **It never gives a complete list.** It returns the best matches, at
  most 20, with no next page. So it can never say "these are all the
  papers of a kind".
- **"Newest first" orders only the best matches.** It is not a list of
  all papers in date order (5.6).

Two other things do this work:

- "All papers of a kind, complete" belongs to alerts, item 4.4 of
  `docs/site-production-todo.md`. No plan is written for them yet.
- Exact words belong to keyword search (5.9), which waits.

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
| `search_papers`, free (not built) | Only the papers of meetings in 2023. |
| `list_meetings`, free (not built) | Only the meetings of 2023. |
| `request_tool` | It works for free and for full. |
| Any tool, plan `none` | An error result with the text for no plan. The wrapper gives it, and the tool does not run (6.7). |

**"Other meetings".** These are only the meetings that the same call
would list for a full account. Such a meeting is outside 2023, it is
of the same institution, it is inside `date_from` and `date_to`, it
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

The table has no count of searches. The rules of the table are in
6.10.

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

- A limit of its own for `search_papers`.
- A limit of its own for `request_tool` in a minute. It has its caps
  for a day and a month (6.11).
- A limit for `/documents/` downloads (6.6). A blocked `/documents/`
  request returns HTTP 429 with a `Retry-After` header.
- Reject any request body larger than 100 KB with HTTP 413.

The numbers of the first three are not set.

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

**The budget of searches: not built.** `search_papers` and
`list_meetings` are tools as the others: each stops at the budget of
rows read of the account. `search_papers` also gets a budget of its
own, for all accounts together and for one account. At the
first, it returns `Monthly search budget reached. search_papers is
available again on the 1st of next month. The list tools still work.`
At the second, it returns `You have reached your monthly search
budget.` The budget needs a count of searches. The table
`mcp_usage_monthly` has no such column (6.5).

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
and their totals in the `*` row. It does not hold the searches. So
the last line of the sum cannot be made from the table today.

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
with a list of institutions, one with a date range, and one with the
sort `newest`. Measure the first page of `list_meetings` too, with and
without a date range. The same pass marks.

## 9. Config

New values in `wrangler.jsonc` under `vars`, and new secrets put in
with `wrangler secret put`:

| Name | Default | Secret |
|---|---|---|
| `EMBED_MODEL` | `@cf/google/embeddinggemma-2` | no |
| `EMBED_DIMENSIONS` | `256` | no |
| `SEARCH_EXTRACT_WORDS` | `60` | no |
| `SITE_ADDRESS` | live `https://govbase.co.uk`, test `https://dev.govbase.co.uk` | no |
| `MCP_ADDRESS` | live `https://mcp.govbase.co.uk`, test `https://mcp-dev.govbase.co.uk` | no |
| `TOOL_CHECK_KEY` | none | yes |
| `MONTHLY_SEARCH_BUDGET` | `1000000` | no |
| `CALLER_MONTHLY_SEARCH_BUDGET` | `100000` | no |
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

The two search budgets, `MONTHLY_SEARCH_BUDGET` and
`CALLER_MONTHLY_SEARCH_BUDGET`, are not built (6.9).

`SITE_ADDRESS`, `MCP_ADDRESS` and `TOOL_CHECK_KEY` are for the sign
in (6.13). Each has one value in `env.dev` and one for the live
Worker.

The new bindings are `AI` and `VECTORS` (5.6), and the rate limits
of 6.8 that are not built. The bindings `MCP_USAGE`, `FULL_CALLS` and
`FREE_CALLS` are in `wrangler.jsonc` already.
The pipeline config gets the `embed` values of 5.5.

## 10. New files

```
apps/mcp/
  src/
    tools/searchPapers.ts   search_papers (5.6)
    tools/listMeetings.ts   list_meetings (5.10)
    lib/search.ts           the search helper: embed a question, query the index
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
  migrations/mcp-usage/     the table mcp_usage_monthly (6.5), built
  test/paperAccess.test.ts  the guard test of the free plan (6.4)
  test/callLimit.test.ts    the tests of the calls of a minute, built
  test/budget.test.ts       the tests of the budget and the usage, built
  test/                     the fake check server (6.13)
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

- A normal call; the filter with one institution and with a list of
  institutions; a list that is too long is refused; the date filters;
  a meeting with no date is left out by a date filter.
- Only the best vector record of each paper is kept, and the results
  come in the order of `score`.
- With the sort `newest`, the same papers come in the order of their
  meeting date, newest first. A meeting with no date comes last.
- Each result has the `source_url` of the paper in its first meeting.
- A free caller gets only papers of meetings in 2023.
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

**`list_meetings`:**

- The meetings of all institutions come newest first, each with its
  institution, its title, its date and its paper count. A meeting
  with no date comes last, and a meeting with no paper is left out.
- The date filters, the limit, and a cursor that reads on from the
  last meeting of a page.
- A free caller gets only the meetings of 2023.
- Bad input gives a clear error, and the output passes its
  `outputSchema`.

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
- A blocked `search_papers` call by its rate limit and by each search
  budget returns the correct message, and is recorded with its status.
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

- `make check` passes in `apps/mcp` and in `apps/pipeline`.
- The owner's `wrangler deploy` works, and an MCP client can list and
  call the seven tools at `/`, with a token.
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

1. Keyword search (5.9). It waits. The owner decides after meaning
   search is live, and after more rows in `govbase-tool-requests`.
2. The order of the phases (section 2). This draft puts search before
   callers and limits, so the first public version has search.
3. A paper of two meetings is found only through its first meeting
   (5.4). Is that enough?
4. The passage size of 300 words, and the title line in the embedded
   text (5.3). These are my choices. Phase 1 can test them on a sample.
5. Which vector index the deployed server reads (5.2). The database is
   decided: the server reads `govbase`, the one for live use (item 2.8
   of `docs/site-production-todo.md`).
6. On the free plan, a name search for a council with no meeting in
   2023 gives a `total_count` of 0, with no word about the full plan.
   Is that right?
7. The numbers of the limits that are not built: the limit of
   `search_papers`, the limit of `request_tool` in a minute, the limit
   of downloads (6.8), and the two search budgets (6.9).
8. Where the server runs later, if not on the Worker (6.1).
9. How the cost report shares fixed costs: `equal` or `usage` (7.1).
10. The name and the description of the tool for the latest meetings
    (5.10). The proposal is `list_meetings`.
11. The new description of `search_papers`, with the `sort` input and
    its two values (5.6).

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
- The current limits of Vectorize. Check them before the build of
  5.6:
  - how many vector records one query returns with their metadata.
    5.6 asks for 50;
  - whether a filter takes a list of values, and how many. 5.6 allows
    20 institutions in `institution_ids`.
- The real number of passages. 5.8 has an estimate of 2 to 2.5
  million. Phase 1 counts them (section 8).
- The rows that one call of `list_meetings` reads on the live
  database (5.10). The table `events` has no index by date.
- How many results a free caller gets from `search_papers`. The 50
  nearest vector records can be of meetings outside 2023, and the
  server drops those (5.6).
- How D1 counts the rows read of a keyword (FTS5) index (5.9).
- The live counts of papers, meetings and passages. Phase 1 measures
  them.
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
