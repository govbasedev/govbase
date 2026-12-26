import json, os, re, sys, html, zlib
OUT = sys.argv[1]
e = html.escape
MARK = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="{box}"/><rect x="7" y="8" width="18" height="3.5" fill="{line}"/><rect x="7" y="14.25" width="18" height="3.5" fill="#ffe45c"/><rect x="7" y="20.5" width="11" height="3.5" fill="{line}"/></svg>'
DARK = MARK.format(box="#141414", line="#ffffff")
NOTE = "For ChatGPT, Claude, Microsoft Copilot and other AI Agents."
def line(d, size=20, w=2, more=""): return f'<svg viewBox="0 0 {size} {size}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{more}>{d}</svg>'
ARROW = line('<path d="M4 10h12M11 5l5 5-5 5"/>')
DOWN = line('<path d="M5 8l5 5 5-5"/>')
NEXT = line('<path d="M7.5 5l5 5-5 5"/>', w=1.5)
COPY = line('<path d="M7.5 7.5V3.2h9.3v9.3h-4.3M3.2 7.5h9.3v9.3H3.2z"/>', w=1.8)
CLOSE = line('<path d="M5 5l10 10M15 5L5 15"/>')
PAUSE = line('<path d="M7 5v10M13 5v10"/>')

def page_head(title, description, first=""):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preload" href="/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{first}<link rel="stylesheet" href="/site.css">
<script src="/site.js" defer></script>
</head>
<body>
"""

def page(title, description, body, current, is_landing=False, right=""):
    now = lambda name: ' aria-current="page"' if current == name else (' aria-current="true"' if current == "article" and name == "articles" else "")
    late = " data-late" if is_landing else ""
    menu = "" if right else f'<nav class="menu" aria-label="Main"><a href="/#how-it-works">How it works</a><a href="/#questions">Q&amp;A</a><a href="/docs/"{now("docs")}>Docs</a><a href="/articles/"{now("articles")}>Articles</a></nav>'
    main = f'<main class="page" id="content">{body}</main>' if is_landing else f'<main class="page reading" id="content"><div class="bar">{body}</div></main>'
    account = "" if current == "account" else """
      <div><h2>Account</h2><ul><li><a href="/join/">Get started</a></li><li><a href="/join/">Sign in</a></li></ul></div>"""
    first = '<script>document.documentElement.classList.add("has-script")</script>\n' if is_landing else ""
    return page_head(title, description, first) + f"""<a class="skip" href="#content">Go to the content</a>
<div class="sheet-white">
<header class="header"><div class="header-bar"><div class="bar">
  <a class="brand" href="/" aria-label="Govbase, home"{now("home")}>{DARK}Govbase</a>
  {menu}
  {right or f'<a class="sign-in" href="/join/">Sign in</a><a class="button" href="/join/"{late}><span class="long">Get started</span><span class="short">Start</span></a>'}
</div></div></header>
{main}
</div>
<footer class="footer">
  <div class="bar">
    <div class="footer-top">
      <div class="footer-brand"><a class="footer-name" href="/">Govbase</a><p>© Govbase 2026.</p></div>
      <div><h2>Product</h2><ul><li><a href="/docs/">Docs</a></li><li><a href="/#ask">What to ask</a></li><li><a href="/#set-up">Set up</a></li></ul></div>
      <div><h2>Read</h2><ul><li><a href="/articles/">Articles</a></li><li><a href="/#questions">Questions</a></li></ul></div>{account}
      <div><h2>Company</h2><ul><li><a href="/terms/">Terms and conditions</a></li><li><a href="/privacy/">Privacy policy</a></li></ul></div>
    </div>
  </div>
  <div class="footer-big" aria-hidden="true">Govbase</div>
