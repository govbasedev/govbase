# Build prompt: Govbase MCP server

Draft 2, 24 November 2026. Draft 2 adds `request_tool` (6.11) and its
table `mcp_tool_requests`, in Phase 3.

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
  parses and scans the papers, finds their topics, and builds the
  search index. It writes the tables and the files that this server
  reads.
- **Paper**: a document that a meeting links to, other than the
  meeting page itself, with a finished parse.
- **Section**: one part of a paper, from one heading line to the next.
  The pipeline cuts each paper into sections.
- **Index**: a search table. It lets the database find words fast.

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
  the Workers Rate Limiting binding, and SQLite FTS5 (contentless
  tables).

### 0.3 Read the pipeline's stores

This server reads the pipeline's tables and files. It does not own
them. Read these parts of `apps/pipeline/README.md` before you write
code: **Sources**, **Stores**, **List store**, **Read store**,
**Parse store**, **OCR store**, **Topics** and **Index**. They are the true shape of the data. If
they disagree with this file, they win. Tell me about each
disagreement.

Do not import code from `apps/pipeline`. Do not copy its files.

### 0.4 Work in phases

Stop at the end of each phase and report to me. Do not start the next
phase until I say so.

- **Phase 1:** the pipeline's `index` step (section 5), the setup of
  `apps/mcp`, and the measurements of section 10.
- **Phase 2:** the eight MCP tools, with tests.
- **Phase 3:** caller ID, auth, rate limits, the monthly usage table
  (9.4 B), budget guard, file route, and `request_tool` with its table
  (6.11). The usage events of 9.4 A were built early, after Phase 2:
  they send `none` as the caller fields until Phase 3.
- **Phase 4:** cost report script, README, deploy steps.

---

## 1. Purpose and hard limits

- The server gives AI agents read-only access to public civic meeting
  papers, and to the topics the pipeline finds in them.
- One tool is not read-only: `request_tool` (6.11). An agent uses it
  to ask for a new tool. It writes one row to the server's own table
  `mcp_tool_requests`, and nothing else. This is the only exception to
  the read-only rule (section 16, decision 15).
- **Data size.** Measure it from D1 in Phase 1 (section 10). Plan for
  up to about 155,000 documents. The parse plan estimates about 1.07 million
  sections, about 6.9 for each paper. 49% of papers are one section.
  The largest paper has 6,372 sections. The largest section has about
  915,000 words. The text in R2 is about 4 GB.
- **Budget: the server must run inside the Cloudflare Workers Paid
  plan ($5 a month).** No other paid service. No one-time costs. Do
  not use Cloudflare AI Search, Vectorize, Workers AI, or any outside
  search service.
- **The plan is shared.** The pipeline uses the same D1 database, the
  same R2 bucket and the same plan. The server's share of the plan is
  in section 9.3.
- **Storage.** The server stores no file in R2. The index tables and
  the server's own tables in D1 must stay below 2 GB together. The whole `govbase` database must stay below
  the 10 GB limit of one D1 database.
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
5. **Read the pipeline's data in place.** Do not copy a paper, a
   section or a file. The pipeline's `index` step builds what the
   tools cannot read fast from the other tables: the search index, the
   meetings of each institution and the meetings of each paper.
6. **Do not change the topic rule.** The topic tools read
   `topic_matches` as the pipeline wrote it. They do not match phrases
   again. See "The topic rule" in the workspace `AGENTS.md`.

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

The MCP endpoint is `POST /mcp`. Other routes: `GET /files/:paper_id`
(section 8) and `GET /` (a short plain-text page that says what the
server is).

The Worker has no Cron Trigger and no queue, and it does not use the
parser SDK: the pipeline's `index` step stores each heading already
made plain.

## 4. Data

### 4.1 What the pipeline holds

The server reads these. It never writes them.

| Table or key | One row or file is | Used for |
|---|---|---|
| `sources` | One source: `id`, `slug`, `name`, `nation`, `website`, `source_type`, `code_scheme`, `code`. A source with no row in `source_sites` is not listed, but it keeps its row. | Institution names. |
| `topics`, `topic_phrases` | One topic (`id`, `name`), and one phrase of a topic. A topic with no phrase is a removed topic. | Topic names (6.9). |
| `events` | One meeting: `id`, `title`, `event_date`. | Meeting date and title. |
| `links` | One link from a meeting to a document: `event_id`, `document_id`, `title`, `url`, `position`. A document under two meetings has two rows. | Paper title, agenda order, `source_url`. |
| `list_request_parents` | The parent of one list request. A walk from a meeting's request up to a `source` row gives its council. | Which institution holds a meeting. |
| `parses` | One document the parse step tried. | A paper has text when `ok_run_id` is not empty. |
| `sections` | One section: `files_id`, `position` (from 0), `heading` (empty text for the text before the first heading), `word_count`. | Headings, word counts, the section list. |
| `scans`, `scan_sections` | The OCR results. | Which file holds a section's text, and its word count (4.4). |
| `topic_matches` | One section linked to one topic, with `title_match` and `heading_match`. | The topic tools (6.9, 6.10). |
| `index_meetings` | One meeting: `event_id`, `source_id`, `event_date`, `paper_count`. | The meetings of an institution, newest first (6.3). |
| `index_papers` | One paper: `files_id`, `fts_rowid`, `title`, `newest_date`, `word_count`, `section_count`, `plain_headings`, `input_key`. | Paper details, and the best heading of a search (6.5). |
| `index_paper_meetings` | One link from a meeting to a paper: `files_id`, `event_id`, `position`, `title`, `url`. | The papers of a meeting, and the meetings of a paper. |
| `index_papers_fts` | The contentless search index of each paper's titles and headings. | `search_papers` (6.5). |
| `parse/<paper_id>/<position>.md` in R2 | The text of one section: its heading line and its body. | `search_paper` and `/files/`. |
| `ocr/<paper_id>/<position>.md` in R2 | The same section with the OCR words added. | The same, when the scan is current. |

