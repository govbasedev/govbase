# The content agent

Status: the owner agreed this baseline on 2026-12-23. The owner wants
to start from it and then change it step by step.

| Part                                              | State on 24 December 2026                         |
| ------------------------------------------------- | ------------------------------------------------- |
| The listener, the record, the judge, the deploy   | Live                                              |
| The metrics for Grafana                           | Written. Live with Part 8 of the runbook          |
| The event of the Worker, in `pipeline-workers`    | Live                                              |
| The round, the writing, the test of two models, the review in Linear | Live |
| The same matter, the public pages, the look at Bing | Written. Live with Part 10 of the runbook |

The runbook is `docs/content-agent-vps-runbook.md`.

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
   value of 55 or more, and at most one of each council. The numbers 3
   and 55 are settings.
4. OpenRouter runs the models that write. Each stage of the writing
   tests at most two models, and an article has one version. See
   **The test of two models**.
5. The batch API is only for the first writing pass, after every paper
   of the round has been through Jev. A model call that a Linear
   webhook starts, such as an edit or a change, is always a live call.
6. Linear sends its webhooks straight to the agent. The agent also
   asks Linear every 15 minutes, so a lost webhook does no harm.
7. The text of an article lives in its issue, and the record of the
   agent keeps the approved text. An approved article goes public on
   the live site. See **The public pages**.
8. A final draft is written only when a person sets `Final draft`.
9. At most three articles go public in a day. A person can choose none,
   one, two or three.

The owner decided these on 24 December 2026, for the work on search:

10. Jev answers one question to say if two papers are about the same
    matter. The pass mark is 80.
11. The public articles live in a new R2 bucket, `govbase-articles`.
12. A public page has a link to the source, and no line about AI.
13. The readers use Copilot. Copilot finds its sources with Bing, so
    the agent measures the pages in Bing. It uses no service of Google.
14. The site is in Google Search Console too, the free tool of Google
    Search. A person reads its numbers there, and the agent does not.
15. Search engines do not list the live site, and it has no articles,
    until its new design is complete. The design is tested at
    `https://dev.govbase.co.uk`, which opens only from the owner's IP
    address.
16. An article is on no site, on the test site only, or on both sites.
    A person moves it with the status in Linear: `On dev` puts it on
    the test site, and `Approved` puts it on the live site too. The
    test site has its own bucket, `govbase-articles-dev`. See **The
    test site**.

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
4. When no event came for 30 minutes and no first draft is open, the
   agent starts a round, at most one with articles in a day. It picks
   the best papers.
5. The agent looks for other councils and older articles on the same
   matter. Then it sends one writing request for each picked paper, in
   one batch for each model.
6. When a batch is done, code and Jev check each article. The agent
   makes one Linear issue for each article, with the status `Waiting`.
7. A person comments on the issue. Linear sends a webhook, and the
   agent changes the article with a live call.
8. A person can set `Final draft`. The agent writes the last version
   with a live call, and sets `Waiting` again.
9. A person sets `On dev`. The agent writes the article to the bucket
   of the test site, and the person reads it there.
10. A person sets `Approved` or `Rejected`. The agent saves the
    decision and the text.
11. The agent writes an approved article to the bucket of the live
    site, and the live site shows it.
12. Once a week the agent reads from Bing how each page does. It can
    propose a change of one page.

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
  article at most, also after a new parse. The record of the paper
  does not change.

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
  Each part is one request, with the facts of the paper and the 17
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

**The stops.** In the old content step a person saw a part before
anything was written, so the limits were only warnings in the issue.
Here a model writes first, so each limit stops a part:

- The title is the name of a meeting formality, such as apologies.
- The titles do not name a matter of news.
- It names or identifies a private person.
- It is the case of one person or one household.
- It is marked exempt, confidential or restricted.
- It says or suggests that a named person or company did wrong.
- It is mostly broken text.
- A content answer or the confidence of an answer is under its limit.
- It records no decision, and it gives no next step after the meeting,
  such as a follow-up meeting. This is a decision of the owner of 25
  December 2026. A part that only asks its meeting to agree a thing
  gets no article, because nobody can see the result in it. Each part
  of a long paper is judged alone.

