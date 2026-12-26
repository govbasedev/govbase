# To do before Govbase goes live

26 December 2026.

This list holds only what we already agreed. It adds no new scope. The details
are in `docs/site-redesign-references.md`.

Words used here:

- The **live site** is `https://govbase.co.uk`. The **test site** is
  `https://dev.govbase.co.uk`, and only your IP address can open it.
- The **MCP server** is the part that AI tools connect to.
- The **sandbox** is the copy of Stripe for tests. No real money moves in it.
- A **secret** is a password that a program needs.
- A **webhook** is a message that Stripe sends to our site when something
  happens, such as a payment.

## The order

| Part | What | Who | Can start |
| --- | --- | --- | --- |
| 1 | Deploy the test site | You | Done, 26 December 2026 |
| 2 | Decide | You | Now |
| 3 | Set up the sign in for the test site | You | Now |
| 4 | Build what is missing | Claude, after your yes | Now |
| 5 | Collect the papers | You | Now |
| 6 | Set up the live accounts | You | After 2.3 |
| 7 | Test | You and Claude | After 3 and 4 |
| 8 | Go live | You | After all other parts |

Part 4 is the largest part. The site cannot go live before it, because its
pages promise things that do not work yet.

## Part 1. Deploy the test site

- [x] **1.1 Push the fix.** The first deploy on 26 December stopped at the
  checks. One test left a changed part behind for the next test. The site
  itself had no fault. The fix is on `dev`.
  ```
  git -C ~/govbase/apps/site push origin dev
  ```
  Good: the `deploy` run of `dev` is green on GitHub.
- [x] **1.2 Look at the test site.** Open `https://dev.govbase.co.uk/join/`.
  Good: the page opens. The two buttons give an error until Part 3 is done.

## Part 2. Decide

- [ ] **2.1 The company.** The name is Govbase. The company has no number yet.
  Give the number when it has one, and the full legal name, such as
  "Govbase Ltd". They fill the last two yellow gaps in the privacy page and
  the terms. The registered address is in the design: 128 City Road, London
  EC1V 2NX.
- [x] **2.2 The email address.** Confirmed on 26 December 2026: the address is
  `support@govbase.co.uk`, and it is in the design. The terms say that a
  person closes an account this way.
- [x] **2.3 VAT.** Decided on 26 December 2026: the prices include VAT. Stripe
  does not let us change this on a price later.
- [x] **2.4 The end of the introductory offer.** Decided on 26 December 2026:
  the offer ends on 1 July 2027. The site does not show when the offer ends.
  From that day, yearly must really cost £59 a month for a new person, and
  `/plan/` shows no offer.
- [x] **2.5 The terms.** Decided on 26 December 2026:
  - Yes: a person who cancels in the first 14 days gets all the money back.
  - Yes: a person must be 18 or older, and one account is for one person.
  - Yes: a new price starts only when the plan renews.
  - Yes: the most that we pay to a business is what it paid us in the 12
    months before.
  - Yes: a person writes to us to close an account.
- [x] **2.6 The lawyer.** Done on 26 December 2026. A lawyer checked the
  privacy page and the terms, with the decisions of that day in them, and said
  that they are good. The lawyer saw these questions too:
  - Is the law of England and Wales right for us?
  - May we show the £59 with a line through it, and not say when the
    introductory offer ends?
  - Can we keep personal data for six years, also the technical logs?
  - Must we pay the yearly fee to the Information Commissioner?
  - Do we follow the new rules for subscriptions? They start on
    1 January 2027.
  - May we show the logos of the 12 councils and the icons of the seven AI
    tools?
- [x] **2.7 The "Last used" label on `/join/`.** Done on 26 December 2026. The
  label marks only a sign in that worked. The server keeps it in a cookie for
  one year, and the privacy page names this cookie.
- [x] **2.8 The database of the MCP server.** Decided on 26 December 2026: the
  database `govbase` is the one for live use. The MCP server reads it.

## Part 3. Set up the sign in for the test site

