# Govbase MCP server: what is decided

Last change: 26 December 2026.

This file lists every decision that the owner made about the Govbase
MCP server, `apps/mcp`. It is the one list. No other file keeps a list
of these decisions.

The MCP server is the program that lets an AI tool, such as Claude or
ChatGPT, read the papers of Govbase. MCP is short for Model Context
Protocol, a standard way for an AI tool to call tools on a server.

## The rules of this file

1. When the owner decides something about the MCP server, add it here
   on the same day. Then change `docs/mcp-server-spec.md` to match.
2. Write only a decision that the owner made. A choice of an agent is
   not a decision. When you are not sure, put it under "Not decided
   yet".
3. Write only the decisions in force. When a new decision takes the
   place of an old one, change the row. Do not keep the old one.
4. One decision is one row: the decision in one or two short
   sentences, the date, and where the detail is.
5. When the owner answers a question of "Not decided yet", move it to
   its group as a decision.
6. Write no database ID, no secret and no IP address in this file.

In the tables, "spec" is `docs/mcp-server-spec.md`, "site doc" is
`docs/site-redesign-references.md`, and "README" is the `README.md`
of `apps/mcp`. "No date" means that no file holds the date of the
decision.

## 1. What the server is

| Decision | Date | Detail |
|---|---|---|
| The MCP server is what Govbase sells. | 25 December 2026 | site doc, "Decisions of the owner" |
| The limits of Cloudflare are the source of truth for a design. A limit that the spec set by its own opinion, such as "20 results at most" or "no next page", is not a rule. A plan does not treat it as one. | 26 December 2026 | This file |
| The spend limit of Cloudflare Workers, $10 a month today, can go up. A plan designs for the best result for the user, and shows the cost of each option and the spend limit that it needs. | 26 December 2026 | This file |
| The server keeps the IDs of the pipeline. The pipeline is the app that collects the papers. A paper ID is 64 lower-case hex characters. A meeting ID is `events.id`. An institution ID is `sources.id`. | No date | This file |
| The tools read the tables and the files of the pipeline directly. The server has no timed job, no queue and no parser SDK. | No date | spec 3 and 4 |
| A tool that reads a paper takes the `meeting_id` with the `paper_id`. The pipeline gets no index on `links (document_id)` for this. | No date | README, "The tools" |
| A cursor of `get_paper` is not signed. A cursor is the text that lets an agent read on from a place. The server checks the hash of the text, and that the place is the start of a line. | No date | README, "How `get_paper` reads a paper" |
| The `AGENTS.md` of the pipeline names the MCP server as a reader of its tables. So a change of their shape is made with the server in mind. This also covers the `embeddings` table and the vector records of search. | No date | `apps/pipeline/AGENTS.md` |

## 2. The sign in of AI tools

| Decision | Date | Detail |
|---|---|---|
| An AI tool signs in with OAuth. OAuth is a standard way for an app to ask a person for access. The app never sees a password. | 25 December 2026 | spec 6.1 |
| The address of the live MCP server is `https://mcp.govbase.co.uk`. The docs page of the site is the source of truth for it. | 25 December 2026 | site doc, "Decisions of the owner" |
| The site gives the sign in: it asks the person, and it gives the tokens. The MCP server only checks the token of each request. A token is a long random text that proves what a tool may do. The MCP server is built on a Cloudflare Worker now. | 26 December 2026 | spec 6.1 |
| The MCP server asks the site about the token of each request. A changed plan and a removed access act at the next call. When the site is down, the MCP server answers 503, which means "try again later". It never guesses a plan. | 26 December 2026 | spec 6.2 |
| Open access has ended. A call with no token is refused. The server answers at `/`, and the path `/mcp` is gone. There is no API key and no caller without a name. | 26 December 2026 | spec 6.1 |
| An access token lives 1 hour. A grant, which is one press of "Allow", ends 90 days after its last use. Then the person presses "Allow" again. | 26 December 2026 | site doc, "How the sign in of an AI tool is built" |
| When the person presses "Do not allow", they go back to the AI tool, with an error. | 26 December 2026 | site doc, "The flow of `/allow/`" |
| The error page of `/allow/` says: "This link from your AI tool did not work. Start again in your AI tool." | 26 December 2026 | site doc, "The flow of `/allow/`" |
| The table `tool_grants` of the site has two more indexes: `tool_grants_by_client` on `client_id`, and `tool_grants_by_end` on `ends_at_unix_ms`. | 26 December 2026 | site doc, "How the sign in of an AI tool is built" |

## 3. Plans and the free plan

A plan is what an account may read. `full` is every paper. `free` is
the free plan. `none` means that the person did not finish joining.