</footer>
</body>
</html>
"""

LOCKED_PARTS = [(name, "", "") for name in ("site.css", "site.js", "join.js", "welcome.js")]
def read_part(folder, name, start, end):
    text = open(os.path.join(folder, name), encoding="utf-8").read()
    text = text[text.index(start):]
    return text[:text.index(end)] if end else text
for name, start, end in LOCKED_PARTS:
    if read_part(OUT, name, start, end) != read_part(os.path.join(os.path.dirname(os.path.abspath(__file__)), "done"), name, start, end):
        raise SystemExit(f"A locked part of {name} is changed. The owner must say yes before it changes.")

def write(path, text):
    done = os.path.join(os.path.dirname(os.path.abspath(__file__)), "done", (path.removesuffix("index.html").strip("/") or "home") + ".html")
    if path.endswith("index.html") and os.path.exists(done) and open(done, encoding="utf-8").read() != text:
        raise SystemExit(f"{path} is done and locked. The owner must say yes before it changes.")
    full = os.path.join(OUT, path)
    for name in ("site.css", "site.js", "welcome.js", "join.js"):
        text = text.replace(f'"/{name}"', f'"/{name}?v={zlib.crc32(open(os.path.join(OUT, name), "rb").read())}"')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(text)

JOIN = '<a class="button" href="/join/">Get started</a>'
DOTS = '<div class="dots" aria-hidden="true"><i></i><i></i><i></i></div>'

BELT = [
    ("Thurrock", "T", "Report to Cabinet, 18 November 2026", "Tilbury Library and 15A Civic Square Refurbishment", [("A contract to approve", "Cabinet is asked to award it to one builder."), ("A café and a pantry", "Both go next door, at 15A Civic Square."), ("Asked for by residents", "They wanted a place to meet and low-cost food."), ("Paid by the Towns Fund", "The bid is inside the money already set aside.")]),
    ("Chichester", "C", "Cabinet, 3 November 2026", "Minerva Heights library provision", [("£66,000 to release", "It comes from a charge on new building."), ("£80,000 in total", "The library service pays the other £14,000."), ("Self-service", "People find and borrow books on their own."), ("A pilot", "If it works, other places could get one.")]),
    ("Staffordshire", "S", "Cabinet, 18 November 2026", "Libraries Displays, Events and Activities Policy", [("One rule for all", "It says who can use library space, and for what."), ("Neutral places", "Libraries stay out of party politics."), ("Books stay the same", "It does not change how books are chosen."), ("Why now", "More groups ask for rooms and displays.")]),
]
def belt_card(c, copy):
    name, letter, small, title, facts = c
    bars = "".join('<i class="is-marked"></i>' if n == 7 else "<i></i>" for n in range(1, 26))
    return f'<li{" aria-hidden=true" if copy else ""}><div class="page-pic" aria-hidden="true"><span>{e(small)}</span>{e(title)}{bars}</div><div><h3><i aria-hidden="true">{letter}</i>{e(name)}</h3>' + "".join(f"<p><b>{e(a)}</b>{e(b)}</p>" for a, b in facts) + "</div></li>"


ASKS = [
    ("Which UK institutions discussed school places this month?", "Your agent searches by topic and date, then lists the meetings."),
    ("Find the newest budget paper from Leeds and list the savings in it.", "Your agent looks through the newest meetings of Leeds, then reads the paper."),
    ("What did the planning committee in Bristol decide last month?", "Your agent finds the meeting, then reads its minutes, the written record."),
    ("What are UK institutions doing about knife crime?", "Your agent searches every paper by topic, then reads the ones that match."),
    ("Which papers went to the last Executive Board in Wychavon?", "Your agent finds the meeting and reads the list of its papers."),
    ("Compare the last two housing reports from Thurrock.", "Your agent finds both papers, reads them, and writes what changed."),
]
ICONS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons.json")))
TOOLS = ["ChatGPT", "Claude", "Claude Code", "Codex", "Gemini", "Grok", "Microsoft Copilot"]
FREE_LABEL = "Try it free"
FREE_QUESTION = "Not sure yet?"
CALL_TEXTS = ("Connect your AI agent to hundreds of UK institutions.", "Ask your first question today.")
ANSWERS = [
    ('How do I search council meeting minutes across the UK?', ['Ask your AI agent in plain words. Govbase has papers from hundreds of UK institutions in one place, and searches them by topic, not just exact words.']),
    ('Is there an MCP server for UK public data?', ['Yes, Govbase. It gives your AI agent the agendas, reports and minutes that UK institutions publish.']),
    ('What is an MCP server, in simple words?', ['It connects your AI tool to a source of facts. You add one address to your AI tool, once. You do not write any code. MCP stands for Model Context Protocol.']),
    ('How do I connect ChatGPT, Claude or Copilot to council papers?', [f'Copy the Govbase address into your AI tool, then sign in. There are steps for {", ".join(TOOLS[:-1])} and {TOOLS[-1]}. <a href="/docs/#ai-tools">See the steps</a>.']),
    ('How do I get an alert when a topic I am interested in is discussed?', ['Tell your AI agent the topic once. It uses the Govbase alert tool to set up the alert. Govbase is updated daily, and tells you in your AI tool when a new paper mentions your topic.']),
    ('How do I find council contracts before the tender?', ['Many contracts start in a meeting paper. Ask your agent who plans to buy what you sell. It finds the papers, with the values and dates they name.']),
    ('How do I check an AI answer against the original paper?', ['Each paper keeps the link to the institution’s own copy, so your agent will always have the original source. Your agent writes the answer, and you can check it there.']),
    ('How can I test Govbase?', [f'<a href="/join/">Sign in with Google or Microsoft</a>. Then, on the page with the plans, select the “{FREE_LABEL}” link next to “{FREE_QUESTION}”.']),
    ('How often are new council papers added?', ['Every day.']),
]
def anchor(name): return name.lower().replace(" ", "-")
def picked(name): return "copilot" if name == "Microsoft Copilot" else anchor(name)
def part(name): return f"/docs/#{anchor(name)}"
tool = lambda name: ICONS[name].replace("<svg ", '<svg aria-hidden="true" ', 1) + name

P = lambda d: f'<svg viewBox="0 0 44 44" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
TILES = [
    (14.35, 141, "#ffd84a", "#141414", "", P('<path d="M7 38V8h30M14 8v8M30 8v8M14 16h16M14 16l-2 14h20l-2-14M22 30v8"/>')),
    (28.24, 136, "#1f1f1f", "#fff", "", P('<path d="M6 18L22 7l16 11M9 18h26M12 18v16M19 18v16M26 18v16M33 18v16M7 37h30"/>')),
    (55.69, 170, "#e4e4da", "#141414", " is-side", P('<path d="M8 12c5-3 10-2 14 1 4-3 9-4 14-1v22c-5-3-10-2-14 1-4-3-9-4-14-1zM22 13v22"/>')),
    (71.23, 115, "#7a4df3", "#fff", "", P('<path d="M9 9h26v24H9zM9 21h26M22 9v12M14 38v-5M30 38v-5M14 27h2M28 27h2"/>')),
    (89.48, 243, "#ffffff", "#f2662a", " is-plain is-side is-dot", P('<circle cx="22" cy="22" r="20.5" fill="currentColor"/>')),
    (19.64, 555, "#3d5a80", "#fff", " is-side", P('<path d="M22 6v32M6 38h32M22 10l12 6-12 6"/>')),
    (88.49, 579, "#141414", "#fff", " is-side", P('<path d="M22 38V22M22 22c-9 0-12-6-12-13 8 0 12 5 12 13zM22 26c7 0 11-4 11-10-7 0-11 3-11 10zM14 38h16"/>')),
    (13.89, 728, "#ffffff", "#141414", " is-plain is-side", P('<path d="M12 5h14l8 8v26H12zM26 5v8h8M18 21h10M18 28h10"/>')),
    (30.09, 883, "#8fe388", "#123", "", P('<path d="M7 21L22 8l15 13M11 18v19h22V18M18 37V27h8v10"/>')),
    (47.62, 892, "#2563eb", "#fff", "", P('<path d="M22 39s13-11 13-21a13 13 0 0 0-26 0c0 10 13 21 13 21z"/><circle cx="22" cy="18" r="4.5"/>')),
    (74.74, 872, "#ef3f56", "#fff", "", P('<path d="M10 14h24l-2.5 24h-19zM6 14h32M17 14V8h10v6M18 21v10M26 21v10"/>')),
    (84.85, 820, "#ffffff", "#141414", " is-plain is-side", P('<circle cx="12" cy="29" r="7"/><circle cx="33" cy="29" r="7"/><path d="M12 29l6-14h9l6 14M18 15l5 14h-4M24 10h5"/>')),
]

QUOTES = [
    ("634 new homes in Medway during 2024/25, which is 1,002 dwellings below the annual requirement of 1,636.", TILES[8][5], "Planning performance report, paragraph&nbsp;7.6", "http://democracy.medway.gov.uk/documents/s92297/document.pdf", "Medway Council", "18&nbsp;November&nbsp;2026"),
    ("While the Government has confirmed that local government reorganisation in Hertfordshire will proceed, implementation has been deferred to April 2029.", TILES[1][5], "Budget report, paragraph&nbsp;4.2", "https://stalbans.moderngov.co.uk/documents/s50081153/document.pdf", "St Albans City and District Council", "19&nbsp;November&nbsp;2026"),
    ("The airport contributes around £737 million of economic value each year and supports more than 9,100 jobs across West Yorkshire.", P('<path d="M22 5c2 0 3 3 3 6v6l14 8v4l-14-4v8l4 3v3l-7-2-7 2v-3l4-3v-8L5 29v-4l14-8v-6c0-3 1-6 3-6z"/>'), "Economic vision update, paragraph&nbsp;33, on Leeds Bradford Airport", "https://democracy.leeds.gov.uk/documents/s287396/document.pdf", "Leeds City Council", "18&nbsp;November&nbsp;2026"),
    ("We have more than 23,000 households on the waiting list and over 4,200 households in temporary accommodation.", P('<path d="M6 9v27M6 30h32M38 36V25a6 6 0 0 0-6-6H19v11"/><circle cx="12.5" cy="22" r="3"/>'), "Borough action plan, final draft, section&nbsp;3", "http://moderngov.southwark.gov.uk/documents/s136861/document.pdf", "Southwark Council", "18&nbsp;November&nbsp;2026"),
]
LEFT = line('<path d="M12 5l-5 5 5 5"/>')
RIGHT = line('<path d="M8 5l5 5-5 5"/>')

HERO_PLACES = [(20, 42), (8, 104), (80, 38), (92, 92), (87, 212), (13, 218), (95, 318), (5, 326), (17, 408), (8.5, 502), (83, 412), (91.5, 506)]
def tile(x, y, place):
    bg, ink, more, icon = place
    return f'<span class="tile{more}" style="--x:{x};--y:{y};background:{bg};color:{ink}">{icon}</span>'
hero_tiles = "".join(tile(x, y, (t[2], t[3], t[4].replace(" is-side", ""), t[5])) for (x, y), t in zip(HERO_PLACES, TILES))

DATE = P('<path d="M7 10h30v27H7zM7 19h30M15 5v9M29 5v9"/>')
FILE = P('<path d="M11 5h14l8 8v26H11zM25 5v8h8M17 22h10M17 30h10"/>')
TICK = P('<path d="M8 23l9 9 19-21"/>')
PDF = """<svg viewBox="0 0 88 88" aria-hidden="true"><path d="M26 18a5 5 0 0 1 5-5h23l17 17v60H26z" fill="#fff"/><path d="M54 13v12a5 5 0 0 0 5 5h12z" fill="#d8d8d8"/><path d="M34 26h12" stroke="#141414" stroke-width="3.5" stroke-linecap="round"/><path d="M34 37h29M34 44h29M34 73h29M34 80h20" stroke="#dedede" stroke-width="3" stroke-linecap="round"/><path d="M32 49.5h33v8H32z" fill="#ffe45c"/><path d="M34 53.5h27" stroke="#141414" stroke-width="2.5" stroke-linecap="round"/><rect x="11" y="56" width="39" height="21" rx="6.5" fill="#d9283f"/><text x="30.5" y="71" text-anchor="middle" fill="#fff" font-size="13" font-weight="700">PDF</text></svg>"""

INSTITUTIONS = [
    ("Kent County Council", "kent-county-council.svg"),
    ("Essex County Council", "essex-county-council.svg"),
    ("Hampshire County Council", "hampshire-county-council.svg"),
    ("Lancashire County Council", "lancashire-county-council.svg"),
    ("Surrey County Council", "surrey-county-council.svg"),
    ("Hertfordshire County Council", "hertfordshire-county-council.svg"),
    ("Birmingham City Council", "birmingham-city-council.svg"),
    ("Norfolk County Council", "norfolk-county-council.svg"),
    ("West Sussex County Council", "west-sussex-county-council.svg"),
    ("Staffordshire County Council", "staffordshire-county-council.svg"),
    ("Nottinghamshire County Council", "nottinghamshire-county-council.svg"),
    ("Devon County Council", "devon-county-council.svg"),
]
LOGO_AREA, LOGO_MOST_HIGH, LOGO_MOST_WIDE = 5600, 52, 184
def institution(name, logo):
    svg = open(os.path.join(OUT, "logos", logo), encoding="utf-8").read()
    wide, high = map(float, re.search(r'viewBox="[\d.-]+[ ,]+[\d.-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', svg).groups())
    size = min((LOGO_AREA / (wide * high)) ** .5, LOGO_MOST_HIGH / high, LOGO_MOST_WIDE / wide)
    return f'<li><img src="/logos/{logo}" alt="{e(name)}" width="{wide * size:.0f}" height="{high * size:.0f}"></li>'
institutions = "".join(institution(*i) for i in INSTITUTIONS)

OUT_ARROW = line('<path d="M6 14l8-8M7.5 6H14v6.5"/>')
def original(url, paper): return f'<a class="original" href="{url}">Original paper<span class="hidden-label">: {e(paper)}</span>{OUT_ARROW}</a>'
HOMES = original("https://democracy.ipswich.gov.uk/documents/s48723/document.pdf", "HOMES Framework Procurement, Ipswich")
SCHOOLS = original("https://moderngov.harrow.gov.uk/documents/s203551/document.pdf", "Education Capital Maintenance and Procurement, Harrow")
WAVERLEY = original("https://modgov.waverley.gov.uk/documents/s77907/document.pdf", "Minutes of the Executive, Waverley")
SECURITY = original("https://moderngov.harrow.gov.uk/documents/s203550/document.pdf", "Vacant Property Security Services, Harrow")
DREDGING = original("https://moderngov.dorsetcouncil.gov.uk/documents/s54985/document.pdf", "Proposed Procurement of Dredging Services, Dorset")
CHARGING = original("https://staffordshire.moderngov.co.uk/documents/s211493/document.pdf", "Local Electric Vehicle Infrastructure Programme, Staffordshire")
LIGHTING = original("https://staffordshire.moderngov.co.uk/documents/s211506/document.pdf", "Post PFI Street Lighting Contract Model, Staffordshire")
FEATURES = [
    ("Search by topic", "Many contracts start in a meeting paper. Ask in plain words, and your agent finds them, even when the paper uses other words.", ["Search hundreds of UK institutions at once", "Narrow it down by institution or date"], "Who is about to hire firms for building repairs?", f"""<h4>Papers on this topic</h4><p class="small">Best match first</p><ul>
      <li><b>HOMES Framework Procurement</b><span>Ipswich, Executive, 3 November 2026</span><q>These include <mark>responsive repairs, electrical and gas safety works, damp and mould treatment, roofing, plumbing</mark>…</q>{HOMES}</li>
      <li><b>Education Capital Maintenance and Procurement</b><span>Harrow, Cabinet, 19 November 2026</span><q>The programme will invest <mark>approximately £7.9m in school buildings</mark> across the borough…</q>{SCHOOLS}</li>
      <li><b>Minutes of the Executive</b><span>Waverley, Executive, 6 October 2026</span><q>…which sought approval to <mark>commence procurement processes for two contracts relating to the maintenance, repair and improvement</mark>…</q>{WAVERLEY}</li></ul>"""),
    ("Compare contracts", "Ask one question about many institutions. Your agent reads each paper and puts the plans side by side.", ["See what each one plans to buy, and its value", "Each line comes from its own paper"], "What do Harrow, Dorset and Staffordshire plan to buy?", f"""<h4>Three plans to buy</h4><p class="small">From three Cabinet papers of November 2026</p><ul class="compare">
      <li><div><b>Harrow</b>{SECURITY}</div><p><span>The contract</span>Security for empty properties</p><p><span>Value and length</span>Up to £2.58m, for up to five years</p></li>
      <li><div><b>Dorset</b>{DREDGING}</div><p><span>The contract</span>Yearly dredging at West Bay harbour</p><p><span>Value and length</span>£800,000 to £1 million, for five years</p></li>
      <li><div><b>Staffordshire</b>{CHARGING}</div><p><span>The contract</span>Electric vehicle charging in car parks and community hubs</p><p><span>Value and length</span>Up to £2.588m in funding. Early talks are for 15 to 20 years</p></li></ul>"""),
    ("Follow a contract", "See how one contract moves, from the first report to the tender, and when the old contract ends.", ["Reports and minutes in order of date", "The next dates that a paper names"], "When does Staffordshire go to tender for its street lights?", f"""<h4>Street lighting</h4><p class="small">Staffordshire, from one report to Cabinet</p>{LIGHTING}<ol class="path">
      <li><span>18 November 2026</span><b>Cabinet is asked to approve the plan</b></li>
      <li class="is-next"><span>By March 2027, planned</span><b>The tender is published</b></li>
      <li class="is-next"><span>October 2027, planned</span><b>The offers are judged and approved</b></li>
      <li class="is-next"><span>19 May 2028, planned</span><b>The new service starts, one day after the old contract ends</b></li></ol>"""),
    ("Get an alert", "Choose what you sell once. When a new paper is about it, Govbase tells you.", ["New papers are checked every day", "Sent straight to your AI tool"], "Tell me when a new paper is about housing repairs.", f"""<h4>Your topics</h4><p class="small">Checked against every new paper</p><ul class="watch"><li><b>Housing repairs</b><i></i></li><li><b>School buildings</b><i></i></li><li><b>Street lighting</b><i></i></li><li><b>Electric vehicle charging</b><i></i></li></ul>"""),
]
ALERT = f'''<div class="scene-alert"><i aria-hidden="true">{P('<path d="M9 32h26l-3-5v-8a10 10 0 0 0-20 0v8zM18 37h8M22 9V6"/>')}</i><p><b>New paper on housing repairs</b><span>HOMES Framework. Ipswich, 3 November 2026</span>{HOMES}</p></div>'''
def feature_words(title, text, points): return f'<h3>{e(title)}</h3><div class="fold"><div><p class="lead">{e(text)}</p>' + "".join(f'<p class="point">{POINT}{e(p)}</p>' for p in points) + "</div></div>"
POINT = line('<path d="M4 10.5l4 4 8-9"/>')
inside = f'''<section class="inside column" id="how-it-works">
  <div class="inside-text">
    <div class="inside-title"><p class="step">Real-life example</p><h2 class="t44">Find the contract<br> before the tender.</h2></div>
    <ol class="topics">{"".join(f"<li>{feature_words(t, w, p)}</li>" for t, w, p, _, _ in FEATURES)}</ol>
    <div class="inside-note"><span class="pdf">{PDF}</span><div><h3>Straight from the source</h3><p>Each paper keeps the link to the institution’s own copy, so your agent will always have the original source.</p></div></div>
  </div>
  <div class="panels">
    {"".join(f'<div class="panel-block"><div class="panel-words">{feature_words(t, w, p)}</div><div class="panel"><div class="scene"><p class="scene-ask">{e(q)}</p><div class="scene-card">{c}</div>{ALERT if t == "Get an alert" else ""}</div></div></div>' for t, w, p, q, c in FEATURES)}
  </div>
</section>'''

landing = f"""
<section class="hero">
  <div class="hero-tiles" aria-hidden="true">{hero_tiles}</div>
  <div class="hero-text column">
  <h1 class="t80">The intelligence<br> behind the nation.</h1>
  <p class="lead">Unlocking intelligence, knowledge and actionable insights<br> from hundreds of UK institutions.</p>
  <div class="pair" data-hero>{JOIN}<a class="button is-soft" href="#how-it-works">See how it works {ARROW}</a></div>
  <p class="hero-note">{NOTE}</p>
  </div>
