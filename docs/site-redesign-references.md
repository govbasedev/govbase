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
| `/` | **Done and locked**, 26 December 2026: the design. Not built yet |
| `/docs/` | **Done and locked**, 26 December 2026: the design. Not built yet. The steps for the AI tools are not tested in the tools themselves |
| `/articles/` | **Done and locked**, 26 December 2026: the design. Not built yet |
| `/articles/<title>/` | **Done and locked**, 26 December 2026: the design. Not built yet |
| `/allow/` | **Done and locked**, 26 December 2026: the design, in all three forms. Not built yet |
| `/privacy/` | **Design locked**, 26 December 2026. The words are still a draft: the owner must fill the gaps, and a lawyer must check it. Not built yet |
| `/terms/` | **Design locked**, 26 December 2026. The words are still a draft: the owner must fill the gaps, and a lawyer must check it. Not built yet |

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
  second account. So the page keeps in the browser which button the person
  used last. That button has a small yellow label on its edge, "Last used". The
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
- The MCP server holds this rule, in every tool that gives a meeting or a
  paper. The address of the server is the same for both plans.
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
| A known tool on the computer of the person | The return address is `localhost` or `127.0.0.1`, and the name is in our list | The same, with the name and the icon of that tool | "After this, you go back to Claude Code on your computer (localhost). We cannot check that it is really Claude Code, so press “Allow Claude Code” only if you started this yourself." |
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

Nobody has tested what each tool sends. Test all seven when the sign in of
the MCP server is built, before we write the list of addresses in the code.

In the design, each tool has a page of its own, such as `/allow/chatgpt/`
and `/allow/unknown/`, only so that the owner can look at them.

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
- Decide when the introductory offer ends. After that day, a new person pays
  £59 a month for yearly, and `/plan/` shows no offer.
- Decide if the price includes VAT.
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

`docs/mcp-server-spec.md` must change too. Its section 6 has API keys and
callers without a name. With OAuth, each caller is an account. The spec
must say how the server follows the
[authorization part of the MCP standard](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/authorization),
how it learns which plan an account has, and how each tool keeps a free
account to 2023.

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