`files_id` is the paper ID. It is the same value as `links.document_id`.

The server never reads `runs`, `requests`, `files`, `source_sites` or
the `images/` and `bytes/` files.

### 4.2 IDs

Keep the pipeline IDs.

- A paper ID is the document ID: 64 lower-case hex characters.
- A meeting ID is `events.id`.
- An institution ID is `sources.id`: a UUIDv7, with hyphens. In the
  search index it is stored with the hyphens removed, so it is one
  search token.
- A topic ID is `topics.id`.
- A section is named by its paper ID and its `position`. Its position
  starts at 0, as in `sections`.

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

- Institution names are read from the pipeline's `sources` table, and
  topic names from its `topics` table, so the server keeps no copy of
  them.
- D1 does not hold the body text of the papers. The pipeline's
  `sections` table holds headings and word counts only.

### 4.4 How the server finds the text of a paper

This is the pipeline's rule. The site and the server use the same one.

- A document is a paper when `parses.ok_run_id` is not empty, and at
  least one row of `links` has its ID as `document_id` and an
  `event_id` that is not its own ID. The meeting page is not a paper.
- Its sections are its `sections` rows, in the order of `position`.
- The scan is current when `scans.ok_run_id` is not empty and
  `scans.sdk_version` equals `parses.sdk_version`.
- For a section with a `scan_sections` row, when the scan is current:
  the file is `ocr/<paper_id>/<position>.md`, and the word count is
  `scan_sections.word_count`.
- For every other section: the file is `parse/<paper_id>/<position>.md`,
  and the word count is `sections.word_count`.
- The heading is always `sections.heading`.

```sql
SELECT sections.position, sections.heading,
  COALESCE(scan_sections.word_count, sections.word_count) AS word_count,
  scan_sections.position IS NOT NULL AS has_ocr_text
FROM sections
JOIN parses ON parses.files_id = sections.files_id
LEFT JOIN scans ON scans.files_id = sections.files_id
  AND scans.ok_run_id IS NOT NULL
  AND scans.sdk_version = parses.sdk_version
LEFT JOIN scan_sections ON scan_sections.files_id = scans.files_id
  AND scan_sections.position = sections.position
WHERE sections.files_id = ?
ORDER BY sections.position
```

Put this query in one place, `src/lib/paperSections.ts`. All tools
use it.

The files of a paper, joined in the order of `position`, give the
whole text of the paper.

## 5. The pipeline's index step

The pipeline builds the search index in a new step, `index`, the last
step of its chain: `list → read → parse → ocr → topic → index`. It
follows the pipeline's `AGENTS.md`, like every other step. The MCP
server only reads what it writes.

Words used in this section:

- **Full count**: working out the wanted rows of every paper in each
  run, instead of tracking which papers changed.
- **Input key**: a hash of everything the index holds for a paper. A
  paper whose key changed is written again.

### 5.1 The tables

The list run makes them with the other tables, with `CREATE TABLE IF
NOT EXISTS`. Only the `index` step writes them. Every column is NOT
NULL.

```sql
CREATE TABLE IF NOT EXISTS index_meetings (
  event_id    TEXT NOT NULL PRIMARY KEY REFERENCES events (id),
  source_id   TEXT NOT NULL,
  event_date  TEXT NOT NULL,                 -- events.event_date, empty text when the page shows none
  paper_count INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS index_meetings_by_source
  ON index_meetings (source_id, event_date DESC, event_id DESC);

CREATE TABLE IF NOT EXISTS index_papers (
  files_id       TEXT NOT NULL PRIMARY KEY REFERENCES files (requests_id),
  fts_rowid      INTEGER NOT NULL UNIQUE,     -- the rowid of this paper in index_papers_fts
  title          TEXT NOT NULL,               -- its link title in its newest meeting
  newest_date    TEXT NOT NULL,               -- the date of its newest meeting
  word_count     INTEGER NOT NULL,            -- by the rule of 4.4
  section_count  INTEGER NOT NULL,
  plain_headings TEXT NOT NULL CHECK (json_valid(plain_headings)), -- JSON [[position, heading made plain]]
  input_key      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS index_paper_meetings (
  files_id TEXT NOT NULL REFERENCES files (requests_id),
  event_id TEXT NOT NULL REFERENCES events (id),
  position INTEGER NOT NULL,                  -- links.position
  title    TEXT NOT NULL,                     -- links.title
  url      TEXT NOT NULL,                     -- links.url
  PRIMARY KEY (files_id, event_id)
);
CREATE INDEX IF NOT EXISTS index_paper_meetings_by_event
  ON index_paper_meetings (event_id, position, files_id);

CREATE VIRTUAL TABLE IF NOT EXISTS index_papers_fts USING fts5(
  title,       -- every link title of the paper, made plain, one per line
  headings,    -- every heading of the paper, made plain, one per line
  source_ids,  -- the source ids of its meetings, with no hyphens
  content='',
  contentless_delete=1,
  tokenize='porter unicode61 remove_diacritics 2'
);
```

