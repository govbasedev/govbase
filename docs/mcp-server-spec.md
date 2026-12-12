# Build prompt: Govbase MCP server

Draft 3, 11 December 2026.

You are going to build a public MCP server. It serves civic meeting
papers to AI agents. Read all of this file before you write code.

When you report to me, use short sentences and plain words.

Words used in this file:

- **MCP**: Model Context Protocol. A standard way for an AI agent to
  call tools on a server.
- **Worker**: a small program that runs on Cloudflare.
- **D1**: the Cloudflare database. It is SQLite. Govbase has one,
  named `govbase`.
- **R2**: the Cloudflare file store. Govbase has one bucket, named
  `govbase`.
- **Binding**: the name a Worker uses to reach a D1 database, an R2
  bucket, or another Cloudflare service.
- **Pipeline**: the Govbase app in `apps/pipeline`. It lists, reads,
  parses and scans the papers. It writes the tables and the files that
  this server reads.
- **Paper**: a document that a meeting links to, other than the
  meeting page itself, with a finished parse.
- **Document file**: the file in R2 that holds the whole text of one
  paper, as markdown.
- **Scan file**: the file in R2 that holds the words that OCR found on
  the scanned pages of one paper.
- **Page**: the part of the text of a paper that one `get_paper` call
  returns, of about 500 words.
- **Cursor**: an opaque text that a tool returns as `next_cursor`. The
  agent sends it back to get the next page.
- **Offset**: a place in a file, counted in bytes from the start.

---

## 0. Before you write code

### 0.1 The decisions are made

Section 16 lists the decisions. Do not change one without asking me.

### 0.2 Check the current docs

Some of these APIs are new. Do not rely on memory. Read these pages
first, and follow them if they disagree with this file. Tell me about
each disagreement.

- MCP TypeScript SDK v2 index: https://ts.sdk.modelcontextprotocol.io/v2/llms.txt
- SDK v2 tools: https://ts.sdk.modelcontextprotocol.io/v2/servers/tools.md
- SDK v2 on Workers: https://ts.sdk.modelcontextprotocol.io/v2/serving/web-standard.md
- SDK v2 state and scaling: https://ts.sdk.modelcontextprotocol.io/v2/serving/sessions-state-scaling.md
- Cloudflare docs for: D1, D1 limits, R2 Workers API, R2 jurisdictions
  (the `govbase` bucket is in the EU jurisdiction), Workers limits
  (CPU time and subrequests for one call), Workers Analytics Engine,
  the Workers Rate Limiting binding, and ranged reads of the R2
  binding.

### 0.3 Read the pipeline's stores

This server reads the pipeline's tables and files. It does not own
them. Read these parts of `apps/pipeline/README.md` before you write
code: **Sources**, **Stores**, **List store**, **Read store**,
**Parse store** and **OCR store**. They are the true shape of the data. If
they disagree with this file, they win. Tell me about each
disagreement.

Do not import code from `apps/pipeline`. Do not copy its files.

### 0.4 Work in phases

Stop at the end of each phase and report to me. Do not start the next
phase until I say so.

- **Phase 1:** the setup of `apps/mcp`, and the measurements of
  section 10.
- **Phase 2:** the four read tools, with tests.
- **Phase 3:** caller ID, auth, rate limits, the monthly usage table
  (9.4 B), budget guard, file route, and `request_tool` with its table
  (6.11). The usage events of 9.4 A were built early, after Phase 2:
  they send `none` as the caller fields until Phase 3.
- **Phase 4:** cost report script, README, deploy steps.

---

## 1. Purpose and hard limits

- The server gives AI agents read-only access to public civic meeting
  papers.
- One tool is not read-only: `request_tool` (6.11). An agent uses it
  to ask for a new tool. It writes one row to the server's own table
  `mcp_tool_requests`, and nothing else. This is the only exception to
  the read-only rule (section 16, decision 13).
- **Data size.** Measure it from D1 in Phase 1 (section 10). Plan for
  up to about 155,000 documents. The text in R2 is about 4 GB. Some
  papers are very long: the largest has more than 900,000 words.
- **Budget: the server must run inside the Cloudflare Workers Paid
  plan ($5 a month).** No other paid service. No one-time costs. Do
  not use Cloudflare AI Search, Vectorize, Workers AI, or any outside
  search service.
- **The plan is shared.** The pipeline uses the same D1 database, the
  same R2 bucket and the same plan. The server's share of the plan is
  in section 9.3.
- **Storage.** The server stores no file in R2. The server's own
  tables in D1 must stay below 2 GB. The whole `govbase` database must
  stay below the 10 GB limit of one D1 database.
- **The server never changes pipeline data.** It writes only its own
  tables (section 4.3), and only from Phase 3.
- **The server never sends a request to a council's site.** It only
  reads D1 and R2 through its bindings. It returns `source_url` as
  text and never fetches it. This follows the workspace rule that all
  traffic to a source goes through the deployed browser or relay.

## 2. Design rules

1. **The agent does all the inference. The server is exact.** No tool
   takes a plain-language question. No LLM runs on the server.
   `request_tool` takes plain text, but the server only checks its
   length and stores it. It never reads its meaning.
2. **No server-side Code Mode.** Use plain typed tools.
3. **Stateless.** Keep no memory between requests. No sessions.
4. Use MCP specification version `2026-07-28`.
5. **Read the pipeline's data in place.** Do not copy a paper or a
   file. The tools read the pipeline's tables and files directly. The
   server cuts the text of a paper into pages when it reads it, and
   stores no page.

## 3. Platform

| Part | Choice |
|---|---|
| App folder | `apps/mcp`, its own git repository, as every Govbase app |
| Language | TypeScript, strict mode |
| Runtime for scripts and checks | Bun, with a `Makefile` (`install`, `check`, `check-docs`) |
| Host | Cloudflare Workers |
| MCP SDK | Official TypeScript SDK v2 (`@modelcontextprotocol/server`), served with `createMcpHandler` |
| Schemas | `zod` version 4.2 or later |
| Database | The pipeline's D1 database `govbase`. Binding `DB`. |
| File store | The pipeline's R2 bucket `govbase`, EU jurisdiction. Binding `FILES`. |
| Usage events | Workers Analytics Engine. Binding `USAGE`. Dataset `mcp_usage`. |
| Rate limits | Workers Rate Limiting binding |
| Tests | Vitest with `@cloudflare/vitest-pool-workers`, run with `bun run test` |

The MCP endpoint is `POST /mcp`. Other routes: `GET /documents/:paper_id`
(section 8) and `GET /` (a short plain-text page that says what the
server is).

The Worker has no Cron Trigger and no queue, and it does not use the
parser SDK.

## 4. Data

### 4.1 What the pipeline holds

The server reads these. It never writes them.

