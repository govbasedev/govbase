# What Govbase does

What Govbase does today, from the code and the READMEs of 25 December
2026.

## In short

UK councils publish papers for their meetings. The papers are on hundreds
of websites, in many formats, and some are only pictures of pages.

Govbase collects these papers every day and turns them into clean text.

**The product is the Govbase server.** An AI tool, such as Claude, reads
the papers through it. This server is not public yet.

Govbase writes articles from the best papers. They are not the product.
Their job is to bring people to Govbase from search engines, such as
Google.

## What it cannot do yet

- **Search.** An AI tool cannot search for a word. It must pick a council,
  then a meeting, then a paper.
- **Accounts and payment.** Nobody can sign in or pay. These pages are
  designed, but not built.
- **Every council.** A few sites ask a person to click a box first.
  Govbase does not try to pass that check.
- **Other public bodies.** Today, every source is a council.

## Future features

**Words used in this section**

- **Vector search**: a search by meaning, not only by exact words. A search
  for "bin collection" also finds a paper about "household waste".
- **Webhook**: a message that Govbase sends to a web address of the user
  when something happens.
- **MCP event**: a message that the Govbase server sends to an AI tool when
  something happens.

None of these is built yet.

1. **Search every paper.** Vector search finds the right papers across all
   of Govbase.
2. **Get told about new papers.** A user keeps a vector search. When
   something new is published that is related to it, Govbase tells the user
   with a webhook or an MCP event.
3. **Every layer of government, plus public bodies.** Govbase collects
   their publications too, not only the papers of councils.

   | Group | Examples |
   | --- | --- |
   | Parliaments | UK, Scotland, Wales and Northern Ireland |
   | National government | Departments and their agencies |
   | Local government | Groups of councils with a mayor, and every council |
   | NHS | Hospital trusts, health boards, ambulance services |
   | Police | Police forces and the bodies that oversee them |
   | Fire | Fire authorities |
   | Education | Universities, colleges, school trusts |
   | Justice | Courts and prisons |
   | Other institutions | Regulators, national parks, the Bank of England |

### What Govbase would then do

1. **Answer one question across many bodies.** For example: "What did the
   NHS, the police and the council each decide about knife crime here?"
   Search finds the papers, and the AI tool compares them.
   Extra work: none.
2. **Follow one matter over time.** For example, a plan to close a library,
   from the first report to the final vote. Govbase already stores each
   paper with its meeting, and the planned search can filter by date.
   Extra work: collect older papers.
3. **Choose from more stories.** Govbase already picks papers and writes
   articles. More bodies give it a better choice, not more articles.
   Extra work: new questions for each kind of body.
4. **Send fewer, better alerts.** To pick papers for articles, Govbase
   already scores how much a paper changes and how many people it affects.
   An alert could leave out the papers with a low score.
   Extra work: use these scores for alerts too.
5. **Show what comes next.** Public bodies publish many papers before the
   meeting. Govbase could show what a meeting is asked to decide before it
   takes place.
   Extra work: collect meetings that are still to come. Today, Govbase
   leaves out every meeting with a date after today.
6. **Follow one matter from the top down.** Parliament passes a law. A
   department sets the money. The NHS, the police and a council then decide
   what to do. Govbase would show the whole path in one place.
   Extra work: link the papers of different bodies to each other. Nothing
   does this today.

### Who would want this most

Each percentage is an estimate. Govbase has no customers yet.

1. **Public affairs firms: 95%.** They follow public decisions for their
   clients, every week and across many bodies. All six functions help with
   this work, and their clients pay for it.
2. **Companies that sell to public bodies: 90%.** They want to know about a
   need or a budget before the tender, which is the public call for offers.
   Alerts and coming meetings give them that time.
3. **Property and planning firms: 85%.** One decision about land, homes or
   roads can change the value of a site. They follow one plan for years.
   Many planning files never go to a meeting, so Govbase has only a part.
4. **Trade bodies and unions: 80%.** They speak for members across the
   country. They need to see what every body decides on one subject, such
   as care fees or pay.
5. **Charities and campaign groups: 75%.** They follow one cause, such as
   library cuts, across many councils. They have less money to spend.
6. **Newsrooms: 70%.** Reporters look for stories every day, and have no
   time to read every paper. Many local newsrooms have little money.
7. **Consultants who advise public bodies: 65%.** They compare how several
   bodies solve the same problem. They need this for a project, not every
   week.
8. **Staff of councils and other public bodies: 60%.** They want to see
   what others did before they write their own report. Their IT team may
   have to allow the tool first.
9. **Researchers: 50%.** They study how decisions change over many years.
   They need far more old papers than Govbase has now.
10. **Residents and local councillors: 40%.** They care about one area and a
    few matters. The full price is too high for most of them, and the
    articles are free.

### What is ready

- The database can hold the official code of an NHS or government body.
- The relay is our server that sends requests from the UK. It already
  allows the UK Parliament, the Scottish Parliament, the Senedd, the Bank
  of England and every `.gov.uk` address.
- The Govbase server already says "institution" in the names of its tools.
- Govbase can read the same kinds of file from any public body.

### What we would build

- **New kinds of source.** The code accepts only councils today.
- **Papers with no meeting.** Today, every paper belongs to a meeting. A
  department also publishes papers with no meeting, such as a plan or a
  report.
- **New readers.** Each new publishing system needs its own code.
- **A longer relay list.** It does not have `nhs.uk` or `police.uk` yet.
- **New questions for the articles.** Today's are about council papers.
- **Search.** With more papers, lists are too slow for an AI tool.
- **Rights and privacy.** We must check that we may use the papers, and
  protect private people that police, NHS and court papers name.
