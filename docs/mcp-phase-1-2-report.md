# Report: MCP server, Phases 1 and 2

24 November 2026. The design is `docs/mcp-server-spec.md`.

Phases 1 and 2 are built. A Claude agent used the MCP server's tools
from a server that ran on the owner's computer.

Words used in this file:

- **MCP**: Model Context Protocol. A standard way for an AI agent to
  call tools on a server.
- **Index step**: the pipeline step that builds the search index the
  MCP server reads.
- **Remote bindings**: a Wrangler setting that lets a Worker on this
  computer read the live D1 database and R2 bucket.

## 1. What was built

| App | Commits | Checks |
|---|---|---|
| Pipeline: the new `index` step | `eb86361` | 612 tests, 100% coverage |
| MCP server: the setup and the eight tools | `f341a38`, `5b6b6b7` | 108 tests |
| Spec `docs/mcp-server-spec.md` | Updated for the index step | — |

Both apps are pushed to GitHub.

An independent reviewer checked each app. The pipeline review found 7
points, and 5 were fixed. The MCP review found 6 points, and 4 were
fixed. Section 6 lists the open points.

## 2. Measurements on the live database (spec section 10)

The live data holds about one month: 2,831 papers, 12,844 sections,
211 meetings, 138 councils and 6,405 topic matches. Most papers have 1
section, 99% have 55 or fewer, and the largest has 415. The largest
section has 371,027 words.

| Pass mark | Result |
|---|---|
| The index tables are below 2 GB | Pass. About 1.7 MB of text today. At 155,000 papers, the estimate is about 100 to 200 MB. D1 has no `dbstat` view, so this is an estimate. |
| A full index writes below 5 million rows | Pass, estimated. Today's full index wrote 8,704 rows. At 155,000 papers that is about 480,000 rows, plus D1's own index rows, which were not measured. |
| A run with no change writes almost no rows | Pass. "Nothing to do", in 12 seconds. A Cloud Run job of the step on 24 November also found nothing to do. |
| Each search and topic page finishes in less than 2 seconds | Pass. 10 searches took 0.2 to 1.5 ms each. The paper with the most sections loaded in 1.2 ms, and topic pages in less than 1 ms. |

## 3. Running the server in Claude Code

- With the app's test data: the server was started, all 8 tools were
  called over MCP, and a Claude agent with only this server loaded
  found the tools, called 5 of them, and answered correctly.
- With live data: the account's `workers.dev` subdomain is registered
  (`shaun-fae.workers.dev`), so remote bindings work. The server stays
  private, because its config keeps `workers_dev` and `preview_urls`
  off.

To run it:

```
cd apps/mcp
bun run dev
claude mcp add --transport http govbase-local http://localhost:8787/mcp
```

Then start a new Claude Code session and type `/mcp` to see
`govbase-local` with 8 tools. To try it with test data and no network,
use `bun run dev:local` in place of `bun run dev`. To remove the server
from Claude Code, run `claude mcp remove govbase-local`.

## 4. Workarounds on the owner's Mac

- **Node.** The Mac has Node 22.9. Wrangler and the test runner need
  22.12 or newer. `bun install` in `apps/mcp` also installs Node
  22.23.5 into the app. A Mac with an Apple chip needs its own newer
  Node.
- **macOS.** The Mac runs macOS 12.7. The Workers runtime needs 13.5.
  A script builds a patched copy of the runtime once, with Xcode's
  tools, and sets `CI=true` to skip Wrangler's version check. On newer
  macOS and on Linux it does nothing. An update of macOS removes the
  need for it.

## 5. Things to know

- **Local SQLite in the pipeline.** Before a local run with
  `d1.store: file`, set `d1.sqliteLibraryPath:
  /usr/local/opt/sqlite/lib/libsqlite3.dylib` in the local pipeline
  config. The tests find Homebrew's SQLite by themselves.
- **A new config minimum.** `d1.mostBatchStatements` must be 5 or
  more, because the save of one paper is 5 statements.
- **`get_paper`.** Its description promises download links, but
  `downloads` stays empty until Phase 3 adds them.
- **The protocol.** MCP 2026-07-28 has no `initialize` call. The server
  supports the new style and the older one, so current clients work.
- **Small choices in the build:**
  - a date filter leaves out meetings with no date;
  - the topic match flags are `true` or `false`, not 1 or 0;
  - search results with equal scores come in a fixed order.
- **The Grafana board.** `apps/pipeline/grafana/dashboards/pipeline-index.json`
  has two panels: the rows written and the run duration. A run with
  nothing to do sends no data to either panel. The "Rows written"
  panel uses `increase(...[1h])`, which needs two data points, so a
  short run that saves its rows at once may show nothing. This is not
  checked yet.

## 6. Left open

- **A security decision for Phase 3.** The MCP SDK advises a check of
  the `Host` and `Origin` headers, to block DNS rebinding (a way for a
  web page to reach a server on the reader's computer). The check
  needs the public host name, for example `mcp.govbase.co.uk`.
- **Two short delays.** While the index is behind the live tables, a
  paper's section count can differ from its section list. A removed
  paper can leave one stale meeting link until a later index run. Later
  runs fix both.
- **Not checked.** `wrangler deploy`, Phases 3 and 4, and the new
  pipeline tests on Linux CI.

## 7. For the owner

1. Try `bun run dev` with Claude Code, as in section 3.
2. Commit the workspace `Makefile` and `AGENTS.md`, which now list
   `mcp`.
3. Check the Grafana board, as in section 5.