</section>

<section class="institutions">
  <div class="institutions-row" role="group" tabindex="0" aria-label="A moving row of UK institutions. It stops while you are on it.">
    <div class="institutions-view"><div><ul aria-label="UK institutions on Govbase">{institutions}</ul><ul aria-hidden="true">{institutions}</ul></div></div>
  </div>
</section>

<section class="video column" aria-label="Example of an answer">
  <div class="dark">{DOTS}
    <button class="play" type="button" aria-label="Stop the example" hidden>{PAUSE}<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.2v13.6a.8.8 0 0 0 1.2.7l11-6.8a.8.8 0 0 0 0-1.4l-11-6.8A.8.8 0 0 0 8 5.2Z"/></svg></button>
    <div class="dark-grid">
      <div>
        <p class="ask">Do you know if my local council is using the government’s Playground Fund?</p>
        <ul class="steps"><li>Found the institution: <b>Wychavon</b></li><li>Found the meeting: <b>Executive Board, 18 November 2026</b></li><li>Read the paper: <b>Playground Fund</b></li></ul>
        <div class="answer">
          <p>Yes. Wychavon plans to build one new playground and refurbish two others. The costs are estimates, and the money comes from the government’s Playground Fund.</p>
          <table class="costs"><tr><th scope="row">Droitwich Lido <span>refurbished</span></th><td>£140,000</td></tr><tr><th scope="row">Vines Park <span>refurbished</span></th><td>£65,000</td></tr><tr><th scope="row">Woodmans Rise <span>new</span></th><td>£65,000</td></tr></table>
          <p><a class="cite" href="http://mgov.wychavon.gov.uk/documents/s71860/document.pdf">Playground Fund, paragraph 4.1</a></p>
        </div>
      </div>
      <div class="sheet">
        <p class="sheet-date">Executive Board, 18th November 2026</p>
        <h3>Playground Fund</h3>
        <h4>4. Implications and impact</h4>
        <div class="clause"><span>4.1</span><div>What are the financial/resource implications?
          <div class="clause"><span>i)</span><p>This budget is to be funded solely from Playground Funding.</p></div>
          <div class="clause"><span>ii)</span><p><mark>We estimate that £140,000 will be spent on Droitwich Lido, £65,000 on Vines Park and £65,000 on Woodmans Rise.</mark> These are estimated costs and any changes to the planned dispersal of funds will be reported to MHCLG in line with their requirements.</p></div>
          <div class="clause"><span>iii)</span><p>The projects will be implemented by the site-relevant Parks Officer and Senior Parks and Green Spaces Officer.</p></div>
          <div class="clause"><span>iv)</span><p>Relevant Procurement rules will be followed when engaging contractors to undertake the works.</p></div>
        </div></div>
      </div>
    </div>
  </div>
</section>

<section class="problem column">
  <h2 class="t44 centred"><span>UK public data is scattered,</span> <span>messy, and time consuming to read.</span> <span>Govbase fixes that.</span></h2>
  <div class="window">{DOTS}
    <button class="pause" type="button" aria-label="Stop the moving cards">{PAUSE}</button>
    <div class="talk">
      <p class="you">You</p>
      <p class="bubble">What happens to these libraries?</p>
      <p class="agent">{DARK}Your agent</p>
      <p class="says">I’ll read the library papers of Thurrock, Chichester and Staffordshire.</p>
      <p class="used">Used the Govbase MCP server {NEXT}</p>
      <p>Got 3 papers. This is what each one says.</p>
    </div>
    <div class="belt"><ul>{"".join(belt_card(c, False) for c in BELT)}{"".join(belt_card(c, True) for c in BELT * 2)}</ul></div>
  </div>
</section>

{inside}

<section class="asks-block column" id="ask">
  <h2 class="t44 centred">Ask one question. Go deeper.</h2>
  <p class="lead centred">Ask about something as simple as bus fares, and your agent also finds papers on other related topics like transport costs.</p>
  <ul class="asks">{"".join(f'<li><p class="ask-text">{e(a)}</p><p class="ask-more" id="more-{i}" hidden>{e(b)}</p><div class="ask-end"><button class="icon copy" type="button" aria-label="Copy the question: {e(a)}">{COPY}</button><span class="done" role="status"></span><button class="icon expand" type="button" aria-expanded="false" aria-controls="more-{i}" aria-label="How the agent finds it">{DOWN}</button></div></li>' for i, (a, b) in enumerate(ASKS))}</ul>
</section>

<section class="quote column" aria-labelledby="examples">
  <p class="step" id="examples">Real-life examples</p>
  <div class="quotes">
    <button class="quote-move" type="button" aria-label="The example before" hidden>{LEFT}</button>
    {"".join(f'<figure{" class=is-shown" if n == 0 else ""}><blockquote class="t56 centred">“{e(words)}”</blockquote><div class="quote-pic" aria-hidden="true">{icon}</div><figcaption class="centred"><b>{where}</b><span>From a paper of <a href="{url}">{e(who)}</a>, {day}</span></figcaption></figure>' for n, (words, icon, where, url, who, day) in enumerate(QUOTES))}
    <button class="quote-move" type="button" aria-label="The next example" hidden>{RIGHT}</button>
  </div>
  <div class="quote-dots" role="group" aria-label="Choose an example" hidden>
    {"".join(f'<button class="dot" type="button" aria-label="Example {n + 1} of {len(QUOTES)}"{" aria-current=true" if n == 0 else ""}><span></span></button>' for n in range(len(QUOTES)))}
  </div>
  <p class="hidden-label" role="status"></p>