| Table or key | One row or file is | Used for |
|---|---|---|
| `sources` | One source: `id`, `slug`, `name`, `nation`, `website`, `source_type`, `code_scheme`, `code`. A source with no row in `source_sites` is not listed, but it keeps its row. | Institution names. |
| `events` | One meeting: `id`, `title`, `event_date`, `source_id`. `source_id` is the source whose listing found the meeting. The index `events_by_source` is on `(source_id, event_date, id)`. | Meeting date and title, and the meetings of an institution. |
| `links` | One link from a meeting to a document: `event_id`, `document_id`, `title`, `url`, `position`. A document under two meetings has two rows. The primary key is `(event_id, document_id)`. There is no index on `document_id`, so a tool reads a link by its meeting first. | Paper title, agenda order, `source_url`, and the meeting of a paper. |
| `documents` | One document the parse step tried: `files_id`, `ok_run_id`, `sdk_version`, `hash`. | A paper has text when `ok_run_id` is not empty. `hash` checks a cursor (6.6). |
| `scans` | One document the OCR step tried: `files_id`, `ok_run_id`, `sdk_version`. | Whether the scan is current (4.4). |
| `documents/<paper_id>.md` in R2 | The whole text of the document, as markdown. | `get_paper` and `/documents/`. |
| `scans/<paper_id>.md` in R2 | The words of each scanned page of the document (4.4). It can be empty. | The scan words of `get_paper` and `/documents/`, when the scan is current. |

`files_id` is the paper ID. It is the same value as `links.document_id`.

`hash` is the lower-case hex SHA-256 of the UTF-8 bytes of the
document file. It is an empty text until the first finished parse.

The server never reads `runs`, `requests`, `files`, `source_sites`,
`list_request_parents`, or the files in `images/` and `files/`.

### 4.2 IDs

Keep the pipeline IDs.

- A paper ID is the document ID: 64 lower-case hex characters.
- A meeting ID is `events.id`.
- An institution ID is `sources.id`: a UUIDv7, with hyphens.

Check each ID with a pattern before you use it. A paper ID must match
`^[0-9a-f]{64}$`. Check the meeting ID form in the live data in
Phase 1, and tell me what it is.

### 4.3 The server's own tables

The server's own tables start with `mcp_`: `mcp_api_keys`,
`mcp_usage_monthly` and `mcp_tool_requests` (sections 7, 9 and 6.11).
They belong to Phase 3. Phases 1 and 2 make no table of the server.
The usage events (9.4 A) need no table: a deployed server writes them
to Analytics Engine, and a local server can send them to Grafana Cloud
Logs. `mcp_usage_monthly` (9.4 B) is still Phase 3.

```sql
CREATE TABLE mcp_api_keys (
  key_hash   TEXT PRIMARY KEY,               -- SHA-256 of the key, hex
  caller_id  TEXT NOT NULL UNIQUE,           -- for example k_7f3a
  label      TEXT NOT NULL,
  created_at TEXT NOT NULL,
  revoked_at TEXT
);

CREATE TABLE mcp_usage_monthly (
  month          TEXT NOT NULL,              -- for example 2026-11
  caller_id      TEXT NOT NULL,              -- '*' is the total for all callers
  calls          INTEGER NOT NULL DEFAULT 0,
  rows_read      INTEGER NOT NULL DEFAULT 0,
  objects_served INTEGER NOT NULL DEFAULT 0,
  object_bytes   INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (month, caller_id)
);

CREATE TABLE mcp_tool_requests (
  id               TEXT PRIMARY KEY,         -- crypto.randomUUID()
  created_at       TEXT NOT NULL,            -- ISO time, UTC
  caller_id        TEXT NOT NULL,            -- from resolveCaller (7.1)
  status           TEXT NOT NULL DEFAULT 'new', -- new, accepted, declined, built
  contact_email    TEXT NOT NULL,            -- personal data (9.4)
  tool_name        TEXT NOT NULL,            -- proposed_tool.name
  content          TEXT NOT NULL             -- JSON: the seven sections of 6.11
);

CREATE INDEX mcp_tool_requests_by_caller
  ON mcp_tool_requests (caller_id, created_at);
CREATE INDEX mcp_tool_requests_by_time
  ON mcp_tool_requests (created_at);
CREATE INDEX mcp_tool_requests_by_name
  ON mcp_tool_requests (tool_name, created_at);
```

Put them in `migrations/` and apply them with `wrangler d1
migrations`. The pipeline never touches a table with the `mcp_`
prefix.

Notes:

- Institution names are read from the pipeline's `sources` table, so
  the server keeps no copy of them.
- D1 does not hold the body text of the papers. R2 holds it.

### 4.4 How the server finds the text of a paper

This is the pipeline's rule. The site and the server use the same one.

- A document is a paper when `documents.ok_run_id` is not empty, and at
  least one row of `links` has its ID as `document_id` and an
  `event_id` that is not its own ID. The meeting page is not a paper.
- The text of a paper is its document file, `documents/<paper_id>.md`.
- The scan is current when `scans.ok_run_id` is not empty and
  `scans.sdk_version` equals `documents.sdk_version`.
- When the scan is current, the server reads the scan file,
  `scans/<paper_id>.md`. A scan file is small, so this is one read of
  the whole file.

```sql
SELECT d.hash,
  (s.ok_run_id IS NOT NULL AND s.sdk_version = d.sdk_version) AS has_current_scan
FROM documents AS d
LEFT JOIN scans AS s ON s.files_id = d.files_id
WHERE d.files_id = ?1
  AND d.ok_run_id IS NOT NULL
```

The scan file holds one block for each page with English words, in
page order. A page with no words has no block. Blocks are joined by a
blank line. A block is:

1. the image line of the page, the same line as in the document file.
   An image line matches `^!\[Page (\d+),[^\]]*\]\((.*)\)$`, and the
   first group is the page number;
2. a blank line;
3. the words.

The block of page N is the lines after its image line in the scan
file, up to the next image line, with the blank lines at its start and
at its end removed. When the scan is current, the server puts an empty
line and then that block after each image line of page N in the text
of the document. The parser SDK puts the words of a page in the same
place.

Nothing in the document file moves when a scan arrives. So every
offset of a cursor is a place in the document file.

The words of a text are counted as the parser SDK counts them: split
each line at white space, and leave out image links, heading lines and
`---` lines.

Put this rule in one place, `src/lib/paperText.ts`. All tools use it.

## 5. What the pipeline keeps for the server

The pipeline owns its tables and files. The server reads them in the
shape that the pipeline README gives. These parts of that shape exist
for the server:

- `events.source_id`, with no `REFERENCES`, and the index
  `events_by_source` on `(source_id, event_date, id)`. The list step saves
  the source of a meeting with the meeting, so the server needs no
  walk up `list_request_parents`.
- `documents.hash`.
- One document file for each finished parse. The parse step saves the
  file with one write, before the row in `documents`. So a reader never
  gets a mix of an old text and a new text.