`index_paper_meetings` exists because `links` has no index on
`document_id`, so a lookup from a paper to its meetings in `links`
reads every row. `plain_headings` holds each non-empty heading of the
paper, with its position, after the parser SDK's `readPlainText`, so
the Worker needs no parsing code.

### 5.2 What one run does

1. Read the meetings with their sources (`ListStoreReader.readEvents`),
   the finished parses, the scans, and the headings and word counts of
   the sections, through the readers of the earlier steps.
2. Work out the papers by the rule of 4.4. A paper with no meeting
   left is gone.
3. Work out every wanted row: one `index_meetings` row for each
   meeting with at least one paper, and for each paper its
   `index_papers` row, its `index_paper_meetings` rows and its
   `index_papers_fts` row. Make each title and heading plain with
   `readPlainText`, as the topic step does, and leave out a heading
   that is empty after this.
4. Read the stored rows, and compare each paper's `input_key` (5.3).
5. Save the difference, through the row saver, at least
   `index.saveGapInMs` apart: for each changed or new paper, in one
   call, delete its old fts row and meeting rows and write its new
   rows; for each gone paper, delete its rows; and write the
   `index_meetings` rows that changed and delete the ones that are
   gone. A new paper gets the next free `fts_rowid`; a paper keeps its
   `fts_rowid` while it stays.
6. A run writes at most `index.mostSavedRows` rows (200,000), always at
   least one paper, and leaves the other changed papers for the next
   run.

The step keeps no `runs` row, as the topic step does not. A run with
nothing changed has no work. A failed save is a log line and a
problem, and the next run tries again.

### 5.3 The input key

A hash of:

- `parses.ok_run_id` and `parses.sdk_version`;
- `scans.ok_run_id`, `scans.sdk_version` and `scans.engine_version`,
  when the paper has a scan;
- each of its link rows (`event_id`, `title`, `url`, `position`),
  sorted;
- the source ID and date of each of its meetings.

A new SDK release parses every paper again, so after it every paper is
changed. At 200,000 rows a run, a full rebuild takes a few runs.

### 5.4 Two clouds at once

The pipeline writes a paper's index rows in one call. A tool that
reads while the step writes sees the old rows or the new rows of a
paper, never half. A paper that changes after a run is caught by the
next run.

## 6. The MCP tools

There are nine tools. Register them in this order. Phase 2 builds the
first eight. Phase 3 adds `request_tool` (6.11), registered last.

### 6.1 Rules for all tools

- Each tool has a zod `inputSchema` and a zod `outputSchema`.
- Each tool returns `structuredContent` and also the same data as JSON
  text in `content`.
- Every tool states its annotations. There is no default. Each read
  tool has `annotations: { readOnlyHint: true }`.
  `request_tool` has `annotations: { readOnlyHint: false,
  destructiveHint: false, idempotentHint: true, openWorldHint: false }`.
- Field names are the same in all tools: `institution_id`,
  `meeting_id`, `paper_id`, `position`, `topic_id`, `word_count`.
- Dates are ISO strings, for example `2026-11-16`.
- All list tools take `limit` (default 20, maximum 50) and an optional
  `cursor`. They return `next_cursor` (a string, or `null` on the last
  page). A cursor is an opaque base64 string. Fetch `limit + 1` rows
  to know if there is a next page.
- An unknown ID gives a clear error, for example: `No paper with id
  <id>. Use search_papers or list_papers_by_meeting to find valid
  IDs.`
- All SQL uses bound parameters. Never put input text into a SQL
  string.
- A paper can be in more than one meeting. A tool that returns a paper
  returns all its meetings, as `meetings: [{ meeting_id,
  institution_id, date }]`, newest first.
- A section with an empty heading shows the paper title as its
  `heading`.
- Use the exact descriptions below. Agents read them to choose a tool.
- Use the exact server instructions of 6.12.

### 6.2 `list_institutions`

**Description (use this text):**
> List the institutions (for example councils and public bodies) that have meeting papers on this server. Returns each institution's ID and name. Call this first to get a valid institution_id for list_meetings_by_institution, search_papers and list_sections_by_topic.

