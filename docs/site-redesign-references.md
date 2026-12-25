# References for the redesign of the site

Status: started on 25 December 2026. Nothing here is built. The owner
chose reference 1 and made the decisions below. The part "The design"
is a proposal until the owner says yes.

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
| The join flow | A person commits before they meet the paywall. In this order: "Get started", the sign in, the three questions, the paywall, then the account page. Before the last question is answered, no page says a price, "free" or "2023" |
| Try it free | The MCP server with papers from 2023 only. It has a page of its own, `/free/`. A link under the paywall opens it. It is an order of £0 on Stripe |
| The price | Three ways to pay. Yearly is £49 a month, quarterly is £59 a month, and monthly is £79 a month |
| The papers of 2023 | We collect them before the release. The pipeline does not change |
| The account page | It is small. A person can change their personal details and cancel their plan. Most use of Govbase is through the MCP server, not on the site |
| Sign in for a person | Only with an account of Google or Microsoft. We have no password, and we send no code |
| Sign in for the MCP server | OAuth. It checks who the user is when their AI tool connects |
| Where the design comes from | Mobbin. We search it through its MCP server and define our design from what we find |
| The landing page | It must match the MCP page of Mobbin, reference 1, pixel for pixel: the same blocks in the same order, the same sizes, spacing and movement. The words, the logo, the pictures and the colours are our own. The reference is the set of pictures that the Mobbin MCP server gives, not the live page |
| The colours of the landing page | Every block has colour, as the last call does. The model for this is Mural, reference 2 |
| The hero | The 12 coloured icons of the last call are around the title of the hero |
| The AI tools in the set up | Real icons, in alphabetical order by the name on the card: ChatGPT, Claude, Claude Code, Codex, Gemini, Grok, Microsoft Copilot. "See all" is always last. Each card links to the part for that tool on the docs page |
| The article pages | They get a design of their own. We find one on Mobbin that is made for reading. It can differ from the landing page |
| The header | One header for the whole site. It must fit the landing page and the article pages |
| The footer | One footer for the whole site. It must fit the landing page and the article pages |
| The three questions | A new person answers three short questions, so that we learn who our customers are: their role, what they will use Govbase for, and which feature would help them most. No question can be skipped. The questions are a step of joining, not a popup. The model is the setup of HeadshotPro, which its founder Danny Postma described on 2 November |
| The docs | The header has a link to the docs, and no link named "MCP". The docs are one page, with a part for each AI tool |
| The number of pages | As few as we can. There are 12: `/`, `/docs/`, `/articles/`, the page of an article, `/join/`, `/welcome/`, `/plan/`, `/free/`, `/account/`, `/allow/`, `/privacy/` and `/terms/` |
| The addresses | Short and clean: `/`, `/docs/`, `/articles/` and `/articles/<title>/`. The join flow has `/join/`, `/welcome/`, `/plan/`, `/free/` and `/account/`. `/join/` is also the page to sign in. An AI tool opens `/allow/`. A part of a page is `/#questions`. No address or link has `index` or `.html` in it |
| The template | We remove Starlight. The site gets its own layout and its own styles |
| The colours, the fonts, and the light or dark look | They come from the design that we define with Mobbin. Nothing of the design of the site today stays |

## The pages and their state

This is the list of pages to do. Only the owner can mark a page as done.
"Done" means that the owner agreed to the design. No page is built in
`apps/site` yet.

A page that is done is locked. Do not change its words, its layout or its
look without a clear yes from the owner. This also covers a change to a
shared style that would change the page.