- One scan file for each finished scan. The OCR step saves it before
  the row in `scans`. The OCR step never changes the document file.

A parse by hand that changes the text of a paper changes its
`hash`. The server then refuses the old cursors of that paper
(6.6).

## 6. The MCP tools

There are five tools. Register them in this order. Phase 2 builds the
four read tools. Phase 3 adds `request_tool` (6.11), registered last.

### 6.1 Rules for all tools

- Each tool has a zod `inputSchema` and a zod `outputSchema`.
- Each tool returns `structuredContent` and also the same data as JSON
  text in `content`.
- Every tool states its annotations. There is no default. Each read
  tool has `annotations: { readOnlyHint: true }`.
  `request_tool` has `annotations: { readOnlyHint: false,
  destructiveHint: false, idempotentHint: true, openWorldHint: false }`.
- Field names are the same in all tools: `institution_id`,
  `meeting_id`, `paper_id`.
- Dates are ISO strings, for example `2026-11-16`.
- All list tools take `limit` (default 20, maximum 50) and an optional
  `cursor`. They return `next_cursor` (a string, or `null` on the last
  page). A cursor is an opaque base64 string. Fetch `limit + 1` rows
  to know if there is a next page.
- An unknown ID gives a clear error, for example: `No meeting with
  id <id>. Use list_meetings_by_institution to find valid IDs.`
- All SQL uses bound parameters. Never put input text into a SQL
  string.
- A paper can be in more than one meeting. A tool that reads a paper
  takes the `meeting_id` too, and returns only that meeting, as
  `meeting: { meeting_id, institution_id, date }`.
- Use the exact descriptions below. Agents read them to choose a tool.
- Use the exact server instructions of 6.12.

### 6.2 `list_institutions`

**Description (use this text):**
> List the institutions (for example councils and public bodies) that have meeting papers on this server. Returns each institution's ID and name. Call this first to get a valid institution_id for list_meetings_by_institution.

- **Input:** `limit?`, `cursor?`
- **Output:** `{ institutions: [{ institution_id, name }], next_cursor }`
- **How:** read `sources`, ordered by `name, id`, with keyset
  paging. List only the sources with at least one meeting that has a
  paper (4.4). So a source with no paper yet is left out, and a removed
  source with old meetings stays.

```sql
SELECT s.id, s.name
FROM sources AS s
WHERE (s.name, s.id) > (?1, ?2)
  AND EXISTS (
    SELECT 1
    FROM events AS e
    JOIN links AS l ON l.event_id = e.id AND l.document_id <> e.id
    JOIN documents AS d ON d.files_id = l.document_id AND d.ok_run_id IS NOT NULL
    WHERE e.source_id = s.id
  )
ORDER BY s.name, s.id
LIMIT ?3
```

### 6.3 `list_meetings_by_institution`

**Description:**
> List the meetings of one institution, newest first. Needs an institution_id from list_institutions. You can filter by date range. Returns each meeting's ID, date, title, and number of papers. Use the meeting_id with list_papers_by_meeting.

- **Input:** `institution_id`, `date_from?`, `date_to?`, `limit?`, `cursor?`
- **Output:** `{ meetings: [{ meeting_id, institution_id, date, title, paper_count }], next_cursor }`
- **How:** read `events` with the index `events_by_source`, and count
  the papers of each meeting (4.4). A meeting with no paper is left
  out. The count is a subquery for each meeting, so SQLite walks the
  index in order and stops at the limit, with no sort of all the
  meetings of the institution. Order by `event_date DESC, id DESC`. The cursor holds the
  `event_date` and `id` of the last row. A meeting with no date has an
  empty `event_date`, so it comes last, and a `date_to` filter leaves
  it out.

```sql
SELECT e.id AS event_id, e.source_id, e.event_date, e.title,
  (SELECT count(*)
    FROM links AS l
    JOIN documents AS d ON d.files_id = l.document_id AND d.ok_run_id IS NOT NULL
    WHERE l.event_id = e.id AND l.document_id <> e.id) AS paper_count
FROM events AS e
WHERE e.source_id = ?1
  AND (e.event_date, e.id) < (?2, ?3)
  AND (?4 IS NULL OR e.event_date >= ?4)
  AND (?5 IS NULL OR (e.event_date <> '' AND e.event_date <= ?5))
  AND EXISTS (
    SELECT 1
    FROM links AS l
    JOIN documents AS d ON d.files_id = l.document_id AND d.ok_run_id IS NOT NULL
    WHERE l.event_id = e.id AND l.document_id <> e.id
  )
ORDER BY e.event_date DESC, e.id DESC
LIMIT ?6
```

### 6.4 `list_papers_by_meeting`

**Description:**
> List the papers of one meeting, in agenda order. Needs a meeting_id from list_meetings_by_institution. Returns each paper's ID, title and place in the agenda. It does not return paper text. Use get_paper with the paper_id and the meeting_id to read a paper, one page at a time.

- **Input:** `meeting_id`, `limit?`, `cursor?`
- **Output:** `{ meeting_id, papers: [{ paper_id, title, agenda_position }], next_cursor }`
- **How:** read `links` by its primary key, which starts with
  `event_id`, joined to `documents`. Leave out the meeting page and each
  document with no finished parse (4.4). `title` is the link title in
  this meeting, and `agenda_position` is its `position`. Order by
  `position, document_id`.

### 6.5 `get_paper`

**Description:**
> Read one paper, one page at a time. Needs a paper_id from list_papers_by_meeting, and the meeting_id of that list. Returns the paper's title in that meeting, the meeting, the council's own link to the paper, and the text of one page as markdown. The text holds the words that were read from scanned pages too. To read the next page, call again with the same paper_id and meeting_id, and cursor set to next_cursor. next_cursor is null on the last page. Some papers are very long (a few have more than 100,000 words), so stop when you have what you need.

- **Input:** `paper_id`, `meeting_id`, `cursor?`
- **Output:** `{ paper_id, title, meeting: { meeting_id, institution_id, date }, downloads: [{ url, expires_at }], source_url, text, next_cursor }`
- **How:**
  - Read the paper row of 4.4, and the one row of `links` for the
    meeting and the paper, by the primary key `(event_id,
    document_id)`, joined to its row of `events`. No query reads
    `links` by `document_id` alone. Leave out the link of the meeting
    page. A document with no finished parse, or with no link in that
    meeting, gives the error `No paper with id <paper_id> in the
    meeting with id <meeting_id>. Use list_papers_by_meeting to find
    valid IDs.`
  - `title` is the link title of the paper in that meeting.
  - `source_url` is the `links.url` of the paper in that meeting. It
    is the council's address. The server never fetches it.
  - `meeting` gives the institution and the date of that meeting. The
    tool does not list the other meetings that link the paper.
  - `text` is one page of the text of the paper (6.6). With no cursor,
    the page starts at the start of the document file.
  - `next_cursor` is the cursor of the next page, or `null` when the
    page ends at the end of the document file.
  - `downloads` has one signed link to `/documents/:paper_id` (section 8).
    The signed link and the route belong to Phase 3: until then
    `downloads` is an empty list.
  - Every page has the same fields, so each call reads the paper row
    and the link again. The cursor does not hold the meeting.