| Decision | Date | Detail |
|---|---|---|
| The free plan is the MCP server with the papers of 2023 only. It is an order of £0 on Stripe, and it has the page `/free/`. | 25 December 2026 | site doc, "Decisions of the owner" |
| A free account gets only the papers of meetings in 2023. The date of the meeting decides. One place in the code holds this rule for every tool: the `db` helper. | 26 December 2026 | spec 6.4 |
| A plan with a late payment (`past_due` on Stripe) is a full plan. A plan that is `unpaid` or `paused` is free. | 26 December 2026 | spec 6.2 |
| The plan comes from the store of the site. The site does not ask Stripe at a check. So a plan that ended while a message of Stripe was missed stays full until the person opens the site. | 26 December 2026 | spec 6.2 |
| The text for a free account that asks for more: "This is outside the free plan of Govbase, which has only the papers of meetings in 2023. The full plan has every paper. Tell the user, and give them this address:", then the address of `/plan/`. | 26 December 2026 | spec 6.4 |
| For a free account, the instructions of the server get one more sentence: "This account has the free plan: it has only the papers of meetings in 2023." | 26 December 2026 | spec 6.4 |
| The text for an account with no plan: "This Govbase account has no plan yet. Finish joining at", then the address of `/plan/`. | 26 December 2026 | spec 6.4 |
| A free account gets the plan text for a list of meetings only when there are "other meetings". These are only the meetings that the same call would list for a full account. When there are none, the free account gets an empty list. | 26 December 2026 | spec 6.4 |

## 4. Limits and budgets

| Decision | Date | Detail |
|---|---|---|
| Each account has two limits: the calls in one minute, and a budget of database rows read in one month. | 26 December 2026 | spec 6.7 to 6.10 |
| The calls in one minute, all tools together: 120 for an account with the full plan, and 30 for an account with the free plan. | 26 December 2026 | spec 6.8 |
| The budget of all accounts together is 15,000,000,000 rows read a month. The server's own tables stay below 2 GB. | No date | spec 3 and 6.9 |
| The budget of one account is 1,500,000,000 rows read a month with the full plan, and 150,000,000 with the free plan. | 26 December 2026 | spec 6.9 |
| When an account reaches its own budget of the month, every tool stops for that account, except `request_tool`. | 26 December 2026 | spec 6.9 |
| When all accounts together reach the total budget, only `get_paper` stops, for every account. | 26 December 2026 | spec 6.9 |
| A search counts against the monthly budget of an account, by its real price. One query of the vector index counts as a number of rows read. The number is a config value. There is no budget of searches apart from this one. | 26 December 2026 | spec 5.12 and 6.9 |
| The owner sets a spend alert at Cloudflare, for example at $40. It sends an email only. It stops nothing. | 26 December 2026 | spec 5.8 |
| A tool that stops at the budget of one account gives this text: "You have reached the monthly limit of your plan. The limit resets on the 1st of next month. For a custom plan, email support@govbase.co.uk." | 26 December 2026 | spec 6.9 |

## 5. The server's own data

D1 is the database of Cloudflare. The papers are in the D1 database
`govbase`.

| Decision | Date | Detail |
|---|---|---|
| `request_tool` is the one tool that writes. It writes only to the server's own store. A request never adds a tool by itself. | No date | spec 3 and 6.11 |
| The tool requests are in one D1 database of their own, `govbase-tool-requests`. It is not connected to the papers database `govbase`. The test server and the live server both use it. | 26 December 2026 | spec 6.11 |
| The usage of each month is in one D1 database of its own, `govbase-mcp-usage`. The test server and the live server both use it. | 26 December 2026 | spec 6.10 |
| Both databases have the column `environment`. It holds `dev` for the test server or `production` for the live server. Each server reads, writes and counts only its own rows. | 26 December 2026 | spec 6.10 and 6.11 |
| Cloudflare stores the log lines of the server. Cloudflare's own record of each request stays off, because it holds the IP address of the caller. | 26 December 2026 | spec 6.12 |

## 6. Tools

| Decision | Date | Detail |
|---|---|---|
| `list_institutions` gives `total_count` on every page, and it has the optional input `name_contains`, which finds an institution by its name. | 26 December 2026 | spec 1 |
| The words of the description of `list_institutions`, of its input `name_contains` and of `total_count` are agreed. They tell an agent to search by name and not to read every page. | 26 December 2026 | `apps/mcp/src/tools/listInstitutions.ts` |
| One tool lists meetings: `list_meetings`. It uses no vectors. Its inputs are all optional: `institution_ids` (one or more institutions; with none, all of them), `date_from`, `date_to`, `limit`, `cursor` and `sort`. It gives the meetings newest first, or oldest first when `sort` says so, each with the institution, the title, the date and the paper count. `list_meetings_by_institution` is removed when `list_meetings` is built. | 26 December 2026 | spec 5.10 |
| A rule for every tool that gives a list, today and later: it has the optional inputs `limit` (1 to 50, default 20), `cursor` and `sort`, and its answer has `next_cursor`. The names and the meaning are the same in every tool. The values of `sort` depend on the tool. No tool uses an offset. A test in `apps/mcp` checks the rule. | 26 December 2026 | `apps/mcp/AGENTS.md` and `apps/mcp/src/lib/schemas.ts` |

## 7. Search

Search is not built yet. It is item 4.3 of
`docs/site-production-todo.md`, search by topic.