**Governance disputes.** This is a decision of the owner of 25 December
2026. A governance dispute is a matter that is disputed, that went
wrong, or that many residents would question, in how the council makes
decisions, spends public money or is held to account. An example is a
critical audit. Such a part passes with no decision and no next step,
and gets a news value from 80 to 100. The last two stops of the list do
not count for it. All the others do, so a part that says that a named
person broke the law, was dishonest or was negligent gets no article.
The model gives a councillor or an officer who is blamed by the role
only.

A part that is stopped gets no article. The record keeps its answers
and the name of the limit.

## The pick

A round starts when all of these are true:

- Every paper has been through Jev. A paper that waits for a new try
  holds the round, for about 4 hours at most.
- No event with a paper came for `GOVBASE_RUN_QUIET_IN_MINUTES` (30).
- No first draft is open.
- No article was picked on the same UTC day. So a long wait inside the
  OCR step cannot give 6 articles in one day.

1. The round takes every judged paper of the pool.
2. It keeps the best part of each paper.
3. It keeps the parts with a news value of
   `GOVBASE_LEAST_NEWS_VALUE` (55) or more.
4. It keeps the best part of each council, so one council gets at most
   one article in a round. The owner decided this on 24 December 2026,
   after a run in which one council had the two highest news values.
5. It picks the `GOVBASE_MOST_ARTICLES_IN_ROUND` (3) parts with the
   highest news value.

Every other paper of the round leaves the pool. A paper has one
chance.

## The test of two models

**Words used in this section**

- **Stage:** one of the three kinds of writing: the first draft, an
  edit, and the final draft.
- **A/B test:** two models do the same kind of work on different
  articles, and the results are compared.

The owner decided this on 24 December 2026. The aim is the smallest
test that works, with as little proofreading as possible.

- Jev is always the judge. It is never part of a test.
- Each stage has its own setting: `GOVBASE_DRAFT_MODELS`,
  `GOVBASE_EDIT_MODELS` and `GOVBASE_FINAL_MODELS`. Each holds one
  model, or two with a comma between them. Two models are a test. One
  model is no test. Three models are a wrong setting, and the agent
  does not start.
- An article has one model in each stage, and one version. Nobody
  reads two versions of one article.
- The agent gives an article its three models when it picks the paper.
  The models take turns down the list of picked papers. So when a
  round has two or three articles, each model gets at least one. With
  three articles, one model gets two.
- The model that gets two changes from round to round. The turn
  changes each round for the draft, each second round for the edit,
  and each fourth round for the final draft. So the same two models
  are not always together on one article.
- A new try of an article uses the same model.
- The issue in Linear does not name the models. The record names them.
- The results are one table in Grafana, with one row for each stage
  and model: the articles, the approved ones, the rejected ones, the
  changes that a person asked for, and the texts that failed a check.

## The same matter

**Words used in this section**

- **Matter:** one named thing that councils decide on, such as one
  fund, one law, one scheme or one place.
- **Name:** two or three words in a row that start with a capital
  letter, such as "household support fund".

Many sites can sum up one paper. Only we hold the papers of many
councils. So the agent looks for the matter of a paper in the other
papers, before it writes. It does this once for each article.

- When a paper is judged, code saves the names in its text.
- Code finds the papers of other councils, and our own articles, that
  share a name with the picked paper. A rare name counts more. The
  other articles of the same round are in the look too.
- Jev then says if two texts are about the same matter. Without Jev, a
  shared name such as "Audit Committee" would give a false match.

| What is found | What the agent does with it |
| --- | --- |
| Papers of other councils | It gives the model one fact: "at least N other councils have a paper on the same matter", with at most five names |
| An article of another council | The two pages link to each other |
| An article of the same council | The new article is an update of the older one, and takes its page |

Why it works in this way:

- **Code counts, not the model.** A model can make up a number.
- **"At least".** The record holds only the papers of the last 30 days,
  and Jev reads at most 20 of them for one article. So the true number
  can be higher, and is never lower.
- **One page for each matter of a council.** Two pages on one matter
  take readers from each other in a search.
- **No answer means no guess.** When Jev does not answer about one of
  our own articles, the draft waits. A wrong match writes over a public
  page.

## The first pass

The agent sends the writing requests of a round to OpenRouter as one
batch for each draft model, because a batch has one model only. So a
round of a test sends two batches.

- One request for each picked part. It holds the house style and the
  writer's instructions, today's date, the facts of the paper, and the
  text of the part with no image line.
