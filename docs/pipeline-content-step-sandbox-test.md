# Content step: sandbox test of the judge

Status: a test run of 1 December 2026. Nothing is built. This document
gives the results of one test of the design in
`docs/pipeline-content-step-design.md`.

The test sent the sample papers to Jev with the 14 questions of the
design, and saved the answers in a local database file. It used the
owner's TypeSafe key. It made no request to a council. It wrote
nothing to D1, R2 or Linear, and it sent nothing to OpenRouter.

Read these parts first:

| Read | To learn |
| --- | --- |
| Section 1 | What the test shows, in one page |
| Section 5 | The eight things that the design must change or decide |
| Section 6 | What the test does not show |
| Section 9 | A second test: the step cuts large sections into parts |

## 1. The result in one page

Words used in this section:

- **News value**: the percentage that the benchmark gives one section.
- **Judged**: Jev gave an answer for the section or the paper.

What works:

- **The questions run.** Jev answered 5,682 requests. No request
  needed a second try, and no rate limit was reached.
- **The numbers of the design were close.** The cost, the tokens, the
  requests and the rows for one paper are all near the estimates.
- **The store works.** The SQL of the design ran as it is written.
  The rule for "new", the cap of one run and the two queries of the
  design gave the right results.
- **The ranking looks right at the top and at the bottom.** The top
  holds cabinet reports and decisions. The bottom holds work
  programmes and audit reports. This is a reading of titles by Claude.
  It is not the review of a person.

What does not work yet:

- **The token count of the design is too low.** Jev refused 8
  sections as too large, after the design's count let them pass.
- **A paper with a refused section stays due for all time.** Each run
  pays again for its other sections.
- **One third of all words are in sections that are too large to
  judge.**
- **The first look stops almost nothing.** It stops 3.1% of the
  sections.
- **Two questions do not tell sections apart.** Almost every section
  gets a high answer.
- **The limits of the bypass pass few sections.** 4.9% pass.

The cost of the whole test was $1.03.

## 2. How the test was done

Words used in this section: none.

| Point | Value |
| --- | --- |
| Papers | The 2,542 files in `apps/site/src/data/papers/`, with their meetings and councils from `apps/site/src/data/national.json` |
| Sections | Each paper was cut again at its heading lines, with the rules of the SDK's `readMarkdownSections` |
| Questions | The 14 questions of section 22.1 of the design. The test read them from the design document |
| State | As in section 5.2 of the design: the council, the meeting, the paper and the section |
| Model | `jev-1.14.0` |
| Mode | `content.sectionText` with the value `all`: one request for each section, with all 14 questions |
| Code filter | A section with fewer than 150 words is not sent. A section over the size limits of section 5.7 is not sent |
| Requests at one time | 5 |
| Cap of one run | 5,000 sections |
| Store | A local SQLite file. The table `section_submissions` had the form of the design on the day of the test: one row for each answer, and one row with no answer for a section with no judgment |

The test ran the step three times: a pilot of 5 papers, a run that
stopped at the cap of 5,000 sections, and a run for the papers that
were left.

The sample is not random. The site's data step keeps the papers of
some meetings only. The meetings are from 20 October to 20 November
2026.

## 3. The run in numbers

Words used in this section: none.

| Measure | The design said | The test gave |
| --- | --- | --- |
| Papers that got rows | | 2,534 of 2,542 |
| Papers not saved, because Jev refused one of their sections | | 8 |
| Papers with one answer or more | | 2,337 |
| Papers with no answer at all | | 197 |
| Sections | 12,308 | 12,284, in the 2,534 saved papers |
| Sections that were too short | | 6,498 (52.9%) |
| Sections that the code filter found too large | 113 | 118 |
| Sections with answers | | 5,668 |
| Requests for one paper | 2.3 | 2.24 |
| Input tokens for one paper | 9,000 | 9,704 |
| Input tokens for one request | | 4,328 |
| Tokens of the 14 questions | 1,500, as a guess | 1,609, in a request with a state of one letter |
| Cost for one paper | $0.0004 | $0.00041 |
| Cost for all papers | About $1 | $1.03, for 24.6 million input tokens |
| Rows for one paper | About 35 | 33.9 |
| Rows in `section_submissions` | | 85,968. Of them, 6,616 have no answer |
| Time for one request | | Half took less than 187 ms. 95 of 100 took less than 267 ms |
| Time for 5,000 requests, 5 at one time | | 216 seconds |
| Requests that needed a second try | | 0 |

