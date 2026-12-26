# References for the redesign of the site

Status: started on 25 December 2026. The design of all 12 pages is agreed
and locked. Five pages are built: see "The pages and their state".

This file holds the pages that we look at when we redesign
`apps/site`. Use a reference for its order, its spacing and its ideas.
Do not copy its text, its pictures, its logo or its font files.

To add a reference, add a part with the same sections as reference 1.

**Words used in this file**

- **Landing page:** the first page a new visitor sees. It says what the
  product is and asks for one action.
- **Hero:** the first block of a landing page, seen before any scroll.
- **Main button:** the one action the page wants from the visitor.
- **MCP:** Model Context Protocol. A standard way for an AI agent to
  call tools on a server.
- **Starlight:** the ready-made template that gives the site its header,
  its layout and its styles today.
- **Mobbin:** a library of screens from real apps and websites. Its own
  MCP server lets Claude Code search it.
- **SEO:** search engine optimisation. Work that helps people find our
  pages in a search engine.
- **OAuth:** a standard way for an app to ask a person for access to
  their account in another app. The app never sees a password.
- **Stripe:** a company that takes payments for websites.
- **Token:** a long random text. A program sends it to prove what it may
  do.
- **Authorization server:** in OAuth, the program that asks the person and
  then gives the tokens. For Govbase it is the site.
- **Resource server:** in OAuth, the program that holds the data and checks
  the token of each request. For Govbase it is the MCP server.
- **Ask:** one request of an AI tool for access, from the moment the tool
  opens `/allow/` until the person answers.
- **Code:** a short-lived text that the site gives to the tool after
  "Allow". The tool swaps it for tokens.
- **Grant:** one press of "Allow": the right of one tool to use the MCP
  server for one account.
- **Access token:** the token that the AI tool sends with each request to
  the MCP server.
- **Refresh token:** the token that the AI tool sends to the site to get a
  new access token, with no new press of "Allow".
- **PKCE:** a rule of OAuth. The tool makes a random secret. It sends a hash
  of the secret when it starts, and the secret itself when it swaps the
  code. This proves that the tool that started is the tool that finishes.
  `S256` is the name of the hash, SHA-256.
- **Tool file:** a JSON file about an AI tool, at a web address of the
  company of the tool. That address is the ID of the tool. The standard
  calls it a Client ID Metadata Document.
- **Registration:** the other way for a tool to get an ID. The tool sends
  its name and its return addresses to the site in a POST, and the site
  gives it an ID.
- **Check key:** a secret that the MCP server sends to the site, to prove
  that a question about a token comes from the MCP server.
- **px:** pixel, the unit of size on a screen.

## Decisions of the owner

Made on 25 December 2026.

| Subject | Decision |
| --- | --- |
| What we sell | The MCP server. The landing page sells only this |
| The job of the articles | SEO. They bring people to the site from search engines |
| The main button | "Get started". It starts the join flow |
| The join flow | A person commits before they meet the paywall. In this order: "Get started", the sign in, the five questions, the paywall, then the account page. Before the last question is answered, no page says a price, "free" or "2023". One exception, by choice of the owner: the answer to "How can I test Govbase?" on the landing page says "Try it free" |
| Try it free | The MCP server with papers from 2023 only. It has a page of its own, `/free/`. A link under the paywall opens it. It is an order of £0 on Stripe |
| The price | Three ways to pay. Yearly is £49 a month, quarterly is £69 a month, and monthly is £79 a month |
| The papers of 2023 | We collect them before the release. The pipeline does not change |
| The account page | It is small. A person can copy the address of the MCP server, read the steps for their AI tool, change their personal details and cancel their plan. It has no green. Most use of Govbase is through the MCP server, not on the site |
| Sign in for a person | Only with an account of Google or Microsoft. We have no password, and we send no code |
| Sign in for the MCP server | OAuth. It checks who the user is when their AI tool connects |
| The address of the MCP server | `https://mcp.govbase.co.uk`. The docs page and the account page give it. The docs are the source of truth, as Stripe does it. Every other page links to the docs |
| Where the design comes from | Mobbin. We search it through its MCP server and define our design from what we find |
| The landing page | It must match the MCP page of Mobbin, reference 1, pixel for pixel: the same blocks in the same order, the same sizes, spacing and movement. The words, the logo, the pictures and the colours are our own. The reference is the set of pictures that the Mobbin MCP server gives, not the live page |
| The colours of the landing page | Every block has colour, as the last call does. The model for this is Mural, reference 2 |
| The words of the landing page | It says "UK institutions", not "councils". Some of the questions in "Questions and answers" say "council", because people search with that word. The name of a real institution and the words of a real paper stay as they are. The question in the dark window says "my local council", by choice of the owner. The four features of `/plan/` are on the landing page too |
| The hero | The 12 coloured icons of the last call are around the title of the hero |
| The AI tools in the set up | Real icons, in alphabetical order by the name on the card: ChatGPT, Claude, Claude Code, Codex, Gemini, Grok, Microsoft Copilot. "See all" is always last. Each card links to the part for that tool on the docs page |
| The article pages | They get a design of their own. We find one on Mobbin that is made for reading. It can differ from the landing page |
| The header | One header for the whole site. It must fit the landing page and the article pages |
| The footer | One footer for every page that has a footer, with the same lists and the same words. It has one rule: on `/account/` it leaves out the "Account" list, because that person is signed in. The pages of the join flow have no footer |
| The five questions | A new person answers five short questions, so that we learn who our customers are: their role, the institution they are most interested in, the AI tool they use, what they will use Govbase for, and which feature is useful to them. No question can be skipped. The questions are a step of joining, not a popup. The model is the setup of HeadshotPro, which its founder Danny Postma described on 2 November |
| The docs | The header has a link to the docs, and no link named "MCP". The docs are one page, with a part for each AI tool |
| The number of pages | As few as we can. There are 12: `/`, `/docs/`, `/articles/`, the page of an article, `/join/`, `/welcome/`, `/plan/`, `/free/`, `/account/`, `/allow/`, `/privacy/` and `/terms/` |
| The addresses | Short and clean: `/`, `/docs/`, `/articles/` and `/articles/<title>/`. The join flow has `/join/`, `/welcome/`, `/plan/`, `/free/` and `/account/`. `/join/` is also the page to sign in. An AI tool opens `/allow/`. A part of a page is `/#questions`. No address or link has `index` or `.html` in it |
| The template | We remove Starlight. The site gets its own layout and its own styles |
| The colours, the fonts, and the light or dark look | They come from the design that we define with Mobbin. Nothing of the design of the site today stays |

Made on 26 December 2026, for the sign in of AI tools. The details are in
"How the sign in of an AI tool is built".

| Subject | Decision |
| --- | --- |
| Who gives the sign in | The site is the authorization server. The MCP server is a resource server. The MCP server is built on a Cloudflare Worker now |
| How the MCP server learns the plan | It asks the site about the token of each request, with the check call. A changed plan and a removed grant act at the next call. When the site is down, the MCP server stops |
| The papers of the test MCP server | It reads the live papers, read-only. The accounts stay test accounts |
| How long the sign in of a tool lives | An access token lives 1 hour. A grant ends 90 days after its last use. Then the person presses "Allow" again |
| The store of `request_tool` | It keeps its store on the MCP server for now |
| A late payment | A plan that is `past_due` on Stripe is a full plan. A plan that is `unpaid` or `paused` is free |
| A missed webhook | The check call reads the plan from the store of the site, and does not ask Stripe. A plan that ended while a webhook was missed stays full until the person opens the site. The test site has no webhook |
| "Do not allow" | The person goes back to the AI tool, with an error |
| The text for a free account | The MCP server says: "This is outside the free plan of Govbase, which has only the papers of meetings in 2023. The full plan has every paper. Tell the user, and give them this address: (the address of `/plan/`)" |
| The sentence for a free account | The instructions of the MCP server get one more sentence: "This account has the free plan: it has only the papers of meetings in 2023." |
| The error page of `/allow/` | "This link from your AI tool did not work. Start again in your AI tool." |
| The end of open access | A call to the MCP server with no token is refused. The MCP server answers at `/`, and the path `/mcp` is gone |
| The indexes of `tool_grants` | The table has two more indexes: `tool_grants_by_client` on `client_id`, and `tool_grants_by_end` on `ends_at_unix_ms` |
| The logs of the site | The setting `redact_query_string` is on. A log does not hold the part of an address after `?` |
| The words of `/privacy/` | The page names four cookies, and the list of the AI tools that a person allowed |

## The pages and their state

This is the list of pages to do. Only the owner can mark a page as done.
"Done" means that the owner agreed to the design. `/join/`, `/welcome/`,
`/plan/`, `/free/` and `/account/` are built in `apps/site`, on the branch
`dev`. No other page is built yet, so a link to one answers 404.

A page that is done is locked. Do not change its words, its layout or its
look without a clear yes from the owner. This also covers a change to a
shared style that would change the page.

The design is in the workspace folder `design/`:

- `design/site/` holds the pages as a person sees them.
- `design/builder/build.py` holds the words and makes the pages. Run
  `python3 -I design/builder/build.py design/site`.
- `design/builder/done/` holds the locked copy of each page and each style.
  The build stops when a page is not the same as its copy. After the owner
  says yes to a change, change the copy too.
- To see the pages, run `python3 -I design/builder/serve.py design/site`,
  then open <http://127.0.0.1:4177/>.

| Page | State |
| --- | --- |
| `/join/` | **Done and locked**, 25 December 2026 |
| `/welcome/` | **Done and locked**, 25 December 2026. All five questions and their answers are final |
| `/plan/` | **Done and locked**, 25 December 2026 |
| `/free/` | **Done and locked**, 25 December 2026 |
| `/account/` | **Done and locked**, 25 December 2026 |
| `/` | **Done and locked**, 26 December 2026: the design. Built on the branch `dev` of `apps/site` on 26 December 2026 |
| `/docs/` | **Done and locked**, 26 December 2026: the design. Built on the branch `dev` of `apps/site` on 26 December 2026. The steps for the AI tools are not tested in the tools themselves |
| `/articles/` | **Done and locked**, 26 December 2026: the design. Built on the branch `dev` of `apps/site` on 26 December 2026 |
| `/articles/<title>/` | **Done and locked**, 26 December 2026: the design. Built on the branch `dev` of `apps/site` on 26 December 2026 |
| `/allow/` | **Done and locked**, 26 December 2026: the design, in all three forms. Built on the branch `dev` of `apps/site` on 26 December 2026 |
| `/privacy/` | **Design locked**, 26 December 2026. A lawyer checked the words on 26 December 2026. Two gaps are left for the owner: the name and the number of the company. Built on the branch `dev` of `apps/site` on 26 December 2026, with the two gaps |
| `/terms/` | **Design locked**, 26 December 2026. A lawyer checked the words on 26 December 2026. Two gaps are left for the owner: the name and the number of the company. Built on the branch `dev` of `apps/site` on 26 December 2026, with the two gaps |

