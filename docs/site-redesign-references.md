# References for the redesign of the site

Status: started on 25 December 2026. Nothing here is built. The owner
chose the reference. Each idea for Govbase is only an idea until the
owner says yes.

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
- **px:** pixel, the unit of size on a screen.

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

### Sizes and colours

| Part | Value |
| --- | --- |
| Main column | 1069 px wide |
| Narrow column, for the set up and the questions | 758 px wide |
| Space above and below the content of a block | 160 px each |
| Hero title | 80 px, line height 80 px, semi-bold |
| Heading of the last call | 60 px, line height 60 px |
| Heading of a block | 44 px, line height 48 px |
| Heading of a card | 24 px, line height 30 px |
| Text under the hero title | 20 px, line height 26 px, grey |
| Normal text | 16 px, line height 24 px |
| Button | 44 px high, fully round ends, 16 px semi-bold text |
| Header | 92 px high at the top, about 68 px after a scroll |
| Round corners | 32 px on the hero panel, 24 px on large cards, 16 px on small cards |
| Space between cards | 20 px |
| Question row | 64 px high, 12 px apart |
| Black, for text, main button and footer | `#141414` |
| Grey text | `#707070` |
| Grey panel | about `#F4F4F4` |
| Card border and second button | about `#F0F0F0` |
| Font | Saans. Check its licence and its price before any use |

### Small details to keep

- The header stays at the top during a scroll. It becomes less high and
  gets a thin line under it.
- The main button comes into the header only after the hero button has
  gone off the screen. So the visitor sees one main button at a time.
- The second button is light grey with an arrow. It never looks as
  important as the main one.
- An open question gets a darker grey than the closed ones.
- The white page ends in round corners on top of the black footer.

### Do not copy

- The large title is an `h2` in the code, and the small text under it
  is the `h1`. Ours must have the large title as the `h1`, the main
  heading that a search engine and a screen reader look for.
- The page is very long: about 12,000 px, or 19 screens on a small
  laptop. Ours can be half of that.
- Some cards are empty for about a second before their pictures come.
  Ours must show the content at once.
- It has a light look only. Our site follows the light or dark setting
  of the system.
- It uses 53 images and a video. Ours must stay fast.

## Ideas for the landing page of Govbase

These are ideas, not decisions.

| Block | Idea for Govbase | What it needs |
| --- | --- | --- |
| Hero | One title on what councils are about to decide, and one main button | The choice in question 1 below |
| Video | An AI agent that reads a council paper through our MCP server, or a still picture of an article | A recording or a picture |
| Problem | Council papers are long, and they are spread over many sites | Nothing |
| What is inside | 3 topics, each with a real paper or article | Approved articles, or papers we can show |
| Example questions | Questions that the tools of today can answer, such as "List the papers of the next meeting of my council" | A test of each question on the server |
| Customer quote | Leave it out until a real person gives us one | A real quote, and a yes from the person |
| When to use it | From the paper, to the text, to an answer with a link to the source | A diagram |
| Set up | One tile for each AI tool that can connect | A live MCP server |
| Questions and answers | What Govbase is, where the papers come from, what it costs | Answers from the owner |
| Last call | The same main button as the hero | Nothing |

A number on the page, such as how many councils or papers we hold, must
come from the live database on the day we write it.

## What must change before we build it

`apps/site/AGENTS.md` has rules that stop a page like this today. The
owner must change each one first.

| Rule today | Why it matters here |
| --- | --- |
| There is no page at `/`, and none may be added | A landing page lives at `/` |
| The address of every page with content starts with `/articles/` | A landing page does not |
| The design is Starlight's, with no custom styling | This layout needs its own styles. Starlight is the template of the site |
| The header has one link, "Articles" | A main button in the header is a second link |
| Our only browser script sets the light or dark look | A header button that comes in late, and copy buttons, need a script |

The README and the tests of the site name some of these rules too.
Change them in the same piece of work.

The MCP server is not live yet. `docs/mcp-server-spec.md` has the work
that is left. So a button to connect to it has nowhere to go today.

## Questions for the owner

1. What does the landing page sell: the articles, the MCP server, or
   both?
2. What is the one main button? While the server is not live, it could
   open the articles or take an email address for a waiting list.
3. Do we keep the light and dark looks, or have a light look only?
4. Do the article pages get the new look too, or only the landing page?
5. Do we keep the orange of the icon, `#FF412C`, as the one colour on a
   black and white page?

## When we start

- Work on the branch `dev`, which deploys to
  `https://dev.govbase.co.uk`. Only the owner can open it.
- Step 10.11 of `content-agent-vps-runbook.md` puts the new design on
  the live site.