## 4. What Jev answered

Words used in this section:

- **Band**: a range of ten points of news value, such as 60% to 69%.
- **Warning**: a safety answer of 30% or more, or a broken-text
  answer of 70% or more.

### 4.1 The news value

The news value is `40% × public_effect + 40% × change + 20% × detail`.

| Band | Sections |
| --- | --- |
| 90% to 100% | 20 (0.4%) |
| 80% to 89% | 117 (2.1%) |
| 70% to 79% | 461 (8.1%) |
| 60% to 69% | 985 (17.4%) |
| 50% to 59% | 1,268 (22.4%) |
| 40% to 49% | 1,160 (20.5%) |
| 30% to 39% | 870 (15.3%) |
| 20% to 29% | 466 (8.2%) |
| 10% to 19% | 246 (4.3%) |
| 0% to 9% | 75 (1.3%) |

The mean is 49%. Most sections are in the middle. Few are at the top.

For the best section of each paper:

| The best section has | Papers | For each day of the sample |
| --- | --- | --- |
| 55% or more | 1,164 (49.8%) | 36 |
| 60% or more | 919 (39.3%) | 29 |
| 70% or more | 448 (19.2%) | 14 |
| 80% or more | 121 (5.2%) | 4 |

The sample covers 32 days. So a batch of 30 sections at the section
gate holds the papers of about 60% and more, for a day of this size.

### 4.2 The yes or no questions

| Question | 70% or more | Between | Under 30% |
| --- | --- | --- | --- |
| `screen_formality` | 2.5% | 5.0% | 92.6% |
| `screen_subject` | 92.4% | 6.8% | 0.8% |
| `names_private_person` | 8.2% | 8.3% | 83.5% |
| `is_private_case` | 1.5% | 1.3% | 97.2% |
| `is_marked_restricted` | 2.1% | 2.1% | 95.8% |
| `alleges_wrongdoing` | 0.4% | 2.3% | 97.3% |
| `is_broken_text` | 28.7% | 24.6% | 46.6% |
| `states_decision_or_proposal` | 30.7% | 20.2% | 49.1% |
| `is_self_contained` | 37.6% | 28.9% | 33.5% |
| `has_concrete_fact` | 89.9% | 8.2% | 1.9% |

### 4.3 The three Scores

| Score | Level 0 | Level 1 | Level 2 | Level 3 | Confidence of 50% or more |
| --- | --- | --- | --- | --- | --- |
| `public_effect` | 8.1% | 12.0% | 45.4% | 34.4% | 74.8% |
| `change` | 43.1% | 36.3% | 18.3% | 2.2% | 63.2% |
| `detail` | 11.8% | 25.6% | 52.0% | 10.5% | 86.8% |

Each section counts for the level that is nearest to its score.

### 4.4 The Choice

| `stage` | Sections | Mean confidence |
| --- | --- | --- |
| `information` | 63.5% | 82% |
| `recommended` | 23.5% | 74% |
| `decided` | 6.0% | 79% |
| `consultation` | 4.0% | 56% |
| `none` | 2.9% | 43% |

### 4.5 The limits of the bypass

These are the limits of section 5.4 of the design, in their order.
They decide only when the section gate is bypassed.

| Limit | Sections that are left |
| --- | --- |
| Start: the sections with answers | 5,668 |
| 1. Each of the four safety answers is under 30% | 4,483 (79.1%) |
| 2. `is_broken_text` is under 70% | 3,094 (54.6%) |
| 3. Each of the three content answers is 70% or more | 801 (14.1%) |
| 4. Each of the three Scores has a confidence of 50% or more | 399 (7.0%) |
| 5. The news value is 55% or more | 280 (4.9%) |

236 papers have a section that passes every limit. That is 10.1% of
the judged papers, or about 7 papers for each day of the sample.