</section>

<section class="when column">
  <h2 class="t44 centred">Keep up with what<br> UK institutions publish.</h2>
  <div class="when-grid">
    <div class="when-card is-wide">
      <div class="when-text"><h3 class="t24">Papers from hundreds of<br> UK institutions, in one place</h3><p>Each one publishes on its own website. Govbase collects the papers, so your agent only has to look in one place.</p></div>
      <div class="flow">
        <ul><li><i aria-hidden="true">{DATE}</i>Agendas<span>What will be decided</span></li><li><i aria-hidden="true">{FILE}</i>Reports<span>Why, and at what cost</span></li><li><i aria-hidden="true">{TICK}</i>Minutes<span>What was decided</span></li></ul>
        <svg viewBox="0 0 80 240" preserveAspectRatio="none" aria-hidden="true"><path d="M0 38C50 38 30 120 80 120M0 120H80M0 202C50 202 30 120 80 120"/></svg>
        <div class="hub"><svg viewBox="0 0 32 32" role="img" aria-label="Govbase"><rect x="7" y="8" width="18" height="3.5" fill="#fff"/><rect x="7" y="14.25" width="18" height="3.5" fill="#ffe45c"/><rect x="7" y="20.5" width="11" height="3.5" fill="#fff"/></svg></div>
        <svg viewBox="0 0 80 240" preserveAspectRatio="none" aria-hidden="true"><path d="M0 120H80"/></svg>
        <div class="chip">Your agent<span>An answer, with the link</span></div>
      </div>
    </div>
    <div class="when-card is-daily"><div class="when-pic" aria-hidden="true"><div class="chip">Capital Programme<span>18 November 2026</span></div><div class="chip">Scrutiny Board<span>9 November 2026</span></div><div class="chip">Strategic Planning Panel<span>3 November 2026</span></div></div><div><h3 class="t24">Updated daily with new publications</h3><p>Govbase looks for new papers every day. Ask your agent what is new.</p></div></div>
  </div>
</section>

<section class="setup narrow" id="set-up">
  <h2 class="t44 centred">Two steps to set it up.</h2>
  <ol class="setup-steps">
    <li><span class="step">Step 1</span><div><h3 class="t24">Make your account</h3><p>Sign in with Google or Microsoft, and choose a plan.</p>{JOIN}</div></li>
    <li><span class="step">Step 2</span><div><h3 class="t24">Add Govbase to your AI tool</h3><p>These tools can use an MCP server. Add the address once, and your agent does the rest.</p><ul class="tools">{"".join(f'<li><a href="{part(name)}">{tool(name)}</a></li>' for name in TOOLS)}<li><a href="/docs/#ai-tools">{tool("See all")}</a></li></ul></div></li>
  </ol>
</section>

<section class="answers narrow" id="questions">
  <h2 class="t56 centred">Questions and answers</h2>
  <div class="answers-list">{"".join(f"<details{' open' if i == 0 else ''}><summary>{e(q)}{DOWN}</summary>{''.join(f'<p>{p}</p>' for p in a)}</details>" for i, (q, a) in enumerate(ANSWERS))}</div>
</section>

<section class="last">
  <div aria-hidden="true">{"".join(f'<span class="tile{more}" style="--x:{x};--y:{y};background:{bg};color:{ink}">{icon}</span>' for x, y, bg, ink, more, icon in TILES)}</div>
  <div class="last-text">
    <h2 class="t56">Unlock intelligence, knowledge<br> and actionable insights</h2>
    <p class="lead">{CALL_TEXTS[0]}<br> {CALL_TEXTS[1]}</p>
    <div class="pair">{JOIN}<a class="button is-line" href="/articles/">Read the articles {ARROW}</a></div>
  </div>
