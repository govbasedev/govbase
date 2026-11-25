# govbase workspace

This folder is a workspace, not one project. It has two top-level
folders. `apps/` holds independent app repositories side by
side so an agent can work across them. `docs/` holds the shared design
documents.

| Folder                 | GitHub repository | Language           |
| ---------------------- | ----------------- | ------------------ |
| `apps/pipeline`        | pipeline          | TypeScript, on Bun |
| `apps/parser-sdk`      | parser-sdk        | TypeScript, on Bun |
| `apps/browser`         | browser           | TypeScript, on Bun |
| `apps/relay`           | relay             | nginx config, bash |
| `apps/site`            | site              | TypeScript, on Bun, with Astro |
| `apps/mcp`             | mcp               | TypeScript, on Cloudflare Workers |

Each app folder is its own git repository. The workspace repository
ignores them. The workspace tracks this file, `README.md`, `Makefile`,
`.gitignore`, `.claude/`, and `docs/`.

There is no `CLAUDE.md` anywhere in this workspace. Claude Code reads
`AGENTS.md` only when no `CLAUDE.md` or `CLAUDE.local.md` exists in the
working folder or above it. `make check-agents` fails if one appears.

## Rules

1. Before you edit inside an app folder, read that folder's
   `AGENTS.md`. Its rules win over this file inside that folder.
2. Every app owns its own linting, formatting, type checking,
   tests, test fixtures, and tooling. Do not add shared code, config,
   or fixtures at the workspace root.
3. Run each app's checks with that app's own tools. From the
   workspace root, `make check` runs them all.
4. Do not import code across app folders. Do not copy files
   between app folders unless the task says so.
5. Branches, commits, and pull requests happen inside each app
   folder. A change that spans apps is one branch per app, all
   with the same branch name.
6. Never run `git add`, `git commit`, or `git push` from the workspace
   root for app code. The workspace `.gitignore` hides the app
   folders, so it would not work anyway.
7. Skills that apply to every app live in `.claude/skills/` here.
   Skills for one app live in that app's own `.claude/skills/`.
8. Each app holds one `README.md` at its root and no other
   documentation. Do not add any other markdown file, a `docs/`
   folder, a `CHANGELOG`, or design notes inside an app. The only
   other markdown file allowed is `AGENTS.md` at the app root.
   Shared documentation goes in the workspace `docs/` folder. A hook
   in `.claude/settings.json` blocks writes that break this rule, and
   `make check-docs` in each app fails if a stray file exists.
9. As an agent, do not add comments to code. This covers inline
   comments, block comments, notes such as `TODO` or `FIXME`, and
   commented-out code. Put any explanation in your reply to the user,
   not in the file. Leave existing comments as they are. This is a
   rule for agents only. It is not a code standard for the people who
   work in these repositories. Each app has its own lint rules for
   comments, and those rules decide what a human may write.
10. Documentation always goes in the workspace `docs/` folder, as a
    markdown file in this repository. Never write it as a hosted
    artifact, such as a Claude Doc or a claude.ai page. When the user
    asks for a doc, an explanation to keep, or notes on code, write
    a file in `docs/`, and give the user its path.
11. As an agent, after you change code in an app and its checks pass,
    use the `reviewer` agent to review the change, before you tell the
    user the work is done. Its file is `.claude/agents/reviewer.md` in
    the workspace, and that file sets its effort and says what it looks
    for. Give it the diff, the app's `AGENTS.md` and the spec, and not
    your own conclusions. Fix
    each finding, or say why you did not. In your reply to the user,
    list what the review found, what you fixed and what is left open.
    A change to documents only needs no review.
12. Never build backwards compatibility when you add a feature or
    refactor code. Backwards compatibility is code that keeps an old
    shape, an old path or an old behaviour working beside the new one.
    Do not add a fallback read of an old folder, a second code path
    for an old record shape, a migration step inside an app, a
    deprecated alias, or a flag that turns the old behaviour back on.
    Change every caller to the new form in the same change, and delete
    the old code. A change of this kind can cause a regression: a
    thing that worked before the change and does not work after it,
    such as stored data in the old shape that the new code cannot
    read. Before you make the change, tell the user what will stop
    working, and ask if they are okay to continue. Wait for a yes.
    When stored data has the old shape, let the owner decide what to
    do with it.

## The name

The product is named Govbase. Write `Govbase` in text, titles,
dashboards, alerts and messages. Write `govbase` where lowercase is
needed, such as in a host name, a package name, a metric name, a label
or a file path. Never write `GovBase` or any other spelling.

## Conventions every app follows

- An `AGENTS.md` at the app root with that app's rules. No
  `CLAUDE.md`.
- A `Makefile` at the app root with these targets:
  - `install` installs dependencies.
  - `check` runs format check, lint, type check, and tests. It exits
    non-zero on any failure.
- One `README.md` at the app root is the only documentation. The
  `check` target depends on `check-docs`, which fails if any other
  documentation file exists.

## The topic rule

A meeting has a topic when one of its papers has a hit for one of the
topic's phrases in the paper's link title or in one of its heading
lines. A hit in the body does not count. The meeting page itself is not
a paper.

- `hasTitleOrHeadingHit` in `apps/site/src/lib/buildNationalData.ts`
  is the source of truth for this rule. Every chart and page of the
  site uses it.
- The pipeline's topic step is built around it. It matches phrases in
  two places only: the link title of each paper in the `links` table,
  and the heading of each section in the `sections` table. It saves a
  row of `topic_matches` for each section and topic with a match,
  with `title_match` and `heading_match` flags. The site reads
  `MAX(title_match)` and `MAX(heading_match)` for each paper as the
  `title` and `headings` of its mentions.
- Which lines are headings is decided in these places. The parser SDK
  marks them when it reads a document: `src/pdf/buildPdfBlocks.ts`,
  `src/pdf/readHeadingLevels.ts` and `src/pdf/readRunningLines.ts`,
  with the pipeline config value `textReading.headingLeastSizeShare`,
  `src/word/readWordTree.ts`, `src/html/readHtmlTree.ts` and
  `src/markdown/buildMarkdown.ts`. `src/markdown/readMarkdownSections.ts`
  then cuts the markdown into the sections whose headings the parse
  step saves. The topic step turns each title and heading into plain
  words with the SDK's `src/markdown/readPlainText.ts`, and matches
  the phrases in
  `apps/pipeline/src/domain/buildTopicStep/buildTopicStep.ts`. A
  change to any of these changes what the rule finds.
- Ask the owner before you change this rule in any app. This covers a
  change to `hasTitleOrHeadingHit`, to the zones the topic step counts,
  to which lines count as headings, and to the meeting page exclusion.
  Say what would change and why, and wait for a yes. Do this even when
  the task seems to need the change.

## Adding an app

1. Create its GitHub repository.
2. Add its folder name to `REPOS` in the `Makefile`.
3. Add a row to the table above.
4. Give it an `AGENTS.md`, a `README.md`, and a `Makefile` with
   `install`, `check`, and `check-docs`.

## Workspace commands

```
make clone           clone any app repo that is missing
make pull            git pull in every app folder
make status          git status in every app folder
make install         run make install in every app folder
make check           run check-agents, then make check in every app
make check-agents    fail if a CLAUDE.md hides the AGENTS.md files
```

A target only touches app folders that exist on disk, so you can
work with one app cloned and the rest absent.