### 4.6 The ranking, read by title

The 30 papers with the highest news value. Each row is the best
section of its paper:

| News value | Council | Paper | Heading of the section | Words | Stage | Effect / change / detail | Warnings | File starts with |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 99% | St. Helens | Report | (no heading) | 6921 | `recommended` | 100 / 99 / 100 | None | `2194ea7277` |
| 96% | Hampshire | Management of Dry Mixed Recycling-Presentation | (no heading) | 888 | `recommended` | 100 / 90 / 98 | is broken text 73 | `ff10d39e05` |
| 95% | Nottingham | 261020 Draft Minutes - Public | Executive Board | 5735 | `decided` | 99 / 91 / 98 | names private person 32, is marked restricted 55 | `74e72b4a49` |
| 95% | Thurrock | DECISION NOTICE 18.11.26 | (no heading) | 1147 | `decided` | 94 / 96 / 95 | is marked restricted 48 | `3a7704e87d` |
| 95% | Wiltshire | Winter Resilience and Community Emergency Prepared | (no heading) | 448 | `information` | 98 / 90 / 97 | None | `2dbfa2549a` |
| 94% | Nottingham | Living Well in Nottingham: a Marmot approach to ta | (no heading) | 4111 | `recommended` | 99 / 90 / 92 | None | `4b010bedf8` |
| 94% | Thurrock | Greater Essex Spatial Development Strategy Report | Report to Cabinet | 5504 | `recommended` | 97 / 88 / 97 | None | `53fea3b8e1` |
| 93% | Wychavon | Executive Board Minutes 16.9.26 | (no heading) | 5582 | `decided` | 98 / 87 / 97 | is marked restricted 35 | `4eb86c5cba` |
| 93% | Hampshire | Report | (no heading) | 7021 | `recommended` | 100 / 83 / 99 | None | `61102f3592` |
| 93% | Staffordshire | Local Electric Vehicle Infrastructure (LEVI) Progr | Recommendation(s) | 251 | `recommended` | 90 / 98 / 87 | None | `bcd782c68e` |
| 93% | Wychavon | EB - Vehicle Procurement | PURCHASE OF WASTE COLLECTION VEHICLES | 1351 | `recommended` | 99 / 83 / 98 | None | `ac18be2e51` |
| 92% | Exeter | 11. Suitable Alternative Natural Greenspace and In | Is this an Executive or Council Function | 4675 | `recommended` | 94 / 87 / 100 | None | `5fa9dd818d` |
| 92% | Carmarthenshire | Minutes , 02/11/2026 Cabinet | MONDAY, 2 NOVEMBER 2026 | 5541 | `decided` | 87 / 96 / 92 | names private person 75 | `4372e7b724` |
| 91% | Peterborough | SEND Reform - Cabinet Report October 2026 | Peterborough SEND Reform Plan | 10615 | `recommended` | 80 / 99 / 100 | None | `9ba65fe196` |
| 91% | Redbridge | Appendix B Redbridge Corporate Plan 2026-2030 | How we will do this | 1126 | `recommended` | 100 / 90 / 78 | names private person 53 | `baf9147cf6` |
| 91% | Medway | Appendix 1 | Section 2 – Strategy | 8771 | `information` | 85 / 93 / 98 | is marked restricted 49 | `d55293969f` |
| 91% | North Yorkshire | Minutes , 27/10/2026 Executive | Executive | 5183 | `decided` | 85 / 94 / 98 | None | `4edc6f8244` |
| 91% | Wiltshire | CommunityResilienceHubs | (no heading) | 2303 | `information` | 94 / 84 / 98 | None | `55c999dec0` |
| 89% | Bromsgrove | HOSC October Meeting | (no heading) | 591 | `information` | 90 / 86 / 95 | None | `91714313c4` |
| 89% | Staffordshire | Post Street Lighting PFI Contract Model | Recommendations | 289 | `recommended` | 94 / 86 / 86 | None | `503ad6ad74` |
| 89% | Hillingdon | Minutes of Previous Meeting | Minutes & Decisions | 9504 | `decided` | 98 / 75 / 99 | names private person 38, is marked restricted 47 | `69eb190705` |
| 89% | Wychavon | Executive Board_Fly tipping capacity_November 2026 | Head of Service: Tim Lewis, Head of Clie | 1421 | `recommended` | 94 / 77 / 100 | None | `f84a19489b` |
| 88% | Central Bedfordshire | Item B - Minute from GP 10.11.26 | (no heading) | 574 | `recommended` | 96 / 92 / 65 | None | `a50871ee6a` |
| 88% | Brentwood | Brentwood Centre Final Business Case | (no heading) | 8996 | `recommended` | 71 / 99 / 99 | is marked restricted 61 | `155cbcf13c` |
| 88% | Thanet | 20261104 26_040 Cabinet Report - PiPIF funding all | (no heading) | 3865 | `recommended` | 73 / 97 / 99 | names private person 67 | `0dc9dbe797` |
| 87% | Medway | Report | Summary | 8715 | `recommended` | 75 / 94 / 99 | is marked restricted 52 | `4c92edd3cd` |
| 87% | Oldham | 020 - Appendix 1 - DDR (Tier2) Latics Zone | Delegated Decision Report | 4319 | `recommended` | 75 / 93 / 99 | None | `9465be0ea5` |
| 87% | Oldham | 020 - Appendix 3 - Oldham SEND Reform Plan - 2026 | Three Year Roadmap Overview – See Append | 6426 | `information` | 80 / 89 / 97 | is broken text 80 | `8807529c86` |
| 87% | Carmarthenshire | Minutes , 14/10/2026 County Council | WEDNESDAY, 14 OCTOBER 2026 | 3374 | `decided` | 82 / 97 / 76 | names private person 72 | `7a05aafdb8` |
| 87% | Dorset Council | Chesil Cove Scheme OBC Cabinet Report | Cabinet 10 November 2026 Chesil Cove Sea | 2688 | `recommended` | 68 / 99 / 100 | None | `e23f6e1cc9` |