- **Input:** `limit?`, `cursor?`
- **Output:** `{ institutions: [{ institution_id, name }], next_cursor }`
- **How:** read `sources`, ordered by `name, id`, with keyset
  paging. List only the sources with at least one row in
  `index_meetings`, so a source with no meetings yet is left out, and a
  removed source with old meetings stays.

### 6.3 `list_meetings_by_institution`

**Description:**
> List the meetings of one institution, newest first. Needs an institution_id from list_institutions. You can filter by date range. Returns each meeting's ID, date, title, and number of papers. Use the meeting_id with list_papers_by_meeting.

- **Input:** `institution_id`, `date_from?`, `date_to?`, `limit?`, `cursor?`
- **Output:** `{ meetings: [{ meeting_id, institution_id, date, title, paper_count }], next_cursor }`
- **How:** read `index_meetings` with the index
  `index_meetings_by_source`, joined to `events` for the title. Order
  by `event_date DESC, event_id DESC`. The cursor holds the
  `event_date` and `event_id` of the last row.

### 6.4 `list_papers_by_meeting`

**Description:**
> List the papers of one meeting, in agenda order. Needs a meeting_id from list_meetings_by_institution. Returns each paper's ID, title, place in the agenda, and word count. It does not return paper text. Some papers are very long (a few have more than 100,000 words), so check word_count. Use search_paper to read parts of a paper, or get_paper for its sections and a download link.

- **Input:** `meeting_id`, `limit?`, `cursor?`
- **Output:** `{ meeting_id, papers: [{ paper_id, title, agenda_position, word_count, section_count }], next_cursor }`
- **How:** read `index_paper_meetings` with the index
  `index_paper_meetings_by_event`, joined to `index_papers`. `title` is
  the link title in this meeting, and `agenda_position` is its
  `position`.

### 6.5 `search_papers`

**Description:**
> Keyword search across ALL papers. Use it to find which papers are about a topic. It searches paper titles and section headings only. It does not search body text, so a word that is only in the body does not find the paper. Title matches rank first, then heading matches. Give 1 to 4 keywords, not a sentence. A paper matches when every keyword is in its title or its section headings, so use fewer keywords to get more results. This is an exact word search: it does not understand synonyms, so "parking" does not find "car park". Try other words if you get no results, or use list_topics for ready-made topics. You can filter by institution_id and date range. Returns one result per paper, with the section that best matches, if one does. It does not return paper text. To read the matching text, call search_paper with the paper_id.

- **Input:** `query` (2 to 200 characters), `institution_id?`, `date_from?`, `date_to?`, `limit?`, `cursor?`
- **Output:** `{ results: [{ paper_id, title, meetings, word_count, best_position, best_heading, matching_sections }], next_cursor }`

**How:**

1. Build the match string from the query (6.8).
2. Run this query. `SEARCH_MATCH_CAP` defaults to 500.

```sql
WITH hits AS (
  SELECT rowid AS fts_rowid,
         bm25(index_papers_fts, 10.0, 5.0, 0.0) AS score
  FROM index_papers_fts
  WHERE index_papers_fts MATCH ?1
  ORDER BY score
  LIMIT ?2                                  -- SEARCH_MATCH_CAP
)
SELECT p.files_id AS paper_id, p.title, p.word_count, p.plain_headings
FROM hits h
JOIN index_papers p ON p.fts_rowid = h.fts_rowid
WHERE (?3 IS NULL AND ?4 IS NULL) OR EXISTS (
  SELECT 1 FROM index_paper_meetings pm
  JOIN index_meetings m ON m.event_id = pm.event_id
  WHERE pm.files_id = p.files_id
    AND (?3 IS NULL OR m.event_date >= ?3)
    AND (?4 IS NULL OR m.event_date <= ?4)
)
ORDER BY h.score, p.files_id
LIMIT ?5 OFFSET ?6
```

3. The headings of each returned paper are its `plain_headings`.
4. Read the meetings of the returned papers from `index_paper_meetings`
   and `index_meetings` in one query.
5. For each paper, turn each heading and the keywords into terms, as `search_paper` does (6.6,
   step 5). A heading matches when it holds at least one keyword term.
   - `matching_sections` is the number of matching headings.
   - `best_position` and `best_heading` belong to the heading with the
     most different keyword terms. On a tie, the lowest `position`
     wins.
   - When no heading matches (the hit is in the title only),
     `matching_sections` is 0, and `best_position` and `best_heading`
     are `null`.
6. The cursor is the offset, base64 encoded.

Notes:

- The weights are: title 10, heading 5, institution IDs 0.
- The institution filter goes into the match string (6.8), not the
  `WHERE` clause. Then it is applied before the cap of 500.
- A contentless index returns no text, so there is no snippet. Do not
  call `snippet()` or `highlight()`.

### 6.6 `search_paper`