</section>
"""

ARTICLES = [
    ("droitwich-playgrounds", "Droitwich could get a new playground and two better ones", "Wychavon District Council", "The council has £270,000 from the government for three sites, and a report names each one.", "2026-12-24", "24 December 2026"),
    ("tilbury-library", "Tilbury Library could get a café and a low-cost food pantry", "Thurrock Council", "Cabinet is asked to award the contract. The work is planned to start in December 2026 and end by May 2027.", "2026-12-23", "23 December 2026"),
    ("minerva-heights-library", "A small self-service library is planned for Minerva Heights", "Chichester District Council", "Cabinet is asked to release £66,000 for a pilot that could be copied in other parts of the district.", "2026-12-22", "22 December 2026"),
    ("leeds-allotments", "What 991 people told Leeds about its allotments", "Leeds City Council", "Plot holders report high satisfaction. The survey also finds that maintenance and communication could be better.", "2026-12-21", "21 December 2026"),
    ("staffordshire-libraries", "Staffordshire writes rules for displays and events in libraries", "Staffordshire County Council", "The council says that the policy does not change how it chooses books.", "2026-12-20", "20 December 2026"),
]
def rows(items, tag, base):
    return '<ul class="rows">' + "".join(
        f'<li><time datetime="{iso}">{day}</time><div><{tag}><a href="/articles/{slug}/">{e(head)}</a></{tag}><p class="council">{e(council)}</p></div><p class="about">{e(about)}</p></li>'
        for slug, head, council, about, iso, day in items) + "</ul>"

listing = f'''
<div class="list-top"><h1>Articles</h1><p class="lead">News from the latest publications in the United Kingdom.</p></div>
{rows(ARTICLES, "h2", "")}
'''

DOC_TOOLS = [
    ("list_institutions", "Find the council", TILES[1][5], "#2563eb", "#fff", "Lists the councils and public bodies that have papers on Govbase.", "Nothing", "The name and the ID of each one"),
    ("list_meetings_by_institution", "Find the meeting", DATE, "#7a4df3", "#fff", "Lists the meetings of one council, with the newest first.", "The ID of the council. A first and a last date, if you want only some of the meetings", "The ID, the date and the title of each meeting, and how many papers it has"),
    ("list_papers_by_meeting", "Find the paper", FILE, "#8fe388", "#141414", "Lists the papers of one meeting, in the order of the agenda. It does not give the text.", "The ID of the meeting", "The ID and the title of each paper, and its place in the agenda"),
    ("get_paper", "Read the paper", TILES[2][5], "#ffd84a", "#141414", "Gives the text of one paper, one page at a time.", "The ID of the paper and the ID of the meeting", "The text of the page, the meeting, and the link to the council’s own copy"),
]
SERVER = "https://mcp.govbase.co.uk"
def run(line): return f"<pre><code>{line}</code></pre>"
HOW = {
    "ChatGPT": (["Open <a href=\"https://chatgpt.com/plugins\">the plugins page of ChatGPT</a> in your browser.", "Press the plus, then “Add custom MCP server”.", "Name it Govbase, and paste <code>" + SERVER + "</code> as the “Server URL”.", "Pick OAuth for the authentication. Press “I understand and want to continue”, then “Create as a plugin”.", "Install the plugin. In a new chat, type @ and pick Govbase."], "In ChatGPT Business, an admin or an owner must add it. In Business, Enterprise and Edu, it works only in the browser."),
    "Claude": (["Open <a href=\"https://claude.ai/customize/connectors\">the connectors page of Claude</a>.", "Press “+ Add”, then “Add custom connector”.", f"Paste <code>{SERVER}</code>, and press “Continue”.", "Check the name and the “Sign-in method”, then press “Add”.", "In a chat, press “+”, then “Connectors”, and turn on Govbase."], "On a Team or Enterprise plan, an owner adds it first, in “Organization settings”, then “Connectors”. After that, each person presses “Connect”."),
    "Claude Code": ([f"Run this command:{run(f'claude mcp add --transport http govbase {SERVER}')}", "Start Claude Code, type <code>/mcp</code>, pick Govbase and sign in.", "To check it, run <code>claude mcp list</code>."], "To use Govbase in all your projects, add <code>--scope user</code> to the first command."),
    "Codex": ([f"Run this command:{run(f'codex mcp add govbase --url {SERVER}')}", "To sign in, run <code>codex mcp login govbase</code>.", "To check it, run <code>codex mcp list</code>."], "In the Codex app, open “Settings”, then “MCP servers”. In your code editor, open the gear menu, then “MCP servers”."),
    "Gemini": ([f"Run this command:{run(f'gemini mcp add --transport http govbase {SERVER}')}", "Start Gemini CLI, and type <code>/mcp auth govbase</code> to sign in."], "These steps are for Gemini CLI, the Gemini tool that runs in a terminal. Google says that the Gemini app takes your own MCP server only in the United States."),
    "Grok": (["Open <a href=\"https://grok.com/connectors\">the connectors page of Grok</a>.", "Press “New Connector”, then “Custom”.", f"Paste <code>{SERVER}</code>, and pick OAuth for the authentication."], "On a Business or Enterprise plan, a team admin must set it up first."),
    "Microsoft Copilot": (["In Copilot Studio, open your agent, then “Tools”.", "Press “Add a tool”, “New tool”, then “Model Context Protocol”.", f"Give it a name and a description, and paste <code>{SERVER}</code>.", "Pick OAuth 2.0 for the authentication, and press “Create”.", "Press “Create a new connection”, then “Add to agent”."], "Copilot Studio is the Microsoft tool to build agents."),
}
assert list(HOW) == TOOLS
def how(name, mark=True):
    steps, more = HOW[name]
    own = f' id="{anchor(name)}"' if mark else ""
    return f'<h3{own}>{tool(name)}</h3><ol>{"".join(f"<li>{x}</li>" for x in steps)}</ol><p class="docs-more">{more}</p>'
ADDRESS = f'<div class="address"><code>{SERVER}</code><button class="button" type="button" data-copy>Copy</button></div>'
DOC_MENU = [("start", "Start"), ("ai-tools", "Add it to your AI tool"), ("sign-in", "Sign in"), ("tools", "The tools"), ("long-papers", "Long papers"), ("scanned-pages", "Scanned pages"), ("new-tools", "Ask for a new tool")]
TOOL_MENU = "<ul>" + "".join(f'<li><a href="#{anchor(name)}">{name}</a></li>' for name in TOOLS) + "</ul>"
MENU_SCRIPT = """<script>(menu => {
  const small = matchMedia("(max-width: 48rem)");
  const fit = () => { menu.open = !small.matches; };
  fit();
  small.addEventListener("change", fit);
  menu.addEventListener("click", event => { if (small.matches && event.target.closest("a")) menu.open = false; });
})(document.currentScript.previousElementSibling)</script>"""
docs = f'''
<div class="docs">
  <nav class="docs-menu" aria-label="On this page"><details open><summary>On this page{DOWN}</summary><ul>{"".join(f'<li><a href="#{i}">{e(t)}</a>{TOOL_MENU if i == "ai-tools" else ""}</li>' for i, t in DOC_MENU)}</ul></details>{MENU_SCRIPT}</nav>
  <div class="body">
    <h1>Docs</h1>
    <p class="standfirst">How your AI agent uses Govbase.</p>
    <h2 id="start">Start</h2>
    <p>Govbase is an MCP server. MCP stands for Model Context Protocol. It is a standard way for an AI agent to use a tool or a source of facts.</p>
    <p>Make your account. Then add the address of the server to your AI tool. You do this once.</p>
    <p>{JOIN}</p>
    <h2 id="ai-tools">Add it to your AI tool</h2>
    <p>This is the address of the server. It is the same for each AI tool.</p>
    {ADDRESS}
    <div class="docs-how">{"".join(f"<section>{how(name)}</section>" for name in TOOLS)}</div>
    <p>Then ask your first question, such as “What did my council decide about parks?”</p>
    <h2 id="sign-in">Sign in</h2>
    <p>The first time your AI tool connects, it opens a page of Govbase in your browser. Sign in with Google or Microsoft, then press “Allow”. Your AI tool never sees a password.</p>
    <h2 id="tools">The tools</h2>
    <p>Your agent has four tools to read papers. Each one gives the ID that the next one needs.</p>
    <ol class="docs-tools">{"".join(f'<li><span class="docs-icon" aria-hidden="true" style="background:{bg};color:{ink}">{icon}</span><div><h3>{e(t)}</h3><code>{name}</code><p>{e(what)}</p><dl><dt>It needs</dt><dd>{e(needs)}.</dd><dt>It gives back</dt><dd>{e(gives)}.</dd></dl></div></li>' for name, t, icon, bg, ink, what, needs, gives in DOC_TOOLS)}</ol>
    <h2 id="long-papers">Long papers</h2>
    <p>Some papers are very long. A few have more than 100,000 words. So <code>get_paper</code> gives one page at a time, and your agent can stop when it has what it needs.</p>
    <h2 id="scanned-pages">Scanned pages</h2>
    <p>Some papers have pages that are pictures of paper. Govbase reads the words in the picture and adds them to the text.</p>
    <h2 id="new-tools">Ask for a new tool</h2>
    <p>When the four tools are not enough, your agent can ask us for a new one with <code>request_tool</code>. The request has your email address with it, so that we can ask you about it.</p>
  </div>
</div>
'''

slug, head, council, about, iso, day = ARTICLES[0]
article = f'''
<article>
  <header class="article-top">
    <p class="article-council">{e(council)}</p>
    <h1>{e(head)}</h1>
    <p class="standfirst">{e(about)}</p>
    <p class="article-dates">Published <time datetime="{iso}">{day}</time></p>
  </header>
  <div class="article-grid">
    <div class="body">
      <p>Wychavon District Council plans to build one new playground in Droitwich and to refurbish two others. The money, £270,000, comes from the government’s Playground Fund.</p>
      <p>A report to the council’s Executive Board on 18 November 2026 names the three sites and gives an estimated cost for each one.</p>
      <h2>Where the money would go</h2>
      <ul><li>Droitwich Lido, refurbished: £140,000</li><li>Vines Park, refurbished: £65,000</li><li>Woodmans Rise, a new playground: £65,000</li></ul>
      <p>The council says that these are estimates. It will report any change to the government.</p>
      <h2>Why Droitwich was chosen</h2>
      <p>The £18 million fund is for 66 communities in England. To choose them, the government looked at how many children live in low-income homes, how many children share each playground, how large the playgrounds are, and how far children must travel to reach one.</p>
      <h2>What happens next</h2>
      <p>The report asks the Executive Board to recommend that the full council adds the money to its capital programme, its plan for large spending. Half of the money is for 2026/27 and half is for 2027/28.</p>
      <p>The council has already asked people near Woodmans Rise what kind of playground they want. It says that it will also ask people about the plans for Droitwich Lido and Vines Park.</p>
    </div>
    <aside class="source-card"><h2>Source</h2><a href="http://mgov.wychavon.gov.uk/documents/s71860/document.pdf">Playground Fund</a><p>Executive Board, 18 November 2026</p></aside>
  </div>
</article>
<section class="offer"><div><h2>Ask your own AI agent to deep dive on this topic</h2><p>{" ".join(CALL_TEXTS)}</p></div>{JOIN}</section>
<section class="more"><h2>More articles</h2>{rows(ARTICLES[1:4], "h3", "../")}</section>
'''


WALL = [TILES[i % len(TILES)] for i in (0, 4, 8, 1, 9, 5, 2, 6, 10, 3, 7, 11, 5, 0, 8, 4, 1, 9, 6, 2, 11, 10, 3, 7, 8, 5, 1, 0, 4, 6)]
wall = f'<div class="wall" aria-hidden="true"><div>{"".join(f"<i style='background:{x[2]};color:{x[3]}'>{x[5]}</i>" for x in WALL)}</div></div>'
NEWS = P('<path d="M7 9h23v26H11a4 4 0 0 1-4-4zM30 18h7v13a3.5 3.5 0 0 1-7 0M13 16h11M13 23h11M13 30h7"/>')
LOOK = P('<circle cx="19" cy="19" r="11"/><path d="M27.5 27.5L37 37"/>')
CASE = P('<path d="M7 15h30v21H7zM16 15V8h12v7M7 25h30"/>')
SHOUT = P('<path d="M7 18v9h7l17 8V10l-17 8zM14 27v9h6v-6M37 19v7"/>')
STAR = P('<path d="M22 6l5 10.5 11.5 1.5-8.5 8 2.2 11.5L22 32l-10.2 5.5L14 26l-8.5-8L17 16.5z"/>')
DOTS = P('<path stroke-width="5" d="M11 22h.1M22 22h.1M33 22h.1"/>')
CLOCK = P('<circle cx="22" cy="22" r="15"/><path d="M22 13v9l6 4"/>')
BRANCH = P('<path d="M22 14v8M10 30v-4h24v4M22 22v8"/><circle cx="22" cy="10" r="4"/><circle cx="10" cy="34" r="4"/><circle cx="22" cy="34" r="4"/><circle cx="34" cy="34" r="4"/>')
BELL = P('<path d="M9 32h26l-3-5v-8a10 10 0 0 0-20 0v8zM18 37h8M22 9V6"/>')
HEART = P('<path d="M22 36S7 27 7 17a8 8 0 0 1 15-4 8 8 0 0 1 15 4c0 10-15 19-15 19z"/>')
OFFICE = P('<path d="M10 37V7h24v30M6 37h32M17 15h2M25 15h2M17 22h2M25 22h2M19 37v-7h6v7"/>')
TOWER = P('<path d="M14 37V14l8-9 8 9v23M9 37h26M14 27h16"/><circle cx="22" cy="19" r="3"/>')
SHIELD = P('<path d="M22 6l14 5v10c0 9-6 14-14 17-8-3-14-8-14-17V11z"/>')
CAP = P('<path d="M4 17l18-8 18 8-18 8zM12 21v9c3 4 17 4 20 0v-9M40 17v11"/>')
SCALES = P('<path d="M22 7v29M14 36h16M10 12h24M10 12L5 24a5 5 0 0 0 10 0zM34 12l-5 12a5 5 0 0 0 10 0z"/>')
TALK = P('<path d="M7 9h30v20H21l-8 7v-7H7zM15 19h14"/>')
BARS = P('<path d="M7 37h30M12 31V20M22 31V8M32 31V15"/>')
COUNCIL, BOOK, HOUSE = TILES[1][5], TILES[2][5], TILES[8][5]
OTHER = ("other", "Something else", DOTS)
TOOL_VALUES = ["chatgpt", "claude", "claude-code", "codex", "gemini", "grok", "copilot"]
PAINT = [("#2563eb", "#fff"), ("#ffd84a", "#141414"), ("#7a4df3", "#fff"), ("#f2662a", "#141414"), ("#8fe388", "#141414"), ("#ef3f56", "#fff"), ("#3d5a80", "#fff")]
ASKED = [
    ("role", "What is your role?", "Pick the one closest to what you do.", [("journalist", "Journalist", NEWS), ("research", "Researcher or analyst", LOOK), ("public", "Public sector", COUNCIL), ("property", "Property or planning", HOUSE), ("gtm", "GTM", CASE), ("charity", "Charity, union or trade body", SHOUT), ("affairs", "Public affairs", TALK), OTHER]),
    ("institution", "What institution are you most interested in?", "Today, Govbase has councils. Your answer tells us what to add next.", [("council", "Council", COUNCIL), ("nhs", "NHS", HEART), ("department", "Government department", OFFICE), ("parliament", "Parliament", TOWER), ("police", "Police or fire service", SHIELD), ("education", "School or university", CAP), ("regulator", "Regulator", SCALES), OTHER]),
    ("tool", "What AI tool are you using?", "Pick the one you use most.", [(value, name, ICONS[name]) for value, name in zip(TOOL_VALUES, TOOLS, strict=True)] + [OTHER]),
    ("use", "What will you use Govbase for?", "Pick the main one.", [("news", "Write news stories", NEWS), ("policy", "Study a policy", BOOK), ("learn", "Learn from other institutions", COUNCIL), ("building", "Follow building plans", HOUSE), ("leads", "Find sales leads", CASE), ("issue", "Follow an issue", SHOUT), ("clients", "Advise my clients", TALK), OTHER]),
    ("help", "What feature is useful to you?", "Some of these do not exist yet. Your answer tells us what to build first.", [("ideas", "Get newsworthy source material daily", STAR), ("search", "Search every paper by topic", LOOK), ("compare", "Compare decisions across institutions", BARS), ("time", "Follow one issue over time", CLOCK), ("next", "See what institutions will decide next", DATE), ("across", "Follow a policy across government", BRANCH), ("alert", "Be alerted about my topic", BELL), OTHER]),
]
def choice(name, place, item):
    value, label, icon = item
    bg, ink = ("#e4e4da", "#141414") if value == "other" else PAINT[place % len(PAINT)]
    return f'<label class="choice"><input type="radio" name="{name}" value="{value}" required><span class="choice-icon" aria-hidden="true" style="--paint:{bg};--on:{ink}">{icon}</span><span>{e(label)}</span></label>'
def asked(number, item):
    name, title, more, items = item
    own = f'<div class="own"><label for="{name}-own">Tell us in your own words</label><input id="{name}-own" name="{name}-own" maxlength="200" autocomplete="off"></div>' if OTHER in items else ""
    note = f'<p class="asked-more" id="{name}-more">{e(more)}</p>' if more else ""
    described = f' aria-describedby="{name}-more"' if more else ""
    return f'<fieldset class="asked is-{len(items)}" data-step="{number}"{described}><legend tabindex="-1"><h1>{e(title)}</h1></legend>{note}<div class="choices">{"".join(choice(name, i, c) for i, c in enumerate(items))}</div>{own}</fieldset>'
welcome = page_head("Welcome | Govbase", "Five quick questions about you.").replace("/site.js", "/welcome.js") + f"""<div class="enter welcome" data-now="1">
<main class="enter-main">
  <div class="welcome-head">
    <span class="brand">{DARK}Govbase</span>
    <p>{TICK}You are signed in</p>
  </div>
  <form class="enter-box welcome-form" method="post">
    <div class="steps"><p>Question <b>1</b> of {len(ASKED)}</p><ol aria-hidden="true">{"<li></li>" * len(ASKED)}</ol></div>
    <script>{{ const page = document.documentElement; page.classList.add("has-script"); addEventListener("load", () => {{ if (!document.querySelector(".welcome-form").noValidate) page.classList.remove("has-script"); }}); }}</script>
    {"".join(asked(i, q) for i, q in enumerate(ASKED, 1))}
    <p class="welcome-note" role="status"></p>
    <div class="welcome-end">
      <button class="button is-line" type="button" data-back>Back</button>
      <button class="button" data-next>Next</button>
    </div>
    <p class="small">We keep your answers with your email address, to learn who needs Govbase. <a href="/privacy/">Privacy</a></p>
  </form>