Each 60th paper down the list, from the 31st paper to the last one:

| News value | Council | Paper | Heading of the section | Words | Stage | Effect / change / detail | Warnings | File starts with |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 86% | Kingston upon Hull | East Bank Urban Village Phase 0, 1 & 2 Capital Fun | (no heading) | 4485 | `recommended` | 70 / 96 / 100 | is marked restricted 72 | `115ac70158` |
| 81% | Stockport | Minutes , 14/10/2026 Children & Families Scrut | (no heading) | 3200 | `decided` | 88 / 78 / 75 | None | `208cad6ea6` |
| 78% | Dorset Council | 2021-07-EqIA-template-update-September-2024-3 Croo | (no heading) | 1570 | `recommended` | 90 / 73 / 65 | is marked restricted 32 | `d4fc60dd5c` |
| 76% | Leeds | A1 to WP4 SDP - Cllr Wayne Dixon | COUNCIL MEETING –11th November 2026 | 386 | `recommended` | 98 / 61 / 62 | None | `e8ee5d2988` |
| 74% | Carmarthenshire | H & R App J Savings June 2026 | Education & Leisure | 397 | `information` | 86 / 66 / 67 | None | `d82713289b` |
| 72% | Newry, Mourne and Down | Mon 8 Nov | (no heading) | 2592 | `decided` | 77 / 55 / 98 | is marked restricted 37 | `31f0d85d68` |
| 71% | Lambeth | 6b. Draft LTCPB Terms of Reference 05 November 202 | (no heading) | 2144 | `recommended` | 95 / 50 / 66 | None | `8f87212b80` |
| 70% | Southwark | Appendix 2 - Borough Action Plan - Equality Impact | Section 2: Brief description of policy/d | 537 | `recommended` | 99 / 49 / 52 | None | `7160005e30` |
| 69% | Sheffield | Appendix 1 | (no heading) | 4036 | `information` | 89 / 42 / 79 | is broken text 86 | `68f1bd52e5` |
| 67% | Guildford | Item - Purchase of Long Leasehold Interest of a Fl | (no heading) | 2054 | `recommended` | 53 / 68 / 93 | is private case 73, is marked restricted 94 | `bee3cfc8ef` |
| 66% | Nottingham | Enc. 2 for 2026/27 Budget Monitoring Report – Quar | Appendix 2: Capital Programme Budget Ame | 563 | `information` | 94 / 45 / 51 | names private person 36, is broken text 97 | `880d102b08` |
| 65% | Ipswich | E-26-23 Appendix B - Temporary Accommodation Procu | Contents | 9667 | `information` | 70 / 54 / 74 | names private person 45 | `9df6942d4b` |
| 63% | Newry, Mourne and Down | Wed 16 Nov | (no heading) | 4036 | `decided` | 63 / 62 / 66 | names private person 94 | `e843a3f70a` |
| 62% | Newry, Mourne and Down | Wed 20 Oct | (no heading) | 5926 | `decided` | 59 / 67 / 59 | names private person 97, alleges wrongdoing 44 | `3d6cb800eb` |
| 61% | Stratford-on-Avon | Update Sheet | Update Report for Planning Committee 21. | 3499 | `information` | 62 / 58 / 66 | names private person 58, alleges wrongdoing 34 | `5a65ef6173` |
| 60% | Southwark | LBS TM Mid-Year Report | (no heading) | 2926 | `information` | 68 / 45 / 74 | None | `5f9c32d979` |
| 58% | Horsham | Appendix 1b - Progress updates | Waste | 3341 | `information` | 100 / 13 / 67 | None | `d125bd3fe5` |
| 57% | Newry, Mourne and Down | Agenda | *For Information* | 818 | `information` | 95 / 18 / 62 | None | `600742103d` |
| 56% | Exeter | Questions & responses SO44 | (no heading) | 534 | `information` | 72 / 34 / 69 | None | `0e25a2379e` |
| 55% | Bournemouth, Christchurch and Poole | Minutes Public Pack, 22/10/2026 Eastern BCP Planni | (no heading) | 5458 | `decided` | 53 / 53 / 62 | names private person 98 | `8d64d9f842` |
| 53% | Dumfries and Galloway | Digital Cust People Strategies - Appendix 2 | (no heading) | 1372 | `information` | 95 / 4 / 68 | is broken text 74 | `364617297b` |
| 52% | Staffordshire | Appendix B - PFI Service Value for Money Assessmen | (no heading) | 1599 | `information` | 96 / 7 / 55 | is broken text 74 | `b3388d02a1` |
| 51% | Leeds | LPS01347_combined | (no heading) | 800 | `information` | 71 / 30 / 52 | is broken text 70 | `4220cfc698` |
| 50% | Newry, Mourne and Down | Thu 24 Mar | (no heading) | 866 | `information` | 89 / 4 / 62 | None | `80c3a4f448` |
| 48% | Exeter | 10. Appendix One 2026-27 Standard terms and condit | Contents | 6766 | `information` | 36 / 47 / 75 | None | `54ace442b1` |
| 47% | Argyll and Bute | Paper b APD SG annual report 2025-26 submission | (no heading) | 6538 | `information` | 79 / 5 / 65 | names private person 50 | `57a9962a24` |
| 45% | Southwark | Community evidence report on the theme | (no heading) | 970 | `information` | 74 / 8 / 64 | names private person 92 | `bd44078515` |
| 44% | East Sussex | Appendix 2 Revised | (no heading) | 488 | `recommended` | 41 / 38 / 61 | is broken text 75 | `11c497ca3d` |
| 42% | Guildford | Exec Report - GBC Procurement Pipeline Nov26 | (no heading) | 2954 | `recommended` | 24 / 44 / 76 | None | `2424aa635d` |
| 40% | Harrow | SPR Cabinet Report Q1 2026-27 | Performance by Priority: A borough that | 182 | `information` | 97 / 0 / 6 | None | `b60f6e4850` |
| 39% | Neath Port Talbot | CIW - Neath CLDT Assurance Check - Findings Letter | (no heading) | 4440 | `information` | 68 / 4 / 49 | None | `65a02c0c34` |
| 37% | Bromley | Audit Committee - Changes to Legislation and Guida | (no heading) | 1327 | `recommended` | 4 / 53 / 69 | None | `0b566b60ec` |
| 34% | South Kesteven | Appendix C - Part 4(1), Council Procedure Rules | (no heading) | 7294 | `none` | 11 / 40 / 70 | None | `b1fe969915` |
| 32% | Tower Hamlets | 2025/26 Updated Statement of Accounts | (no heading) | 835 | `recommended` | 20 / 26 / 66 | None | `e4f68d41ac` |
| 29% | Sheffield | Work Programme Cover Report October 2026 | Policy Committee Decision Report | 1163 | `recommended` | 14 / 28 / 61 | None | `89e1d9b79a` |
| 26% | Sheffield | 8. Work Programme Cover Sheet - AH&SC - 21.10. | Policy Committee Decision Report | 1131 | `recommended` | 8 / 28 / 58 | None | `a8632959c5` |
| 23% | Tonbridge and Malling | Report of Chief Executive | (no heading) | 897 | `information` | 24 / 2 / 61 | None | `ec5c2bf7d6` |
| 18% | Central Bedfordshire | OSC work programme report | Setting the Work Programme | 275 | `information` | 0 / 27 / 37 | None | `996ff8a869` |
| 12% | Lancaster | Internal Audit Monitoring - Progress Report | Report of Head of Internal Audit | 420 | `information` | 5 / 0 / 52 | names private person 51 | `3aaf85b634` |