**Description:**
> Search INSIDE one paper and return the text of the best matching parts. Needs a paper_id from search_papers, list_papers_by_meeting or list_sections_by_topic. Use it to read the relevant parts of a paper without the full text. A part is one section of the paper, or about 500 words of a long section. Give 1 to 4 keywords. All keywords must be in the same part. Words match their other forms, so "charge" also finds "charges" and "charging". Returns up to 5 parts, best first, each with its section position, part number, heading, word count, and text. A very long paper is searched in windows of sections: if sections_left is above 0, call again with from_position set to next_from_position. If you get no results, try other keywords, or call get_paper to see the list of section headings.

- **Input:** `paper_id`, `query` (2 to 200 characters), `from_position?` (default 0), `limit?` (default 3, maximum 5)
- **Output:** `{ paper_id, title, word_count, searched_from, searched_to, sections_left, next_from_position, parts: [{ position, part_no, heading, word_count, text }] }`

**How:**

1. Read the `index_papers` row, and the paper's sections with the query
   of 4.4. An unknown paper gives the error in 6.1. A part's `heading`
   is the section's heading from `plain_headings`, or the paper title
   when the section has none.
2. Take the sections from `from_position`, at most
   `SEARCH_PAPER_MAX_FILES` of them (default 200). Set this value
   below the Workers limit on subrequests in one call (0.2).
   `searched_from` and `searched_to` are the first and last positions
   taken. `sections_left` is the number of sections after them.
   `next_from_position` is `searched_to + 1`, or `null` when none are
   left.
3. Read the file of each section taken (4.4) from R2. Read them a few
   at a time, not all at once. Count each read as one object served
   (section 9).
4. Cut each section into parts:
   - A section of 800 words or fewer is one part, with `part_no` 1.
   - A longer section is cut at paragraph breaks (blank lines) into
     parts of about 500 words. `part_no` counts from 1 in each
     section.
   - A paragraph longer than 800 words is cut at white space into
     pieces of 500 words.
   - A part's `text` is its exact text from the file. Its `word_count`
     counts words by the same rule as the parser SDK.
5. Turn the keywords and each part's text into terms: take steps 1 and
   2 of 6.8 for the keywords, then split at characters that are not
   letters or digits, change to lower case, remove diacritics, and
   apply the Porter stemmer. This is the same as the FTS5 tokenizer
   `porter unicode61 remove_diacritics 2`. The section file starts
   with its heading line, so the terms of the first part include the
   heading. Add the heading terms to the other parts of the section
   too.
6. Keep only the parts that hold every keyword term.
7. Rank the kept parts with BM25 (k1 = 1.2, b = 0.75) over all parts
   searched. Return the best `limit` parts.

### 6.7 `get_paper`

**Description:**
> Get the details of one paper: title, meetings, word count, the list of section headings, the council's own link to the paper, and download links for the full text as markdown. It does not return the paper text. The download links work for 15 minutes. Some papers are very long (a few have more than 100,000 words), so to read parts of a paper, use search_paper.

- **Input:** `paper_id`
- **Output:** `{ paper_id, title, meetings, word_count, section_count, sections: [{ position, heading, word_count, has_ocr_text }], sections_truncated, downloads: [{ from_position, to_position, url, expires_at }], source_url }`
- **How:**
  - Read the `index_papers` row, the meetings, and the sections with the
    query of 4.4.
  - A section's `heading` is its heading from `plain_headings`, or the
    paper title when it has none.
  - If the paper has more than 300 sections, return the first 300 and
    set `sections_truncated: true`.
  - `source_url` is the `links.url` of the paper in its newest
    meeting. It is the council's address. The server never fetches it.
  - `downloads` has one signed link to `/files/:paper_id` (section 8)
    for each run of at most `FILE_MAX_SECTIONS` sections (default
    200). Most papers have one link. The signed links and the route
    belong to Phase 3: until then `downloads` is an empty list.

### 6.8 How to build the match string

Never pass the user's query to FTS5 directly. FTS5 has its own query
syntax, and raw input can cause errors.

1. Split the query at white space.
2. Remove all `"` characters from each word. Drop empty words. Keep at
   most 8 words.
3. Wrap each word in double quotes.
4. Join the words with `AND`, inside the two text columns:
   `{title headings} : ("parking" AND "charges")`
5. For the institution filter, check the ID against the UUID pattern,
   remove its hyphens, and add: ` AND source_ids : "<id>"`

`search_paper` does not use FTS5. It takes steps 1 and 2 for its
keywords (6.6).

Write unit tests for this function. Include tests with quotes,
brackets, `*`, `:`, the words `AND`, `OR`, `NOT`, `NEAR`, and an empty
query.

### 6.9 `list_topics`

**Description:**
> List the ready-made topics, such as cost of living or homelessness. Each topic is a set of phrases that Govbase matches in paper titles and section headings, never in body text. Returns each topic's ID and name. Use the topic_id with list_sections_by_topic.

- **Input:** `limit?`, `cursor?`
- **Output:** `{ topics: [{ topic_id, name }], next_cursor }`
- **How:** read `topics` that have at least one row in
  `topic_phrases`, ordered by `name, id`, with keyset paging. A topic
  with no phrase is a removed topic and is left out. There are 95
  topics today.

### 6.10 `list_sections_by_topic`