## Reference 1: the MCP page of Mobbin

- Address: <https://mobbin.com/mcp>
- For: the landing page of Govbase.
- Read on: 25 December 2026, on a screen 1280 px wide.
- Not checked: the phone layout. Look at it on a phone before we design
  ours.

The page sells an MCP server to people who use AI agents. Govbase has
an MCP server too, so the job of the page is close to ours.

### Why it works

1. One idea in each block. Each block has one large heading and one
   picture.
2. One action on the whole page. The main button is in the hero, then
   in the header, then at the end.
3. It shows the product at once. A video of the product starts right
   under the hero.
4. It names the problem first, then gives the answer.
5. Almost no colour. The page is black, white and grey, so the
   pictures stand out.
6. A lot of empty space, so each block is easy to read.

### The blocks, in order

| # | Block | What it holds |
| --- | --- | --- |
| 1 | Header | Logo and 4 links on the left. 2 social icons and a link to the app on the right |
| 2 | Hero | A title of 3 short lines, 2 lines of grey text, 2 buttons, and a small note on who can use it |
| 3 | Video | The product in use, in a dark window on a wide grey panel |
| 4 | Problem | 4 short centred lines: what goes wrong today, then who fixes it. Under it, a window with moving examples |
| 5 | What is inside | The heading and 3 topics stay still on the left. 3 picture panels scroll past on the right, and the topic of the panel turns black |
| 6 | Example questions | 6 cards, 3 in a row. Each holds one question to ask the agent, and a copy button |
| 7 | Customer quote | One large quote, a round photo, a name and a role |
| 8 | When to use it | One wide card with a diagram from sources to result, then 2 smaller cards |
| 9 | Set up | 2 numbered steps. Step 2 has 10 tiles, one for each AI tool, 5 in a row |
| 10 | Questions and answers | 7 grey rows. A click opens the answer under the question |
| 11 | Last call | A large heading and 2 buttons, with app icons around them |
| 12 | Footer | Black, with 3 lists of links and the name of the product in very large letters |

### Pictures of the blocks

The Mobbin MCP server has a picture of 8 of the 12 blocks. All of them
show a screen 1512 px wide.