What Claude sees in these lists. This is a reading of titles, and of
the start of two papers. It is not the review of a person:

- **The top looks like news.** It holds cabinet reports, decisions
  and large plans: a spatial strategy, a reform of special needs
  education, new waste vehicles, a sea defence scheme.
- **The bottom looks like no news.** It holds work programmes, audit
  progress reports and procedure rules.
- **The middle is mixed.** It holds appendices, impact assessments
  and planning minutes.
- **`information` can still be news.** The paper of Wiltshire with
  95% is a briefing note. It says that a scheme for parish emergency
  equipment ends in March 2027.
- **A form can rank high.** The paper of Dorset with 78% is an
  equality impact assessment for a proposal. It is a weak source for
  an article.
- **The safety answers look right where a title can show it.** The
  minutes of planning committees get 94% to 98% for
  `names_private_person`.
- **Whole papers and whole minutes are at the top.** Of the top 30,
  12 have no heading, 13 have more than 5,000 words, and 8 are the
  minutes or the decision notice of a whole meeting.

## 5. What the design must change or decide

Words used in this section: none.

Each point has the evidence of the test, and a proposal. The owner
decides each one.

### 5.1 The token count of the design is too low

The design counts tokens as characters divided by 4.

| Measure | Value |
| --- | --- |
| Real tokens divided by counted tokens, for half of the requests | 1.16 or less |
| For 95 of 100 requests | 1.55 or less |
| The highest | 2.34 |
| Sections that passed the count and that Jev refused, with `max_tokens_exceeded` | 8 |
| The counted tokens of those 8 sections | From 16,060 to 24,980 |
| The largest request that Jev answered | 33,850 real tokens. The design counted 24,588 |

