# The own-site crawl

Built on 15 November 2026 in `apps/pipeline` and `apps/parser-sdk`, and fixed the same day after a staff review. Not committed yet.

**Words used in this section**

- **Own site**: a council that runs its own meetings pages. Its entry in `config/sources.yaml` has `meetings.system: own-site`.
- **Crawl**: reading a site page by page, by following the links on each page.
- **Window**: the days that the list step covers, from `range.windowInDays` days ago up to today.

This document tells how the list step reads an own site. It names each rule of the crawl, the site shape that the rule serves, and the test that keeps the rule in place. Read it before you change the crawl. A change that breaks a rule can lose meetings, or make the crawl read pages without end.

The crawl has no page limit. Until 15 November 2026, `range.maxIndexPagesPerSource` stopped each crawl after 80 pages. `config/sources.yaml` has 29 own-site entries. In the logs of the 13 November list run, the limit stopped 18 of the 27 own-site crawls, so it lost meetings and told no one. The rules below replace the limit.

## 1. What the crawl reads

**Words used in this section**

- **Start page**: a page that the crawl always reads first: `meetings.base_url`, then each page in `meetings.start_pages`.
- **Queue**: the links that wait to be read. It is an Effect `RedBlackTree`, a tree that stays sorted, so the link closest to today is always first.
- **Dated link**: a link that the parser SDK gives an earliest and a latest day.
- **Sitemap**: an XML page that lists a site's pages, each with `<lastmod>`, the date the page last changed.

- The crawl reads every start page first, in order.
- Then it takes the first link from the queue, reads that page, and puts the page's links in the queue. It stops when the queue is empty.
- It follows only links on the same host, under the path of a start page or matching a pattern in `meetings.pages`. It never follows a link that matches `meetings.skip`.
- It reads each page once. A page that fails is recorded once, and the crawl does not ask for it again.
- The parser SDK gives each link two days, `earliestDate` and `latestDate`: the first and the last day that the link names.
  - A day gives itself for both: `12 November 2026` gives `2026-11-12` twice.
  - A month gives its first and its last day: `November 2026` gives `2026-11-01` and `2026-11-30`.
  - A span gives both ends: `May 2025 – April 2026` gives `2025-05-01` and `2026-04-30`.
  - A day found by `meetings.link_date` in the address gives that day for both.
  - A sitemap link takes its days from its address, such as `/meeting/planning-committee-7-october-2026`, because its `<lastmod>` is a change date, not a meeting date.
- A link gets no days when its dates are not sure bounds of the page behind it:
  - A bare year, such as `2025`.
  - A span whose start has no year, such as `September - December 2026` or `1 - 30 November 2026`.
  - An open span, with `since`, `onwards`, `until`, `till`, `before`, `after` or `to date`.
  - A date of something else, with `next`, `upcoming` or `forthcoming`, such as `Planning Committee. Next meeting: 20 November 2026`.
- A link with no days goes into the queue at the place of the oldest dated link on its page. On a start page it counts as today. On a page with no dated link it takes the page date. A link with neither goes last.

## 2. The rules

**Words used in this section**

- **Useful page**: a page that shows a new dated link inside the window, or a new meeting with documents inside the window. New means that no earlier page showed it. A meeting with no date counts as inside the window.
- **Warmer page**: a page whose new dated links are closer to the window than those of the page that led to it. A start page has no dated links of its own to compare, so its children are never warmer.
- **Menu page**: a page with no dated link, whatever its own date, such as a committee page that links "Members" and "Meetings" and shows "Last updated 3 June 2024".
- **Address pattern**: a page address with each run of digits changed to `#`. So `/list?page=2` and `/list?page=3` have the same pattern.
- **Chain of menus**: the menu pages, one after the other, that led to a page.
- **Lead page**: a start page, a useful page, a warmer page, or a menu page that a lead page led to and whose address pattern is new in its chain of menus. A lead page passes all its links on.
- **Visit**: what the page that led to a link tells about it: whether that page was a lead page, its distance from the window, and its chain of menus.
- **Shape test**: a test in `apps/pipeline/test/domain/readOwnSiteListing/readOwnSiteListing.test.ts` that builds one site shape. It checks the pages the crawl asks for and the meetings it lists.

