# Long-tail search for the content agent

Status: agreed and written on 24 December 2026. Not live yet. Part 7 is
not built. Part 10 of `content-agent-vps-runbook.md` has the steps to
turn it on.

## Goal

**Words used in this section**

- **SEO:** work that helps a page to show high in a search.
- **Long-tail phrase:** a long, exact search that few people make, such
  as "Clere School closure date".
- **SEO competitor:** a site that shows for the searches we want.
- **Copilot:** the AI helper of Microsoft. It finds its sources with
  Bing, the search engine of Microsoft.

Scope:

- A person asks Copilot or Bing about an exact council matter. They find
  a Govbase article that helps them more than the page of a competitor.
- Not in scope: more articles in a day, short phrases such as "council
  tax", adverts, and links from other sites.

## The rules we follow

**Words used in this section**

- **Page description:** the short text under a link in a search.

Google wrote these rules. They are good rules for Bing too:

- AI text is allowed. Many AI pages that add no value are spam [1] [2].
- AI pages made mainly to rank are spam too [3].
- A person must check the facts before we publish, also in the title and
  the page description [1].
- Never invent an author [3].
- Do not make one page for each form of a search [4].
- The exact phrase is not needed. Search engines understand other words
  for the same thing [4].
- Correct a page when its facts change [4].

One difference: Google advises a site to tell readers how a text was
made [1]. You chose only a link to the source.

## The idea

- News value picks the papers, as before. Search never picks one.
- People search with the names of the council, the place and the matter.
  The paper has these names, so we use them.
- We give more than a summary of one paper, because we hold the papers of
  many councils.

## The work

**Words used in this section**

- **Sitemap:** a file that lists our pages for a search engine.
- **Bing Webmaster Tools:** a free tool that shows how our pages do in
  Bing.
- **Record:** the database file of the agent.

| Part | What it does | State |
| --- | --- | --- |
| 1. Publish | A page for each approved article: a fixed address, a page description, dates, a link to the paper, and a sitemap | Written |
| 2. Write for search | The names in the headline, the main answer first, then the reader's next questions, such as "who pays?" | Written |
| 3. One page for each matter | A new article of the same council on the same matter is an update of the older one, and takes its page | Written |
| 4. Our own data | Code counts the other councils with a paper on the same matter. The article gives the count as "at least" | Written |
| 5. Links | Code links our pages on the same council or matter | Written |
| 6. Measure and improve | Once a week: views, clicks and place in Bing. The agent proposes at most one change, for a page at place 4 to 20 | Written |
| 7. Compare | The council matters that competitors show for and we do not | Waits for you |

- **Limit of part 4:** the count starts from the day that this goes live,
  and covers 30 days of meetings. So the counts are small at first.
- **Limit of part 6:** Bing gives no Copilot numbers to a program. You
  read them on the page **AI Performance** of Bing Webmaster Tools.
- You approve each new article and each change in Linear.
- An approved article does not change by itself when the minutes of its
  meeting come. A later paper on the same matter can update it.

## What stays the same

- The pass mark of 55, at most 3 articles a day, and one for each council.
- You choose what we publish: none, one, two or three. Only an article
  that you approve goes on the site.
- Each fact comes from a council paper or a count of our papers.
- The test of Google against OpenAI.

## Risks

| Risk | Guard |
| --- | --- |
| A search engine sees our pages as summaries with little value | Part 4, and your check of each page |
| Bing leaves out rare searches | We measure each page, not each phrase |
| Two papers look like the same matter, but are not | Jev must give 80 or more. With no answer, the agent does not guess |
| You have more to proofread | No day needs an article, and Bing brings at most one change a week |

## Your decisions

Made on 24 December 2026:

- One question to Jev decides if two papers are on the same matter. The
  pass mark is 80.
- The public articles live in a new bucket, `govbase-articles`.
- A page shows only a link to the source.
- Our readers use Copilot, so we measure in Bing.

Still open:

1. **Who are our SEO competitors?** I need 3 to 5 site names for part 7.
2. **May I use your Ahrefs account for part 7?** It can use up credits.

## Done when

- An approved article is public with no work by hand.
- After three months, a table shows the views and clicks of each page.

## Sources

Read on 24 December 2026.

1. [Using generative AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)
2. [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies)
3. [Helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
4. [AI features in Search](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