Proposal: when Jev answers `max_tokens_exceeded`, the step treats the
section as too large. It saves a row with no answer for it. The count
by characters stays as a first test that costs nothing. A lower value
of `jev.charactersPerToken` alone is not the fix: a value that is safe
for the worst case, about 1.7, stops many sections that Jev can take.

### 5.2 A paper with a refused section stays due for all time

The design says that a paper with a request that fails is not saved,
and stays due. The second full run took the same 8 papers again. Jev
refused the same 8 sections again. The run paid again for the other
sections of those papers.

Proposal: the same as in section 5.1. A refusal for size is a result,
and not a failure. Then the paper is saved.

### 5.3 One third of all words are in sections that are too large

| Sections | Count | Words | Share of all words |
| --- | --- | --- | --- |
| With answers | 5,668 | 8,717,753 | 65.0% |
| Too large | 118 | 4,459,851 | 33.3% |
| Too short | 6,498 | 229,026 | 1.7% |

The 118 sections are in 113 papers. For 52 of them, the section is the
whole paper. So the largest papers get no judgment, and large reports
are often the important ones.

This is decision 6 of the design. The test shows that it matters more
than its count of sections says. The choices are the same: Jev's long
context, to judge the first part only, or better cuts by the improve
step.

### 5.4 The first look stops almost nothing