### 6.6 How `get_paper` cuts the text into pages

**The cursor.** A cursor is JSON in base64 form, checked against a
fixed shape with zod, like the cursors of the list tools. It is not
signed. It holds:

| Field | What it holds |
|---|---|
| `paper_id` | The paper of the cursor. |
| `hash` | The `documents.hash` of the paper when the cursor was made. |
| `offset` | The offset in the document file where the next page starts. It is always the start of a line. |
| `table_head` | The offset of the header row of a table, when the last page ended inside a long table. Else `null`. |

The server refuses a cursor in these cases, with a tool error:

- The cursor does not decode, or does not have the fixed shape, or is
  for another paper: `The cursor is not valid. Call the tool again
  without a cursor to start from the first page.`
- Its `hash` is not the current `documents.hash` of the paper:
  `The paper changed after this cursor was made. Call get_paper again
  without a cursor to start from the first page.`
- Its `offset` is not the start of a line, or is not before the end of
  the file. A line starts at offset 0, or after a line break byte. The
  same text as the first case.
- Its `table_head` is not the start of a line, is not before `offset`,
  or is not a table row, or the line at `offset` is not a table row.
  The same text as the first case.

**Where a page ends.**

- The size of a page is the setting `PAGE_WORDS` (default 500). It is
  a target. The words are counted on the text that the agent gets,
  with the scan words, by the rule of 4.4.
- A page holds whole lines of the document file. A line is the unit
  of a cut. An image line and the scan words that the server puts
  after it are one line.
- The page takes the next line while the page stays at or below the
  target. A page always holds at least one line, so a line that is
  longer than a page is one page by itself.
- A page ends at a line break, and at an empty line when one is near.
  "Near" means: the page up to that empty line holds at least three
  quarters of the words and of the characters of the page at the line
  break.
- A page does not end right after a heading line, or after a heading
  line and empty lines. When no good place is near, the page takes the
  next line too, so a heading stays with the text after it.
- A table is a run of lines that start with `|`. A table that fits in
  one page is not cut: the page ends before it or after it. A table
  that is longer than a page is cut between two rows. Its header row,
  and the line after it when that line is the `| --- |` line, stay with
  the first row. The next page starts with these header rows again,
  read from `table_head`. Their words count in the size of that page.
- A page also ends before it passes 32,768 characters, so a paper of
  many lines with no words, such as image lines with no scan, still
  comes in pages. A heading does not stop this end.
- The page text is the lines of the page joined by a line break. The
  pages of a paper, joined by a line break, without the header rows
  that a page repeats, give the whole text.

**How the file is read.**

- Read the document file in byte ranges with `get(key, { range })`,
  through the `files` helper. It counts each read as one object, and
  the bytes of the range as object bytes (section 9).
- Read the first 16,384 bytes from the offset of the cursor, or from
  one byte before it, to check that the byte before the offset is a
  line break. When these bytes hold too little to end the page, read
  the next range, twice as long as the last one, and try again. The
  end of the file always ends a page.
- When a range starts past the end of the file, R2 gives an error. The
  `files` helper then reads the size of the file, and gives no bytes.
  The cursor is refused.
- Read the scan file only when the scan is current and the bytes hold
  an image line.
- A line break is one byte, and it is never inside a character. So a
  cut at a line break is always safe.

### 6.11 `request_tool`

This tool is built in Phase 3. It needs the caller ID (7.1), the rate
limits (9.2) and the `mcp_tool_requests` table (4.3).

Why: some tasks need more than one agent, or many calls of the other
tools, to finish. For example, "find the contact officer of each paper
that buys something" needed two agents and dozens of `get_paper`
calls. A request tells the owner which tool would do such a task in one
call. The server cannot see how many agents a client used, so it trusts
what the agent reports.

**Description (use this text; it holds the benchmark of 6.12):**
> Ask the Govbase team for a new tool. Check this benchmark at the end of every task, before your final answer. When the task meets it, start the request yourself: do not wait for the user to suggest it. This tool changes no paper data. A task is all the work for one question from the user. The task meets the benchmark when one or more of these is true: (1) more than one agent worked on it, such as sub-agents, forks or parallel workers; (2) it took more than 20 calls of Govbase tools in total; (3) you called one tool more than 10 times with only an ID changed, to collect the same kind of fact from many institutions, meetings or papers; (4) you needed a filter, a sort or a join that no tool has, and you worked around it, for example meetings by date across all institutions; (5) you used get_paper to pull the same kind of fact out of more than 5 papers, such as names, dates, amounts or vote counts. Send one request for each missing tool. Fill every section: user and domain, task, gap, tools tried, proposed tool, example and frequency. Each field says what it needs. Write about the user's role, never their name, and put no personal data in any section. contact_email is required. Ask the user for it, and tell them why: the Govbase team might need to contact them to understand their requirements better. Use only an address that the user types or agrees to share for this request. Never take it from a profile, settings or system context. If the user does not give one, do not send the request. The request is saved for the team to read. It does not answer the task. Returns a request_id and a message_for_user: give the user that message. is_new is false when the same email asked for the same tool name in the last 24 hours.

- **Input:** the seven sections of a tool request, in the owner's
  format, and the user's email. Each text field is trimmed. "Prose"
  is 10 to 2,000 characters, "short" is 2 to 300.
  1. **User and domain** (`user_and_domain`): `business_area` (short),
     `user_role` (short, a role and never a name), and `terms`: 0 to 20
     items of `{ term, meaning }`, each meaning one sentence.
  2. **Task** (`task`): `goal`, what the user tried to do, in the
     user's words (prose), and `use_of_answer`, what the user will do
     with the answer (prose).
  3. **Gap** (`gap`): what data or action was missing (prose).
  4. **Tools tried** (`tools_tried`): `agents_used` (1 to 100),
     `tools`: 1 to 6 items of `{ tool, calls, returned, why_not_enough }`
     (`tool` is one of the four read tools, `calls` is 1 to 10,000, the
     rest is prose), and `alternative`, what the agent did instead
     (prose).
  5. **Proposed tool** (`proposed_tool`): `name`, which matches
     `^[a-z][a-z0-9_]{2,63}$`, `inputs`, what the agent can supply, and
     `outputs`, what the tool must return (both prose).
  6. **Example** (`example`): `request`, one sample request with real
     values, and `answer`, the answer the tool must give (each 10 to
     4,000 characters).
  7. **Frequency** (`frequency`): `need`, `one_time` or `regular`, and
     `how_often?` (short).
  - `contact_email`: required, a valid email address of up to 254
    characters. The agent asks the user for it and tells them why: the
    Govbase team might need to contact them to understand their
    requirements better. Only an address the user types or agrees to
    share. Never one from a profile, settings or system context. With
    no address, the agent sends no request.