- Most papers are written before their meeting, so the meeting can be
  over when the model writes. So the instructions say how to write
  about a past date: a planned thing "was due to" happen, and the
  article says once that the paper does not give the result of the
  meeting. An edit and a final draft have the same rules, with the
  date of their own day. No check looks for a wrong tense.
- The reply is plain markdown: the headline as the first line, then
  the body.
- The model is the draft model of the article. It must have a batch
  form at OpenRouter.
- Each request has the article id as its `custom_id`, because the
  results do not come in the order of the requests.
- The model gets no tool. The text of a paper is not trusted: it can
  hold words that look like orders to a model. So a paper can change
  only the words of its own article, and a person reads each article
  before anything is published.

**When the batch ends.** The agent asks OpenRouter once a minute if a
batch has ended. OpenRouter can also send a webhook at the end of a
batch, but the agent does not use it. It would need one more path, one
more secret and one more signature check, and it would save less than
a minute.

A batch can take up to 24 hours. A request that failed or expired goes
into a new batch after `GOVBASE_WRITE_RETRY_WAIT_IN_MINUTES` (60), at
most `GOVBASE_WRITE_MOST_TRIES` (3) times.

**The checks.** They run on each text that a model writes, before a
person sees it, so that a person has less to proofread.

Code checks that:

- the text has a headline and a body.
- each run of words inside quote marks is in the text of the paper.
  Only the case, the spaces and the form of the quote mark can differ.
- each number is in the text of the paper. A whole number under 10 is
  not checked, because a writer can count to 9 in a text.

Then Jev reads the article and the part of the paper, and answers
whether the article:

- states a thing that the paper does not say.
- says that a thing is decided when the paper only proposes it.
- names a private person.

The first two answers stop a text at 50, and the last one at 30. These
are first values. The results of real articles can show better ones.

When one of the first two answers stops a text, Jev gets one more
request, with the same question for each sentence. So the reason names
the sentence that most likely failed, and three at most. A reason about
a private person names no sentence, so that the name does not go to
Linear.

A text that fails a check counts as a failed request. The next request
names the fault, so the model can do better. When Jev does not answer,
the same text is checked again an hour later, for about a day.

## The review in Linear

The agent makes one issue for each article, in the team `Content`,
with the status `Waiting` and the label `Article`. The title is the
headline, and the description is the body. An attachment gives the
address of the paper, with the council, the meeting and the date, so a
person can open the paper with one click. The issue does not hold the
answers of Jev: the record has them. The issue id is a hash, so a
second send makes no second issue.

Linear sends each message of the team to `POST /linear` of the agent.
The agent does these checks:

1. The header `Linear-Signature` must be the hex HMAC-SHA256 of the
   raw body, made with the signing secret.
2. `webhookTimestamp` must be at most one minute from now.
3. Only a change of a person counts: `actor.type` is `user`. A change
   of the application `Govbase`, or with no maker, is dropped. So a
   change that the agent makes starts nothing.

The agent answers 200 at once, because Linear waits only 5 seconds.
The work comes after the answer. The agent uses the message only as a
sign that something changed: it then reads its waiting issues from
Linear. So it saves no message, and a message that comes twice does no
harm.

The agent puts a thumbs up on each new comment before it starts the
change, also while it works on another article. So the person knows that
the comment has arrived. A comment of an issue with another status than
`Waiting` or `Final draft` gets none, because the agent does nothing
with it.

| A person                          | The agent                                             |
| --------------------------------- | ----------------------------------------------------- |
| comments on a waiting issue       | changes the article with a live call to its edit model |
| sets `Final draft`                | writes the last version with a live call to its final model, and sets `Waiting` again |
| sets `On dev`                     | saves the text of that moment, and shows it on the test site only |
| sets `Approved`                   | saves the decision and the text of that moment, and shows it on both sites |
| sets `Rejected`                   | saves the decision and the text of that moment, and takes it off both sites |
| edits the description by hand     | nothing. The next change starts from the edited text, but a rewrite does not |

**A change.** The live call holds the text of the part, the article as
it is in Linear now, and all new comments of the issue. The comments of
before go with it as a block of their own, so that the model keeps a
decision that a person gave. A rewrite is the exception, see below.

- The same checks run on the reply. The new comments count as the paper
  too, so a person can add a fact. For the question about a decision,
  all comments of the issue count.