</main>
{wall}
</div>
</body>
</html>
"""

GO = {"home": f'<a class="brand" href="/" aria-label="Govbase, home">{DARK}Govbase</a>'}
PLAIN_LOGO = f'<span class="brand">{DARK}Govbase</span>'
def step(title, description, body):
    return page_head(f"{title} | Govbase", description).replace("/site.js", "/join.js") + body + "</body>\n</html>\n"
def mock(text): return f'<p class="mock"><b>Design only.</b> {text}</p>'

COMPANIES = [
    ("Google", '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>'),
    ("Microsoft", '<svg viewBox="0 0 21 21" aria-hidden="true"><path fill="#F25022" d="M1 1h9v9H1z"/><path fill="#7FBA00" d="M11 1h9v9h-9z"/><path fill="#00A4EF" d="M1 11h9v9H1z"/><path fill="#FFB900" d="M11 11h9v9h-9z"/></svg>'),
]
def enter():
    title = "Get started or sign in"
    return step(title, "Get started with Govbase, or sign in, with Google or Microsoft.", f"""<div class="enter">
<main class="enter-main">
  {GO["home"]}
  <div class="enter-box">
    <h1 tabindex="-1">{title}</h1>
    <p class="lead">We’ll use this to connect your AI agents to Govbase.</p>
    <div class="companies">{"".join(f'<button class="company" type="button" data-company="{name}">{mark}Sign in with {name} <span class="last-used" data-last="{name}" hidden>Last used</span></button>' for name, mark in COMPANIES)}</div>
    <p class="small">New accounts are subject to our <a href="/terms/">terms &amp; conditions</a> and <a href="/privacy/">privacy policy</a>.</p>
  </div>
</main>
{wall}
</div>
<dialog class="ask-box" aria-labelledby="company-title">
  <h2 id="company-title">The page of <span data-from>Google</span> opens here</h2>
  <p>This is a design, so nobody signs in. On the real site, you sign in on the page of <span data-from>Google</span>, and then you come back. Go on as:</p>
  <div class="pair"><button class="button" type="button" data-new>A new person</button><button class="button is-line" type="button" data-known>A person with an account</button></div>
  <button class="link" type="button" data-no>Go back</button>
</dialog>
""")

YEARLY, QUARTERLY, MONTHLY = (f"£{n} <small>a month</small>" for n in (49, 69, 79))
def ways(year, quarter, month): return f'<span data-for="year">{year}</span><span data-for="quarter" hidden>{quarter}</span><span data-for="month" hidden>{month}</span>'
OPTIONS = f"""      <div class="plan-options" role="radiogroup" aria-label="How to pay">
        <label class="option"><input type="radio" name="plan" value="year" checked><span><b>Yearly</b><em class="option-label">Introductory offer</em> Save £30 a month (38%)</span><strong><s><span class="hidden-label">After the offer: </span>£59</s> <span class="hidden-label">Now: </span>{YEARLY}</strong></label>
        <label class="option"><input type="radio" name="plan" value="quarter"><span><b>Quarterly</b>Save £10 a month (13%)</span><strong>{QUARTERLY}</strong></label>
        <label class="option"><input type="radio" name="plan" value="month"><span><b>Monthly</b>Cancel anytime</span><strong>{MONTHLY}</strong></label>
      </div>
"""
BILLED = f"""      <p aria-live="polite">{ways("£588 billed annually", "£207 billed quarterly", "Billed monthly")}</p>
"""
yellow_wall = wall.replace("#ffd84a", "#c9b8ff")
free = step(FREE_LABEL, "Try Govbase free with papers from 2023. You do not need a card.", f"""<div class="enter plan-page">
<main class="enter-main">
  {PLAIN_LOGO}
  <div class="enter-box">
    <h1 tabindex="-1">{FREE_LABEL}</h1>
    <ul class="ticks plan-gets"><li>{TICK}Papers from meetings in 2023</li><li>{TICK}Every tool</li><li>{TICK}No end date</li></ul>
    <div class="plan-pay">
      <p class="plan-price">£0</p>
      <p>You do not need a card.</p>
      <button class="button" type="button" data-start-free>Start for free</button>
    </div>
    <p class="plan-other">Do you need newer papers? <a href="/plan/">See the full plan</a></p>
  </div>
</main>
{yellow_wall}
</div>
<dialog class="ask-box" aria-labelledby="stripe-title">
  <h2 id="stripe-title">Stripe’s page opens here</h2>
  <p>This is a design, so there is no order. On the real site, you leave Govbase and confirm an order of £0 on Stripe’s own page. You do not need a card.</p>
  <div class="pair"><button class="button" type="button" data-yes>Go on as if you confirmed</button><button class="button is-line" type="button" data-no>Go back</button></div>
</dialog>
""")
plan = step("Choose a plan", "Get every paper on Govbase from £49 a month.", f"""<div class="enter plan-page">
<main class="enter-main">
  {PLAIN_LOGO}
  <div class="enter-box">
    <h1 tabindex="-1"><span data-use>Start</span> with Govbase</h1>
    <ul class="ticks plan-gets"><li>{TICK}Updated daily with new publications</li><li>{TICK}Search every paper by topic, not just exact words</li><li>{TICK}Papers from hundreds of UK institutions, in one place</li><li>{TICK}Be alerted when a topic is mentioned</li></ul>
    <form class="plan-pay" data-full method="post">
{OPTIONS}{BILLED}      <button class="button">Go to payment</button>
    </form>
    <p class="plan-other">{FREE_QUESTION} <a href="/free/">{FREE_LABEL}</a></p>
  </div>
</main>
{yellow_wall}
</div>
<dialog class="ask-box" aria-labelledby="stripe-title">
  <h2 id="stripe-title">Stripe’s page opens here</h2>
  <p>This is a design, so nothing is paid. On the real site, you leave Govbase and pay {ways("£588", "£207", "£79")} on Stripe’s own page.</p>
  <div class="pair"><button class="button" type="button" data-yes>Go on as if you paid</button><button class="button is-line" type="button" data-no>Go back</button></div>