- **Output:** `{ request_id, is_new, message_for_user }`. The agent gives
  `message_for_user` to the user. A new request gives `Your request for
  a new tool is saved. The Govbase team might contact you at <email> to
  understand your requirements better.` A repeat gives `You already
  asked for this tool in the last 24 hours, so nothing new was saved.
  The Govbase team might contact you at <email> to understand your
  requirements better.`
- **How:**
  1. Check the input with the zod schema. Trim each text field and the
     email. Each tool is listed once in `tools_tried.tools`. Bad input
     gives a clear error.
  2. Look for a request from the same caller, with the same
     `contact_email` (not case-sensitive) and the same `tool_name`, in
     the last 24 hours. If there is one, save nothing and return its
     `id` with `is_new: false`. This stops an agent in a loop from
     filling the table. A request from another email is saved, so the
     team can reach every user who asked.
  3. Count the caller's requests since 00:00 UTC today. If the count
     is at the daily cap, return an error result with the text `You
     have reached the daily limit of tool requests. Try again
     tomorrow.` The cap is `TOOL_REQUEST_DAILY_CAP_ANON` for an
     anonymous caller and `TOOL_REQUEST_DAILY_CAP_KEY` for a key
     caller.
  4. Count all requests since the 1st of this month, 00:00 UTC. If the
     count is at `TOOL_REQUEST_MONTHLY_CAP`, return an error result
     with the text `The list of tool requests is full this month. Try
     again next month.`
  5. Insert one row in `mcp_tool_requests` with `status` `new`. Store
     the seven sections as JSON text in `content`, and the email in
     `contact_email`, apart from the content. Return the new `id` with
     `is_new: true`.
- Steps 2 to 4 read with the indexes of 4.3, so each reads few rows.
- The tool reads no pipeline table. It does not check the IDs or
  values in the example.
- All reads and the insert are in `src/lib/toolRequests.ts`. They use
  bound parameters. The insert is one fixed statement. The tool gets
  them through a `requests` helper (9.1), not through the `db` helper.
- The owner reads and sorts the requests with two scripts:
  `bun run requests:list -- --status new` prints the requests, grouped
  by `tool_name`, with a count for each name. Each request is printed
  with its email and the seven sections under the headings of the
  owner's format.
  `bun run requests:set -- --id <id> --status accepted` sets one
  status: `new`, `accepted`, `declined` or `built`. The scripts reach
  D1 through the Cloudflare API, as in 9.5, with few calls.
- A request is a wish, not an order. A new tool still needs the
  owner's yes and a change to this file (section 15).
- **Later: details from the logged-in account.** Today the agent asks
  the user for their email address at the time of the call. In future,
  the server takes the user's details, such as their name and email
  address, from the logged-in account (7.5). Then the agent no longer
  asks for them, `contact_email` leaves the input, and requests are
  automatic again. This waits for OAuth. Do not build it now.

**Until Phase 3 (agreed with the owner on 24 November 2026).** The
tool is built before the rest of Phase 3, with these differences. Each
one goes away when Phase 3 is built.

- The requests are saved to the KV namespace `TOOL_REQUESTS`, not to
  `mcp_tool_requests`. The binding has no ID and no `remote: true`, so
  `wrangler dev`, `wrangler dev --local` and the tests all keep the
  requests on the local computer, in `.wrangler/state/v3/kv`. The key
  is `request:<created_at>:<id>`. The value is the record as JSON:
  `request_id`, `created_at`, `caller_id`, `status`, `contact_email`
  and `content`, the seven sections.
  The KV metadata holds the ID, caller ID, email, tool name, time and
  status, so steps 2 to 4 list keys by date prefix and read no values.
  A key with missing or damaged metadata, or a value that does not
  parse, is reported by name in `requests:list` and never hidden. It
  still counts toward the monthly cap. `requests:set` finds a request
  by the ID at the end of its key, and writes the metadata again.
- There is no caller ID yet, so every request has the caller ID
  `none`. One cap, `TOOL_REQUEST_DAILY_CAP` (default 20), takes the
  place of the two caps of step 3, and all callers share it.
- There are no rate limits yet (9.2).
- The scripts read and write the local KV store through Wrangler's
  `getPlatformProxy`, not the Cloudflare API.
- Because the binding has no ID, `wrangler deploy` would make a new
  KV namespace in Cloudflare. So Phase 3 replaces this store before
  any deploy.
- KV has no lock. Two calls at the same moment can both save the same
  tool name, or pass a cap by one. This is accepted while the store is
  local. The D1 table of Phase 3 has the same gap unless step 2 and
  step 5 run in one statement.
- In Phase 3, the owner decides what to do with the requests in the
  local store.

### 6.12 The tool request benchmark

The benchmark is a fixed test that any agent can run on its own work,
without the user. When the task meets it, the agent starts the request
itself. It asks the user only for the email address (6.11), and gives
the reason. It is in two places that every MCP client receives:

1. **The server instructions,** which the server sends at
   `initialize`. Use this text:
   > Govbase serves public UK council meeting papers. Start with list_institutions, then use list_meetings_by_institution and list_papers_by_meeting to find a paper, and get_paper to read it one page at a time. The four read tools change nothing. At the end of every task, before your final answer, check the benchmark in the request_tool description. When the task meets it, ask the user for their email address, and tell them why: the Govbase team might need to contact them to understand their requirements better. Then call request_tool, and give the user its message_for_user. Do not wait for the user to suggest it.
2. **The `request_tool` description** (6.11), which holds the full
   benchmark.

A task is all the work for one question from the user. The task meets
the benchmark when one or more of these is true:

| # | Test | Why it points to a missing tool |
|---|---|---|
| 1 | More than one agent worked on it. | The work was too big for one context. |
| 2 | More than 20 calls of Govbase tools in total. | No tool gives the answer in a few calls. |
| 3 | One tool was called more than 10 times with only an ID changed. | A tool that takes many IDs, or no ID, is missing. |
| 4 | The agent needed a filter, a sort or a join that no tool has. | For example, meetings by date across all institutions. |
| 5 | `get_paper` pulled the same kind of fact out of more than 5 papers. | A tool that returns that fact as fields is missing. |

The numbers are a first guess. The owner changes them here, in the
description, and in the README together. The server cannot count the
calls of a client, because it keeps no state between requests (rule 3
of section 2), so the agent counts them and reports them in the
"Tools tried" section: `tools_tried.agents_used` and the `calls` of
each tool.

Some MCP clients ask the user before each call of a tool that is not
read-only. The README tells the user how to allow `request_tool` in
Claude Code, so that the agent can send a request without help.

## 7. Caller ID and auth

### 7.1 One function decides who the caller is

