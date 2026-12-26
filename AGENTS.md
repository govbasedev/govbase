# govbase workspace

This folder is a workspace, not one project. It has three top-level
folders. `apps/` holds independent app repositories side by
side so an agent can work across them. `docs/` holds the shared design
documents. `design/` holds the agreed design of the site as web pages.

| Folder                          | GitHub repository        | Language                          |
| ------------------------------- | ------------------------ | --------------------------------- |
| `apps/pipeline`                 | pipeline                 | TypeScript, on Bun                |
| `apps/parser-sdk`               | parser-sdk               | TypeScript, on Bun                |
| `apps/browser`                  | browser                  | TypeScript, on Bun                |
| `apps/relay`                    | relay                    | nginx config, bash                |
| `apps/site`                     | site                     | TypeScript, on Bun, with Astro    |
| `apps/mcp`                      | mcp                      | TypeScript, on Cloudflare Workers |
| `apps/pipeline-workers`         | pipeline-workers         | TypeScript, on Cloudflare Workers |
| `apps/improve-parser-sdk-agent` | improve-parser-sdk-agent | TypeScript, on Bun                |
| `apps/content-agent`            | content-agent            | TypeScript, on Bun                |

Each app folder is its own git repository. The workspace repository
ignores them. The workspace tracks this file, `README.md`, `Makefile`,
`.gitignore`, `.claude/`, `design/`, `docs/`, and `tools/`, which holds
the workspace's own commit hook and its test.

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
13. As an agent, when the user has said yes to a commit or a merge,
    do it yourself. When you cannot, such as when the sandbox does not
    let you write to a repository, give the user the commands to copy
    and paste, as a last resort. Try the commit first. Put all the
    commands in one block that runs from one folder. Name the exact
    files, the full commit message and the branch, and leave out every
    change that is not yours. Say why you could not do it.

## Commit messages

Every commit in every repository, the workspace included, follows the
Git project's guide, "Describe your changes well" in
https://git-scm.com/docs/SubmittingPatches#describe-changes.

- Write the subject in the imperative mood, as an order to the code,
  such as `add the COINS meeting reader`. The subject completes the
  sentence "If applied, this commit will …", the test in
  https://cbea.ms/git-commit/#imperative.
- Start the subject with the verb. The Git project puts an area such
  as `doc:` first; these repositories leave the area out, so the
  subject reads as one sentence after "If applied, this commit will".
- Start the subject with a lowercase letter, as the Git project does
  after its area. Beams' guide capitalises it; these repositories
  follow Git.
- End the subject with its last word, not a full stop. Aim for 50
  characters. 72 is the limit.
- When a commit does more than one thing, add a body after one blank
  line. The body says what changed and why.
- A release commit that `make patch`, `make minor` or `make major`
  writes keeps its own form, such as `minor: v0.27.0`.

The `commit-msg` hook in `tools/git-hooks/` checks each message before
git makes the commit. `make install` turns it on. Every app holds the
same copy as the workspace, so an app that is cloned alone still has
it. To change the hook, change the workspace copy, run
`sh tools/testCommitMsgHook.sh`, and copy the hook into every app.
`make check-hooks` fails when a copy is missing or differs, or when
the hooks are off in a repository.

Git writes some messages itself, and they break the rule: a merge
commit's `Merge branch …` and a revert's `Revert "…"`. Merge with
`git merge --ff-only` where you can, or give the merge commit a
message by the rule. `git revert` and `git cherry-pick` do not run the
hook, so reword their commit with `git commit --amend`, which does. A
commit made on GitHub, by a workflow, by Renovate or by the merge
button, never meets the hook.

## The name

The product is named Govbase. Write `Govbase` in text, titles,
dashboards, alerts and messages. Write `govbase` where lowercase is
needed, such as in a host name, a package name, a metric name, a label
or a file path. Never write `GovBase` or any other spelling.

## Column names

Every column of every database table has a singular name. A column
holds one value in each row, so its name names one thing.

- Write `request_id`, not `requests_id`.
- A column that counts things is `<thing>_count`, such as
  `scan_page_count`, not `scan_pages`.
- A column that holds one JSON object with many values still has a
  singular name, such as `config`.
- A unit at the end of a name, such as `_ms` in `ended_at_unix_ms`, is
  not a plural.
- The rule covers columns only, not table names.

Each app that makes tables checks its columns with a test. In the
pipeline, a test of the list store fails when a column has a plural
name.

## Conventions every app follows

- An `AGENTS.md` at the app root with that app's rules. No
  `CLAUDE.md`.
- A `Makefile` at the app root with these targets:
  - `install` installs dependencies and runs `hooks`.
  - `hooks` turns on the git hooks in `tools/git-hooks/`, with the
    `commit-msg` hook among them.
  - `check` runs format check, lint, type check, and tests. It exits
    non-zero on any failure.
- One `README.md` at the app root is the only documentation. The
  `check` target depends on `check-docs`, which fails if any other
  documentation file exists.
- Every server that an app sets up installs its security updates at
  02:00 UK time, and restarts at 03:30 UTC when an update needs it.
  So no server updates or restarts during the morning run of the
  pipeline, which starts at 06:00 UK time. One file in each app sets
  both times: `tools/vps/installHost.sh` in `pipeline`,
  `deploy/prepare.sh` in `improve-parser-sdk-agent` and in
  `content-agent`, `relay-server-times.sh` in `relay`, and
  `set-server-times.sh` in `browser`, which also holds the same
  values in `cloud-init.yaml`. Ask the owner before you change a
  time, and change every one of these files in the same piece of
  work. A new server gets the same two times in its setup file.

## Adding an app

1. Create its GitHub repository.
2. Add its folder name to `REPOS` in the `Makefile`.
3. Add a row to the table above.
4. Give it an `AGENTS.md`, a `README.md`, and a `Makefile` with
   `install`, `hooks`, `check`, and `check-docs`.
5. Copy `tools/git-hooks/commit-msg` from the workspace into it, and
   run `make install` in it.

## Workspace commands

```
make clone           clone any app repo that is missing
make pull            git pull in every app folder
make status          git status in every app folder
make install         run make hooks, then make install in every app folder
make hooks           turn on the commit-msg hook in the workspace repository
make check           run check-agents and check-hooks, then make check in every app
make check-agents    fail if a CLAUDE.md hides the AGENTS.md files
make check-hooks     fail if a commit-msg hook is wrong, missing, different or off
```

A target only touches app folders that exist on disk, so you can
work with one app cloned and the rest absent.