**Description:**
> List the sections of papers that match one topic. Needs a topic_id from list_topics. A section is in the list when its own heading matches the topic, or when the title of its paper matches (then every section of that paper is in the list). title_match and heading_match say which. Set match to "heading" to get only sections whose own heading matches. You can filter by institution_id and date range. It does not return text. Use search_paper or get_paper with the paper_id to read a paper.

- **Input:** `topic_id`, `match?` (`any` or `heading`, default `any`), `institution_id?`, `date_from?`, `date_to?`, `limit?`, `cursor?`
- **Output:** `{ topic_id, sections: [{ paper_id, paper_title, position, heading, word_count, title_match, heading_match, meetings }], next_cursor }`
- **How:**

```sql
SELECT tm.files_id, tm.position, tm.title_match, tm.heading_match,
       s.heading, p.title AS paper_title
FROM topic_matches tm
JOIN sections s ON s.files_id = tm.files_id AND s.position = tm.position
JOIN index_papers p ON p.files_id = tm.files_id
WHERE tm.topic_id = ?1
  AND (?2 = 'any' OR tm.heading_match = 1)
  AND (tm.files_id > ?3 OR (tm.files_id = ?3 AND tm.position > ?4))
  AND (?5 IS NULL AND ?6 IS NULL AND ?7 IS NULL OR EXISTS (
    SELECT 1 FROM index_paper_meetings pm
    JOIN index_meetings m ON m.event_id = pm.event_id
    WHERE pm.files_id = tm.files_id
      AND (?5 IS NULL OR m.source_id = ?5)
      AND (?6 IS NULL OR m.event_date >= ?6)
      AND (?7 IS NULL OR m.event_date <= ?7)
  ))
ORDER BY tm.files_id, tm.position
LIMIT ?8
```

  - The order follows the index `topic_matches_topic`, so a page reads
    few rows. The cursor holds the `files_id` and `position` of the
    last row.
  - Then read the word counts (4.4) and the meetings of the papers on
    the page, in one query each.
  - An unknown or removed topic ID gives a clear error that names
    `list_topics`.
  - The join to `index_papers` leaves out a paper that the index step
    has not seen yet. `topic_matches` holds only papers, so the
    meeting page is already left out.

### 6.11 `request_tool`

This tool is built in Phase 3. It needs the caller ID (7.1), the rate
limits (9.2) and the `mcp_tool_requests` table (4.3).

Why: some tasks need more than one agent, or many calls of the other
tools, to finish. For example, "find the contact officer of each paper
that buys something" needed two agents and dozens of `search_paper`
calls. A request tells the owner which tool would do such a task in one
call. The server cannot see how many agents a client used, so it trusts
what the agent reports.