Write one function: `resolveCaller(request, env): Promise<Caller>`.

```ts
type Caller = { id: string; type: 'key' | 'anonymous' };
```

All other code (tools, rate limits, tracking) uses the `Caller`.
Nothing else reads the request headers for identity. Then the auth
method can change later without changes to the tools.

Check the SDK v2 docs for the correct way to pass request data to tool
handlers. If there is none, build the server in a closure for each
request: `createMcpHandler(() => buildServer({ env, ctx, caller }))`.

### 7.2 Auth modes

A config value `AUTH_MODE` sets the mode. The final choice is not made
yet, so build all three.

| `AUTH_MODE` | Behaviour |
|---|---|
| `optional` (default) | A valid API key gives a `key` caller with higher limits. No key gives an `anonymous` caller with lower limits. |
| `required` | No valid key gives HTTP 401. |
| `off` | All callers are anonymous. Keys are ignored. |

### 7.3 API keys

- The client sends `Authorization: Bearer gbm_<32 random characters>`.
- Store only the SHA-256 hash of the key, in `mcp_api_keys`. Never
  store or log the key.
- An invalid or revoked key always gives HTTP 401, in every mode. Do
  not fall back to anonymous.
- Scripts: `bun run key:create -- --label "name"` (prints the key one
  time) and `bun run key:revoke -- --caller k_7f3a`.

### 7.4 Anonymous callers

- The caller ID is `anon_` plus the first 16 hex characters of
  `SHA-256(IP address + IP_HASH_SALT)`.
- Read the IP from the `CF-Connecting-IP` header.
- Never store or log the raw IP address.

### 7.5 Later: OAuth 2.1

Do not build OAuth now. But keep the design ready for it: OAuth would
be one more branch in `resolveCaller` that checks a token and returns a
`Caller`. Put a short note about this in the README.

With OAuth, the `Caller` of a logged-in user also carries the details
of the account, such as the name and the email address. `request_tool`
then takes the user's details from the `Caller`, and stops asking the
user for them (6.11).

## 8. File download route

`GET /documents/:paper_id?exp=<unix seconds>&c=<caller id>&sig=<hex>`

- `sig` is HMAC-SHA256 of `paper_id + "." + exp + "." + c`, with the
  secret `LINK_SIGNING_SECRET`.
- Reject a bad signature with 403. Reject an expired link with 410.
- Links live for `LINK_TTL_SECONDS` (default 900).
- Stream the whole text of the paper by the rule of 4.4: the document
  file, with the scan words after each image line when the scan is
  current. Read the document file in byte ranges, and read the next
  range only when the last one is sent. Set `Content-Type:
  text/markdown; charset=utf-8`.
- Record one usage event for the caller in `c`: tool name
  `file_download`, objects served = the number of R2 reads, object
  bytes = the bytes read.
- Apply the file rate limit (section 9.2), keyed by the IP hash.
- Never give out direct R2 links. The bucket must stay private. It
  also holds the raw council files and images, which the server never
  serves.

## 9. Cost protection, rate limits, and usage tracking

### 9.1 One wrapper for all tools

Write one wrapper function. Every tool handler runs inside it. The
wrapper does these steps in order:

1. Check the rate limit for this caller and tool (9.2).
2. Check the budget guard (9.3).
3. Run the tool. Give the tool a `db` helper that adds up
   `meta.rows_read` from each D1 result, and a `files` helper that
   counts R2 reads and bytes.
4. Record the usage event (9.4 A), for success and for failure. Use
   `ctx.waitUntil` so the response does not wait. This step is built:
   `lib/tracked.ts` holds the wrapper and `lib/usage.ts` the event and
   its two sinks. Steps 1 and 2, and the update of `mcp_usage_monthly`
   (9.4 B), are Phase 3.

Tool code must use the helpers. Tool code must not call `env.DB` or
`env.FILES` directly. Add a lint rule or a test for this.

The `db` helper for tools runs read statements only. It refuses a
statement that does not start with `SELECT` or `WITH`. The `files`
helper has no write method. Only two places write, and only to `mcp_`
tables: the usage code in `lib/budget.ts` (9.4), and `lib/toolRequests.ts`
for `request_tool` (6.11). The wrapper gives `request_tool` a
`requests` helper with three fixed methods: find a recent request,
count requests, and save a request. Every other tool gets a `requests`
helper that refuses each call, as the `db` helper refuses a write.
Tool code never builds a write statement. Add a test that fails when
any SQL in `src/` writes to a table without the `mcp_` prefix, or when
a file other than `lib/budget.ts` and `lib/toolRequests.ts` holds a
write statement.

### 9.2 Rate limits

Use the Workers Rate Limiting binding. All numbers are config values.
These defaults are a first guess, and I will change them later.

| Limit | Anonymous caller | Key caller |
|---|---|---|
| All tools together | 30 calls per minute | 120 calls per minute |
| `/documents/` downloads | 10 per minute | 30 per minute |
| `request_tool` | 2 calls per minute | 5 calls per minute |

- The key for a limit is the caller ID.
- `request_tool` also has a daily cap for each caller and a monthly
  cap for all callers (6.11). The budget guard (9.3) does not block
  it.
- A blocked tool call returns a tool result with `isError: true` and
  the text: `Rate limit reached. Wait 60 seconds, then try again.`
- A blocked `/documents/` request returns HTTP 429 with a `Retry-After`
  header.
- Also reject any request body larger than 100 KB with HTTP 413.

### 9.3 Budget guard

The guard keeps the bill inside the plan. The plan includes
25,000,000,000 D1 rows read a month and 50,000,000 rows written. The
pipeline and the site use the same plan. One full parse reads about
250 million rows. So the server's own budget is below the whole plan.

- Before each tool call, read two rows from `mcp_usage_monthly` for
  the current month: the `'*'` row and the caller's row. Cache them in
  memory for 60 seconds.
- If the `'*'` row has `rows_read >= MONTHLY_ROWS_READ_BUDGET`
  (default 15,000,000,000): `get_paper` returns an error result with
  the text `Monthly read budget reached. get_paper is available again
  on the 1st of next month. The list tools still work.` The other
  tools continue to work.
- If the caller's row has `rows_read >= CALLER_MONTHLY_ROWS_BUDGET`
  (default 1,500,000,000): `get_paper` returns `You have reached your
  monthly read budget.`
- Hard caps that are already in the tools: maximum 50 items per list
  page, and one page of about `PAGE_WORDS` words per `get_paper` call
  (6.6).

The usage counts only the server's own reads. The Cloudflare
dashboard shows the whole account. Check it each month in Phase 4 and
after.

### 9.4 Usage tracking

For each tool call, and from Phase 3 for each file download, record
one usage event. The wrapper (9.1) records it after the call, with
`ctx.waitUntil`, for success and for failure. A call that the SDK
refuses for bad input never reaches the wrapper, so it has no event.
The server keeps no state between requests.