| Decision | Date | Detail |
|---|---|---|
| Item 4.3 is meaning search, as section 5 of the spec has it: the pipeline step `embed`, the Vectorize index and the tool `search_papers`. With it comes the tool `list_meetings`. | 26 December 2026 | spec 5 |
| Search is meaning search: it finds text with a meaning near the question, also when the words differ. It uses Vectorize, the vector database of Cloudflare, and a pipeline step named `embed`. It does not use Cloudflare AI Search. | 13 December 2026 | spec 5.1 |
| The model is `embeddinggemma-2`. Its size is decided by a test first. The size is the number of dimensions: how many numbers hold the meaning of one passage. Step 0 runs the search test at the short size, 256, and at the full size, 768. If the short size finds the same papers, the size is 256. If not, it is 768. | 26 December 2026 | spec 5.2 and 5.14 |
| All papers are in the search. The step `embed` joins the daily run of the pipeline. It calls the model of Cloudflare Workers AI directly. It works on a paper again only when the paper changed. | 26 December 2026 | spec 5.5 |
| The vector index stores the text of each passage, in the metadata of the vector record. A passage is a short part of a paper. | 26 December 2026 | spec 5.4 |
| A paper of two meetings is found through its newest meeting. | 26 December 2026 | spec 5.4 |
| The pipeline gets the new table `embeddings`, with the columns `file_id`, `run_id`, `ok_run_id`, `hash`, `scan_run_id`, `event_id`, `event_date`, `model` and `passage_count`. `event_date` is a copy of the date that was sent to the index, so that the step sees when a council moves a meeting. There is no copy of the institution, because the pipeline never changes it. | 26 December 2026 | spec 5.5 |
| The pipeline adds an index by date on its table of meetings: `events_by_date`, on `events`. It serves `list_meetings`. | 26 December 2026 | spec 5.10 |
| There is one vector index. The test server and the live server both read it. | 26 December 2026 | spec 5.2 |
| A reranker is not a part of item 4.3. A reranker is a second model that puts the top results in a better order. | 26 December 2026 | spec 5.11 |
| `search_papers` has the input `sort`: by meaning, which is the default, or newest first. Newest first puts the best matches in the order of their meeting date. It is not a full list of all papers in date order. The description says so, and it tells the agent to give a date range when it wants recent papers. | 26 December 2026 | spec 5.6 |
| `search_papers` has a filter by a list of institutions. It is one input that takes one or more institution IDs. | 26 December 2026 | spec 5.6 |
| Each result of `search_papers` has `source_url`, the address of the original paper. | 26 December 2026 | spec 5.6 |
| The reason for these three is a real request in `govbase-tool-requests`. An agent that looked for council procurement papers made 23 calls and covered 8 of 357 institutions. | 26 December 2026 | spec 5.6 |
| On the free plan, `search_papers` and `list_meetings` give only what belongs to meetings in 2023, by the same rule as the other tools. | 26 December 2026 | spec 5.6, 5.10 and 6.4 |
| Keyword search waits. It finds the exact words of a question. It is not a part of item 4.3. The owner decides after meaning search is live, and after more rows in `govbase-tool-requests`. | 26 December 2026 | spec 5.9 |

## 8. Deploy: the test server and the live server

| Decision | Date | Detail |
|---|---|---|
| The database `govbase` is the one for live use. The MCP server reads it. | 26 December 2026 | `docs/site-production-todo.md`, item 2.8 |
| The test server reads the live database `govbase` and its file store, read-only. Its accounts stay test accounts. | 26 December 2026 | spec 6.13 |

## Not decided yet

1. On the free plan, a name search for a council with no meeting in
   2023 finds nothing. Should the answer say that the full plan has
   more?
2. Does Govbase get keyword search? The owner decides after meaning
   search is live. (spec 5.9)
3. Is the order of the work right: search first, then the download
   route and the last limits, then the deploy? (spec 2)
4. The size of the model: 256 or 768? It waits for the test of
   step 0. (spec 5.2 and 5.14)
5. Are a passage size of 300 words, and the title line in the text
   that is embedded, right? Step 0 tests 200, 300 and 500 words.
   (spec 5.3 and 5.14)
6. Deep paging lets an agent read past the 100 best passages of a
   search. Is it built now, with the rest of `search_papers`, or
   later? (spec 5.6 and 5.14, step M6)
7. What are the numbers of the limits that are not built: the limit
   of `request_tool` in a minute, and the limit of downloads?
   (spec 6.8)
8. Where does the MCP server run later, if not on a Cloudflare
   Worker? (spec 6.1)
9. In the cost report, how are fixed costs shared between the
   accounts: the same for each, or by use? (spec 7.1)
10. Are the words of the description of `list_meetings`, and of the
    new sentences of the server instructions, right? (spec 5.13)
11. Are the words of the description of `search_papers` right?
    (spec 5.13)
12. Are the two words of `sort` in `search_papers` right: `relevance`
    and `newest`? (spec 5.13)