</dialog>
""")


def field(name, label, kind, value, more):
    return f"""<div class="row" data-row="{name}">
      <div class="row-now"><div><h3>{label}</h3><p data-value>{value}</p></div><button class="button is-line" type="button" data-edit><span data-verb>Change</span><span class="hidden-label"> your {label.lower()}</span></button></div>
      <form method="post" hidden><label for="{name}">{label}</label><input id="{name}" name="{name}" type="{kind}" autocomplete="{name}" required aria-describedby="{name}-note"><p class="wrong" id="{name}-note" role="status"></p>{more}<div class="pair"><button class="button">Save</button><button class="button is-line" type="button" data-stop>Go back</button></div></form>
    </div>"""
account = f"""
<div class="account">
  <h1>Your account</h1>
  <p class="account-news" role="status" data-news></p>
  <section class="connect">
    <h2 class="hidden-label" id="tool-title">Your AI tool</h2>
    <select aria-labelledby="tool-title" data-tool><option value="">Pick your AI tool</option>{"".join(f'<option value="{picked(name)}">{name}</option>' for name in TOOLS)}</select>
    <p>Pick your AI tool, copy this address, then follow the steps.</p>
    {ADDRESS}
    <div class="body"><div class="docs-how">{"".join(f'<section data-steps="{picked(name)}" hidden>{how(name, False)}</section>' for name in TOOLS)}</div></div>
  </section>
  <section class="rows-box">
    <h2>Personal details</h2>
    {field("name", "Name", "text", "Sam Lee", "")}
    <div class="row"><div class="row-now"><div><h3>Email address</h3><p>sam@example.com, from your <span data-from>Google</span> account</p></div></div></div>
  </section>
  <section class="rows-box">
    <h2>Your plan</h2>
    <div class="row" data-when="free"><div class="row-now"><div><h3>Free</h3><p>Papers from 2023 only. <a href="/plan/">Upgrade to get every paper</a> and these features:</p></div><a class="button" href="/plan/">Upgrade now</a></div><ul class="ticks"><li>{TICK}Updated daily with new publications</li><li>{TICK}Search every paper by topic, not just exact words</li><li>{TICK}Papers from hundreds of UK institutions, in one place</li><li>{TICK}Be alerted when a topic is mentioned</li></ul></div>
    <div class="row" data-when="paid" hidden><div class="row-now"><div><h3>Full plan</h3><p>{ways("£588 each year.", "£207 every three months.", "£79 each month.")} The next payment is on <span data-next>the same day</span>.</p></div><button class="button is-line" type="button" data-cancel>Cancel plan</button></div></div>
    <div class="row" data-when="paid" hidden><div class="row-now"><div><h3>How you pay</h3><p data-way>Card</p></div><button class="button is-line" type="button" data-way-change>Change<span class="hidden-label"> how you pay</span></button></div></div>
    <div class="row" data-when="ended" hidden><div class="row-now"><div><h3>Your plan is cancelled</h3><p>You have every paper until <span data-next>the last day</span>. After that, you have the free papers from 2023. We will not take another payment.</p></div><button class="button" type="button" data-keep>Keep my plan</button></div></div>
  </section>
</div>
<dialog class="ask-box" aria-labelledby="stripe-title">
  <h2 id="stripe-title">Stripe’s page opens here</h2>
  <p>This is a design, so nothing changes. On the real site, you leave Govbase and <span data-does></span> on Stripe’s own page.</p>
  <div class="pair"><button class="button" type="button" data-yes>Go on as if you did</button><button class="button is-line" type="button" data-no>Go back</button></div>
</dialog>
"""

CROSS = P('<path d="M12 12l20 20M32 12L12 32"/>')
def allow(name, back, path):
    known = name in TOOLS
    short = name if known else "this tool"
    can = f"Allow {short}"
    who = "" if known else f'<p class="allow-who">The tool calls itself <b>{e(name)}</b>. We do not know this tool.</p>'
    if back == "localhost":
        after = f"After this, you go back to {name} on your computer (<b>localhost</b>). We cannot check that it is really {name}, so press “{can}” only if you started this yourself."
    elif known:
        after = f"After this, you go back to <b>{back}</b>. Press “{can}” only if you started this in {name}."
    else:
        after = f"After this, you go back to <b>{back}</b>. Press “{can}” only if you know this address and you started this yourself."
    return step(f"Connect {name if known else 'an AI tool'}", "An AI tool asks to use your Govbase account.", f"""<div class="enter allow-page">
<main class="enter-main">
  {PLAIN_LOGO}
  <div class="enter-box allow" data-tool="{e(short)}">
    <section data-ask>
      <h1 tabindex="-1">Connect {name if known else "an AI tool"} to Govbase</h1>
      <p class="lead">You are signed in as <b>sam@example.com</b>. <a href="/join/">Use another account</a></p>
      {who}<ul class="ticks"><li>{TICK}Can read the papers on Govbase</li><li>{TICK}Can send us a request for a new tool</li><li>{CROSS}Cannot see or change your details</li><li>{CROSS}Cannot see or change your plan or payments</li></ul>
      <div class="companies"><button class="company is-dark" type="button" data-yes>{ICONS[name] if known else ""}{can}</button><button class="company" type="button" data-no>Do not allow</button></div>
      <p class="small">{after}</p>
    </section>
    <section data-end hidden>
      <h1 tabindex="-1" data-end-title></h1>
      <p class="lead" data-end-text></p>
      <div class="companies"><a class="company" href="{path}">See the page again</a><a class="company" href="/account/">Go to your account</a></div>
      {mock(f"The real page goes back to {short} by itself.")}
    </section>
  </div>
</main>
{wall}
</div>
""")
BACK = {"ChatGPT": "chatgpt.com", "Claude": "claude.ai", "Claude Code": "localhost", "Codex": "localhost", "Gemini": "localhost", "Grok": "grok.com", "Microsoft Copilot": "copilotstudio.microsoft.com"}

write("free/index.html", free)
write("join/index.html", enter())
write("plan/index.html", plan)
write("account/index.html", page("Your account | Govbase", "Your Govbase account.", account, "account", right='<a class="button is-soft" href="/" data-leave>Sign out</a>').replace("</body>", '<script src="/join.js" defer></script>\n</body>'))
write("allow/index.html", allow("Claude", BACK["Claude"], "/allow/"))
for name in TOOLS:
    if name != "Claude":
        write(f"allow/{anchor(name)}/index.html", allow(name, BACK[name], f"/allow/{anchor(name)}/"))
write("allow/unknown/index.html", allow("Paper Reader", "paper-reader.example", "/allow/unknown/"))
write("welcome/index.html", welcome)
write("index.html", page("Govbase: papers from UK institutions for your AI agent", "Govbase is an MCP server that lets your AI agent read the meetings and papers of UK institutions.", landing, "home", True))

def gap(text): return f"<mark>[{text}]</mark>"
LEGAL_DAY = "26 December 2026"
COMPANY = gap("name of the company")
COMPANY_NUMBER = gap("company number")
COMPANY_ADDRESS = "128 City Road, London EC1V 2NX"
CONTACT = "support@govbase.co.uk"
VAT = "The price includes VAT"
COMPANY_LAW = "England and Wales"

def legal(title, about, parts):
    menu = "".join(f'<li><a href="#{i}">{e(name)}</a></li>' for i, name, _ in parts)
    text = "".join(f'<h2 id="{i}">{e(name)}</h2>{words}' for i, name, words in parts)
    return f'''
<div class="docs">
  <nav class="docs-menu" aria-label="On this page"><details open><summary>On this page{DOWN}</summary><ul>{menu}</ul></details>{MENU_SCRIPT}</nav>
  <div class="body">
    <h1>{title}</h1>
    <p class="standfirst">{about} Last changed on {LEGAL_DAY}.</p>
    {mock("A lawyer checked the words on 26 December 2026. The yellow parts wait for an answer. The real page does not have this box.")}
    {text}
  </div>
</div>
'''

WHO = f"<p>Govbase is a service of {COMPANY}, company number {COMPANY_NUMBER}. Our address is {COMPANY_ADDRESS}. You can write to us at {CONTACT}.</p>"

privacy = legal("Privacy policy", "What we know about you, why we keep it, and what you can ask us to do.", [
    ("who", "Who we are", f"""{WHO}
<p>Personal data is any information about you. We decide how we use yours, so the law calls us the “controller”.</p>"""),
    ("what", "What we keep about you", """<ul>
<li><b>Your account.</b> Your name, your email address and a fixed ID number. They come from Google or Microsoft when you sign in. We never see your password.</li>
<li><b>Your answers when you join.</b> Your role, the institution you are most interested in, what you use Govbase for, the feature that is useful to you, and your AI tool.</li>
<li><b>Your plan and payments.</b> Your plan, its price and dates, and how you pay, such as the last four numbers of a card. Stripe takes the payment. We never see your full card number.</li>
<li><b>How your AI tool uses Govbase.</b> Which part of Govbase it used, when, how long it took and how much it read.</li>
<li><b>The AI tools that you allowed.</b> We keep a list of the AI tools that you allowed to use your account, and when you allowed each one.</li>
<li><b>Your alerts.</b> The topics that you ask us to watch.</li>
<li><b>Your requests and messages.</b> What you or your AI agent ask us for, with your name and email address, so that we can answer you.</li>
<li><b>Technical logs.</b> A log is a list of what our computers did. It can hold the page that you opened, the time, your type of browser and your IP address, which is the number of your internet connection.</li>
</ul>"""),
    ("why", "Why we use it", """<p>The law says that we need a reason for each use.</p>