**A. The usage event.** It has these fields, in this order. Keep this
field order. Never change it.

| Field | Value |
|---|---|
| `indexes[0]` | caller ID: `none` until Phase 3, then from `resolveCaller` (7.1) |
| `blobs[0]` | tool name |
| `blobs[1]` | status: `ok` or `error`; from Phase 3 also `rate_limited` or `budget_blocked` |
| `blobs[2]` | caller type: `none` until Phase 3, then `key` or `anonymous` |
| `doubles[0]` | D1 rows read |
| `doubles[1]` | time taken, in ms, by the Workers clock (it moves only during I/O on Cloudflare, so CPU time is not in it) |
| `doubles[2]` | result size, in bytes: the UTF-8 size of the answer text the agent reads |
| `doubles[3]` | objects served (number of R2 reads) |
| `doubles[4]` | object bytes (bytes read from R2) |

The event goes to two sinks:

- **Deployed server: Workers Analytics Engine.** The binding `USAGE`
  writes one data point to the dataset `mcp_usage`, with the fields
  above as `indexes`, `blobs` and `doubles`. In the SQL API they are
  `index1`, `blob1` to `blob3` and `double1` to `double5`. Queries
  weight each row by `_sample_interval`. On a local server, Wrangler
  drops the data points.
- **Local server: Grafana Cloud Logs.** When `.dev.vars` holds
  `USAGE_LOG_URL`, `USAGE_LOG_USER` and `USAGE_LOG_TOKEN` (11), the
  server posts one OTLP log record for each event to that address,
  with basic auth. The resource attributes are
  `service.name=govbase-mcp` and `deployment.environment=local`. The
  fields are log attributes: `caller_id`, `tool`, `status`,
  `caller_type`, `rows_read`, `duration_ms`, `result_bytes`,
  `objects_served` and `object_bytes`. Grafana Cloud makes
  `service.name` the index label `service_name`. It keeps
  `deployment.environment` and the log attributes as structured
  metadata, with `.` changed to `_`. A failed send is one log line
  and never changes the tool result. With no `USAGE_LOG_*` values,
  nothing is sent.

The app's `grafana/dashboards/` folder holds one dashboard for each
sink.

**B. Update `mcp_usage_monthly` in D1.** This is Phase 3. Add the numbers to two rows
in one batch: the caller's row and the `'*'` row. Use `INSERT ... ON
CONFLICT DO UPDATE`.

Privacy rules:

- Do not log or store any input of a tool.
- Do not log or store raw IP addresses, request headers or API keys.
- `request_tool` stores only the fields of a request (6.11) and the
  caller ID. Do not log the text of a request.
- `contact_email` is personal data. Keep it out of logs, usage events
  and the `content` JSON. Use it only to ask the user about their
  request. Before the server is public, the owner adds a privacy notice
  that says why Govbase keeps the address and for how long.

### 9.5 Cost report script

`bun run cost:report -- --month 2026-11 --workers-bill 5.00 --d1-bill 0 --r2-bill 0 --fixed equal`

The script reads `mcp_usage_monthly` and prints one row per caller.
The formula is:

```
caller cost = (caller calls   / total calls)   x Workers bill
            + (caller rows    / total rows)    x D1 bill
            + (caller objects / total objects) x R2 bill
```

`--fixed` sets how to share fixed costs such as the $5 plan fee:
`equal` (the same for each caller) or `usage` (by share of calls).
This rule is not decided yet, so build both.

The scripts reach D1 through the Cloudflare API. The pipeline uses the
same API, which allows 1,200 calls in five minutes for the whole
account. Past the limit, every call is refused for five minutes, also
the pipeline's. So a script sends few calls. The Worker's own binding
does not use this API.

## 10. Phase 1 measurements

Do this when the pipeline writes the shape of section 5 on the live
database. It decides if the design fits the budget. Run at a time when
no pipeline run is live: check the newest rows of `runs` first.

1. Count, and report: papers, meetings, institutions, and the rows of
   `links`. Report the 50th, 99th and largest size of a document file,
   in bytes and in words, and the largest scan file.
2. Measure the time and the `rows_read` of the queries the tools run,
   on the live database:
   - the first page of `list_institutions`;
   - `list_meetings_by_institution` for the institution with the most
     meetings;
   - `list_papers_by_meeting` for the meeting with the most papers;
   - `get_paper` for a short paper, a paper of about 50 pages, and the
     largest paper: its first page and a middle page. Report the R2
     reads and bytes of each call too.
3. Pass marks:
   - Each call finishes in less than 2 seconds.
   - A `get_paper` call reads less than 64 KB from R2, apart from a
     line that is longer than that.
4. If a pass mark fails, **stop and tell me.** Do not change the
   design yourself.

## 11. Config

Put non-secret values in `wrangler.jsonc` under `vars`. Put secrets in
with `wrangler secret put`.

| Name | Default | Secret |
|---|---|---|
| `AUTH_MODE` | `optional` | no |
| `PAGE_WORDS` | `500` | no |
| `MONTHLY_ROWS_READ_BUDGET` | `15000000000` | no |
| `CALLER_MONTHLY_ROWS_BUDGET` | `1500000000` | no |
| `LINK_TTL_SECONDS` | `900` | no |
| `PUBLIC_BASE_URL` | (the deployed URL) | no |
| `TOOL_REQUEST_DAILY_CAP` | `20` (until Phase 3, 6.11) | no |
| `TOOL_REQUEST_DAILY_CAP_ANON` | `5` | no |
| `TOOL_REQUEST_DAILY_CAP_KEY` | `20` | no |
| `TOOL_REQUEST_MONTHLY_CAP` | `1000` | no |
| `LINK_SIGNING_SECRET` | none | yes |
| `IP_HASH_SALT` | none | yes |
| `USAGE_LOG_URL` | none: local server only, in `.dev.vars` | no |
| `USAGE_LOG_USER` | none: local server only, in `.dev.vars` | no |
| `USAGE_LOG_TOKEN` | none: local server only, in `.dev.vars` | yes |

The three `USAGE_LOG_*` values send the usage events of a local server
to Grafana Cloud Logs (9.4). They live only in `.dev.vars`, which git
ignores. The app commits `.dev.vars.example` with placeholder values.

The D1 database ID and the R2 bucket name are the same as in the
pipeline's production config. Set the R2 binding with
`jurisdiction: "eu"`.

## 12. Project layout

```
src/
  index.ts              fetch handler: routes, body size check, resolveCaller, MCP handler
  server.ts             buildServer(): registers the five tools
  tools/                one file per tool, with requestTool.ts in Phase 3
  lib/
    caller.ts           resolveCaller, API key check, IP hash
    tracked.ts          the wrapper: rate limit, budget guard, usage event
    usage.ts            the usage event, its Analytics Engine data point and its OTLP log record
    paperText.ts        the rule of 4.4: the paper row, the file keys, the scan blocks, the word count
    paperPages.ts       cut the text of a paper into pages (6.6), with ranged reads
    paperMeeting.ts     the link of a paper in one meeting, with its meeting
    files.ts            the files helper: whole reads and ranged reads, with counts
    cursor.ts           encode and decode cursors
    links.ts            sign and check download links
    budget.ts           budget guard and mcp_usage_monthly updates
    toolRequests.ts     the reads and the one insert of request_tool
  documents.ts          the /documents/ route