| Block | Picture |
| --- | --- |
| 1 Header and 4 Problem | [8bf68b5a](https://mobbin.com/sites/sections/8bf68b5a-0a5d-419e-9948-13532f78c385) |
| 5 What is inside | [3831c736](https://mobbin.com/sites/sections/3831c736-982d-45dc-bb8a-09b9a7b96ada) |
| 6 Example questions | [186e63cb](https://mobbin.com/sites/sections/186e63cb-fbfe-4ca2-9e46-4da553276552) |
| 7 Customer quote | [da75ac79](https://mobbin.com/sites/sections/da75ac79-7584-4732-ac48-63dfd7259097) |
| 10 Questions and answers | [191eb40a](https://mobbin.com/sites/sections/191eb40a-a303-4fd6-9b5e-c41541f0a60c) |
| 11 Last call | [eeaf2e42](https://mobbin.com/sites/sections/eeaf2e42-1e3d-4874-a823-103b65a0cb24) |
| 12 Footer | [d0037cf9](https://mobbin.com/sites/sections/d0037cf9-cb1d-4895-be9f-8d7b0f57bd6c) |

There is no picture of the hero, the video, "when to use it" or the set
up. The sizes of step 2 in the set up come from the code of the live
page, which the owner gave. For the rest, only the sizes marked "live
page" below are known, and the exact places are our own choice.

### Sizes and colours

Measured in the pictures, on a screen 1512 px wide. A row marked "live
page" was read on the live page, on a screen 1280 px wide.

| Part | Value |
| --- | --- |
| Main column | 83.5% of the page: 1262 px, and 1069 px on a 1280 px screen |
| Header and footer column | 1100 px |
| Narrow column, for the set up and the questions | 768 px |
| Space above and below the content of a block | 160 px each (live page) |
| Hero title | 80 px, line height 80 px, semi-bold (live page) |
| Large heading: quote, questions, last call | 56 px, line height 56 px |
| Heading of a block | 44 px, line height 44 px |
| Topic in "What is inside" | 32 px, line height 32 px |
| Heading of a card | 24 px, line height 30 px (live page) |
| Grey text under a heading | 20 px, line height 26 px |
| Normal text | 16 px, line height 22 px or 24 px |
| Button | 44 px high, fully round ends, 16 px semi-bold text, 16 px at each side |
| Space between two buttons | 10 px |
| Header | 92 px high at the top (live page), 68 px after a scroll |
| Round corners | 32 px on the window, 24 px on panels, 20 px on question cards, 16 px on rows |
| Space between cards | 20 px |
| Question card | 407 px wide, 194 px high |
| Question row | 72 px high, 20 px apart |
| Panel in "What is inside" | 745 px wide, 687 px high |
| App tile in the last call | 80 px |
| Tool tile in the set up | 100 px high, 5 in a row, 12 px apart, round corners of 16 px, an icon of 24 px, and 8 px between the icon and the name |
| Step label in the set up | A black line of 1 px, round corners of 8 px, 16 px above the heading |
| Black, for text, main button and footer | `#141414` |
| Grey text | `#707070` |
| Grey panel | `#F5F5F5`, and `#F2F2F2` in "What is inside" |
| Second button | `#F0F0F0` |
| Thin lines and card borders | `#EBEBEB` |
| Very large name in the footer | `#222222` |
| Font | Saans. It needs a licence, so we do not use it |

### Small details to keep

- The header stays at the top during a scroll. It becomes less high and
  gets a thin line under it.
- The main button comes into the header only after the hero button has
  gone off the screen. So the visitor sees one main button at a time.
- The second button is light grey with an arrow. It never looks as
  important as the main one.
- An open question has the same grey as the closed ones.
- The white page ends in round corners on top of the black footer.

### Do not copy

- The large title is an `h2` in the code, and the small text under it
  is the `h1`. Ours must have the large title as the `h1`, the main
  heading that a search engine and a screen reader look for.
- Some cards are empty for about a second before their pictures come.
  Ours must show the content at once.
- It uses 53 images and a video. Ours must stay fast.

## Reference 2: Mural

- Address: <https://www.mural.co/>
- For: the colours of the landing page.
- Pictures: [cards](https://mobbin.com/sites/sections/9dfd2201-96ec-42cd-924d-2cc161831725),
  [page for developers](https://mobbin.com/sites/sections/d98fd0c4-8ff4-4ef8-bf82-c2597b1edb38)
  and [AI page](https://mobbin.com/sites/sections/4cd4795f-1739-4806-a01c-c2ad36c8b11d).
- What we take from it: the page is white with a dark button, and each
  card has a bright colour of its own behind its picture.
- What we do not take: its layout, its font and its drawings.

## The design

A proposal. It waits for a yes from the owner.

**The one idea:** the page is white with black text, and each block has
its own bright colour behind the picture. On a paper or in an answer,
the yellow of a marker pen means "these words come from the paper of the
council".

### Where each part comes from

| Part | Page on Mobbin | What we take from it |
| --- | --- | --- |
| The landing page, the header and the footer | Reference 1 | All of it, with our own words, logo and pictures |
| The row of councils | [Air](https://mobbin.com/sites/sections/bd1cad4f-bd38-479a-ba58-17604bf31fb4) and [Coda](https://mobbin.com/sites/sections/b327d6ea-bdba-48d0-ab2e-e9d437fdc27f) | Air: a row of logos that goes pale at both edges. Coda: one small grey line above the row, with a lot of white around it |
| Join and sign in | [Mobbin](https://mobbin.com/screens/31818ee3-4885-4b23-bbb2-46bb0b5b0d8d) and [Gumloop](https://mobbin.com/screens/ffb9ac48-4dce-4c7d-bdcd-389048d6e01a) | Mobbin: the sign in on the left, a wall of bright pictures on the right. Gumloop: only two buttons, Google and Microsoft, one below the other |
| The five questions | `/join/` and [Laravel Cloud](https://mobbin.com/flows/50d44602-9183-47a6-8e5f-91782acd2840) | The style of `/join/`: the question on the left, the wall of bright pictures on the right. Laravel Cloud: the number of the question, and a line with one part for each question |
| The paywall after the questions, with a quiet way to start for free | [Meetup](https://mobbin.com/screens/6e446594-86b4-4563-a18b-a632709a6630) | The last step of the set up asks the person to pay. "Not sure yet?" gives free access |
| Free or full plan | [Typefully](https://mobbin.com/screens/22e40704-d8d3-43dd-8eb8-5392170d3fbb) | One card for each plan, with a large price, a short list and a button |
| Yearly, quarterly or monthly | [Riverside](https://mobbin.com/screens/725a3c3e-5c4f-455c-8d4c-8d4f2abb4b4b) | Cards to pick from, with the yearly one picked first |
| The "Introductory offer" label | [Luma](https://mobbin.com/screens/c66560d4-2f87-4f23-a02b-6f31c2aec417) | A small label on the top edge of one card |
| Account | [Julienne](https://mobbin.com/screens/8199668c-7754-41b0-bdb6-a0f1f1aafec8) | One short page with no menu. Each row has a name, a value and one button |
| Cancel a plan | [Coursera](https://mobbin.com/flows/762a8be3-1693-465a-96ab-213caee8d177) | The plan says the date it ends, with one button to keep it |
| Allow an AI tool | [Semrush, on a page of Google](https://mobbin.com/screens/a2b2383f-b14a-44bc-9317-048c97527809) | Who asks, for which account, what it can do, and two buttons |
| List of articles | [Family](https://mobbin.com/sites/sections/c2d79516-6543-4688-a527-efbd93aa8e01) | Date, title and summary in one row. It needs no picture |
| Top of an article | [Stripe](https://mobbin.com/sites/sections/2d92ea06-bafd-4c12-8254-62c038e72c9d) | A large title on the left, with the date under it |
| Body of an article | [Obvious](https://mobbin.com/screens/48ebdb36-0d47-4585-8e92-fee7b45133f8) | One narrow column to read, and a small part beside it that stays in view |

### The look

The sizes of reference 1, with these differences.

| Part | Value |
| --- | --- |
| Look | Light only |
| Grey text | `#6E6E6E`, so that it is easy to read on a grey panel too |
| Marker yellow | `#FFE45C` |
| Bright colours | Yellow `#FFD84A`, purple `#7A4DF3`, orange `#F2662A`, blue `#2563EB`, green `#8FE388`, red `#EF3F56` |
| Lighter colours, for cards with text on them | Lilac `#C9B8FF`, light blue `#A9CBFF`, peach `#FFB994`, pink `#FFB3BE` |
| Text on a colour | `#141414`, or `#333333` for the smaller text |
| Font | Schibsted Grotesk, made for news sites. Its licence, the SIL Open Font License, is free for this use. At the same size its letters are as tall as those of Saans. They are wider, so the space between letters is smaller |
| Text of a council paper | Arial, so that it looks like the paper |
| Text of an article | 19 px, line height 31 px, 656 px wide |
| Logo | A black square with three lines of text, and one line is yellow |

### The landing page, in order

| # | Block | What it holds |
| --- | --- | --- |
| 1 | Header | Logo with the name "Govbase" beside it, then "How it works", "Q&A", "Docs" and "Articles". This is the order in which a person decides: what it does, then their doubts, then how to set it up. "Articles" is last, because it leads away from joining. On the right, "Sign in", and the main button after the hero has gone. The page hides that button before it is first drawn, so the button never shows for a moment at the top. A small tablet leaves out "Articles". A phone shows "How it works" only, and has the other links in the footer |
| 2 | Hero | "The intelligence behind the nation.", then "Unlocking intelligence, knowledge and actionable insights from hundreds of UK institutions.", "Get started" and "See how it works", and a note that names some AI tools. The 12 coloured icons are around the text. A phone shows four of them, above the title |
| 3 | Row of councils | The logos of the 12 biggest councils that Govbase covers move past, all in grey. There is no title above them |
| 4 | Product in use | A dark window that plays like a video, for 18 seconds, again and again: a question on the government's Playground Fund, the three steps, the real paper with its words in yellow, and the answer. It is made of real text and not of a video file, so it is sharp at every size |
| 5 | Problem | "UK public data is scattered, messy, and time consuming to read. Govbase fixes that." on three lines, then a window where cards from three real library papers move past |
| 6 | What is inside | A small label, "Real-life example", then "Find the contract before the tender.", for people who sell to institutions. Four features: search by topic, compare contracts, follow a contract, get an alert. Each one has a picture with a question, the result and a link to the original paper. On a phone, each picture comes right after its own words. Under them, a small picture of a PDF with the title "Straight from the source" |
| 7 | Example questions | "Ask one question. Go deeper.", then "Ask about something as simple as bus fares, and your agent also finds papers on other related topics like transport costs." Six cards. The arrow on a card shows how the agent finds the answer |
| 8 | Quotes | A small label, "Real-life examples", then four real quotes that fade from one to the next. Each one is for one of the top groups of customers. By choice of the owner, none is on community life or on contracts |
| 9 | When to use it | "Keep up with what UK institutions publish." A wide card, "Papers from hundreds of UK institutions, in one place": agendas, reports and minutes go in, one answer comes out. Then a second wide card, "Updated daily with new publications". Alerts are in block 6 only |
| 10 | Set up | Join, then add the address to the AI tool. Seven tools with their icons, then "See all", which opens the part for AI tools on the docs page |
| 11 | Questions and answers | Nine rows. The words are in "The questions and answers of the landing page" |
| 12 | Last call | "Unlock intelligence, knowledge and actionable insights", then "Connect your AI agent to hundreds of UK institutions. Ask your first question today.". Two buttons, with 12 small pictures of things that UK institutions decide on |
| 13 | Footer | Four lists of links, and "Govbase" in very large letters. The lists are Product, Read, Account and Company. Company has "Terms and conditions" and "Privacy policy". "© Govbase 2026." stands under the small name at the left. There is no line at the bottom, and only a small space above the very large name |

Three parts differ from reference 1:

- **"What is inside"** has four topics, not three.
- **The quotes** are from real papers, not from customers. Add the words of
  a real customer when one gives them to us and says yes.
- **The social icons** are not in the header. We have no such pages.

The moving cards stop when the pointer is on them, and a small button
stops them too. A person who has turned off movement on their computer
sees no movement.

The dark window with the example plays only while it is on the screen, and
a button in its corner stops it. A phone shows the answer first and the
paper after it, because the paper is below the answer there. A person who
has turned off movement sees the finished picture.

The four pictures of "What is inside" move too. When a picture comes on the
screen, the question comes first, then the white card, then the results one
by one. It takes about 4 seconds and then stays still, so that a person can
read it and open the links. It plays again when the picture has left the
screen and comes back. A person who has turned off movement sees the finished
picture.

The four quotes fade, and do not slide, because words that move sideways are
hard to read. One quote is gone before the next one comes. They have no timer,
by choice of the owner: a quote changes only when a person clicks. There is a
chevron on the left and on the right of the quote. On a phone the chevrons are
beside the round picture, so that the words keep the full width. Four dots
show which quote it is. These are the quotes, each in the exact words of its
paper:

- Property and planning firms: new homes in
  [Medway](http://democracy.medway.gov.uk/documents/s92297/document.pdf),
  paragraph 7.6.
- Public affairs firms: the reorganisation in Hertfordshire, from
  [St Albans](https://stalbans.moderngov.co.uk/documents/s50081153/document.pdf),
  paragraph 4.2.
- Trade bodies and unions: Leeds Bradford Airport, from
  [Leeds](https://democracy.leeds.gov.uk/documents/s287396/document.pdf),
  paragraph 33.
- Charities and campaign groups: homes in
  [Southwark](http://moderngov.southwark.gov.uk/documents/s136861/document.pdf),
  section 3.

"What is inside" uses these real papers. Each value, date and yellow word on
the page comes from one of them:

- Housing repairs: [Ipswich](https://democracy.ipswich.gov.uk/documents/s48723/document.pdf)
  and [Waverley](https://modgov.waverley.gov.uk/documents/s77907/document.pdf).
- School buildings: [Harrow](https://moderngov.harrow.gov.uk/documents/s203551/document.pdf).
- Security for empty properties: [Harrow](https://moderngov.harrow.gov.uk/documents/s203550/document.pdf).
- Harbour dredging: [Dorset](https://moderngov.dorsetcouncil.gov.uk/documents/s54985/document.pdf).
- Electric vehicle charging: [Staffordshire](https://Staffordshire.moderngov.co.uk/documents/s211493/document.pdf).
- Street lighting: [Staffordshire](https://Staffordshire.moderngov.co.uk/documents/s211506/document.pdf).

The row of councils has these rules:

- **Which councils:** the 12 councils with the most people, from the list
  of councils that Govbase covers. The number of people is the ONS
  estimate for the middle of 2025: Kent, Essex, Hampshire, Lancashire,
  Surrey, Hertfordshire, Birmingham, Norfolk, West Sussex, Staffordshire,
  Nottinghamshire and Devon.
- **The edges:** each logo fades out before it gets to the left or the
  right icon of the hero. So a logo is never on top of an icon or behind
  one. A phone has no icon there, and the logos fade at the edges of the
  screen.
- **The words:** the row has no title. No words on the page say that a council
  is a customer or a partner.
- **The movement:** it stops when the pointer is on the row, and when the
  row has the focus of the keyboard or of a tap.
- **The logos:** each place shows the logo of the council, never its name as
  text. All logos are in grey, and they look about the same size. The files
  are from the English Wikipedia, which marks them as "fair use". So they
  have no free licence, and each logo belongs to its council.

### The article pages

- The council, the title, the summary and the date are at the top.
- The source is a card beside the text, with a yellow edge. On a phone
  it comes after the text.
- After the text comes a box with the main button, so that a reader from
  a search engine meets the MCP server.

### The join flow

The owner chose the order of the steps. The details in this part are a
proposal.

| # | Page | What the person does |
| --- | --- | --- |
| 1 | `/join/` | Signs in with Google or Microsoft. A person who has an account signs in here too |
| 2 | `/welcome/` | Answers the five questions |
| 3 | `/plan/` | Meets the paywall, and picks how to pay for the full plan: yearly, quarterly or monthly |
| 4 | The page of Stripe, or `/free/` and then the page of Stripe | Pays for the full plan, or presses "Start for free" and confirms an order of £0 |
| 5 | `/account/` | Copies the address of the MCP server, and follows the steps for their AI tool |

- The rule covers the landing page, the docs, the articles, the header and
  the footer too. The set up says "choose a plan", with no price, so that
  no page lets a person think that everything is free.
- The title of the paywall uses the answer to question 4, such as "Follow
  an issue with Govbase".
- The paywall has the same style as `/join/` and `/welcome/`: the words and the
  prices are on the left, and the wall of bright pictures is on the right.
  The colour behind the wall is yellow.
- On the left, the order is: the title, what the person gets, then the prices.
  A clear gap keeps the prices apart from what the person gets. The prices
  have no title.
- The three ways to pay are one below the other, so that they are easy to
  compare. They have round ends, like the answers on `/welcome/`. Below them
  are the line about the payment and the button.
- What the person gets is four lines, in this order:
  1. Updated daily with new publications
  2. Search every paper by topic, not just exact words
  3. Papers from hundreds of UK institutions, in one place
  4. Be alerted when a topic is mentioned
- The search and the alerts are not built yet. Both must work before this
  page is public.
- The list of benefits will grow. The owner plans more benefits, such as
  MCP events: a message to the AI tool when something new comes in. Add any
  other benefit to the list only when it works.
- Under the paywall is one line: "Not sure yet? Try it free". Keep it easy
  to see, because each person signed in before they saw a price.
- `/free/` has the same style as `/plan/`, with the same yellow wall. On the
  left are the title "Try it free", what the person gets, a clear gap, then
  the price of £0 and the button. Below the button is a link back to the full
  plan.
- An account has no papers until an order on Stripe is complete, for the
  full plan or for free. A person who stops before that comes back to
  `/plan/` when they sign in.
- `/join/` is one page for a new person and for a person who has an
  account. "Get started" and "Sign in" both open it. After the sign in, a
  person with an order goes to `/account/`. A person who has answered the
  five questions, but has no order, goes to `/plan/`. Each other person
  goes to `/welcome/`.
- The pages of the flow have the logo, but no menu and no footer. They
  are not for search engines.
- On `/welcome/`, `/plan/`, `/free/` and `/allow/` the logo is not a link, so
  that a person cannot click it to leave the flow. On `/join/` it opens the
  landing page.
- Never put the email address or an answer in the address of a page.

### The sign in with Google or Microsoft

The owner chose to have no other way to sign in. The details in this part
are a proposal.

- The page has two buttons, in alphabetical order and of the same size:
  "Sign in with Google" and "Sign in with Microsoft". Follow the
  [rules of Google](https://developers.google.com/identity/branding-guidelines)
  and the
  [rules of Microsoft](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-branding-in-apps)
  for the words, the logos and the colours, and use their own files.
- Under the title is one line that says why we need the sign in: "We'll use
  this to connect your AI agents to Govbase." It says nothing about how the
  sign in works, such as OAuth.
- Under the buttons is one line: "New accounts are subject to our terms &
  conditions and privacy policy." It links to `/terms/` and `/privacy/`.
- We ask for three things only: the name, the email address, and the fixed
  ID of the account.
- Know a person by the fixed ID, never by the email address. An email
  address can change, and another person can get it later. Both companies
  say this.
- A person who joined with Google and comes back with Microsoft gets a
  second account. So the site keeps which button the person used last, in a
  cookie that lasts one year. The server sets it only after a sign in that
  worked. That button has a small yellow label on its edge, "Last used". The
  label is a part of the button, so it cannot belong to the other one. The
  idea comes from
  [Searchable](https://mobbin.com/screens/d56b974a-2a8c-4522-8c2a-7092dcabcd1a).
- We give the email address to Stripe, so that the person does not type it
  again.
- A person who has no account with either company cannot join. A person can
  make one with an email address that they already have.
- An employer can stop its staff from using an app until the IT team
  allows it. This can stop people who work at a council or a newspaper.
  Do the
  [publisher check of Microsoft](https://learn.microsoft.com/en-us/entra/identity-platform/publisher-verification-overview)
  before the release, and test with a work account.
- Google shows our name and logo to people only after it checks our
  [brand](https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification).
  It needs a public homepage and a privacy page on the same domain.

### What is free

The owner chose the year and the prices. The other rows are a proposal.

| Part | Try it free | Full plan |
| --- | --- | --- |
| Price | £0 | Yearly: £49 a month, as one payment of £588. Quarterly: £69 a month, as one payment of £207 every three months. Monthly: £79 a month |
| Papers | From meetings in 2023 | Every paper on Govbase, and new ones when councils publish them |
| Tools | All | All |
| Card | Not needed | Needed |
| End | No end date | It goes on each year, each three months or each month, until the person cancels |

- The date of the meeting decides the year. A meeting with no date is not
  free.
- The MCP server holds this rule in one place, for every tool that gives a
  meeting or a paper: see 6.4 of `mcp-server-spec.md`. The address of the
  server is the same for both plans.
- A person whose payment failed for good has a plan that is `unpaid` or
  `paused` on Stripe. `/account/` still shows that plan, so that the person
  can pay. The MCP server must not open every paper for it.
- When a free account asks for another year, the server does not say
  "nothing found". It says that the full plan has it, and gives the
  address of `/plan/`.
- A free account needs a limit on the number of calls in a day, or one
  person can cost us a lot. The limits are in section 6 of
  `mcp-server-spec.md`.
- The questions on the landing page are about today, so the free plan
  cannot answer them.
- The year is fixed. It does not move on each January.

### The free order

- Free is a [no-cost order](https://docs.stripe.com/payments/checkout/no-cost-orders?ui=full-page)
  on Stripe: an order of £0 that a person makes once. It is not a plan
  that renews, because free has no end date.
- "Start for free" opens the page of Stripe. It shows one line, the papers
  from 2023, for £0. After that, Stripe sends the person to `/account/`.
- So each person is in one place, Stripe, from the first day. We can see who
  is free and who pays.
- The free papers start when Stripe sends us the event
  `checkout.session.completed`. A free order has no payment, so do not wait
  for an event about a payment.
- To move to the full plan, the person goes to `/plan/` and pays. Use the
  same customer on Stripe for both orders.
- When a full plan ends, the account has the free papers. The person does
  not make a new order.
- The page of Stripe asks for an email address and no card. Its button says
  "Complete order". We saw this in the sandbox on 25 December 2026.
- Check if Stripe takes a fee for an order of £0, because its pages for
  developers do not say.

### The payment

- The person pays on Stripe's own page, at an address of Stripe. "Go to
  payment" opens it. We build no payment page, and a card number never
  comes to our server.
- We set the logo, the colours, the font and the name on that page.
- Our own text on that page says, above the button: the price, how often
  the person pays, that the plan goes on until they cancel, how to cancel,
  and that they can change their mind for 14 days. Stripe calls this setting
  [`custom_text`](https://docs.stripe.com/payments/checkout/custom-components?ui=full-page).
- The last button must say that it takes money. Leave `submit_type` out,
  because Stripe refuses the value `pay` for a plan. The button then says
  "Pay and subscribe". We saw this in the sandbox on 25 December 2026. Read
  the word again before we take the first payment.
- We charge in pounds only, for every person in every country. The bank of the
  person changes the money, not Stripe. The owner decided this.
- So set `adaptive_pricing.enabled` to `false` on every order, the free one
  too. Adaptive Pricing is a setting of Stripe that shows the price in the
  money of the visitor's country. It is on by default, and in a test it
  showed €731.61 in place of £588.
- Turn it off for the whole account too, on the
  [settings page](https://dashboard.stripe.com/settings/adaptive-pricing) of
  Stripe, in the sandbox and in the live account. Do not use a Payment Link,
  a ready-made payment address of Stripe, because it is
  [always on there](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing).
- After the payment, Stripe sends the person to `/account/`. Its back
  button sends them to `/plan/`.
- The person can pay by card. In the sandbox, the page for a plan also shows
  Apple Pay, Link, Amazon Pay and Revolut Pay. Test Google Pay.
- One line under the three ways to pay says what the person pays. It
  changes when they pick another way: "£588 billed annually", "£207
  billed quarterly" or "Billed monthly".
- Yearly says "Save £30 a month (38%)", quarterly says "Save £10 a month
  (13%)", and monthly says "Cancel anytime". Both savings are against the
  £79 of monthly.
- The biggest step goes to yearly, because it asks for the most money at
  once. Monthly to quarterly is £10 less a month. Quarterly to yearly is
  £20 less a month.
- Yearly has the label "Introductory offer" on its top edge. The label is in
  the middle, and on a phone it is on the right, above the price.
- The yearly row shows £59 before the £49, with a diagonal line through the
  £59, from the bottom left to the top right.
- The £59 is the yearly price after the offer: £708 billed annually. The offer
  must be true, because UK law bans a price claim that misleads people. A
  person who joined during the offer keeps the £49.
- When a price changes, change both savings and both percentages too.
- The price of a person does not change while their plan goes on.

#### The setup on Stripe

Stripe has a sandbox and a live account. The sandbox is a copy for tests, and
no real money moves in it. The live account takes real money.

| Account | State on 25 December 2026 |
| --- | --- |
| Sandbox | The two products, the four prices and the customer page are set up |
| Live | Not set up. The Stripe MCP cannot see this account yet |

Both accounts must have the same products and prices. A lookup key is a fixed
name for a price. The code asks Stripe for the lookup key, because the ID of a
price is different in each account.

| Product | ID | Price | Lookup key |
| --- | --- | --- | --- |
| Govbase full plan | `govbase_full` | £588 every year | `govbase_full_yearly` |
| Govbase full plan | `govbase_full` | £207 every three months | `govbase_full_quarterly` |
| Govbase full plan | `govbase_full` | £79 every month | `govbase_full_monthly` |
| Govbase papers from 2023 | `govbase_free_2023` | £0, one time | `govbase_free_2023` |

- Each product has the metadata `access`, which is `full` or `free_2023`. The
  code reads it to know which papers to open.
- The customer page is a page of Stripe where a person changes, cancels or
  keeps their plan, changes their card and sees their invoices. A plan that is
  cancelled goes on to the end of the time that the person paid for. The person
  cannot change their name or email address there.
- A person can change between Yearly, Quarterly and Monthly on that page:
  - To a longer plan, the change is at once. Stripe takes the new price, less
    the part of the old plan that the person did not use.
  - To a shorter plan, the change is at the end of the time that the person
    paid for. There is no refund.
- Stripe makes an invoice for each payment of a plan. We do not build this.
- The prices do not say if VAT is included. Set `tax_behavior` on each price
  after the owner decides. It cannot be changed after that.
- No webhook is set up. A webhook is a message that Stripe sends to our server
  when something happens. It needs an address on our server first.

New rules for people who pay for a subscription as a consumer start on
1 January 2027:
[SI 2026/1275](https://www.legislation.gov.uk/uksi/2026/1275/contents),
with a [summary by TLT](https://www.tlt.com/insights-and-events/insight/dmcc-act-subscription-contracts-regime-brought-forward-by-the-pm-what-do-businesses-need-to-know).
They ask for the points above, and for reminders, a right to change
your mind for 14 days, and an easy way to cancel online. We read the
summaries of law firms, not the full rules. Ask a lawyer before we take
the first payment.

### How the join flow is built

The owner said yes to this on 25 December 2026, and asked for one full flow
first: from `/join/` to `/account/`, with a real order on Stripe. It is in
`apps/site`, on the branch `dev`. The homepage, the docs and the articles come
after it.

- **The store:** the accounts are in a D1 database of their own. D1 is the
  database of Cloudflare. The test site and the live site each have one, and
  both keep the data in the EU. The database of the pipeline is not used.
- **What the store holds:** the account, the five answers, the plan and each
  open sign in. It holds no card number and no password.
- **From Google and Microsoft:** the site takes only the name and the email
  address of the person. The owner decided this. With them comes the fixed ID
  number that the company gives to the person. The site keeps the number, so
  that a person who changes their email address keeps their account.
- **The sign in:** the browser gets a random code in a cookie for 30 days. The
  store holds only a hash of it, so a copy of the store cannot sign in as a
  person. A hash is a one-way scramble of a text.
- **The order:** the site asks Stripe for the state of the plan each time that
  a person comes back from Stripe, and each time that Stripe sends a webhook.
  It also asks when the end date of the plan has passed. So a missed or late
  webhook does not leave a wrong plan.
- **Two orders:** when a payment page opens, the site closes each older one of
  the same person, and looks again if they have a plan. So nobody pays two
  times by mistake. If one person still gets two plans, the log says so.
- **The price:** the site compares the price on Stripe with the price on
  `/plan/`. When they are not the same, nobody can pay.
- **The keys:** the owner puts in each key. No key is in the repository.

### The account page

One page, with three parts:

1. The AI tool. This part shows no title. It has, in this order: a dropdown
   of the seven AI tools, the text "Pick your AI tool, copy this address,
   then follow the steps.", the address of the MCP server with a copy
   button, and the steps for the tool that the person picked.
2. Personal details: the name and the email address. Both come from Google
   or Microsoft. A person can change the name here. The email address is
   the one of that account, so it does not change here.
3. The plan: what it is, the next date and the way to pay. Each button of a
   paid plan opens a page of Stripe. A free person sees "Papers from 2023
   only. Upgrade to get every paper and these features:", then the four
   lines of `/plan/` in the same order. "Upgrade to get every paper" is a
   link to `/plan/`, and so is the button "Upgrade now".

- The steps look the same as on the docs page and have the same words. Both
  pages take the address and the steps from one place, so a change to the
  docs changes the account page too.
- The dropdown opens on the AI tool that the person picked in the five
  questions. After "Something else" it says "Pick your AI tool", and no
  steps show until the person picks one.
- The first part has no colour behind it and no box, the same as the other
  two parts. The layout comes from
  [Tines](https://mobbin.com/screens/e5e6c15e-cff6-4a82-9d0d-97af65e89a0a).
- The person manages the plan on Stripe's own page. "Cancel plan", "Change"
  (beside the way to pay) and "Keep my plan" all open the same page of Stripe,
  where the person can change the plan, cancel it, keep it, change how they pay
  and see their invoices. The name at the top left of that page goes back to `/account/`.
- When the person comes back, the site reads the plan again from Stripe.
- When a change to a shorter plan waits, the page says the new price and the
  date that it starts, in place of the next payment.
- After a cancel the person has the full plan until the end of the time
  that they paid for. Then they have the free papers again. The page shows
  that date, and a button to keep the plan. We send an email that says the same.
- When a person is signed in, the header shows "Account" in place of
  "Sign in" and the main button.
- On the account page, the header has only the logo and "Sign out". It has
  no links to the articles or the questions, because this person has
  already joined. The footer is the footer of the whole site, with no
  "Account" list.

### The sign in of an AI tool

1. The person copies the address of the MCP server from the account page or
   the docs page, and adds it to their AI tool.
2. The AI tool opens `/allow/` in the browser. A person who is not signed
   in goes to `/join/` first, then comes back. A person with no account
   goes through the rest of the join flow too, then comes back.
3. The page says which tool asks, for which account, what the tool can
   do, what it cannot do, and which website it goes back to.
4. The person presses "Allow". The AI tool can now use the MCP server.

- The tool can read papers, and send us a request for a new tool.
- The tool cannot see or change the details, the plan or the payment.
- The page has the same style as `/join/`: words on the left, the lilac wall
  of pictures on the right, and two wide buttons with round ends. "Allow
  Claude" has the icon of the tool, as "Sign in with Google" has the icon of
  Google.
- One list says what the tool can do, with ticks, and what it cannot do, with
  crosses. There are no coloured boxes.

**One page for every tool.** The address is always `/allow/`. The page fills
in the tool that asks, from the same list of seven tools that `/welcome/`
and `/account/` use. A tool sends its name and the address that it goes back
to. A tool chooses its own name, so the name alone proves nothing. The page
has three forms:

| Form | When | Title and button | Text below the buttons |
| --- | --- | --- | --- |
| A known tool on a website | The return address belongs to the company of a tool in our list | "Connect Claude to Govbase", "Allow Claude" with its icon | "After this, you go back to claude.ai. Press “Allow Claude” only if you started this in Claude." |
| A known tool on the computer of the person | The return address is `localhost`, `127.0.0.1` or `[::1]`, and the name is in our list | The same, with the name and the icon of that tool | "After this, you go back to Claude Code on your computer (localhost). We cannot check that it is really Claude Code, so press “Allow Claude Code” only if you started this yourself." |
| Any other tool | All other cases, also a known name with a wrong address | "Connect an AI tool to Govbase", "Allow this tool", no icon. A yellow box says "The tool calls itself …. We do not know this tool." | "After this, you go back to (the address). Press “Allow this tool” only if you know this address and you started this yourself." |

The rules of MCP say that the page must show the name of the return address,
and should warn more when it is `localhost`: see
[the security rules](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations).
The rules also prefer that a tool names itself with a web address of its own
company ("Client ID Metadata Document") and not with a free registration.
Use that way first when we build it.

| Tool | Return address | Source |
| --- | --- | --- |
| ChatGPT | On `chatgpt.com`. The path can differ for each server | [OpenAI](https://developers.openai.com/apps-sdk/build/auth) |
| Claude | `https://claude.ai/api/mcp/auth_callback`, later maybe on `claude.com` | [Claude](https://claude.com/docs/connectors/building/authentication.md) |
| Claude Code | `http://localhost:<port>/callback`. The port changes | [Claude](https://claude.com/docs/connectors/building/authentication.md) |
| Codex | The computer of the person. The port changes | [OpenAI](https://developers.openai.com/codex/mcp) |
| Gemini, as Gemini CLI | `http://localhost:7777/oauth/callback` | [Zuora](https://docs.zuora.com/en/zuora-ai/zuora-mcp-server/zuora-mcp-server/configure-zuora-remote-mcp-server/redirect-uris-by-mcp-client), not Google |
| Grok | Not known. The design shows `grok.com` as an example | None found |
| Microsoft Copilot | Not known. The design shows `copilotstudio.microsoft.com` as an example | None found |

Nobody has tested what each tool sends. So the first list of addresses in
the code holds only what a source in this table confirms. A tool that is not
in the list gets the form "Any other tool". Test all seven when the sign in
of the MCP server is built, and add to the list after each test.

In the design, each tool has a page of its own, such as `/allow/chatgpt/`
and `/allow/unknown/`, only so that the owner can look at them.

### How the sign in of an AI tool is built

The owner said yes to this design on 26 December 2026. It is built in
`apps/site` first, on the branch `dev`, and then in `apps/mcp`. This part
holds all that the site needs. The part of the MCP server is in section 6 of
`mcp-server-spec.md`.

#### Who does what

- **The site is the authorization server.** It has the accounts, the sign in,
  the plans and Stripe. It asks the person on `/allow/`, and it gives the
  tokens. Its name in OAuth, the issuer, is its own address with no last
  slash: `https://govbase.co.uk`, and `https://dev.govbase.co.uk` on the test
  site.
- **The MCP server is a resource server.** It gives no token and shows no
  page. It asks the site about the token of each request: see "The check
  call" below.
- **The store** is the account database of the site, the D1 binding
  `ACCOUNTS`. It holds the tools, the asks, the grants and the tokens. It
  holds only a hash of each token and each code. A deleted account takes its
  asks, grants and tokens with it.
- The code is our own, on D1, with the patterns that the site has:
  `buildToken.ts`, `hashToken.ts`, `saveSignIn.ts`, and the PKCE of
  `startSignIn.ts`. Do not add an OAuth library, a KV store or an outside
  sign in service.
- The site supports both ways for a tool to name itself, the tool file and
  the registration. See "Words used in this file".

#### The tokens and how long they live

Each token, code and ask ID is 32 random bytes as base64url text, from
`buildToken()`. That is 43 characters. The store holds only `hashToken()` of
a token or a code. The ID of a tool in `tool_clients` and the ID of a grant
in `tool_grants` are not secret. Each one is a UUID, a random ID of 36
characters, from `crypto.randomUUID()`.

| Thing | Life |
| --- | --- |
| Ask | 30 minutes, so that a new person can finish the join flow |
| Code | 2 minutes. It works once |
| Access token | 1 hour |
| Refresh token | It changes on each use. The one before the newest stays valid until the newest is used, so that a tool that lost an answer can try again |
| Grant | It ends 90 days after its last refresh |

Access is taken away in these ways:

- **A tool:** `POST /oauth/revoke`.
- **We:** `DELETE FROM tool_grants WHERE account_id = ?`, or
  `WHERE client_id = ?` for a bad tool.
- **A deleted account:** `ON DELETE CASCADE` removes its asks, grants and
  tokens.
- **A person:** not in this work. See "Later, not in the first version".

#### The addresses on the site

Each one has `prerender = false`.

| Path | Method | In | Out |
| --- | --- | --- | --- |
| `/.well-known/oauth-authorization-server` | GET | Nothing | The JSON file below |
| `/oauth/register` | POST, JSON | `client_name` (1 to 100 characters) and `redirect_uris` (1 to 5 addresses, each up to 500 characters). Other fields are ignored | 201 with `client_id`, `client_name`, `redirect_uris`, `token_endpoint_auth_method: "none"`, `grant_types` and `response_types`. Or 400 with `invalid_redirect_uri` or `invalid_client_metadata`. Or 503 with `temporarily_unavailable` when `tool_clients` is full |
| `/allow/` | GET, with the OAuth values | `response_type=code`, `client_id`, `redirect_uri`, `code_challenge`, `code_challenge_method=S256`, `state`, `scope`, `resource` | The site checks them, saves one row in `tool_asks`, and answers 303 to `/allow/?ask=<id>`. So the address bar holds only one random ID |
| `/allow/` | GET, with `ask` | The ID of the ask | The page. Or 303 into the join flow, with the ID kept in a cookie |
| `/allow/` | POST, form | `ask`, and `answer`: `allow`, `deny` or `switch` | 303 to the return address with `code`, `state` and `iss`. Or with `error=access_denied`, `state` and `iss`. `switch` signs the person out and goes to `/join/` |
| `/oauth/token` | POST, form | `grant_type=authorization_code`, `code`, `code_verifier`, `client_id`, `redirect_uri`, `resource`. Or `grant_type=refresh_token`, `refresh_token`, `client_id` | 200 with `{access_token, token_type: "Bearer", expires_in: 3600, refresh_token, scope: "papers"}` and the header `Cache-Control: no-store`. Or 400 with `invalid_client`, `invalid_grant`, `invalid_request`, `invalid_target` or `unsupported_grant_type` |
| `/oauth/revoke` | POST, form | `token` | Always 200. It deletes the grant of that token |
| `/oauth/check` | POST, JSON | See "The check call". Only the MCP server calls it | See "The check call" |

The file `/.well-known/oauth-authorization-server`, with `<site>` for the
address of the site:

```json
{
  "issuer": "<site>",
  "authorization_endpoint": "<site>/allow/",
  "token_endpoint": "<site>/oauth/token",
  "registration_endpoint": "<site>/oauth/register",
  "revocation_endpoint": "<site>/oauth/revoke",
  "response_types_supported": ["code"],
  "grant_types_supported": ["authorization_code", "refresh_token"],
  "code_challenge_methods_supported": ["S256"],
  "token_endpoint_auth_methods_supported": ["none"],
  "scopes_supported": ["papers"],
  "client_id_metadata_document_supported": true,
  "authorization_response_iss_parameter_supported": true
}
```

- The route file is `src/pages/.well-known/oauth-authorization-server.ts`.
- `security.checkOrigin` of Astro stays on. It lets a form POST through
  when the request has no `Origin` header and no `Sec-Fetch-Site` header. A
  server and a command line tool send neither. So `/oauth/token` and
  `/oauth/revoke` are normal Astro routes. A token POST from a script in a
  browser on another site is refused.
- `iss` is the issuer. The site sends it with every redirect to a tool.
- `/oauth/token` answers `invalid_client` when the site does not know the
  tool: the `client_id` is not the address of a tool file, and it has no row
  in `tool_clients`. This tells the tool to register again.

#### The rules of the first request

This is the GET of `/allow/` with the OAuth values. Check them in this order.

1. `client_id` is an ID from `tool_clients`, or an `https` address with a
   path. For such an address, the site fetches the tool file: see "The
   security points" for the limits.
2. `redirect_uri` must be exactly equal to one address that the tool gave: a
   row in `tool_client_redirects`, or an address in the tool file. There is
   one exception. For `http://localhost`, `http://127.0.0.1` and
   `http://[::1]` the port is ignored, because Claude Code and Codex pick a
   new port each time.
3. When rule 1 or rule 2 fails, the site shows the error page, with status
   400. It never redirects. From here on, a failure is a 303 to the return
   address, with `error`, `state` and `iss`.
4. `response_type` must be `code`. Another value gives
   `unsupported_response_type`. `code_challenge` must be there, with 43
   base64url characters, and `code_challenge_method` must be `S256`. A missing
   `response_type`, a bad or missing challenge, or another method gives
   `invalid_request`.
5. `resource`: when it is there, it must be equal to the setting
   `MCP_ADDRESS` of the site. One last slash is ignored. If not, the error is
   `invalid_target`. When it is not there, the site uses `MCP_ADDRESS`. Older
   tools do not send it, and the site gives tokens for one resource only.
6. `scope` is ignored. Every grant gets `papers`. `state` has at most 1,000
   characters, and goes back unchanged. A longer `state` gives
   `invalid_request`.

#### The flow of `/allow/`

**`/allow/?ask=<id>`, a GET:**

- When the ask is unknown or ended, the site shows the error page.
- When nobody is signed in, or `chooseNextPath(account)` is not
  `ACCOUNT_PATH`: the site sets the cookie `__Host-govbase-ask`, then answers
  303 to `chooseNextPath(account)`. The cookie holds only the ID, for 30
  minutes, with the same `COOKIE_RULES` as the other cookies in
  `pageCookies.ts`.
- If not, the site shows the page, in one of its three forms.
- The page is shown every time. There is no "remember this tool".

**The way back from the join flow.** One hook brings the person back. It is
in `account.astro`, on a GET, after `chooseRedirect(ACCOUNT_PATH, account)`
passes: take the cookie. When it holds an ID of the right shape, answer 303
to `/allow/?ask=<id>`.

- This covers the return from Google or Microsoft, and the return from
  Stripe. `chooseNextPath.ts` stays the one place that knows the order of
  the join flow.
- There is no "return to" value. The site goes only to its own
  `/allow/?ask=<id>`.
- A person who comes back from Stripe this way does not see the line "Your
  full plan has started." until they open `/account/` again.

**The POST of the page.** The form posts to its own page. The POST reads the
ask and the account again from the store.

- `allow`: one statement, so that it works once:
  `UPDATE tool_asks SET account_id = ?, code_hash = ?, code_ends_at_unix_ms = ? WHERE id = ? AND code_hash IS NULL AND ends_at_unix_ms > ?`.
  Then 303 to the return address with `code`, `state` and `iss`.
- `deny`, the button "Do not allow": 303 to the return address with
  `error=access_denied`, `state` and `iss`. The person goes back to the tool.
- `switch`, "Use another account": the site signs the person out, keeps the
  ask cookie and goes to `/join/`. In the design it is a link to `/join/`,
  but `chooseRedirect.ts` sends a signed-in person away from `/join/`. So it
  is a small form that looks like the link.

**The error page.** A bad or ended ask, and a failure of rule 1 or 2 of the
first request, show one page with these words: "This link from your AI tool
did not work. Start again in your AI tool." It has the look of the failure
page in `sign-in/[company].astro`, and status 400.

#### Which form the page shows

The three forms and their words are in the table of "The sign in of an AI
tool". The page shows, from the locked design in `design/site/allow/`: the
title, "You are signed in as (email)" with "Use another account", the lines
with ticks and crosses, the two buttons, and the text below with the host in
bold.

- **The name** comes from the tool: `client_name` of its registration or of
  its tool file. It is saved in `tool_asks.client_name`. Astro escapes it.
  Never pass it to `set:html`.
- **The return address** is `tool_asks.redirect_address`, which passed rule 2
  of the first request.
- **The form** is chosen by one pure function, `src/lib/chooseAllowForm.ts`,
  with a data file, `src/lib/toolReturns.ts`:

```
chooseAllowForm({ clientId, clientName, redirectAddress })
  -> { form: "website", tool, host }     the host of the return address is in toolReturns for that tool
  -> { form: "computer", tool }          the host is localhost, 127.0.0.1 or [::1], and the name matches a tool
  -> { form: "other", shownName, host }  every other case, also a known name with a wrong address
```

- `toolReturns.ts` gives, for each `value` of `AI_TOOLS` in `questions.ts`,
  its `hosts` for the website form and its `names` for the computer form.
- The first version holds only what a source confirms:

  - `claude`: the hosts `claude.ai` and `claude.com`.
  - `chatgpt`: the host `chatgpt.com`.
  - `claude-code`, `codex` and `gemini`: names only.
  - `grok` and `copilot`: empty.

- A tool that is not in the list gets the form "Any other tool", with the
  yellow box. That is always safe. The list grows after each test with a
  real tool.
- A name matches when, in lower case, it is equal to a listed name, or it
  starts with a listed name and a space or a bracket follows. So "Claude Code
  (govbase)" matches. The name gives no trust: the page still says "We cannot
  check that it is really Claude Code".
- For a tool with a tool file, the host of its `client_id` proves who
  published the file. The website form also asks that this host is in
  `hosts`. A registered tool has no such proof, so only its return address
  counts.

#### The tables

One new migration in `apps/site/migrations/`: `0004_add_tool_sign_in.sql`,
for the database `ACCOUNTS`. Never change `0001` to `0003`. Each column has a
singular name, and the test in `test/readAccount.test.ts` checks this.

```sql
CREATE TABLE tool_clients (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  created_at_unix_ms INTEGER NOT NULL,
  used_at_unix_ms INTEGER
);

CREATE TABLE tool_client_redirects (
  client_id TEXT NOT NULL REFERENCES tool_clients (id) ON DELETE CASCADE,
  address TEXT NOT NULL,
  PRIMARY KEY (client_id, address)
);

CREATE TABLE tool_asks (
  id TEXT PRIMARY KEY,
  client_id TEXT NOT NULL,
  client_name TEXT NOT NULL,
  redirect_address TEXT NOT NULL,
  state TEXT,
  challenge TEXT NOT NULL,
  resource TEXT NOT NULL,
  created_at_unix_ms INTEGER NOT NULL,
  ends_at_unix_ms INTEGER NOT NULL,
  account_id TEXT REFERENCES accounts (id) ON DELETE CASCADE,
  code_hash TEXT UNIQUE,
  code_ends_at_unix_ms INTEGER,
  grant_id TEXT
);
CREATE INDEX tool_asks_by_end ON tool_asks (ends_at_unix_ms);

CREATE TABLE tool_grants (
  id TEXT PRIMARY KEY,
  account_id TEXT NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  client_id TEXT NOT NULL,
  client_name TEXT NOT NULL,
  redirect_address TEXT NOT NULL,
  resource TEXT NOT NULL,
  refresh_hash TEXT NOT NULL UNIQUE,
  past_refresh_hash TEXT UNIQUE,
  created_at_unix_ms INTEGER NOT NULL,
  refreshed_at_unix_ms INTEGER NOT NULL,
  ends_at_unix_ms INTEGER NOT NULL
);
CREATE INDEX tool_grants_by_account ON tool_grants (account_id);
CREATE INDEX tool_grants_by_client ON tool_grants (client_id);
CREATE INDEX tool_grants_by_end ON tool_grants (ends_at_unix_ms);

CREATE TABLE tool_tokens (
  token_hash TEXT PRIMARY KEY,
  grant_id TEXT NOT NULL REFERENCES tool_grants (id) ON DELETE CASCADE,
  ends_at_unix_ms INTEGER NOT NULL
);
CREATE INDEX tool_tokens_by_grant ON tool_tokens (grant_id);
CREATE INDEX tool_tokens_by_end ON tool_tokens (ends_at_unix_ms);
```

- `tool_clients` holds only the tools that registered themselves. A tool
  with a tool file has no row: its `client_id` is its web address.
- `tool_asks.id` is the ID in the address of `/allow/`.
- `/oauth/token` takes the code with one statement too:
  `UPDATE tool_asks SET grant_id = ? WHERE code_hash = ? AND grant_id IS NULL AND code_ends_at_unix_ms > ? RETURNING …`.
  Then it checks `client_id`, `redirect_address` and `resource`, and that
  `hashToken(code_verifier)` is equal to `challenge`. `hashToken` is SHA-256
  as base64url with no padding, which is exactly the rule of `S256`.
- When that statement takes no row, the answer is `invalid_grant`. The site
  then deletes the grant that this code made, and the ask that holds this
  code. This is so for a code that comes a second time, and for a code that
  ended.
- `tool_grants` has three indexes. `tool_grants_by_account` is for the
  delete of the grants of one account. `tool_grants_by_client` is for the
  delete of the grants of one tool, and for the clean up of `tool_clients`.
  `tool_grants_by_end` is for the delete of the ended grants.
- Clean up as `saveSignIn.ts` does. Each write also deletes the ended asks,
  the ended tokens, the ended grants, and the rows of `tool_clients` that
  are older than 90 days and have no grant.

#### The security points

| Point | Rule |
| --- | --- |
| Return address | Exactly equal to an address that the tool gave, before any redirect. Only `https`, or `http` on `localhost`, `127.0.0.1` and `[::1]`. No `#` part and no user name in it. The port is ignored only for those three hosts |
| PKCE | `S256` only. No challenge is an error. The site checks the secret at `/oauth/token` |
| `state` | It goes back unchanged, also with an error. `iss` goes with every redirect |
| Audience | `resource` is saved on the ask and on the grant. The site compares it at `/oauth/token` and at each `/oauth/check` |
| `localhost` | The port is ignored. The page uses the form with the stronger warning. The name gives no trust |
| Open redirect after `/join/` | The cookie holds one ID of a fixed shape, 43 base64url characters. The site goes only to its own `/allow/?ask=<id>`. The address of the tool comes only from the checked row |
| A forged "Allow" from another site | The form posts to its own page. `security.checkOrigin` stays on. The sign in cookie is `SameSite=Lax`, so a POST from another site does not carry it. `openPage.ts` sets `X-Frame-Options: DENY` |
| A link that a bad person sends | The person sees who asks and where they go back to. The code goes to the return address in the browser of that person, never to the sender of the link. So the site makes the code and redirects by itself, with no extra step through the MCP server |
| The fetch of a tool file | Only `https`, a host name and not an IP address, a path, no port. At most 5 KB and 3 seconds. No redirect is followed. The file must be JSON, and its `client_id` must be equal to its address. Add the flag `global_fetch_strictly_public` to `wrangler.jsonc` of the site. The tests use a fake `fetch`, never a real address |
| Too many registrations | Size limits on each field. A stop at 10,000 rows in `tool_clients`: when the table is full, `/oauth/register` answers 503 with `temporarily_unavailable`. Rows that are not used go after 90 days. The owner adds one rate rule in Cloudflare on `/oauth/register` |
| `/oauth/token` | A code and a token are 256 random bits, so a guess is no risk. `Cache-Control: no-store` |
| Public tools | Only `token_endpoint_auth_method: "none"`. A `client_secret` that a tool sends is ignored |
| The check key | In no file. Different on the test side and the live side. Compared in constant time |
| What is logged | The outcome and the `client_id`. Never a token, a code, a `state`, a PKCE secret, an email address, or the body of `/oauth/check`. The setting `observability.redact_query_string` is on in `wrangler.jsonc` of the site, so a log of Cloudflare does not hold the part of an address after `?`. The first request of `/allow/` has the `state` and the challenge in that part |

#### The test site and the live site

- There are two site Workers and two account databases, as today. A test
  token exists only in `govbase-accounts-dev`, so the live site does not know
  it.
- The site needs the address of the MCP server for each side. Add
  `MCP_ADDRESS` to `vars` in both places of `apps/site/wrangler.jsonc`:
  `https://mcp.govbase.co.uk` for the live site and
  `https://mcp-dev.govbase.co.uk` for the test site.
- `TOOL_CHECK_KEY` is a secret. Add it to `src/worker.d.ts`.
- `/docs/` is a fixed file. It shows the live address of the MCP server on
  the test site too. The owner tests with the test address by hand.
- **The IP rule of the test site.** An AI tool such as ChatGPT calls
  `/oauth/token` from its own servers, and the MCP Worker calls
  `/oauth/check`. So the owner adds an exception to the rule for these paths
  only: `/.well-known/oauth-authorization-server` and `/oauth/*`. `/allow/`
  stays closed to everyone but the owner. Without a press of "Allow" by the
  owner, these paths give nothing.

#### The check call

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

The site decides the plan in a new file, `readToolPlan.ts`, beside
`readAccount.ts`.

#### The order of work

| Step | What the coder builds | Proved by |
| --- | --- | --- |
| S1 | The migration `0004`. Pure files with tests: `chooseAllowForm.ts`, `toolReturns.ts`, `readToolPlan.ts`, `checkReturnAddress.ts`, `readToolFile.ts` (the fetch of a tool file, with a fake `fetch`), `saveToolAsk.ts`, `answerToolAsk.ts`, `swapToolCode.ts`, `refreshToolGrant.ts`, `checkToolToken.ts`. `MCP_ADDRESS` in `vars`, and `TOOL_CHECK_KEY` in `src/worker.d.ts` | `bun test`, with `openLocalStore()` |
| S2 | The routes: `.well-known/oauth-authorization-server.ts`, `oauth/register.ts`, `oauth/token.ts`, `oauth/revoke.ts`, `oauth/check.ts`. The page `allow.astro` with its three forms and the error page. The ask cookie in `pageCookies.ts`. The hook in `account.astro`. `ALLOW_PATH` in `routePaths.ts`. The styles from `design/site/allow/` | A new `test/builtAllowFlow.check.ts`. With `tools/pretendSignIn.ts`, it runs the whole flow as a pretend tool: register, `/allow/`, the way through the join flow, Allow, token, refresh, check, revoke, and each refusal of "The security points" |
| S3 | `AGENTS.md` and `README.md` of the site: the new pages, the new secret, and the check call | `make check` and `bun run test:pages`, also with `CLOUDFLARE_ENV=dev` |

No step stops a thing that works today. The pages are new.

The tests alone can prove every rule of "The rules of the first request",
"The check call" and "The security points", and the three forms of the page.
The schema of the check answer is tested with the four example bodies.

**The coder must check these:**

- That Astro serves a route in a folder named `.well-known`. Prove it in the
  first test of the built pages. That it also works on Cloudflare needs the
  real deploy.
- That the exception to the IP rule works, and whether a call from the MCP
  Worker to the site meets the IP rule at all. This needs the real deploy.
- Which of the seven tools use a tool file, a registration or a client
  secret, what name and return address each one sends, and if it sends
  `resource`. Nobody has tested this. The owner tests it with the real tools
  (item 7.4 of `site-production-todo.md`), first with Claude Code and Claude,
  which have written sources. Then fill `toolReturns.ts`.

#### The steps of the owner

Do the test side first, then the same on the live side. The item numbers are
those of `site-production-todo.md`.

1. **Items 3.1 to 3.3 first.** Without the sign in with Google and Microsoft
   on the test site, nobody can press "Allow".
2. **The check key.** Make one random value for each side with
   `openssl rand -base64 32`. Put the same value in both apps:

   ```
   cd ~/govbase/apps/site && bunx wrangler secret put TOOL_CHECK_KEY --env dev
   cd ~/govbase/apps/mcp  && bunx wrangler secret put TOOL_CHECK_KEY --env dev
   ```

   Live: the same two commands without `--env dev`, with another value.
3. **The IP rule of the test site.** Add the exception for
   `/.well-known/oauth-authorization-server` and `/oauth/*`. Never write the
   IP address in a file.
4. **A rate rule in Cloudflare** on `/oauth/register`, on both sides. For
   example, 10 requests in 1 minute from one IP address.
5. **Deploy the MCP Worker.** Agents never run `wrangler deploy`. Check first
   that nothing else uses the names `mcp-dev.govbase.co.uk` and
   `mcp.govbase.co.uk`. Test: `bunx wrangler deploy --env dev`. Live:
   `bunx wrangler deploy`.
6. **Push the site** to `dev`, and later to `main`. The deploy runs the
   migration `0004` by itself.
7. **Live only.** Item 6.1, the live account database, must be done before
   the live site can deploy. Item 6.8, the spend limit, matters more now,
   because each MCP call also runs the site Worker once.

#### Not in this work

- The list on `/account/` of the AI tools that a person allowed: see "Later,
  not in the first version". The table `tool_grants` already holds
  `client_name`, `redirect_address` and `refreshed_at_unix_ms` for it.
- The work on personal data (item 4.7). It must delete the row in
  `accounts`, which also removes the rows in `tool_asks`, `tool_grants` and
  `tool_tokens`, and the saved tool requests of that `account_id` in the
  store of the MCP server.
- A token request from a script in a browser, a client secret, a scope other
  than `papers`, and "remember this tool".

### The five questions

The page is `/welcome/`. Each new person comes to it from `/join/`. No page
before it says that there are questions.

| # | Question | What it tells us |
| --- | --- | --- |
| 1 | What is your role? | Who they are |
| 2 | What institution are you most interested in? | Which kind of institution to add first |
| 3 | What AI tool are you using? | Which AI tools to test and explain first |
| 4 | What will you use Govbase for? | The problem they have |
| 5 | What feature is useful to you? | What to build first |

- The order goes from the person to what they want. Questions 1 to 3 are
  facts that are easy to answer. Questions 4 and 5 are about what they want,
  and `/plan/` comes straight after them and answers both.
- The page has the same style as `/join/`. The answers look like the sign in
  buttons: white, with round ends and a small picture.
- One question on the screen at a time. The colour behind the wall of
  pictures changes with each question.
- The first thing that the page draws is question 1 with the progress bar,
  so the other questions never show for a moment. When the script of the
  page does not load, all five questions show, so that nobody is stuck.
- "You are signed in" shows beside the logo on question 1 only. `/plan/`
  and `/free/` do not show it.
- The person picks one answer. "Something else" opens a box, and they must
  write their own words in it. They can go back, but they cannot skip a
  question.
- The answers fit every kind of institution, not only councils.
- The answers to question 1 are: Journalist, Researcher or analyst, Public
  sector, Property or planning, GTM, Charity, union or trade body, Public
  affairs, and Something else. "Public sector" is for staff and for elected
  people.
- The answers to question 2 are: Council, NHS, Government department,
  Parliament, Police or fire service, School or university, Regulator, and
  Something else. The line under the question says that Govbase has only
  councils today. When we add another kind, ask the owner before you change
  that line.
- The answers to question 3 are the seven AI tools of the landing page, with
  the same names, icons and order: ChatGPT, Claude, Claude Code, Codex,
  Gemini, Grok and Microsoft Copilot. The last answer is Something else, and
  the person types the name of their tool. The line under the question says
  "Pick the one you use most." When the list on the landing page changes,
  change this one too.
- Each role in question 1 has one answer in question 4, in the same order:

  | Role in question 1 | Answer to question 4 |
  | --- | --- |
  | Journalist | Write news stories |
  | Researcher or analyst | Study a policy |
  | Public sector | Learn from other institutions |
  | Property or planning | Follow building plans |
  | GTM | Find sales leads |
  | Charity, union or trade body | Follow an issue |
  | Public affairs | Advise my clients |
  | Something else | Something else |

- Each role also has one answer in question 5, in the same order. The
  answers use the words of `/plan/`, or come from "Future features" in
  `what-govbase-does.md`:

  | Role in question 1 | Answer to question 5 | Where it comes from |
  | --- | --- | --- |
  | Journalist | Get newsworthy source material daily | Choose from more stories |
  | Researcher or analyst | Search every paper by topic | `/plan/`, line 2 |
  | Public sector | Compare decisions across institutions | Answer one question across many bodies |
  | Property or planning | Follow one issue over time | Follow one matter over time |
  | GTM | See what institutions will decide next | Show what comes next |
  | Charity, union or trade body | Follow a policy across government | Follow one matter from the top down |
  | Public affairs | Be alerted about my topic | `/plan/`, line 4 |
  | Something else | Something else | |

- The line under question 5 says that some of the features do not exist yet.
- Save each answer when the person presses "Next", so that a half
  finished set still counts.
- After the last question comes the paywall, `/plan/`.

### The rest of the customer plan

The questions are step 1 of six. The other steps are not on a page, and
each needs a part that we do not have yet.

| Step | What it does | What it needs first |
| --- | --- | --- |
| 1. Ask | The five questions | The place that keeps the accounts |
| 2. Read each first email | An agent marks why the person wrote to us | An address that people can write to |
| 3. Track what people do | Each click and each sign up is saved as an event in PostHog, a tool that counts what people do on a site | A PostHog account, a line in the privacy page, and a way for a visitor to say yes or no |
| 4. Check words against money | Each answer is matched to what the person does and pays | Step 3, and a price |
| 5. Write down who the customer is | One document that puts customers in groups by their problem. Each group gets its own message on the landing page | Enough answers |
| 6. Keep it fresh | New answers change the document | Step 5 |

### The docs page

- One page at `/docs/`, with a small menu on the left and one column of
  text. The layout comes from
  [Mailchimp](https://mobbin.com/sites/sections/65dc6280-a00f-478b-964e-acc02427b44a).
- The menu stays on the left on a tablet too. At 768 px and less, it is a
  grey bar, "On this page", above the title. A click opens the list, and
  a click on a link closes it.
- It says what each tool of the MCP server needs and gives back. The
  facts come from the code in `apps/mcp/src/tools`. When a tool changes,
  change this page too. It has no part named "How it works".
- It is the source of truth for the address of the MCP server,
  `https://mcp.govbase.co.uk`. The address is above the steps, with a copy
  button, and in each step that needs it.
- It has a part for each AI tool, in alphabetical order, with the steps to
  add Govbase. Each part has a link of its own, such as
  `/docs/#claude-code`. The cards on the landing page open these parts.
- The steps come from the help pages of each company, read on 25 December
  2026. Read them again before the page is public.

### The articles

- The line under the title of `/articles/` is "News from the latest
  publications in the United Kingdom."
- Each article ends with a grey block: "Ask your own AI agent to deep dive on
  this topic", then "Connect your AI agent to hundreds of UK institutions. Ask
  your first question today." on one line, and the main button.
- The last block of `/` has the same two sentences, on two lines. Keep them in
  one constant, so that a change to one changes both.

### The privacy and terms pages

- Both have the style of `/docs/`: a menu on the left, and one column of
  text. The owner let us choose between this and the style of an article.
- `/join/` links to both. So they do not say a price, "free" or "2023". They
  say "the page where you choose".
- A yellow part in the design is a gap that only the owner can fill: the name,
  number and address of the company, an email address for people to write to,
  VAT, and which law applies.
- The pages promise only what the law asks for. The owner decided this on
  26 December 2026. A duty of the law that a page does not have to name is not
  on the page, but we must still do it: see the second table below.
- The terms give no number of days for the notice of a change. They say "a
  reasonable time before", as the law does.
- "Who else gets it" names the kinds of company, not the companies, so a change
  of supplier does not change the page.
- `/privacy/` names four cookies: one for the sign in, one that keeps the sign
  in safe, one for the button that the person used last, and one for the AI
  tool that asked to connect. It also says that we keep a list of the AI tools
  that a person allowed.

These are choices in the draft. The owner has not agreed to them yet:

| Choice | In the draft |
| --- | --- |
| Change your mind in 14 days | We give back all of the payment, also when the person used Govbase |
| Who can join | People of 18 or older. One account is for one person |
| A new price | It starts only when the plan renews |
| The most that we pay to a business | What it paid us in the 12 months before |
| Close an account | The person writes to us |

The owner decided on 26 December 2026 that we keep all personal data for up to
six years. For the account, the answers and the alerts, the six years start
when the person closes the account. When a person asks us to delete their data,
we must still answer within one month.

Ask the lawyer about the six years. The law says that we may not keep personal
data longer than we need it, so we need a reason for each kind. Technical logs
are the hardest to explain.

The law or a page asks for these things. Build each one before a person can
pay:

| What we must do | What we have today |
| --- | --- |
| A cancel in the first 14 days ends the plan at once and gives all the money back. The same after each yearly renewal | Not built. A cancel on the page of Stripe ends the plan at the end of the paid time, with no money back |
| A reminder by email at least every six months, and before each yearly payment | Not set up. Stripe can send [renewal emails](https://docs.stripe.com/billing/revenue-recovery/customer-emails) |
| An email after a cancel. The law says within 24 hours of an online cancel | Not set up |
| We delete data after six years, and the data of a person who asks. We answer that person within one month, at no cost | No tool for it. Deleting the row in `accounts` also deletes the answers, plans and sign ins |
| We do not show the AI tool the details of the person. `/allow/` says this | `request_tool` gives the email address back in its answer today. Take it out |
| We keep each use and the logs for up to six years | Cloudflare deletes each use after three months and the logs after seven days. The page is still true. To keep them longer, we must build a store for them |

The rules that the draft follows. We read the law itself, not legal advice:

- What a privacy page must say:
  [Article 13](https://www.legislation.gov.uk/eur/2016/679/article/13) and
  [Article 14](https://www.legislation.gov.uk/eur/2016/679/article/14) of the
  UK GDPR. Article 14 also covers the people whom the papers name.
- We must answer a complaint about data, and say within 30 days that we have
  it. The page does not name the 30 days:
  [section 164A](https://www.legislation.gov.uk/ukpga/2018/12/section/164A).
- A cookie to sign in needs no "yes" from the person. A tool that counts what
  people do, such as PostHog, needs clear information and a way to say no:
  [Schedule A1](https://www.legislation.gov.uk/uksi/2003/2426/schedule/A1).
  The privacy page must change before we use one.
- Plans that renew, from 1 January 2027:
  [reminders](https://www.legislation.gov.uk/ukpga/2024/13/section/258),
  [how to cancel](https://www.legislation.gov.uk/ukpga/2024/13/section/260),
  [the email after a cancel](https://www.legislation.gov.uk/ukpga/2024/13/section/261)
  and [the 14 days](https://www.legislation.gov.uk/ukpga/2024/13/section/265).
- To keep a part of the money for days that a person used, we must first ask
  the person to agree that the plan starts at once:
  [regulation 19](https://www.legislation.gov.uk/uksi/2026/1275/made).
  `/plan/` does not ask this, so the draft gives all the money back.
- A small company can have to
  [pay a yearly fee](https://www.legislation.gov.uk/uksi/2018/480/regulation/2)
  to the Information Commissioner. Ask the lawyer if we must.

### The questions and answers of the landing page

The owner chose these nine on 25 December 2026. The questions use words
that people type into a search engine. We have no numbers for how many
people search for each one.

The answer to question 8 names two texts of `/plan/`: "Not sure yet?" and
"Try it free". In the code, each text is one constant that both pages use,
so a change on one page changes the other. The names of the AI tools in
question 4 come from the same list as everywhere else.

| # | Question | Answer |
| --- | --- | --- |
| 1 | How do I search council meeting minutes across the UK? | Ask your AI agent in plain words. Govbase has papers from hundreds of UK institutions in one place, and searches them by topic, not just exact words. |
| 2 | Is there an MCP server for UK public data? | Yes, Govbase. It gives your AI agent the agendas, reports and minutes that UK institutions publish. |
| 3 | What is an MCP server, in simple words? | It connects your AI tool to a source of facts. You add one address to your AI tool, once. You do not write any code. MCP stands for Model Context Protocol. |
| 4 | How do I connect ChatGPT, Claude or Copilot to council papers? | Copy the Govbase address into your AI tool, then sign in. There are steps for ChatGPT, Claude, Claude Code, Codex, Gemini, Grok and Microsoft Copilot. [See the steps](https://govbase.co.uk/docs/#ai-tools). |
| 5 | How do I get an alert when a topic I am interested in is discussed? | Tell your AI agent the topic once. It uses the Govbase alert tool to set up the alert. Govbase is updated daily, and tells you in your AI tool when a new paper mentions your topic. |
| 6 | How do I find council contracts before the tender? | Many contracts start in a meeting paper. Ask your agent who plans to buy what you sell. It finds the papers, with the values and dates they name. |
| 7 | How do I check an AI answer against the original paper? | Each paper keeps the link to the institution’s own copy, so your agent will always have the original source. Your agent writes the answer, and you can check it there. |
| 8 | How can I test Govbase? | [Sign in with Google or Microsoft](https://govbase.co.uk/join/). Then, on the page with the plans, select the “Try it free” link next to “Not sure yet?”. |
| 9 | How often are new council papers added? | Every day. |

### Before the pages are public

- Test each of the six example questions on the MCP server.
- Finish the MCP server, the accounts and the payment. The join flow
  promises all three.
- Open the address `https://mcp.govbase.co.uk`. Today the server in
  `apps/mcp` answers at the path `/mcp`, and its `wrangler.jsonc` gives it
  no address of its own. It must have this address and answer at `/`
  before a person can use it.
- Collect the papers of 2023, then count them in the live database. The
  pipeline can do this today: `tools/vps/runPeriod.sh` in `apps/pipeline`
  collects the meetings of past dates.
- The introductory offer ends on 1 July 2027. From that day, a new person pays
  £59 a month for yearly, and `/plan/` shows no offer.
- The price includes VAT.
- Finish the privacy page and the terms page: see "The privacy and terms
  pages". Fill the gaps, get a lawyer to check both, and build what they
  promise. The page of Stripe links to the terms.
- Test Govbase in each AI tool that the page names, from the United
  Kingdom. Microsoft Copilot adds an MCP server through Copilot Studio,
  its tool to build agents. The help page of Google says that the Gemini
  app takes one only from people in the United States.
- Read the brand rules of each company before we show its icon.
- Build the alert tool of the MCP server. `/` says that the agent uses it to
  set up an alert. Today the server has four tools to read papers and
  `request_tool`.
- Build the search by topic and the alerts. `/`, `/plan/` and `/account/`
  promise both.
- Test that an alert gets to each AI tool that the page names. `/` says
  "Sent straight to your AI tool".
- Open each "Original paper" link on `/`, and check that it still works.
- A number on the page, such as how many institutions or papers we hold,
  must come from the live database on the day we write it. `/` and
  `/plan/` say "hundreds of UK institutions", so count them first.

## What must change before we build it

`apps/site/AGENTS.md` has rules that go against the decisions above.
Change each one in the same piece of work as the page that needs it.

| Rule today | Why it matters here |
| --- | --- |
| There is no page at `/`, and none may be added | A landing page lives at `/` |
| The address of every page with content starts with `/articles/` | A landing page does not |
| The design is Starlight's, with no custom styling | We remove Starlight, so the site needs its own styles and its own 404 page |
| The header has one link, "Articles" | The new header serves both kinds of page, and a main button in it is a second link |
| Our only browser script sets the light or dark look | A header button that comes in late, and copy buttons, need a script |
| The site never writes to a bucket, and it holds no key | Accounts need a store for each person, a key to send email, a key for Stripe, one for Google and one for Microsoft |
| `session: false` in `astro.config.mjs` | A session remembers who is signed in from one page to the next. The account page and `/allow/` need it |

The README and the tests of the site name some of these rules too.
Change them in the same piece of work.

An email address is personal data, and so are the answers that we keep
with it. So the join page and the questions must link to a short privacy
page. That page says why we keep them, and how a person can close their
account.

## Later, not in the first version

- A picture, or the logo of the council, in an article. It is nice to
  have. The first design of the article page works with no picture, and
  it keeps a place for one.
- A list on the account page of the AI tools that a person allowed, with
  a button to stop each one.
- A logo belongs to its council. Check that we may use each one before
  we show it.

## When we start

- Work on the branch `dev`, which deploys to
  `https://dev.govbase.co.uk`. Only the owner can open it.
- Step 10.11 of `content-agent-vps-runbook.md` puts the new design on
  the live site.