<ul>
<li><b>To give you Govbase.</b> We use your account, your plan and your alerts. The reason is our contract with you.</li>
<li><b>To take payments and keep our accounts.</b> The reasons are our contract with you, and the tax law that tells us to keep records.</li>
<li><b>To decide what to build next.</b> We use your answers, your requests and how your AI tool uses Govbase. The reason is our “legitimate interest”, which means a fair need of our own. Here, it is to make Govbase better.</li>
<li><b>To keep Govbase safe and working.</b> We use the logs, and how your AI tool uses Govbase. The reason is our legitimate interest in a safe service.</li>
<li><b>To write to you about your account.</b> For example, before your plan renews. The reasons are our contract with you, and the law.</li>
</ul>
<p>You do not have to give us your data. But without your name, your email address and your ID number, we cannot make your account.</p>"""),
    ("shared", "Who else gets it", """<p>Your data goes to:</p>
<ul>
<li>the companies that run our website and keep our database</li>
<li>the company that takes your payments, which also uses some data for its own reasons, such as to stop fraud</li>
<li>the company that signs you in, which then knows that you use Govbase</li>
<li>the company that sends our email</li>
<li>the police, a court or another authority, when the law says that we must give it</li>
</ul>
<p>The company behind your AI tool gets your questions and the papers that it reads for you. You choose that tool, and its own privacy policy applies.</p>"""),
    ("where", "Where we keep it", """<p>Our database of accounts is in the European Union. The companies above can also use your data in other countries, such as the United States.</p>
<p>UK law allows this only when your data stays protected. So we use a country that the UK government has approved, or a contract with terms that the UK’s data protection regulator has approved. You can ask us for a copy of those terms.</p>"""),
    ("how-long", "How long we keep it", """<ul>
<li><b>Your account, your answers and your alerts:</b> while you have an account, and up to six years after you close it.</li>
<li><b>Records of payments:</b> six years after the end of the financial year, because of tax law.</li>
<li><b>Each use by your AI tool:</b> up to six years.</li>
<li><b>Requests and messages:</b> up to six years.</li>
<li><b>Technical logs:</b> up to six years.</li>
</ul>
<p>You can <a href="#rights">ask us to delete your data</a> sooner.</p>"""),
    ("cookies", "Cookies", """<p>A cookie is a small text that a website keeps in your browser. We use four:</p>
<ul>
<li>One keeps you signed in for 30 days.</li>
<li>One lasts 10 minutes, and keeps you safe while you sign in.</li>
<li>One remembers for one year if you used Google or Microsoft the last time, so that we can show you.</li>
<li>One remembers for 30 minutes which AI tool asked to connect, while you sign in.</li>
</ul>
<p>We need the first two and the fourth to sign you in.</p>
<p>The pages of Google, Microsoft and Stripe have their own cookies.</p>"""),
    ("named", "People named in the papers", f"""<p>Institutions publish their papers on their own websites. We copy the papers from there. A paper can name a person, such as a councillor, a member of staff or somebody who spoke at a meeting.</p>
<p>We keep these papers so that people can find and read them, and we write articles about some of them. The reason is our legitimate interest, and that of the public, in papers that are easy to find and check.</p>
<p>The people who use Govbase get the papers through their AI tools. The companies that keep the papers for us, and the AI companies that help us write the articles, get them too. We keep a paper for as long as it is useful to the public.</p>
<p>If a paper or an article names you, and you want us to change it or take it down, write to {CONTACT} with the link. We cannot change the copy on the website of the institution. Only the institution can do that.</p>"""),
    ("rights", "Your rights", f"""<p>You can ask us to:</p>
<ul>
<li>give you a copy of your data</li>
<li>correct it</li>
<li>delete it</li>
<li>use it less, or stop for a time</li>
<li>stop a use that has our legitimate interest as its reason</li>
<li>give you your data in a file that you can take to another service</li>
</ul>
<p>You can change your name on <a href="/account/">your account page</a>. For the rest, or to close your account, write to {CONTACT}. Sometimes the law tells us to keep some data. Then we tell you what we keep, and why.</p>"""),
    ("complain", "Complain", f"""<p>If you think that we used your data in a wrong way, write to {CONTACT}. We look into it, and tell you the result.</p>
<p>You can also complain to the Information Commissioner’s Office, the UK’s data protection regulator, at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>"""),
])

terms = legal("Terms and conditions", "The agreement between you and us.", [
    ("who", "Who we are", WHO),
    ("agreement", "The agreement", """<p>These terms start when you make an account. You must be 18 or older.</p>
<p>If you use Govbase for a company or an institution, you agree to these terms for it. You must have the right to do that.</p>
<p>Our <a href="/privacy/">privacy policy</a> says how we use your data.</p>"""),
    ("service", "What you get", """<p>Govbase gives your AI tool the public papers of UK institutions. Your AI tool connects to Govbase, reads the papers and answers your questions.</p>
<p>The full plan opens every paper on Govbase. An account with no paid plan opens a part of them. The page where you choose says what you get.</p>"""),
    ("account", "Your account", f"""<p>You sign in with Google or Microsoft. Keep that account safe. If you think that somebody else uses your Govbase account, write to {CONTACT}.</p>
<p>An account is for one person. Do not share it.</p>"""),
    ("pay", "Pay for a plan", f"""<p>The page where you choose shows the price of each plan and how often you pay. You pay in pounds. {VAT}.</p>
<p><b>Your plan renews by itself.</b> We take the same price again at the end of each year, each three months or each month, until you cancel.</p>
<p>We email you a reminder at least every six months, and before each yearly payment.</p>
<p>You can change your plan on <a href="/account/">your account page</a>. A longer plan starts at once, and we take off the price of the time that you did not use. A shorter plan starts at the end of the time that you paid for.</p>
<p>If a payment fails, we can stop your full plan.</p>"""),
    ("cancel", "Cancel", f"""<p>You can cancel at any time on <a href="/account/">your account page</a>, or write to {CONTACT}. You do not have to say why.</p>
<p>You keep the full plan until the end of the time that you paid for. We take no more payments.</p>"""),
    ("change-your-mind", "Change your mind in 14 days", """<p>When you buy a plan, you have 14 days to change your mind. The days start on the day after you pay. A yearly plan gives you another 14 days each time it renews.</p>
<p>If you cancel in those 14 days, your plan ends at once and we give back all of that payment, also when you used Govbase. The money goes back to the card or account that you paid with, within 14 days.</p>"""),
    ("use", "What you may do", """<p>You may use Govbase for yourself and for your work. You may quote the papers and share the answers.</p>
<p>A paper belongs to the institution that published it, or to the person who made it. Many institutions let you use their papers under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence</a>, but not all. Check the rules of the institution before you publish a large part of a paper.</p>
<p>You may not:</p>
<ul>
<li>sell Govbase, or give other people a way to use it through your account</li>
<li>copy all of the papers on Govbase, or a large part of them</li>
<li>break or go around our limits or our security</li>
<li>use Govbase to harm or threaten a person, also a person whom a paper names</li>
<li>use Govbase to break the law</li>
</ul>"""),
    ("check", "Check the answers", """<p>Your AI tool writes the answers, and it can be wrong. Open the original paper before you use an answer for something important.</p>
<p>We copy the papers from the websites of the institutions. A paper can be late or missing, or the institution can change it after we copied it. When a page is a picture, some words that we read from it can be wrong.</p>
<p>AI helps us write our articles.</p>
<p>Govbase gives information. It does not give legal advice, financial advice or other professional advice. We are not a part of the government, and we do not speak for any institution.</p>"""),
    ("other-companies", "Your AI tool", """<p>Your AI tool comes from another company, and you need your own account there. Its terms apply to it. We do not control what it does, what it costs or if it works.</p>"""),
    ("changes", "Changes", """<p>We can change Govbase, a price or these terms when we have a good reason. Good reasons are a new law, a new cost, a safety problem, or a better way to do something.</p>
<p>When a change matters to you, we email you a reasonable time before it starts. A new price starts only when your plan renews. If you do not want the change, you can cancel before it starts.</p>
<p>If we take away an important part of your plan, or close Govbase, we give back the money for the time that you did not use.</p>"""),
    ("stop", "When we can stop your account", """<p>We can stop your account if you break these terms in a serious way, or if you put Govbase or other people in danger.</p>
<p>If we stop your account for any other reason, we tell you a reasonable time before, and give back the money for the time that you did not use.</p>"""),
    ("responsible", "If something goes wrong", f"""<p>If Govbase does not work as we say, write to {CONTACT}. If you are a consumer, which means that you use Govbase mainly for yourself and not for work, the law gives you rights. You can ask us to put it right, and you can get some or all of your money back. These terms do not take away those rights.</p>
<p>Nothing in these terms limits what we owe you for death or injury that our carelessness causes, for fraud, or for anything else that the law does not let us limit.</p>
<p><b>If you are a consumer,</b> we pay for a loss that we cause when we break these terms or are careless, if you and we could expect that loss when you joined. We do not pay for the losses of a business.</p>
<p><b>If you use Govbase for work,</b> we do not pay for lost profit or lost customers. The most that we pay for all claims in one year is what you paid us in the 12 months before.</p>"""),
    ("law", "The law", f"""<p>The law of {COMPANY_LAW} applies to these terms, and its courts decide if we do not agree. If you are a consumer and you live in another part of the United Kingdom, you can also use the courts there, and you keep the protection of the law there.</p>"""),
    ("contact", "Questions and complaints", f"""<p>Write to {CONTACT}.</p>"""),
])

write("privacy/index.html", page("Privacy policy | Govbase", "What Govbase knows about you, why we keep it, and what you can ask us to do.", privacy, "privacy"))
write("terms/index.html", page("Terms and conditions | Govbase", "The agreement between you and Govbase.", terms, "terms"))
write("docs/index.html", page("Docs | Govbase", "How your AI agent uses the Govbase MCP server: the tools, long papers and scanned pages.", docs, "docs"))
write("articles/index.html", page("Articles | Govbase", "News from the latest publications in the United Kingdom.", listing, "articles"))
write(f"articles/{slug}/index.html", page(f"{head} | Govbase", about, article, "article"))
write("favicon.svg", DARK.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1).replace(' aria-hidden="true"', ""))
print("built")