- When the checks pass, the agent replaces the article and adds a
  comment that lists only the sentences that changed. So a person does
  not read the whole article again.
- A comment can ask for a rewrite of the whole report. The model then
  writes a new article in the editorial style. By decision of the
  owner, its source is the markdown of the paper, and not the old
  article. The model and the checks get the part of the paper, the
  older report when there is one, and all comments of the issue. They
  do not get the old article. So an error of the old article cannot
  stay, and an edit by hand is lost: a fact that must stay goes in a
  comment. The comment of the agent gives no list then. It asks
  the person to read the whole text, and names each number that the old
  text had and the new text does not have.
- When a check fails, the article stays, and the comment says why. The
  same is true for a reply that is cut off, such as at the limit of
  tokens. The hidden thinking of the model counts in that limit.
- When the issue changed while the model wrote, the agent drops the
  new version and starts again from the issue as it is now. It reads
  the issue just before and just after it writes the text. When a
  person approved or rejected the article in between, the agent puts
  back the text that the person saw. Only an edit by hand, or an
  approval of a final draft, in that same second can be lost.
- When Linear fails at that moment, the issue can be `Approved` or
  `On dev` with a text that the person did not see. The agent does not
  put it on a site. It sets `Waiting` again and asks the person to
  check the text.
- The agent saves its answer in the record before it sends it to
  Linear. So when Linear fails halfway, the next look sends the rest,
  and the model is not paid again. After 5 failed sends the agent
  gives the answer up, so that the next comment is handled.
- The record keeps the text of the paper from the first draft, so each
  change uses the same text.
- A final draft works in the same way. It is not required: a person
  can approve a good first draft at once.
- An article gets at most `GOVBASE_MOST_CHANGES_OF_ARTICLE` (10)
  changes, with the final drafts in that number.

**The net.** Linear sends a failed webhook again only three times:
after 1 minute, 1 hour and 6 hours. It can turn off a webhook whose
address keeps failing. So every `GOVBASE_LINEAR_LOOK_WAIT_IN_MINUTES`
(15) the agent reads its waiting issues from Linear, with their status
and comments, and does what a lost webhook would have started.

The owner changes the address of the webhook in Linear to
`https://content.govbase.co.uk/linear`. After that, the `POST /linear`
part of the Worker does nothing. It is still in `pipeline-workers`, and
goes away in a later change, with its secret and its status names.

## The public pages

**Words used in this section**

- **Bucket:** a folder for files at Cloudflare R2.
- **Page slug:** the last part of the address of a page.
- **Sitemap:** a file that lists our pages for a search engine.

The agent writes each approved article as a file in the bucket
`govbase-articles`, with an index of all pages. The site, `apps/site`,
is a Worker that reads the bucket. So an article is public in a few
minutes, and no person deploys anything.

- The address is `https://govbase.co.uk/articles/<page slug>/`. The
  page slug is the title of the article in small letters. It never
  changes, also when the headline changes. When another page has the
  same title, the new page gets `-2` at the end.
- `https://govbase.co.uk/articles/` lists every article, newest first.
  There is no page for one council.
- The page has the headline, the text, the dates, a link to the paper
  of the council, and links to our pages on the same matter and of the
  same council. The site also has a sitemap.
- The bucket has its own key. The key of the bucket `govbase` still
  only reads, so a fault of the agent cannot harm the papers.

| A person changes an approved issue to | What happens |
| --- | --- |
| `Waiting` or `Final draft` | The review opens again. Both sites keep the old text |
| `On dev` | The test site shows the new text. The live site keeps the old text until the next `Approved` |
| `Rejected` | The page goes off both sites. When the article was an update, the older article comes back |

- One address holds one matter of one council. The article with the
  latest approval is on the page, by the time that Linear gives.
- A person can approve a rejected article again for 30 days.
- The record of the agent decides what is public, and the bucket
  follows. When the bucket fails, the agent tries again after 15
  minutes. So a rejected text goes off the site also when the first
  try failed.
- After a start, the site stays as it is until the agent has read the
  statuses from Linear.

## The test site

**Words used in this section**

- **Live site:** `https://govbase.co.uk`. Everyone can open it.
- **Test site:** `https://dev.govbase.co.uk`. Only the owner can open
  it.
- **Promote:** to move an article from the test site to the live site.
- **Hash:** a short code that changes when a text changes.

An article is in one of three places. Its status in Linear says which:

| Status in Linear | On the test site | On the live site |
| --- | --- | --- |
| `Waiting`, `Final draft` or `Rejected` | No | No |
| `On dev` | Yes | No |
| `Approved` | Yes | Yes |

- There is one exception. While a person changes a live article, the
  live site keeps the old text until the next `Approved`.
- To promote an article, a person changes `On dev` to `Approved`. The
  live site shows the text that the issue has at that moment, at the
  address that the article had on the test site.
- `On dev` is not required. A person can set `Approved` at once, and
  the article goes on both sites.
- Each site has its own bucket, and one key writes to both. A bucket
  of its own means that the live site cannot show an article that no
  person approved, also when the site has a fault.
- The test site shows all pages of the live site too. So the new
  design is tested with real pages.
- The agent keeps the hash of each file of the test site in its
  record, and writes only the files that changed.

## The look at Bing

**Words used in this section**

- **Place:** where a page stands in the results of a search. Place 1
  is the top.
- **View:** one time that a page shows in the results.
- **Bing Webmaster Tools:** the free tool in which Bing shows how
  people find a site.

Once a week the agent asks Bing for the views, the clicks and the place
of each page, and keeps them in its record. Then it can propose a
change of one page.

- It chooses a page at place 4 to 20, with 20 views or more in 28 days.
  Such a page is near the top, so a small change can help. The text
  must be 28 days old, and a page gets one proposal in 90 days.
- The change answers the searches that people used to find the page.
  It uses only facts of the paper, and passes the same checks as an
  edit.
- The proposal is a comment on the approved issue. A person who wants
  it sets `Waiting` in 14 days, checks the text and sets `Approved`.
  With no answer, nothing changes. So search never changes a page on
  its own.
- Strangers write the searches. They go to the model as data, after a
  check of their form.

Bing gives no numbers for Copilot to a program. A person reads them on
the page **AI Performance** of Bing Webmaster Tools.

## The record

The record is one SQLite file on the volume of the VPS. It holds:

| Table            | One row for each                                           |
| ---------------- | ---------------------------------------------------------- |
| `taken_events`   | event id that the listener took                            |
| `papers`         | paper: its facts, its run ids, its state and its try count |
| `parts`          | part of a judged paper: its news value and its answers     |
| `articles`       | article: its paper, its round, its three models, its batch, its state, its text and its counts |
| `paper_names`    | name in a judged paper of the last 30 days                 |
| `matters`        | article whose matter was looked up                         |
| `matter_links`   | pair of articles on the same matter                        |
| `pages`          | article that has an address: its page, its text and its dates |
| `page_files`     | page: which text its file in the bucket has                |
| `dev_files`      | file of the test site: the hash of its text                |
| `page_looks`     | look at Bing                                               |
| `page_results`   | page and day: the views, the clicks and the place in Bing  |
| `page_proposals` | article with a proposed change that waits for a person     |

The id of an article is also the id of its issue in Linear.

The agent writes nothing to the D1 database, and in R2 only to the
buckets `govbase-articles` and `govbase-articles-dev`. When the file is
lost, the papers that wait
are lost, and so are the results of the test of two models and of Bing.
The issues in Linear stay, but the agent does not know them any more,
so it does not answer a comment on them. The public pages stay too,
until the next article goes public. Then the agent writes a new index
with only the pages of its new record. So the old pages are no longer
in the lists or the sitemap, but their addresses still work. There is
one exception. The new record does not know the old addresses. So a new
article with the same title as an old page, also of another council,
takes the address of that page and writes over it.

## The server

One Docker image on the VPS, with the three services of the improve
agent: the network container, the app, and `cloudflared`.

- One user runs the app. No code that a model wrote runs on this
  server, so the second user of the improve agent is not needed.
- The network container lets traffic out only to Jev, OpenRouter,
  Linear, R2, Bing, Grafana and the tunnel. No address of a council is on
  the list, so the agent cannot request `paperUrl`.
- The tunnel gives two paths: `/events` for the Worker and `/linear`
  for Linear. Each checks a signature with its own secret. Every other
  path gets 404.
- The VPS has no open port but SSH.
- A push to `main` builds the image and deploys it, as for the improve
  agent.
- The VPS installs its security updates at 02:00 UK time, and restarts
  at 03:30 UTC when an update needs it. Every Govbase server has
  these two times, so no server updates or restarts during the
  morning run of the pipeline at 06:00 UK time.