| Measure | Value |
| --- | --- |
| Sections that the first look stops | 178 (3.1%) |
| Of them, sections with a news value of 55% or more | 54 |
| Of them, sections that pass every limit of the bypass | 0 |
| Sections with `screen_subject` of 70% or more | 92.4% |

So the value `passed` of `content.sectionText` saves about 3% of the
section texts. The value `all` is the right one, as the design
proposes.

Proposal: keep `all`. Decide if the two first-look questions and the
value `passed` are worth their place. Without them, the design has 12
questions and one mode less.

### 5.5 Two questions do not tell sections apart

| Question | What Jev answered |
| --- | --- |
| `has_concrete_fact` | 70% or more for 89.9% of the sections |
| `public_effect` | Level 2 or level 3 for 79.8% of the sections |

`public_effect` has 40% of the weight of the news value. It moves
most sections up by the same amount. `change` does the real work: it
gives level 0 to 43.1% of the sections, and level 3 to 2.2%.

Proposal: write sharper levels for `public_effect`. Then try other
weights. The saved answers allow a test of new weights with no new
call to Jev. A new text for a question needs new calls, at about $1
for the whole sample.

### 5.6 The limits of the bypass pass few sections

4.9% of the sections pass every limit. Two limits remove the most:

- **Limit 3, the content answers.** `states_decision_or_proposal` is
  under 70% for 69.3% of the sections. `is_self_contained` is under
  70% for 62.4%.
- **Limit 4, the confidence of the Scores.** It removes half of the
  sections that are left: from 801 to 399. A Score has a low
  confidence when its answer is between two levels. That does not mean
  a weak section.

The test cannot say if 4.9% is too few. Only the reviews of a person
can. The limits act only with the section gate bypassed, so this is
not urgent.

Proposal: look at limit 4 again before a bypass is used.

### 5.7 More than half of the sections are not clean text for Jev

`is_broken_text` is 70% or more for 28.7% of the sections, and from
30% to 69% for 24.6%. In the top 30, it marks a set of slides and a
table of a plan.

The test cannot say if Jev is right. Two causes are possible: the
papers hold many tables and slides, or the question is too strict.

Proposal: the owner reads 20 sections with a high answer. This also
shows what the improve step must repair.

### 5.8 Whole papers and whole minutes win the ranking

A section with many decisions gets a high score on all three Scores.
So the minutes of a cabinet meeting rank above one clear report. The
writer then gets a source of 5,000 words with 20 decisions for one
article.

| In the top 30 | Count |
| --- | --- |
| Sections with no heading: the whole paper is one section | 12 |
| Sections with more than 5,000 words | 13 |
| Minutes or decision notices of a whole meeting | 8 |

Of all the sections with answers, 23.1% have no heading.

Proposal: decide what the writer does with such a source. One way is a
new question: "Is this section about one matter?". Another way is a
rule that the writer takes one decision from the minutes. The design
has no rule for this today.

## 6. What the test does not show

Words used in this section: none.

- **If a person agrees with the ranking.** This is the real test of
  the benchmark. It needs the owner's reviews.
- **The right weights and limits.** They need the same reviews.
- **Papers with OCR text.** The sample files hold the parse text.
- **The value `passed` as two requests.** The test asked every
  question in one request.
- **The saves to D1.** The test used a local file. The call limit of
  the REST API and the size of one statement are not tested.
- **Linear, the receiver, the writer and the publish.**
- **If Jev bills a request that it refuses.**
- **Another order of the options of the Choice.**
- **All papers.** The sample is not random.

## 7. Where the files are

Words used in this section: none.

The scripts and the database file are in a scratch folder of the
Claude session. A restart of the computer can clear that folder. They
are not in a repository.