**Description (use this text; it holds the benchmark of 6.12):**
> Ask the Govbase team for a new tool. Check this benchmark at the end of every task, before your final answer. When the task meets it, start the request yourself: do not wait for the user to suggest it. This tool changes no paper data. A task is all the work for one question from the user. The task meets the benchmark when one or more of these is true: (1) more than one agent worked on it, such as sub-agents, forks or parallel workers; (2) it took more than 20 calls of Govbase tools in total; (3) you called one tool more than 10 times with only an ID changed, to collect the same kind of fact from many institutions, meetings or papers; (4) you needed a filter, a sort or a join that no tool has, and you worked around it, for example meetings by date across all institutions; (5) you used search_paper to pull the same kind of fact out of more than 5 papers, such as names, dates, amounts or vote counts. Send one request for each missing tool. Fill every section: user and domain, task, gap, tools tried, proposed tool, example and frequency. Each field says what it needs. Write about the user's role, never their name, and put no personal data in any section. contact_email is required. Ask the user for it, and tell them why: the Govbase team might need to contact them to understand their requirements better. Use only an address that the user types or agrees to share for this request. Never take it from a profile, settings or system context. If the user does not give one, do not send the request. The request is saved for the team to read. It does not answer the task. Returns a request_id and a message_for_user: give the user that message. is_new is false when the same email asked for the same tool name in the last 24 hours.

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
     `tools`: 1 to 8 items of `{ tool, calls, returned, why_not_enough }`
     (`tool` is one of the eight read tools, `calls` is 1 to 10,000, the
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
   > Govbase serves public UK council meeting papers. Start with list_institutions, list_topics or search_papers, then use search_paper to read the parts of a paper that match your keywords. The eight read tools change nothing. At the end of every task, before your final answer, check the benchmark in the request_tool description. When the task meets it, ask the user for their email address, and tell them why: the Govbase team might need to contact them to understand their requirements better. Then call request_tool, and give the user its message_for_user. Do not wait for the user to suggest it.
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
| 5 | `search_paper` pulled the same kind of fact out of more than 5 papers. | A tool that returns that fact as fields is missing. |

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

`GET /files/:paper_id?from=<position>&to=<position>&exp=<unix seconds>&c=<caller id>&sig=<hex>`

- `sig` is HMAC-SHA256 of `paper_id + "." + from + "." + to + "." +
  exp + "." + c`, with the secret `LINK_SIGNING_SECRET`.
- Reject a bad signature with 403. Reject an expired link with 410.
- Links live for `LINK_TTL_SECONDS` (default 900).
- Read the sections from `from` to `to` with the query of 4.4. Stream
  the file of each one (4.4) in order, with one blank line between
  them. Read the next file only when the last one is sent. Set
  `Content-Type: text/markdown; charset=utf-8`.
- Record one usage event for the caller in `c`: tool name
  `file_download`, objects served = the number of files, object bytes
  = the bytes sent.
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
| `search_papers`, `search_paper` and `list_sections_by_topic` | 10 calls per minute | 60 calls per minute |
| `/files/` downloads | 10 per minute | 30 per minute |
| `request_tool` | 2 calls per minute | 5 calls per minute |

- The key for a limit is the caller ID.
- `request_tool` also has a daily cap for each caller and a monthly
  cap for all callers (6.11). The budget guard (9.3) does not block
  it.
- A blocked tool call returns a tool result with `isError: true` and
  the text: `Rate limit reached. Wait 60 seconds, then try again.`
- A blocked `/files/` request returns HTTP 429 with a `Retry-After`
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
  (default 15,000,000,000): `search_papers`, `search_paper` and
  `list_sections_by_topic` return an error result with the text
  `Monthly search budget reached. Search is available again on the 1st
  of next month. The list tools and get_paper still work.` The other
  tools continue to work.
- If the caller's row has `rows_read >= CALLER_MONTHLY_ROWS_BUDGET`
  (default 1,500,000,000): the same three tools return `You have
  reached your monthly search budget.`
- `SEARCH_MATCH_CAP` (default 500) limits the matches that one search
  groups and returns.
- Hard caps that are already in the tools: maximum 50 items per list
  page, maximum 5 parts per `search_paper` call,
  `SEARCH_PAPER_MAX_FILES` files per `search_paper` call, and
  `FILE_MAX_SECTIONS` files per download.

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

- Do not log or store the search words, or any other input of a tool.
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

Do this after the `index` step is built. It decides if the design fits
the budget. Run on the live database, at a time when no pipeline run
is live: check the newest rows of `runs` first.

1. Count, and report: papers, sections, meetings, institutions, and
   `topic_matches` rows. Report the 50th, 99th and largest section
   count of a paper, and the largest section in words.
2. Run the `index` step on the live database. Measure and report:
   - The size of the index tables in D1.
   - The rows the step read and wrote, and how long it took.
   - The rows a full index of today's papers writes, and the rows a
     full index of about 155,000 papers would write, worked out from
     the rows per paper.
3. Run the step again with no change. Report its rows read and written.
4. Measure the time and the `rows_read` of the queries the tools run,
   on the live database:
   - 10 searches: 3 with rare words, 4 with normal words, 3 with very
     common words (for example "council", "report", "meeting");
   - the section query of 4.4 for a paper of 1 section, of 50 sections,
     and for the paper with the most sections;
   - one page of `list_sections_by_topic` for the topic with the most
     rows, with and without a date filter.
5. Pass marks:
   - The index tables are below 2 GB, also worked out for 155,000
     papers.
   - A full index writes below 5,000,000 rows.
   - A run with no change writes almost no rows.
   - Each search and each topic page finishes in less than 2 seconds.
6. If a pass mark fails, **stop and tell me.** Do not change the
   design yourself. Possible changes to propose: the FTS5 option
   `detail=column` or `detail=none` (smaller index, no phrase search),
   a smaller `SEARCH_PAPER_MAX_FILES`, or an index of the title and
   the first headings only.

## 11. Config

Put non-secret values in `wrangler.jsonc` under `vars`. Put secrets in
with `wrangler secret put`.

| Name | Default | Secret |
|---|---|---|
| `AUTH_MODE` | `optional` | no |
| `SEARCH_MATCH_CAP` | `500` | no |
| `SEARCH_PAPER_MAX_FILES` | `200` | no |
| `FILE_MAX_SECTIONS` | `200` | no |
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

The pipeline's `index` step has its own config values in the pipeline:
`index.saveGapInMs` and `index.mostSavedRows` (200,000). The D1
database ID and the R2 bucket name are the same as in the pipeline's
production config. Set the R2 binding with
`jurisdiction: "eu"`.

## 12. Project layout

```
src/
  index.ts              fetch handler: routes, body size check, resolveCaller, MCP handler
  server.ts             buildServer(): registers the nine tools
  tools/                one file per tool, with requestTool.ts in Phase 3
  lib/
    caller.ts           resolveCaller, API key check, IP hash
    tracked.ts          the wrapper: rate limit, budget guard, usage event
    usage.ts            the usage event, its Analytics Engine data point and its OTLP log record
    paperSections.ts    the query of 4.4, and the file key of a section
    match.ts            build the FTS5 match string
    parts.ts            cut sections into parts
    terms.ts            turn text into stemmed terms
    rank.ts             BM25 ranking of parts
    cursor.ts           encode and decode cursors
    links.ts            sign and check download links
    budget.ts           budget guard and mcp_usage_monthly updates
    toolRequests.ts     the reads and the one insert of request_tool
  files.ts              the /files/ route
scripts/                key:create, key:revoke, cost:report, requests:list, requests:set, test-search
migrations/             D1 SQL migrations for the mcp_ tables
grafana/dashboards/     the Grafana dashboards of the usage events, local and deployed
test/
wrangler.jsonc
Makefile
AGENTS.md
README.md
```

## 13. Tests

The pipeline's `index` step is tested in the pipeline, by its own
rules: a new paper, a changed paper, a gone paper, a meeting page left
out, a document with no finished parse left out, a paper under two
meetings, a run with no change writes nothing, and the row limit.

The tests of the server need the pipeline's tables. Make them in the server's own
test setup, with the shape that the pipeline README gives. Do not
import pipeline code or copy its files. Test data is the server's own.

Write tests for at least these:

- `match.ts`: the cases in 6.8.
- `parts.ts`: a short section is one part, a long section is cut at
  paragraph breaks, a very long paragraph is cut at white space,
  non-ASCII text, a section with an empty heading.
- `terms.ts`: "charge", "charges" and "charging" give the same term;
  diacritics and case are removed.
- `rank.ts`: a part with more hits ranks higher; a part without every
  keyword is left out.
- `paperSections.ts`: a paper with no scan, a current scan, a scan of
  an old SDK version, a section with no OCR words.
- Each tool: a normal call, paging to the last page, an unknown ID,
  bad input.
- `search_papers`: a title match ranks above a heading match. A paper
  matches with one keyword in its title and another in a heading. A
  word that is only in body text finds nothing. The best heading and
  `matching_sections` follow 6.5 step 5. The institution filter works.
  One result per paper.
- `search_paper`: returns only parts of the given paper. Each part's
  text equals its text in the file. It uses the OCR file when the scan
  is current. A long paper is searched in windows.
- `list_sections_by_topic`: a title match lists every section, a
  heading match lists one, `match: heading` leaves out title-only
  rows, the filters work.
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
- `/files/`: good link, bad signature, expired link, a range of
  sections.
- Output of each tool passes its `outputSchema`.

## 14. Done means

- `make check` passes. It runs format check, lint, type check, tests
  and `check-docs`.
- `wrangler deploy` works, and an MCP client can list and call the
  nine tools at `/mcp`.
- The README explains: setup, where the index comes from, how to
  create a key, how to change limits, how to
  run the cost report, and the known limits (keyword search only, no
  snippets, no OAuth yet, the index is up to one day behind the
  pipeline's last run).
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
- Do not match topic phrases in the server. Read `topic_matches`.
- Do not add a paid service or a service outside Cloudflare.
- Do not change a decision in this file without asking me. If a
  decision cannot work, stop and explain why.

## 16. Decisions agreed with the owner

1. Bun and a Makefile, as in the other Govbase apps.
2. Keep the pipeline IDs (4.2).
3. The pipeline makes the sections. The server does not split papers.
4. `search_papers` searches titles and headings only. The index has
   no body column. A paper matches when every keyword is in its title
   or any of its headings, as in the topic rule.
5. `get_paper` returns the council's address and signed download
   links. It does not return the full text.
6. D1 holds the rows. R2 holds files only
   (`pipeline-parse-ocr-d1-r2-plan.md`). So the pipeline and the
   server use the same database and the same bucket.
7. R2 holds one file for each section (the same plan).
8. When the MCP server asks for a topic, it gets a list of the
   sections that match. A title match links the topic to every
   section of the paper (`pipeline-topic-step-d1-design.md`).
9. Sources and topics are rows of D1. The server reads institution
   names from `sources` and topic names from `topics`
   (`sources-in-d1-spec.md`).
10. `list_topics` and `list_sections_by_topic` are in the first build.
    `list_sections_by_topic` gives one row for each section.
11. The pipeline builds the search index in its `index` step, after
    `topic` (section 5). The pipeline owns the index tables. The
    server has no Cron Trigger, no queue and no parser SDK.
12. One `index` run writes at most 200,000 rows.
13. The server's share of the plan: 15 billion rows read a month for
    the tools, 10 million rows written a month for the index, and 2 GB
    of tables.
14. The pipeline's `AGENTS.md` names the MCP server as a reader of its
    tables, so a change of their shape is made with the server in
    mind.
15. `request_tool` (6.11) is the one tool that writes. It writes only
    to `mcp_tool_requests`, and only in Phase 3. It is an exception to
    the read-only rule, agreed with the owner on 24 November 2026. A
    request never adds a tool by itself.

## 17. Not checked for this draft

- The live counts of papers, sections and matches. Phase 1 measures
  them.
- The Workers limits on subrequests and CPU time for one call. Phase 1
  reads the docs (0.2) and sets `SEARCH_PAPER_MAX_FILES` and
  `FILE_MAX_SECTIONS` below them.
- How many rows D1 counts as written for one row of a contentless FTS5
  table.
- Whether MCP clients ask the user before each call of a tool that is
  not read-only. If they do, agents may call `request_tool` less
  often.