The agent sends its metrics to Grafana Cloud each minute, and
`grafana/` in the app holds two dashboards and the alert rules. A
dashboard has at most 5 panels, as in the pipeline. The README of the
app lists the metrics.

The secrets are GitHub secrets of `content-agent`, sixteen in all.
The owner sets them with the wizard `deploy/set-secrets.sh`, and
GitHub Actions writes them on the VPS at each deploy. The Worker holds
the secret of the events as `CONTENT_EVENT_SECRET`.

| Secret                                         | What it is                           |
| ---------------------------------------------- | ------------------------------------ |
| `CONTENT_HOST`, `CONTENT_SSH_KEY`, `CONTENT_KNOWN_HOSTS` | The login of the deploy    |
| `CONTENT_TUNNEL_TOKEN`                         | The token of the tunnel              |
| `GOVBASE_EVENT_SECRET`                         | The secret of the events             |
| `GOVBASE_R2_ACCESS_KEY_ID`, `GOVBASE_R2_SECRET_ACCESS_KEY` | A key that only reads    |
| `GOVBASE_JEV_API_KEY`                          | The key of Jev                       |
| `GOVBASE_OPENROUTER_API_KEY`                   | The key of OpenRouter                |
| `GOVBASE_LINEAR_CLIENT_ID`, `GOVBASE_LINEAR_CLIENT_SECRET` | The sign-in of the app `Govbase` |
| `GOVBASE_LINEAR_WEBHOOK_SECRET`                | The signing secret of the webhook    |
| `GOVBASE_GRAFANA_API_TOKEN`                    | The token that sends metrics         |
| `GOVBASE_ARTICLES_ACCESS_KEY_ID`, `GOVBASE_ARTICLES_SECRET_ACCESS_KEY` | A key for the buckets `govbase-articles` and `govbase-articles-dev` only |
| `GOVBASE_BING_API_KEY`                         | The key of Bing Webmaster Tools      |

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

## Not built

- A check of the article at the moment of approval. A person who edits
  the text by hand checks it alone.
- An alert for the writing, the review, the public pages and the look
  at Bing. The seven alert rules of the agent are full, so a wrong key
  of one of them shows only in the log.
- A list of the matters that other sites show for and we do not. The
  owner has not named those sites yet.

## Open points

- The house style. The first one is the draft from section 22.2 of the
  deleted design, `docs/pipeline-content-step-design.md`. It is in
  `src/write/prompts.ts` of the app. On 24 December 2026 the owner
  added an editorial style, in `src/write/editorialStyle.txt`. Only
  the owner changes that file. The README of the app says which rules
  come before it. The first articles in this style can show if more
  texts fail the checks: the style asks why the news matters, and the
  checks stop an effect that the paper does not give.
- The two models of each stage. By decision of the owner, the test is
  Google against OpenAI for now. All three stages start with Gemini 4
  Neon and GPT-6.2 Sol. The owner can change each one with one line
  of `deploy/settings.list`.
- The number of articles is small: at most 3 in a day, so about 45 for
  each draft model in a month. A small difference between two models
  can be chance.
- The use of the statuses `Written`, `Not written` and `Expired` in
  Linear. The agent uses none of them.
- The check `overstates_the_stage` compares an article with its paper
  and, by decision of the owner, with all comments of a person. It does
  not count the older article or an edit by hand. So it can stop an
  update that says that a council has decided, when only the older
  article says so. A comment that gives the decision solves it.
- Two pages of one council can become one matter later, when a third
  article is on the matter of both. The new article takes the page
  that was approved last, and the other page stays.
- A paper that was judged before the look for the same matter went
  live has no saved names, so it is not in the count.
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
2. The pick, the first pass by batch, and the issue in Linear. Written
   on 24 December 2026, with the test of two models.
3. The webhook of Linear, the changes by live call, and the net.
   Written on the same day. Still to do: delete the `POST /linear` part
   of the Worker, after the owner changed the address of the webhook.
4. The removal of the content step from the pipeline. Done in the code
   on 24 December 2026, before parts 2 and 3.
5. The same matter, the public pages and the look at Bing. Written on
   24 December 2026. The scope is `docs/content-agent-search-scope.md`.
6. The test site with its own bucket, and the status `On dev`. Written
   on 24 December 2026.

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