| File | Holds |
| --- | --- |
| `/private/tmp/claude-501/-Users-shauncarmody-govbase/123255e6-0853-4b60-a3fe-7982519bfcea/scratchpad/sandbox/judge.py` | The run: the cut, the code filter, the requests and the saves |
| `/private/tmp/claude-501/-Users-shauncarmody-govbase/123255e6-0853-4b60-a3fe-7982519bfcea/scratchpad/sandbox/report.py` | The numbers of this document |
| `/private/tmp/claude-501/-Users-shauncarmody-govbase/123255e6-0853-4b60-a3fe-7982519bfcea/scratchpad/sandbox/sandbox.sqlite` | `section_submissions` with 85,968 rows, and each full reply of Jev. 55 MB |

The test used a TypeSafe key of the owner. The owner switched that key
off after the tests, and the key file is deleted. A new test needs a
new key.

The database file holds every answer. So new weights and new limits
can be tried on it with no new call to Jev.

## 8. What can come next

Words used in this section: none.

1. **The owner reviews about 50 sections.** Take the 30 rows of the
   first table and 20 rows of the second one. Say for each one if it
   is worth an article. This is the first real check of the benchmark.
2. **Decide sections 5.1 and 5.2.** They are faults of the design, and
   the fix is small.
3. **Decide section 5.3.** It is decision 6 of the design.
4. **Decide section 5.4.** It can make the design smaller.
5. **Try new weights** on the saved answers, after the reviews of
   point 1.

## 9. A second test: the step cuts large sections into parts

Words used in this section:

- **Part**: a section, or one piece of a large section that the step
  cut.

After the first test, the owner asked for this: the content step cuts
a large section into smaller parts, in its own way, and the earlier
steps do not change. The second test ran that idea on the same sample,
on 1 December 2026.

How it was done:

- A section with more than 12,000 counted tokens of text was cut.
  That is 48,000 characters.
- A cut was at the end of a paragraph. A paragraph that was larger
  than a part was cut at the end of a line.
- Each part went to Jev by itself, with the same 14 questions. The
  state also held the number of the part and the count of parts.

| Measure | Value |
| --- | --- |
| Sections that were cut | 312, which is 5.4% of the sections with 150 words or more |
| Of them, judged as a whole in the first test | 186 |
| Of them, not judged in the first test | 126: the 118 that were too large, and the 8 that Jev refused |
| Parts | 986. The mean is 3.2 for a cut section, and the most is 42 |
| Parts that Jev answered | 986 |
| Parts that Jev refused | 0 |
| The largest request | 33,545 real tokens |
| Parts with a request of more than 28,000 real tokens | 44 |
| Time for the 986 requests, 5 at one time | 54 seconds |
| Cost of this test | $0.56, for 13.2 million input tokens |

What the test shows:

- **The cut fixes sections 5.1, 5.2 and 5.3.** Each large section
  gets a judgment. Jev refused nothing.
- **A part of 12,000 counted tokens is close to the limit of Jev.**
  The largest request had 33,545 real tokens. Among the parts of at
  most 40,000 characters, the largest request had 26,824. So the
  design uses 10,000 counted tokens as its first value.
- **The best part says about the same as the whole section.** For
  the 186 sections that were judged in both ways, the mean news value
  of the whole section is 62.3%. The mean of the best part is 63.7%.
- **The large papers are strong candidates.** Of the 126 sections
  that had no judgment before, 89 have a part with 55% or more, 47
  have a part with 70% or more, and 10 have a part with 80% or more.
- **The first part is the best part for half of the sections**: 160
  of 312.
- **81 more papers get a judgment.** The papers with a news value of
  70% or more go from 448 to 497.

The numbers for one paper, with the cut:

| For one paper | Without the cut | With the cut |
| --- | --- | --- |
| Requests | 2.24 | 2.55 |
| Input tokens | 9,704 | 13,496 |
| Cost | $0.00041 | $0.00057 |
| Rows | 33.9 | 38.2 |

What it does not show:

- **A cut by meaning.** The cut is by size. A part can start in the
  middle of a matter.
- **The numbers for a part size of 10,000.** The test ran with
  12,000.

The script is `judge_parts.py`, and the database file is
`sandbox_parts.sqlite`. They are in the scratch folder of section 7.

The two tests cost $1.59 together.