- [x] **3.1 Google.** Done on 26 December 2026: the project
  `govbase` (ID `govbase-518913`) is made in the account `shaun@govbase.co.uk`.
  The sign in screen and the client `Govbase test site` are made, and
  `shaun@govbase.co.uk` is a test user. You copied the client secret.
  The return address is `https://dev.govbase.co.uk/sign-in/google/`, with the
  last slash.
- [x] **3.2 Microsoft.** Make a sign in client for personal accounts and work
  accounts. The return address is
  `https://dev.govbase.co.uk/sign-in/microsoft/`, with the last slash.
  **Done.** On 26 December 2026 the app `Govbase (test site)` was
  registered in the directory `Govbase`, with the account
  `shaun@govbase.co.uk`. Its client ID is
  `5611c5a0-fefd-4a1a-b23f-170439e71dca`. It takes personal accounts and work
  accounts, and the return address is saved. You made the client secret. The
  secret has an end date, and the sign in stops on that day until you make a
  new one. Microsoft shows a warning that the publisher is not verified, so a
  person with a work account of another organisation can be stopped at the
  sign in. A real sign in on the test site will show if this happens.
- [x] **3.3 The secrets.** Each command asks for one value. For Stripe, use the
  key of the sandbox. **Done.** On 26 December 2026 all five values
  were set on the test site. `wrangler secret list --env dev` shows them.
  ```
  cd ~/govbase/apps/site
  bunx wrangler secret put GOOGLE_CLIENT_ID --env dev
  bunx wrangler secret put GOOGLE_CLIENT_SECRET --env dev
  bunx wrangler secret put MICROSOFT_CLIENT_ID --env dev
  bunx wrangler secret put MICROSOFT_CLIENT_SECRET --env dev
  bunx wrangler secret put STRIPE_SECRET_KEY --env dev
  ```
  Good: you can sign in on the test site and get to `/account/`.

The test site has no webhook. The rule that lets in only your IP address also
stops Stripe. The site asks Stripe for the plan when the person comes back.

## Part 4. Build what is missing

Claude builds these. Your part is to say yes to each one, and to look at the
result.

- [x] **4.1 The six new pages:** `/`, `/docs/`, `/articles/`, the page of an
  article, `/privacy/` and `/terms/`. Built and pushed on 26 December 2026, on the
  branch `dev`. Starlight, the old template, is removed, so the old look has stopped.
- [x] **4.2 The sign in of AI tools:** the page `/allow/`, and the sign in on
  the MCP server. The server must know which plan a person has, and give a free
  person only the papers of 2023. It must answer at
  `https://mcp.govbase.co.uk`.
  **Built.** On 26 December 2026 you said yes to the design:
  - The site gives out the sign in of AI tools. The MCP server stays a
    Cloudflare Worker for now, and asks the site about each request.
  - The test MCP server reads the live papers.
  - A token lives 1 hour. A person signs in again after 90 days.
  - `request_tool` saves in one database of its own, `govbase-tool-requests`,
    for the test server and the live server.
  - A person with a late payment keeps the full plan.
  - The test site may show a plan that is a little out of date.
  - "Do not allow" sends the person back to the tool with an error.
  - The three texts: the error for a free plan, the free-plan sentence in the
    instructions of the server, and the words of the new error page.
  - Open access ends: a call with no sign in stops, and so does the path
    `/mcp`.
  The design goes into `docs/mcp-server-spec.md` and
  `docs/site-redesign-references.md`. The build is `apps/site` first, then
  `apps/mcp`, on the branch `dev`.
  Both halves were pushed to `dev` on 26 December 2026. The test MCP server
  is deployed at `https://mcp-dev.govbase.co.uk`. `TOOL_CHECK_KEY` is set on
  both sides, and the IP rule of the test site lets AI tools reach the sign in
  addresses. A call with a made-up token gets 401, so the server can ask the
  site about a token. On the same day you connected Claude to the test
  server, pressed "Allow", and got an answer with real meetings and papers
  of December 2026. Not proved yet: the free plan with a real AI tool (item
  7.5), the other six AI tools (item 7.4), and the live MCP server at
  `https://mcp.govbase.co.uk` (item 8.1).