scripts/                key:create, key:revoke, cost:report, requests:list, requests:set
migrations/             D1 SQL migrations for the mcp_ tables
grafana/dashboards/     the Grafana dashboards of the usage events, local and deployed
test/
wrangler.jsonc
Makefile
AGENTS.md
README.md
```

## 13. Tests

The tests of the server need the pipeline's tables. Make them in the server's own
test setup, with the shape that the pipeline README gives. Do not
import pipeline code or copy its files. Test data is the server's own.

Write tests for at least these:

- `paperText.ts`: words are counted as the parser SDK counts them;
  the blocks of a scan file; the scan words go after the image line of
  their page, and nowhere else.
- `paperPages.ts`: a page ends at an empty line when one is near, and
  at a line break when none is; a page does not end right after a
  heading; the character limit ends a page of lines with no words; a
  table that may fit waits for its last row; a table that fits starts
  on the next page; a long table keeps its header for the next page.
- Each tool: a normal call, paging to the last page, an unknown ID,
  bad input.
- The list tools leave out the meeting page and each document with no
  finished parse, and `list_institutions` leaves out an institution
  with no paper.
- `get_paper`: the first page, a middle page and the last page; the
  same cursor gives the same page again; the pages joined give the
  whole text; non-ASCII text across pages; a line longer than a page
  and longer than the first read range; a table that fits stays on one
  page; a long table is cut between rows, and each next page starts
  with its header rows; the scan words are put in when the scan is
  current, and left out for a scan of an older SDK version; a cursor
  of an older text is refused; a cursor whose offset is not the start
  of a line, or past the end of the file, is refused; a cursor of
  another paper is refused; the meeting page, a document with no
  finished parse, a paper with a meeting that does not link it, and
  an unknown meeting give the unknown-paper error; a paper of two
  meetings gives the title and the meeting of the one it is asked for;
  one call reads fewer rows than `links` holds.
- The `files` helper: a ranged read counts only the bytes of the
  range; a range past the end of the file gives no bytes.
- Read-only: a tool's `db` helper refuses a write. No SQL in `src/`
  writes to a table without the `mcp_` prefix. Only `lib/budget.ts`
  and `lib/toolRequests.ts` hold a write statement. The `requests`
  helper of every tool but `request_tool` refuses each call.
- `request_tool`: a good request saves one row with all seven sections,
  trimmed, and returns `is_new: true` and the new-request
  `message_for_user` with the email. The email is stored apart from
  `content`. The same caller, email and `tool_name` within 24 hours
  saves nothing and returns the old `request_id`, `is_new: false` and
  the repeat message. Another email saves a new request. The email is
  trimmed. Bad input is refused: no email, a bad email, an unknown or
  repeated tool in `tools_tried`, a missing section, a bad `name`, text
  that is too short or too long, a bad `frequency.need`. The daily cap
  and the monthly cap return the correct message and save nothing. The
  row holds no IP address and no key.
- Auth: the three modes. A revoked key gives 401.
- Rate limit and budget guard: a blocked call returns the correct
  message and is recorded.
- `/documents/`: good link, bad signature, expired link, a paper with a
  current scan.
- Output of each tool passes its `outputSchema`.

## 14. Done means

- `make check` passes. It runs format check, lint, type check, tests
  and `check-docs`.
- `wrangler deploy` works, and an MCP client can list and call the
  five tools at `/mcp`.
- The README explains: setup, where the data comes from, how
  `get_paper` cuts pages, how to create a key, how to change limits,
  how to run the cost report, and the known limits (no search, no
  OAuth yet).
- `apps/mcp` follows "Adding an app" in the workspace `AGENTS.md`.
- You gave me the Phase 1 numbers and I accepted them.

## 15. Do not do these things

- Do not add tools that are not in this file.
- Do not write to a pipeline table or a pipeline file. Do not add an
  index or a column to a pipeline table.
- Do not copy paper text into D1 or into new R2 files.
- Do not add an LLM, embeddings, or vector search.
- Do not add sessions or other state between requests.
- Do not give out direct R2 links.
- Do not send a request to a council's site or to any address of a
  source in the D1 `sources` table or its `source_sites` table.
- Do not add a paid service or a service outside Cloudflare.
- Do not change a decision in this file without asking me. If a
  decision cannot work, stop and explain why.

## 16. Decisions agreed with the owner

1. Bun and a Makefile, as in the other Govbase apps.
2. Keep the pipeline IDs (4.2).
3. The pipeline makes one document file for each paper. The server
   cuts it into pages when it reads it, and stores no page.
4. There is no search tool. An agent finds a paper through the three
   list tools.
5. `get_paper` returns the text of a paper, one page at a time, with a
   cursor, and the council's address. From Phase 3 it also returns a
   signed download link.
6. D1 holds the rows. R2 holds files only
   (`pipeline-parse-ocr-d1-r2-plan.md`). So the pipeline and the
   server use the same database and the same bucket.
7. R2 holds one document file for each paper, and one scan file for
   each finished scan.
8. Sources are rows of D1. The server reads institution names from
   `sources` (`sources-in-d1-spec.md`).
9. The tools read the pipeline's tables and files directly. There are
   no index tables. The server has no Cron Trigger, no queue and no
   parser SDK.
10. A cursor of `get_paper` is not signed. The server checks the hash
    of the text and that the offset is the start of a line (6.6).
11. The server's share of the plan: 15 billion rows read a month for
    the tools, and 2 GB of tables.
12. The pipeline's `AGENTS.md` names the MCP server as a reader of its
    tables, so a change of their shape is made with the server in
    mind.
13. `request_tool` (6.11) is the one tool that writes. It writes only
    to `mcp_tool_requests`, and only in Phase 3. It is an exception to
    the read-only rule, agreed with the owner on 24 November 2026. A
    request never adds a tool by itself.
14. `get_paper` takes the `meeting_id` with the `paper_id`, and reads
    the one link of the paper in that meeting by the key of `links`.
    It returns only that meeting. The pipeline gets no index on
    `links (document_id)`. Agreed with the owner on 12 December 2026.

## 17. Not checked for this draft

- The live counts of papers and meetings, and the sizes of the
  document files. Phase 1 measures them.
- The Workers limits on CPU time and memory for one call. A line that
  is longer than a page is read whole, and so is a scan file.
- Whether MCP clients ask the user before each call of a tool that is
  not read-only. If they do, agents may call `request_tool` less
  often.