| Page | State |
| --- | --- |
| `/join/` | **Done and locked**, 25 December 2026 |
| `/welcome/` | **Done and locked**, 25 December 2026 |
| `/plan/` | **Done and locked**, 25 December 2026 |
| `/free/` | **Done and locked**, 25 December 2026 |
| `/` | To do: designed, not agreed |
| `/docs/` | To do: designed, not agreed. The parts for the AI tools are not checked in a browser |
| `/articles/` | To do: designed, not agreed |
| `/articles/<title>/` | To do: designed, not agreed |
| `/account/` | To do: designed, not agreed |
| `/allow/` | To do: designed, not agreed |
| `/privacy/` | To do: not written |
| `/terms/` | To do: not written |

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
| Join and sign in | [Mobbin](https://mobbin.com/screens/31818ee3-4885-4b23-bbb2-46bb0b5b0d8d) and [Gumloop](https://mobbin.com/screens/ffb9ac48-4dce-4c7d-bdcd-389048d6e01a) | Mobbin: the sign in on the left, a wall of bright pictures on the right. Gumloop: only two buttons, Google and Microsoft, one below the other |
| The three questions | `/join/` and [Laravel Cloud](https://mobbin.com/flows/50d44602-9183-47a6-8e5f-91782acd2840) | The style of `/join/`: the question on the left, the wall of bright pictures on the right. Laravel Cloud: "Question 1 of 3" and a line in three parts |
| The paywall after the questions, with a quiet way to start for free | [Meetup](https://mobbin.com/screens/6e446594-86b4-4563-a18b-a632709a6630) | The last step of the set up asks the person to pay. "Not sure yet?" gives free access |
| Free or full plan | [Typefully](https://mobbin.com/screens/22e40704-d8d3-43dd-8eb8-5392170d3fbb) | One card for each plan, with a large price, a short list and a button |
| Yearly, quarterly or monthly | [Riverside](https://mobbin.com/screens/725a3c3e-5c4f-455c-8d4c-8d4f2abb4b4b) | Cards to pick from, with the yearly one picked first |
| The "Best value" label | [Luma](https://mobbin.com/screens/c66560d4-2f87-4f23-a02b-6f31c2aec417) | A small label on the top edge of one card |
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
| 1 | Header | Logo with the name "Govbase" beside it, "Docs", "Articles" and "Questions". On the right, "Sign in", and the main button after the hero has gone. A phone has "Sign in" in the footer |
| 2 | Hero | "Let your AI agent read what councils are deciding.", two lines of text, "Get started" and "See how it works", and a note that names some AI tools. The 12 coloured icons are around the text. A phone shows four of them, above the title |
| 3 | Product in use | A dark window: a question on the playgrounds of Droitwich, the answer, and the real paper with its words in yellow |
| 4 | Problem | Four short lines, then a window where cards from three real library papers move past |
| 5 | What is inside | Find the council, find the meeting, read the paper. Under them, a small picture of a PDF with the title "Straight from the council" |
| 6 | Example questions | Six cards. The arrow on a card shows how the agent finds the answer |
| 7 | Quote | A real sentence from a paper of Thurrock Council, with its paragraph number |
| 8 | When to use it | Agendas, reports and minutes go in, one answer comes out. Then two smaller cards |
| 9 | Set up | Join, then add the address to the AI tool. Seven tools with their icons, then "See all", which opens the question on AI tools |
| 10 | Questions and answers | Seven rows |
| 11 | Last call | Two buttons, with 12 small pictures of things that councils decide on |
| 12 | Footer | Three lists of links, and "Govbase" in very large letters |

Two parts differ from reference 1:

- **The quote** is from a council paper, not from a customer. Change it
  when a real customer gives us their words and says yes.
- **The social icons** are not in the header. We have no such pages.

The moving cards stop when the pointer is on them, and a small button
stops them too. A person who has turned off movement on their computer
sees no movement.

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
| 2 | `/welcome/` | Answers the three questions |
| 3 | `/plan/` | Meets the paywall, and picks how to pay for the full plan: yearly, quarterly or monthly |
| 4 | The page of Stripe, or `/free/` and then the page of Stripe | Pays for the full plan, or presses "Start for free" and confirms an order of £0 |
| 5 | `/account/` | Copies the address of the MCP server into their AI tool |

- The rule covers the landing page, the docs, the articles, the header and
  the footer too. The set up says "choose a plan", with no price, so that
  no page lets a person think that everything is free.
- The title of the paywall uses the answer to question 2, such as "Follow
  local issues with Govbase".
- The paywall has the same style as `/join/` and `/welcome/`: the words and the
  prices are on the left, and the wall of bright pictures is on the right.
  The colour behind the wall is yellow.
- On the left, the order is: the title, what the person gets, then the prices.
  A clear gap and the title "Get every paper" keep the prices apart from what
  the person gets.
- The three ways to pay are one below the other, so that they are easy to
  compare. They have round ends, like the answers on `/welcome/`. Below them
  are the line about the payment and the button.
- The list of benefits will grow. The owner plans more benefits, such as
  MCP events: a message to the AI tool when something new comes in. Add a
  benefit to the list only when it works.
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
  three questions, but has no order, goes to `/plan/`. Each other person
  goes to `/welcome/`.
- The pages of the flow have the logo, but no menu and no footer. They
  are not for search engines.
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
  this account to connect your AI agents with Govbase." It says nothing
  about how the sign in works, such as OAuth.
- Under the buttons is one line: "New accounts are subject to our terms &
  conditions and privacy policy." It links to `/terms/` and `/privacy/`.
- We ask for three things only: the name, the email address, and the fixed
  ID of the account.
- Know a person by the fixed ID, never by the email address. An email
  address can change, and another person can get it later. Both companies
  say this.
- A person who joined with Google and comes back with Microsoft gets a
  second account. So the page keeps in the browser which button the person
  used last, and says it under that button.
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
| Price | £0 | Yearly: £49 a month, as one payment of £588. Quarterly: £59 a month, as one payment of £177 every three months. Monthly: £79 a month |
| Papers | From meetings in 2023 | Every paper on Govbase, and new ones when councils publish them |
| Tools | All | All |
| Card | Not needed | Needed |
| End | No end date | It goes on each year, each three months or each month, until the person cancels |

- The date of the meeting decides the year. A meeting with no date is not
  free.
- The MCP server holds this rule, in every tool that gives a meeting or a
  paper. The address of the server is the same for both plans.
- When a free account asks for another year, the server does not say
  "nothing found". It says that the full plan has it, and gives the
  address of `/plan/`.
- A free account needs a limit on the number of calls in a day, or one
  person can cost us a lot. The limits are in section 6 of
  `mcp-server-spec.md`.
- The questions on the landing page are about today, so the free plan
  cannot answer them. The account page of a free person shows a question
  about 2023.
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
- Test that the page of Stripe asks for no card. Check if Stripe takes a fee
  for an order of £0, because its pages for developers do not say.

### The payment

- The person pays on Stripe's own page, at an address of Stripe. "Go to
  payment" opens it. We build no payment page, and a card number never
  comes to our server.
- We set the logo, the colours, the font and the name on that page.
- Our own text on that page says, above the button: the price, how often
  the person pays, that the plan goes on until they cancel, how to cancel,
  and that they can change their mind for 14 days. Stripe calls this setting
  [`custom_text`](https://docs.stripe.com/payments/checkout/custom-components?ui=full-page).
- The last button must say that it takes money. Set `submit_type` to `pay`,
  because the normal word for a plan is "Subscribe". Read the word on the
  button in a test before we take the first payment.
- After the payment, Stripe sends the person to `/account/`. Its back
  button sends them to `/plan/`.
- The person can pay by card. Test Apple Pay and Google Pay, because the
  pages of Stripe do not say if they are on for a plan.
- One line under the three ways to pay says what the person pays. It
  changes when they pick another way: "£588 billed annually", "£177
  billed quarterly" or "Billed monthly".
- Yearly says "Save £30 a month (38%)", quarterly says "Save £20 a month
  (25%)", and monthly says "Cancel anytime". Both savings are against the
  £79 of monthly.
- Yearly has a "Best value" label, because it has the lowest price for a
  month.
- When a price changes, change both savings and both percentages too.
- The price of a person does not change while their plan goes on.

New rules for people who pay for a subscription as a consumer start on
1 January 2027:
[SI 2026/1275](https://www.legislation.gov.uk/uksi/2026/1275/contents),
with a [summary by TLT](https://www.tlt.com/insights-and-events/insight/dmcc-act-subscription-contracts-regime-brought-forward-by-the-pm-what-do-businesses-need-to-know).
They ask for the points above, and for reminders, a right to change
your mind for 14 days, and an easy way to cancel online. We read the
summaries of law firms, not the full rules. Ask a lawyer before we take
the first payment.

### The account page

One page, with three parts:

1. The address of the MCP server, with a copy button.
2. Personal details: the name and the email address. Both come from Google
   or Microsoft. A person can change the name here. The email address is
   the one of that account, so it does not change here.
3. The plan: what it is, the next date, the way to pay, and the cancel
   button.

- A cancel takes two clicks: "Cancel plan", then "Yes, cancel". We do
  not ask why, and we make no offer first.
- After a cancel the person has the full plan until the end of the time
  that they paid for. Then they have the free papers again. The page shows
  that date, and a button to keep the plan. We send an email that says the same.
- When a person is signed in, the header shows "Account" in place of
  "Sign in" and the main button.
- On the account page, the header has only the logo, "Docs" and "Sign out".
  The header and the footer of this page have no links to the articles or
  the questions, because this person has already joined.

### The sign in of an AI tool

1. The person adds the address of the MCP server to their AI tool.
2. The AI tool opens `/allow/` in the browser. A person who is not signed
   in goes to `/join/` first, then comes back. A person with no account
   goes through the rest of the join flow too, then comes back.
3. The page says which tool asks, for which account, what the tool can
   do, what it cannot do, and which website it goes back to.
4. The person presses "Allow". The AI tool can now use the MCP server.

- The tool can read papers, and send us a request for a new tool.
- The tool cannot see or change the details, the plan or the payment.

### The three questions

The page is `/welcome/`. Each new person comes to it from `/join/`. No page
before it says that there are questions.

| # | Question | What it tells us |
| --- | --- | --- |
| 1 | What is your role? | Who they are |
| 2 | What will you use Govbase for? | The problem they have |
| 3 | What feature would help you most? | What to build first |

- The page has the same style as `/join/`. The answers look like the sign in
  buttons: white, with round ends and a small picture.
- One question on the screen at a time. The colour behind the wall of
  pictures changes with each question.
- The person picks one answer. "Something else" opens a box, and they must
  write their own words in it. They can go back, but they cannot skip a
  question.
- The logo on this page is not a link, so that a person cannot click it to
  leave the questions.
- Question 3 says that some of the choices do not exist yet.
- Save each answer when the person presses "Next", so that a half
  finished set still counts.
- After the last question comes the paywall, `/plan/`.

### The rest of the customer plan

The questions are step 1 of six. The other steps are not on a page, and
each needs a part that we do not have yet.

| Step | What it does | What it needs first |
| --- | --- | --- |
| 1. Ask | The three questions | The place that keeps the accounts |
| 2. Read each first email | An agent marks why the person wrote to us | An address that people can write to |
| 3. Track what people do | Each click and each sign up is saved as an event in PostHog, a tool that counts what people do on a site | A PostHog account, a line in the privacy page, and a way for a visitor to say yes or no |
| 4. Check words against money | Each answer is matched to what the person does and pays | Step 3, and a price |
| 5. Write down who the customer is | One document that puts customers in groups by their problem. Each group gets its own message on the landing page | Enough answers |
| 6. Keep it fresh | New answers change the document | Step 5 |

### The docs page

- One page at `/docs/`, with a small menu on the left and one column of
  text. The layout comes from
  [Mailchimp](https://mobbin.com/sites/sections/65dc6280-a00f-478b-964e-acc02427b44a).
- It says what each tool of the MCP server needs and gives back. The
  facts come from the code in `apps/mcp/src/tools`. When a tool changes,
  change this page too.
- It has a part for each AI tool, in alphabetical order, with the steps to
  add Govbase. Each part has an address of its own, such as
  `/docs/#claude-code`. The cards on the landing page and on the account
  page link to it.
- The steps come from the help pages of each company, read on 25 December
  2026. Read them again before the page is public.

### Before the pages are public

- Test each of the six example questions on the MCP server.
- Finish the MCP server, the accounts and the payment. The join flow
  promises all three.
- Collect the papers of 2023, then count them in the live database. The
  pipeline can do this today: `tools/vps/runPeriod.sh` in `apps/pipeline`
  collects the meetings of past dates.
- Decide if the price includes VAT.
- Write the privacy page. It must say that we keep the answers to the
  three questions with the email address, and why. It must say how a
  person can close their account.
- Write the terms page. The page of Stripe links to it.
- Test Govbase in each AI tool that the page names, from the United
  Kingdom. Microsoft Copilot adds an MCP server through Copilot Studio,
  its tool to build agents. The help page of Google says that the Gemini
  app takes one only from people in the United States.
- Read the brand rules of each company before we show its icon.
- A number on the page, such as how many councils or papers we hold,
  must come from the live database on the day we write it.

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