- [ ] **4.3 Search by topic.** The plan is in section 5 of
  `docs/mcp-server-spec.md`. The pages promise it.
  **Plan agreed, not built.** On 26 December 2026 you agreed to the plan:
  meaning search, which finds text with a meaning near the question, with
  the tool `search_papers`, and one tool that lists meetings,
  `list_meetings`. Keyword search, which finds exact words, waits.
  The order of work: your test (step 0), then `apps/parser-sdk`, then
  `apps/pipeline`, then your steps by hand, then `apps/mcp`.
  What you do: run the search test of step 0, which decides the size of
  the model (256 or 768); make the vector index; make the API token for
  the step `embed`; start the first full run; and set a spend alert at
  Cloudflare. The steps are in 5.14 of the spec.
- [ ] **4.4 Alerts.** The pages promise them, but no plan is written yet. Claude
  writes the plan first, and you say yes to it before the build.
- [ ] **4.5 The limits of the MCP server.** Each person gets a limit on the
  number of calls, so that one person cannot cost us a lot.
  **Built and pushed, not deployed yet.** Claude built it on 26 December
  2026, and the code is pushed to the branch `dev` of `apps/mcp`. The design
  is in sections 6.7 to 6.10 of `docs/mcp-server-spec.md`. On 26 December 2026
  you said yes to the numbers, the calls in a minute and the budgets of a
  month, and to the new database. The decisions are in
  `docs/mcp-decisions.md`. Left to do:
  - You make the new database `govbase-mcp-usage`. The steps are in the
    README of `apps/mcp`, under "Before the first deploy".
  - A deploy of the test server.
  - A test with a real AI tool.
- [ ] **4.6 The money rules.** The law asks for each of these:
  - A cancel in the first 14 days ends the plan and gives the money back.
  - A person gets an email within 24 hours after they cancel. This needs a
    service that sends email. Claude proposes one, and you make the account.
- [ ] **4.7 Personal data.** Claude makes a way to delete the data of a person
  who asks, and takes the email address out of the answer of `request_tool`.

## Part 5. Collect the papers

- [ ] **5.1 The morning run.** Check that it works each day, because the pages
  say "Updated daily". Do the boxes that are still open in
  `docs/pipeline-vps-follow-up.md`, the heartbeat too. It warns you when a run
  fails.
- [ ] **5.2 The papers of 2023.** Turn off the morning run first: see "Stop the
  morning run" in `docs/pipeline-vps-runbook.md`. Then collect one month at a
  time, on the leader, in `/opt/govbase/pipeline/tools/vps`:
  ```
  bash runPeriod.sh 2023-01-01 2023-01-31
  ```
  Turn the morning run on again after it.
- [ ] **5.3 Count.** Ask Claude to count the institutions and the papers of 2023
  in the database. The pages say "hundreds of UK institutions", so this must be
  true. Check the size of the database too: its limit is 10 GB.

## Part 6. Set up the live accounts

- [ ] **6.1 The database.** Make it, then give the ID to Claude. A deploy of the
  live site stops until the ID is in the settings.
  ```
  cd ~/govbase/apps/site
  bunx wrangler d1 create govbase-accounts --jurisdiction eu
  ```
- [ ] **6.2 Stripe.** Open the live account, with your company and your bank.
  Connect it to Claude. Claude then makes the same products, prices and customer
  page as in the sandbox.
- [ ] **6.3 The settings of Stripe,** in the live account:
  - Turn off Adaptive Pricing, so that we charge in pounds only.
  - Set the logo, the colours, the name, and the links to the terms and the
    privacy page.
  - Turn on the emails before a plan renews. The law asks for a reminder at
    least every six months, and before each yearly payment. Ask Claude to check
    that the emails do this.