| Rule | What it does | Why | Shape test |
| --- | --- | --- | --- |
| 1. Leave a link unread only when all its days are outside the window | A link is unread when its `latestDate` is before the window or its `earliestDate` is after today. A link with no days is never left unread because of a date. | A span link such as `May 2025 – April 2026` holds meetings up to April 2026. A committee card that names the next meeting leads to past meetings too. A sitemap page changed long ago can still hold a meeting in the window. | "a link to a span of time is followed when any part of the span is inside the window", "a link whose text names a coming meeting or a span with no start year is followed", "a sitemap link is left out by the meeting date in its address, never by its change date" |
| 2. A page's own date never stops its links | A page date, such as "Last updated 3 June 2024", only sets the queue order. A page with no dated link is a menu page, even when its own date and a file of its own make it a dated meeting. | A stray date says nothing about where the links lead. Many committee pages link a "Terms of reference" file under a general files path. | "an old date written on a page does not stop the crawl from following the page's undated links", "a menu page with a stray old date and a file of its own still leads to its meetings", "links to bare years are followed, since a year names no day" |
| 3. A lead page passes all its links on | Start, useful, warmer and new menu pages lead. | These pages show that the crawl is on a path to the window. | All shape tests |
| 4. One hop more, then stop | A page one hop past a lead page passes its links on once. Its links do not pass theirs on, unless they lead. | A chain of pages that show nothing new, such as an endless "Next" link beside a sidebar of recent meetings, ends one page later. | "an endless next link beside a sidebar of recent meetings ends one page after the list stops giving new meetings" |
| 5. List order | A page one hop past a lead page does not pass its links on when its dated links all run newest first and end before the window, or all run oldest first and end after today. It still passes them on when its dated links are all after today, or when one of them is inside the window, even one seen before. | The rest of a sorted list that misses the window lies outside it, so reading it is waste. Past meetings can be one link from a page of coming meetings, or from this month's page. This rule saves the most pages on short windows. | "a list sorted newest first is not followed past a page that ends before the window", "a page of only coming meetings still leads to the past meetings it links", "a sorted page that shows a day inside the window passes its links on, even when it ends after today" |
| 6. Warmer pages lead | A page whose new dated links are closer to the window than its parent's is a lead page. | A list sorted oldest first starts years before the window. Each next page comes closer until the list reaches it. | "a list sorted oldest first is followed page by page while each page comes closer to the window" |
| 7. Menu pages lead while their pattern is new | A menu page that a lead page led to leads when its address pattern is not yet in its chain of menus. When the pattern repeats, the page gets one hop, as in rule 4. | Committees often sit two or three menus below the start page. An endless chain of undated "Next" pages repeats one pattern, so it ends. | "menu pages with no dates are followed through as many levels as have new address patterns", "an own site follows undated pages while each has a new address pattern, then one page more, so an endless chain of undated pages ends" |
| 8. The strongest visit wins | A link seen again takes the stronger visit and the closer place in the queue. A visit is stronger when it lets the page lead (a lead page led to it, and its chain of menus does not hold the page's pattern), then when it comes from a lead page, then when its distance from the window is larger, then when its chain is shorter. A page already read passes its links on again when a stronger visit makes it lead, at most once as one hop and once as a lead page, with no second request. | Without this rule, the order in which pages are read decides what is found. | "a waiting link seen again from a useful page takes that page's stronger visit and closer rank", "a waiting link seen again closer to today moves up the queue and keeps its visit", "a waiting link seen again from a useful page takes the stronger visit and keeps its closer rank", "a waiting link seen again from a page that lets it lead takes that visit, whatever the order the pages came in", "a page already read from a weak link passes its links on when a useful page links it later", "a page that already passed its links on for one hop passes them on again when a useful page lets it lead" |
| 9. Count what the crawl did | The log line of each council counts the pages of each kind, the pages that failed, and the dated links left unread on pages whose links were followed. `govbase_pipeline_own_site_pages`, by `page_kind` (`start`, `useful`, `warmer`, `menu`, `other`, `failed`), and `govbase_pipeline_own_site_unread_links` send the same counts to Grafana. The list board shows them in the panel "Own-site pages by kind". | With no page limit, the counts show the load of each run. | "the crawl counts its pages by kind, its failed pages and its unread links for Grafana" |

These tests also pin the window and the requests:

- "an own-site meeting exactly as old as the window is listed, and one a day older is not".
- "a page that failed is not asked for again when a later page links it".
- "a page that only a link dated outside the window leads to is not read". This pins a known limit, see section 5.
- "a meeting on the oldest day of the window is left out when the run starts after midnight". This pins a known limit, see section 5.
- "a committee card that shows only its next meeting's date, with no word that says so, is left unread". This pins a known limit, see section 5.
- "a page that already led passes its links on no second time when a stronger page links it later".

An example log line: `rossendale-borough-council: 1 meeting(s) with documents, from 5 page(s) of its own site (1 start, 2 useful, 1 warmer, 0 menu, 1 other), 0 page(s) failed, 5 link(s) dated outside the window left unread`. An `other` page is a page that is not a lead page.

## 3. Why the crawl always ends

**Words used in this section**

- **Runaway**: a crawl that never ends, because the site makes new pages without end, such as a calendar with a "Next month" link that never stops.

- The crawl reads each address once, so it ends on any site with a limited number of addresses.
- A lead page must show something new: a new meeting, a new dated link inside the window, new dates closer to the window, or a new address pattern in its chain of menus.
- A page that is not a lead page passes its links on for one hop only. So a chain of pages that show nothing new ends one page later.
- A warmer page must come closer to the window by at least one day. So a chain of warmer pages is at most as long as the days from its first page to the window.
- A chain of menus ends when an address pattern repeats. A site that puts page numbers in its addresses repeats patterns fast, so an endless "Next" chain ends. A site whose addresses are words, such as `/committees/planning`, gives almost every page its own pattern, so the menu rule reads every undated page that a lead page links under the start path. That is where most pages go: the model's two-level menu shape read 1,773 pages for 40 meetings.
- A page passes its links on at most twice: once for one hop and once as a lead page.
- A dated link outside the window is never read, so a calendar with dated month links ends at the window and at today.
- Not covered: a site that makes new dated links inside the window without end, such as a calendar that puts a new session number in every address. The model and the tests found none. `govbase_pipeline_own_site_pages` would show it as a jump in the pages read.

## 4. What the model showed

**Words used in this section**

- **Model**: a program that ran the crawl rules on made-up sites, on the Mac, with no request to any council.
- **Site shape**: one way that a council arranges its meetings pages, such as a list sorted newest first.

Method:

- The meeting dates are real: every current event of the 26 own-site councils that had saved meetings in the list snapshot of 13 November 2026, grouped by committee.
- Each committee's dates were filled back ten years at its usual gap between meetings. Today was 13 November 2026.
- Each site shape was built around those dates. The shapes come from the review of the first window-only crawl, not from the real sites. So the real page counts depend on the real mix of shapes.
- Each shape ran with windows of 1, 7, 30, 180 and 365 days.
- **Today** is the crawl before this change, with its 80-page limit. **First build** is the window-only crawl built earlier on 15 November 2026. **Final** is the rules in this document.
- The model does not hold link texts, sitemaps or page files, so the SDK's day rules and rule 2's file case are pinned only by the tests.
- Each cell shows meetings found, then pages read, for all 26 councils.

The owner said on 15 November 2026 that short windows will run most often, weekly or even daily. So read the 1-, 7- and 30-day rows first.

Base shape: committee lists sorted newest first, with an undated "Next" link, and a month calendar.

| Window | Meetings in window | Today | First build | Final |
| --- | --- | --- | --- | --- |
| 1 day | 9 | all / 2,080 | all / 571 | all / 404 |
| 7 days | 40 | all / 2,080 | all / 571 | all / 463 |
| 30 days | 195 | all / 2,080 | all / 908 | all / 749 |
| 180 days | 1,788 | 1,095 / 2,080 | all / 2,869 | all / 2,672 |
| 365 days | 3,998 | 1,341 / 2,080 | all / 5,193 | all / 5,053 |

Hard shapes, 7-day window, 40 meetings in the window:

| Site shape | Today | First build | Final |
| --- | --- | --- | --- |
| Endless "Next" with a sidebar of recent meetings | all / 2,080 | never ends (23 of 26 councils) | all / 677 |
| Endless "Next" with no dates | all / 2,080 | all / 545 | all / 437 |
| Year spans ("May 2025 – April 2026") | 31 / 2,080 | 0 / 360 | all / 733 |
| Stray "last updated" date | 12 / 2,080 | 0 / 360 | all / 1,439 |
| Coming meetings first | 39 / 2,080 | 0 / 360 | all / 875 |
| Oldest meetings first | 0 / 2,080 | 0 / 360 | all / 2,405 |
| Bare year links ("2025") | all / 2,080 | all / 397 | all / 352 |
| Two levels of menus with no dates | 10 / 2,080 | 0 / 1,028 | all / 1,773 |

- The final rules found every meeting in all ten shapes and all five windows, and no crawl ran away.
- The most pages for one council on a 7-day window was 263, for the oldest-first shape. In the common shapes it was 40 to 90.
- A first draft of these rules also stopped the crawl after one page that was not useful for each useful page. On short windows it found 1 of 9, 3 of 40 and 104 of 195 meetings in the base shape, and none in most hard shapes. That stop was dropped.
- The list-order fix of the review (rule 5, a page with a day inside the window goes on) changed only the sidebar shape: 511 pages became 677 on a 7-day window, because the sidebar's dates are inside the window.

## 5. Known limits

**Words used in this section**

- **UTC**: the time zone with no summer time, which the pipeline uses for days.

- A page that only a link dated outside the window leads to is not read. For example, when the page of a meeting on 1 January is the only page that links a meeting on 2 January, and the window starts on 2 January, the meeting on 2 January is lost. A test pins this.
- A link whose text names one date of something else, with none of the marker words of section 1, is left out by that date. For example, a committee card that shows only `Planning Committee 20 November 2026` is left unread as a coming meeting, so the committee's past meetings must be reached another way, such as a start page for the committee in `meetings.start_pages`. A test pins this.
- A sitemap page whose address names no date, such as `/meeting/special-meeting-of-the-council`, is read on every run.
- A list sorted oldest first costs the most. Each run reads the whole list from its oldest page.
- A site that gives every page the same address pattern, such as Rugby with `/l/<number>`, goes only one hop through menus with no dates.
- The window reaches back `range.windowInDays` times 24 hours from the time the run starts, and a meeting date counts as midnight UTC. So the oldest day of the window is left out unless the run starts at midnight UTC. A 1-day window lists only the meetings of today. This is true for every system, not only own sites. A test pins this.
- A run that starts between midnight and 1 am in British Summer Time still counts the day before as today, in UTC, so it leaves out the meetings of the new day.
- Coming meetings that runs before 15 November 2026 saved stay in the list store until their date passes.
- Systems with no feed, own sites among them, count the window by meeting date. A short window does not read a meeting page again once the meeting is older than the window, so minutes that a council adds later are missed. ModernGov counts by publish date, so it is not affected.

## 6. How to change a rule

1. Read this document, and the shape test of the rule.
2. Keep every shape test passing as it is written. A shape test that fails means meetings lost, or pages read without end.
3. Judge the change by the pages it reads on short windows first.
4. Ask the owner before you change a rule or a shape test. The pipeline `AGENTS.md` says so, in the section Councils.
5. When you find a new site shape, add a shape test for it, with the pages asked for and the meetings listed. Check that the test fails without your change.
6. A change in the parser SDK moves its version. The parse step parses a document again for each new SDK version, up to `parse.redoShare` of the documents in each run, and the OCR and topic steps follow. Tell the owner this cost before the pipeline moves its SDK tag.
7. After a deploy, watch the list board's panel "Own-site pages by kind" and the log line of each council. More `other` pages with no more `useful` pages is waste, and more `failed` pages is a site or relay problem.

## 7. Where things are

- The crawl: `apps/pipeline/src/domain/readOwnSiteListing/readOwnSiteListing.ts` and `readOwnSiteListing.types.ts`.
- The shape tests: `apps/pipeline/test/domain/readOwnSiteListing/readOwnSiteListing.test.ts`.
- The link days: `readLinkDays` in `apps/parser-sdk/src/site/readSiteDate.ts`, used by `buildMeetingLink` in `apps/parser-sdk/src/site/readSitePage.ts`. Their tests are in `apps/parser-sdk/test/site/`.
- The board: `apps/pipeline/grafana/dashboards/pipeline-list.json`, panel "Own-site pages by kind".
- The rule for agents: `apps/pipeline/AGENTS.md`, section Councils.
- The text for people: `apps/pipeline/README.md`, **Own sites** and **How far back**, and `apps/parser-sdk/README.md`, `readSitePage`.