- [ ] **6.4 The webhook of Stripe,** to `https://govbase.co.uk/stripe/webhook/`.
  The seven events are in the README of `apps/site`, under "Set it up".
- [ ] **6.5 Google and Microsoft.** Make a live sign in client at each one. The
  return addresses are `https://govbase.co.uk/sign-in/google/` and
  `https://govbase.co.uk/sign-in/microsoft/`. At Google, set the app to "In
  production", or only your test users can join.
- [ ] **6.6 The publisher check of Microsoft.** Without it, an employer can stop
  its staff from joining.
- [ ] **6.7 The secrets.** Use the five commands of 3.3 without `--env dev`, and
  with the live values. Then add one more:
  ```
  bunx wrangler secret put STRIPE_WEBHOOK_SECRET
  ```
- [ ] **6.8 The spend limit of Cloudflare.** Today it stops our Workers at $10 a
  month. The site and the MCP server are Workers, so both would stop until the
  end of the billing month. Raise it before people pay.

## Part 7. Test

- [ ] **7.1 The whole flow, on the test site.** Do it one time with Google and
  one time with Microsoft: sign in, five questions, pay with a test card of
  Stripe, change the plan, cancel. Then join for free.
  **In progress.** On 26 December 2026 these worked on the test site: the sign
  in with Google, the sign in with Microsoft, and a payment with a test card.
  Left: change the plan, cancel, and join for free.
- [ ] **7.2 A phone.** Do 7.1 one time on a phone.
- [ ] **7.3 A work account of Microsoft.** Sign in with one.
- [ ] **7.4 The seven AI tools.** Connect each one, and ask a question. The test
  site lets in only your IP address, and tools such as ChatGPT connect from
  their own servers. So Claude must first propose a safe way to test them.
  Two tools need care:
  - Gemini: the Gemini app takes an MCP server only from people in the United
    States. The steps on our page must be for a tool that works here.
  - Microsoft Copilot: it adds an MCP server through Copilot Studio.
- [ ] **7.5 The free plan.** Ask for a paper of 2025 with a free account. Good:
  the answer says that the full plan has it.
- [ ] **7.6 The six example questions** of the homepage. Ask each one. Good: the
  answer agrees with the page.
- [ ] **7.7 An alert.** Set one up in each AI tool. Good: it arrives.
- [ ] **7.8 The money rules.** Cancel in the first 14 days. Good: the money goes
  back, and the email arrives.
- [ ] **7.9 The links to the original papers** on the homepage. Claude checks
  them through the relay or the browser server, never from your Mac.
- [ ] **7.10 The steps in `/docs/`.** Claude reads the help page of each AI tool
  again, because the steps can change.

## Part 8. Go live

Do these in this order.

- [ ] **8.1 The MCP server.** Deploy it first. Good:
  `https://mcp.govbase.co.uk` answers. A tool can connect only after 8.2,
  because the page `/allow/` is on the site.
- [ ] **8.2 The site.** This puts the new design live. Search engines cannot
  list it yet.
  ```
  cd ~/govbase/apps/site
  git switch main
  git merge --ff-only dev
  git push origin main
  ```
  Good: the `deploy` run of `main` is green, and `https://govbase.co.uk` shows
  the new homepage. Then connect one AI tool, and ask a question.
- [ ] **8.3 One real payment.** Join with your own card, on the monthly plan.
  Good: `/account/` shows the plan, and Stripe shows that the webhook got the
  answer 200. Then cancel, and check that the money comes back.
- [ ] **8.4 One real free order.** Check that Stripe takes no fee for it.
- [ ] **8.5 The brand check of Google.** It needs the public homepage and the
  public privacy page, so it comes after 8.2. Google then shows our name and
  logo.
- [ ] **8.6 The first articles.** Do Step 10.12 of
  `docs/content-agent-vps-runbook.md`.
- [ ] **8.7 Search engines.** Do Step 10.13 of the same runbook. Do this last.

Delete this file when every box is ticked.
