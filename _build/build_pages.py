#!/usr/bin/env python3
"""Builds the service and trade pages (one folder each, with an index.html).

Run from the repository root:  python3 _build/build_pages.py
Edit the words in PAGES below, run it again, and every page is rebuilt with the
same header, contact form and footer as the homepage. The ad mock-ups are copied
from index.html, so they always match the homepage.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mervinilyaz.com/"
GOOGLE_PROFILE = "https://www.google.com/maps?cid=2707193907408527881"   # the Google Business Profile
VERSION = "20261224"   # bump to make browsers fetch new styles.css / script.js
HOME = (ROOT / "index.html").read_text(encoding="utf-8")

# ---------- pieces copied from the homepage ----------
SPRITE = re.search(r'<svg width="0" height="0".*?</svg>', HOME, re.S).group(0)
BRAND_MARK = re.search(r'<svg class="brand-mark".*?</svg>', HOME, re.S).group(0)
CONTACT_FORM = re.search(r'<form class="contact-form".*?</form>', HOME, re.S).group(0)
AD_FIGS = re.findall(r'<figure class="ad-wrap">.*?</figure>', HOME, re.S)
AD_FEED, AD_INSTA, AD_SEARCH = AD_FIGS[0], AD_FIGS[1], AD_FIGS[2]


def pen(text):
    """*word* in a headline gets the red-pen underline."""
    return re.sub(r"\*(.+?)\*", r'<span class="pen-under">\1</span>', text)


def head_block(kicker, h2, intro=""):
    intro_html = f'\n        <p class="section-intro">{intro}</p>' if intro else ""
    return f"""      <header class="section-head">
        <p class="kicker">{kicker}</p>
        <h2>{h2}</h2>{intro_html}
      </header>"""


def section(inner, cls="", sid=""):
    sid_attr = f' id="{sid}"' if sid else ""
    return f"""  <section class="section {cls}"{sid_attr}>
    <div class="wrap">
{inner}
    </div>
  </section>"""


def points(kicker, h2, intro, items, cls=""):
    lis = "\n".join(
        f'          <li><span class="pin" aria-hidden="true">{i}</span><div><h3>{t}</h3><p>{p}</p></div></li>'
        for i, (t, p) in enumerate(items, 1))
    return section(f"""{head_block(kicker, h2, intro)}
      <ul class="points">
{lis}
      </ul>""", cls)


def ticks(kicker, h2, intro, items, cls="section-grey", after=""):
    lis = "\n".join(f"          <li>{t}</li>" for t in items)
    return section(f"""{head_block(kicker, h2, intro)}
      <ul class="ticks">
{lis}
      </ul>{after}""", cls)


def job(tag, tag_cls, name, place, headline, text, link, link_label, img, alt):
    return f"""        <li class="job">
          <div class="job-meta">
            <span class="tag {tag_cls}">{tag}</span>
            <h3>{name}</h3>
            <p class="label">{place}</p>
          </div>
          <div class="job-copy">
            <p class="job-headline">“{headline}”</p>
            {text}
            <a class="text-link" href="{link}"{' target="_blank" rel="noopener"' if link.startswith('http') else ''}>{link_label} <svg class="ic"><use href="#i-{'out' if link.startswith('http') else 'arrow'}"/></svg></a>
          </div>
          <a class="job-shot" href="{link}"{' target="_blank" rel="noopener"' if link.startswith('http') else ''} aria-label="{link_label}">
            <img src="../images/{img}" alt="{alt}" width="1440" height="900" loading="lazy">
          </a>
        </li>"""


JOBS = {
    "settle": lambda: job("Live client", "tag-live", "Settle in Ireland", "Dublin · Relocation support",
        "Moving to Ireland? Have someone here from day one.",
        "<p>The website, then six guides aimed at the exact things students search for, like IRP renewals, PPS numbers and accommodation scams. When Google flagged the homepage as a near-copy of the About page, I rewrote it and cut the shared wording from <strong class=\"hl\">51% to 6%</strong>.</p>",
        "https://settleinireland.com/", "Visit settleinireland.com", "settle-in-ireland-desktop.webp", "Settle in Ireland homepage"),
    "jc": lambda: job("Pre-launch", "tag-soon", "JC Heating &amp; Plumbing", "Bunclody, Co. Wexford",
        "Heating that just works every winter.",
        "<p>Written around the moment the boiler stops: a quick symptom check that tells people what's wrong, then gets them to call. The Facebook ad for it goes out before the first cold night, when booking a service is still easy.</p>",
        "https://mervinilyaz.com/jc-heating-and-plumbing/", "See the page", "jc-heating-desktop.webp", "JC Heating &amp; Plumbing homepage"),
    "dh": lambda: job("Concept", "tag-concept", "Daniel Hogan Electrical", "Birr, Co. Offaly",
        "Electrics done safely. Signed off properly.",
        "<p>A first website for an electrician who had none, researched from his Google, Golden Pages and trade listings. The headline answers the two things people worry about when they hire an electrician, and the Instagram ad catches people while their electric car is still on order.</p>",
        "https://mervinilyaz.com/daniel-hogan-electrical-contractor/", "See the concept", "daniel-hogan-desktop.webp", "Daniel Hogan Electrical homepage"),
    "roofit": lambda: job("Redesign concept", "tag-concept", "Roofit UK", "Carlisle, Cumbria",
        "A flat roof that stays dry for 30 years. Not one you patch every winter.",
        "<p>A six-page Wix site rewritten as one page that sells the free roof survey, using photos from their own job gallery. The Google ad repeats what people type, so they know they've found the right roofer.</p>",
        "https://mervinilyaz.com/roofit-roofing-specialists/", "See the concept", "roofit-desktop.webp", "Roofit UK homepage"),
    "borders": lambda: job("Redesign concept", "tag-concept", "Borders Gutter Maintenance", "Langholm, Scotland",
        "Gutters fitted, fixed and kept clear across the Borders.",
        "<p>Sixteen Wix pages and a blog turned into one clear page whose message changes with the seasons: clearing before autumn, repairs after storms.</p>",
        "https://mervinilyaz.com/borders-gutter-maintenance/", "See the concept", "borders-gutters-desktop.webp", "Borders Gutter Maintenance homepage"),
}


def examples(kicker, h2, intro, keys, cls=""):
    return section(f"""{head_block(kicker, h2, intro)}
      <ul class="jobs">
{chr(10).join(JOBS[k]() for k in keys)}
      </ul>""", cls)


def ads(kicker, h2, intro, figs, cls="", link=True):
    more = '\n      <p class="more-link"><a class="text-link" href="../#ads">See every ad example <svg class="ic"><use href="#i-arrow"/></svg></a></p>' if link else ""
    figs_html = "\n".join(f.replace('src="images/', 'src="../images/') for f in figs)
    return section(f"""{head_block(kicker, h2, intro)}
      <div class="ads-grid ads-{len(figs)}">
{figs_html}
      </div>{more}""", cls)


def steps(items, kicker="How it works", h2="From first message to more customers.", intro="You deal with me directly, mostly on WhatsApp, and you always know what's happening next."):
    lis = "\n".join(f"""        <li>
          <span class="step-num">{i}</span>
          <h3>{t}</h3>
          <p>{p}</p>
        </li>""" for i, (t, p) in enumerate(items, 1))
    return section(f"""{head_block(kicker, h2, intro)}
      <ol class="steps">
{lis}
      </ol>""")


def prose(kicker, h2, paras, cls="section-grey", aside=""):
    body = "\n".join(f"        <p>{p}</p>" for p in paras)
    aside_html = f"\n      <aside class=\"prose-aside\">{aside}</aside>" if aside else ""
    return section(f"""      <div class="prose-grid">
        <header class="section-head">
          <p class="kicker">{kicker}</p>
          <h2>{h2}</h2>
        </header>
        <div class="prose">
{body}
        </div>
      </div>{aside_html}""", cls)


def rewrites(kicker, h2, intro, items, cls="section-grey"):
    arts = "\n".join(f"""        <article class="rewrite">
          <p class="label">{lab}</p>
          <p class="rw-old"><s>{old}</s></p>
          <p class="rw-note">{note}</p>
          <p class="rw-new"><span class="hl">{new}</span></p>
        </article>""" for lab, old, note, new in items)
    return section(f"""{head_block(kicker, h2, intro)}
      <div class="rewrites">
{arts}
      </div>""", cls)


def cta(hand, title, text, need, label, wa):
    return f"""  <div class="wrap">
    <div class="cta-strip">
      <div class="cta-copy">
        <p class="hand cta-hand">{hand}</p>
        <p class="cta-title">{title}</p>
        <p>{text}</p>
      </div>
      <div class="cta-actions">
        <a href="#contact" class="btn btn-ink" data-need="{need}">{label} <svg class="ic"><use href="#i-arrow"/></svg></a>
        <a href="#contact" class="btn btn-wa wa-only" data-wa="{wa}"><svg class="ic ic-fill"><use href="#i-wa"/></svg> WhatsApp</a>
      </div>
    </div>
  </div>"""


def custom(html, cls="", head=None):
    return section((head_block(*head) + "\n" if head else "") + html, cls)


# ---------- the pages ----------
PAGES = {}

LINKS = {
    "facebook-instagram-ads": "Facebook &amp; Instagram ads",
    "google-ads": "Google Ads",
    "websites": "Websites",
    "email-marketing": "Email marketing",
    "copywriting": "Copywriting",
    "marketing-for-plumbers": "Marketing for plumbers &amp; heating engineers",
    "marketing-for-electricians": "Marketing for electricians",
    "marketing-for-roofers": "Marketing for roofers &amp; gutter firms",
    "digital-marketing-for-small-businesses": "Digital marketing: where to start",
    "facebook-ads-not-working": "Facebook ads not working?",
    "website-not-getting-enquiries": "Website not getting enquiries?",
    "about": "About Mervin Ilyaz",
}
BLURBS = {
    "facebook-instagram-ads": "Campaigns shown to people near you, written to get a message.",
    "google-ads": "Search ads for the moment someone needs you.",
    "websites": "Fast, phone-first sites written to get calls.",
    "email-marketing": "Reminders and follow-ups that bring customers back.",
    "copywriting": "Words for your site, ads and emails that get a reply.",
    "marketing-for-plumbers": "For emergencies, boiler services and bathroom jobs.",
    "marketing-for-electricians": "For EV chargers, rewires, solar and safety certs.",
    "marketing-for-roofers": "For leaks, flat roofs, storms and gutters.",
    "digital-marketing-for-small-businesses": "Six steps for a small business, cheapest first.",
    "facebook-ads-not-working": "Eight reasons ads get likes but no customers.",
    "website-not-getting-enquiries": "Eight reasons visitors leave without calling.",
    "about": "A digital marketer in Dublin, trained in direct-response copywriting.",
}

STD_STEPS = [
    ("Free ad &amp; copy check", "Send me your business name, an ad you're running or your website. I'll mark it up and tell you the three things costing you the most customers."),
    ("A free discovery project", "Pick one thing, like an ad, an email or a one-page website. I'll do it properly, for free, so you can judge the work before you pay anything."),
    ("A plan and a fixed price", "Like what you see? We agree what comes next, and you get a fixed price in writing before anything starts."),
    ("Launch, test, keep what works", "Calls, forms and WhatsApp messages are tracked from day one, and the effort goes behind whatever brings in customers."),
]

# 1. Facebook & Instagram ads ------------------------------------------------
PAGES["facebook-instagram-ads"] = dict(
    title="Facebook &amp; Instagram Ads in Dublin &amp; Ireland for Small Businesses | Mervin Ilyaz",
    desc="Facebook and Instagram ads management for tradespeople and small businesses in Dublin and across Ireland. Written, targeted and tracked for calls and messages, not likes. Free ad check.",
    crumb="Facebook &amp; Instagram ads",
    service="Facebook and Instagram advertising",
    eyebrow="Facebook &amp; Instagram ads · Dublin and across Ireland",
    h1=["Facebook and Instagram ads", "that get *messages*,", "not likes."],
    lead="Boosting a post gets you likes from people who'll never hire you. A proper campaign is shown to the people near you who need the job done, opens with something they recognise, and makes it one tap to message you. That's what I write, set up and run.",
    need="need-ads", cta_label="Get a free ad check",
    wa="Hi Mervin, I'd like a free check of my Facebook ads. My business is: ",
    sections=[
        points("Why boosted posts don't work", "Likes don't pay for anything.",
            "Most small businesses on Facebook press “Boost” and hope. Here's why that rarely brings in work, and what a proper campaign does instead.", [
            ("It's shown to the wrong people", "A boosted post goes to whoever is most likely to tap like, often miles outside your area. A campaign lets you choose: people within a set distance of you, in the towns you cover, or who've already visited your website."),
            ("It says what everyone else says", "“Quality service at competitive prices” doesn't stop anyone scrolling. The first line has to name a moment they recognise, like “The first cold night is the worst time to find out your boiler isn't working.”"),
            ("It asks for nothing", "No clear next step means no enquiry. Every ad I write asks for one thing: send a WhatsApp, pick a day, or send a photo for a price."),
            ("Nobody counts what it brought in", "Reach and likes are easy to report and mean nothing. I set up tracking so you see messages, calls and form enquiries, and what each one cost."),
        ]),
        ads("Examples", "One service. One customer. One action.",
            "Concepts I wrote for businesses in my portfolio, to show how I'd advertise them. They haven't been run, so there are no made-up results here.",
            [AD_FEED, AD_INSTA], cls="section-grey"),
        ticks("What you get", "Everything a campaign needs, from one person.", "", [
            "Ads written around one service, one type of customer and one action",
            "Two or three hooks tested against each other, so the budget goes behind the winner",
            "Targeting by area: your town, your county or a set distance around you",
            "Formats for the Facebook feed, Instagram, Stories and Reels",
            "Enquiries straight to your phone, by WhatsApp, Messenger or a short form",
            "Tracking on your website, so you see enquiries, not just clicks",
            "Ads for people who visited your website but didn't get in touch",
            "A plain-English report: what you spent, what came in, what it cost per enquiry",
            "Makeovers for ads that used to work and stopped",
        ], cls=""),
        prose("What it costs", "Two separate costs, both in writing.", [
            "<strong>My fee</strong> is a fixed price, agreed after your free check, for writing the ads, setting them up and looking after them. You know what it is before anything starts.",
            "<strong>Your ad spend</strong> is paid straight to Meta from your own ad account, on your own card. You choose how much, you can see every cent, and nothing is ever paid through me.",
            "We start with a small budget for a fair test, find the ad that brings in enquiries, and only then decide together whether to spend more.",
        ]),
        steps(STD_STEPS),
    ],
    faq=[
        ("Should I boost posts or run proper ads?", "Run proper ads. Boosting is quick, but it gives you far less control over who sees the post and what they're asked to do. A campaign set up in Ads Manager lets you choose the area, the audience and the goal, such as messages or enquiries, rather than likes."),
        ("Do you run the ads, or just write them?", "Both. I write the ads, set up who sees them and keep an eye on the results. The ad spend is paid straight to Meta from your own account, so you always see exactly where your money goes."),
        ("Do I need a Facebook page or an Instagram account?", "You need a Facebook business page to run ads on Facebook or Instagram. An Instagram account is useful but not essential. If your page is empty or out of date, I'll help you tidy it up first, because people often check it before they get in touch."),
        ("How much should I spend on ads?", "Enough for a fair test, and no more until something's working. We agree a small budget first, find the ad that brings in enquiries, then decide together whether to spend more."),
        ("How soon will I get enquiries?", "Ads can bring messages soon after they go live, but the first couple of weeks are about finding which hook and audience work best. I'll tell you honestly what I expect before we start, then show you what actually happened."),
        ("Can you fix the ads I'm already running?", "Yes. Send them over and I'll go through the hook, who they're shown to and where they send people. A few changes to the words and the audience often make more difference than a bigger budget."),
    ],
    related=["facebook-ads-not-working", "google-ads", "websites", "marketing-for-plumbers"],
)

# 2. Google Ads ----------------------------------------------------------------
PAGES["google-ads"] = dict(
    title="Google Ads Management for Small Businesses in Dublin &amp; Ireland | Mervin Ilyaz",
    desc="Google Search ads for tradespeople and small businesses in Ireland. Shown to people searching for what you do right now, written to get the call. Fixed price, free check.",
    crumb="Google Ads",
    service="Google Ads management",
    eyebrow="Google Ads · Dublin and across Ireland",
    h1=["Google Ads for the moment", "someone *searches*", "for what you do."],
    lead="Someone types “emergency plumber Dublin” or “flat roof repair near me” when they need it done this week. Search ads put you at the top of that page, with words that match what they typed, and send them to a page that makes it easy to ring you.",
    need="need-ads", cta_label="Get a free ad check",
    wa="Hi Mervin, I'd like a free check of my Google Ads. My business is: ",
    sections=[
        points("Where the money goes", "Why Google Ads waste money for most small businesses.",
            "Google makes it easy to start spending and hard to see what you're paying for. These are the four leaks I fix first.", [
            ("Paying for the wrong searches", "Broad keywords pay for clicks like “plumber salary” or “how to fix a tap myself”. I build the keyword list around people ready to hire, and block the rest."),
            ("Ads that don't match the search", "If someone types “flat roof repair Carlisle”, the ad should say “Flat Roof Repairs Carlisle”. Repeating their words tells them they've found the right business."),
            ("Sending every click to the homepage", "A click about one job should land on a page about that job, with your number at the top. A landing page built for the ad usually beats the homepage."),
            ("No idea what came in", "Without tracking, you only see clicks. I count calls from the ad, form enquiries and WhatsApp taps, so you know what each enquiry cost."),
        ]),
        ads("Example", "An ad that repeats what they typed.",
            "A concept I wrote for a roofer in my portfolio, kept inside Google's character limits. It hasn't been run.",
            [AD_SEARCH], cls="section-grey"),
        ticks("What you get", "Set up properly from the first day.", "", [
            "Keyword research around what your customers actually type",
            "Negative keywords, so you don't pay for searches that will never hire you",
            "Headlines and descriptions written to Google's character limits",
            "Ads shown only in the areas you cover",
            "Call buttons, sitelinks and your Google Business Profile linked in",
            "A landing page built for the ad, if your website isn't up to it",
            "Tracking for calls, forms and WhatsApp taps",
            "A plain-English report: what you spent, what came in, what it cost per enquiry",
            "A check of your existing account, if you already run ads",
        ], cls=""),
        prose("What it costs", "My fee, and your budget.", [
            "<strong>My fee</strong> is a fixed price, agreed after your free check, for setting up and looking after the campaign.",
            "<strong>Your ad spend</strong> is paid straight to Google from your own account. You set a daily budget. Google may spend more than that on a busy day, but over a month it won't charge you more than your daily budget multiplied by 30.4.",
            "What a click costs depends on your trade and your area, so we start with a budget for a fair test and look at the real numbers before spending more.",
        ]),
        steps(STD_STEPS),
    ],
    faq=[
        ("Google Ads or Facebook ads: which is better?", "They do different jobs. Google Ads reach people who are already searching, which suits urgent jobs like a burst pipe or a leaking roof. Facebook and Instagram reach people before they search, which suits planned work and seasonal reminders. Many trades do best with both, but I'll tell you which to start with."),
        ("How much does a click cost?", "It depends on the trade, the area and how many competitors are bidding. Emergency trades in Dublin usually cost more per click than a quieter service in a smaller town. That's why the first weeks are a test with a budget you're comfortable with."),
        ("Do I need a website to run Google Ads?", "You need a page to send people to. If your website is slow or doesn't make it easy to call, a single landing page built for the ad is usually quicker and cheaper than a whole new site."),
        ("What about showing up on the map?", "The map results come from your Google Business Profile, which is separate from ads and free. I set that up too, because for local searches it's often where the first calls come from."),
        ("Can you take over the account I already have?", "Yes. I'll start by going through it with you: what you're paying for, which searches trigger your ads and what's actually coming in. Often the quickest win is switching off the spend that brings nothing."),
    ],
    related=["facebook-instagram-ads", "websites", "digital-marketing-for-small-businesses", "marketing-for-roofers"],
)

# 3. Websites ------------------------------------------------------------------
PAGES["websites"] = dict(
    title="Web Design in Dublin for Small Businesses &amp; Tradespeople | Mervin Ilyaz",
    desc="Web design in Dublin and across Ireland: fast, phone-first websites for tradespeople and small businesses, written to get calls. Custom-coded, no monthly builder fees. See yours free first.",
    crumb="Websites",
    service="Website design",
    eyebrow="Web design · Dublin and across Ireland",
    h1=["Websites that get", "the phone *ringing*."],
    lead="Most people will see your website on a phone, in a hurry, while they compare you with two other businesses. It has to load fast, say what you do and where, show why you're the safe choice, and make it one tap to call or WhatsApp. I'm a web designer who writes the words first, then builds the site around them.",
    need="need-site", cta_label="See my website free first",
    wa="Hi Mervin, I'd like to see a free website for my business. My business is: ",
    sections=[
        points("What a good website does", "Four jobs, in the first few seconds.", "", [
            ("Says what you do and where", "“Boiler repairs and servicing in Bunclody” beats “Welcome to our website”. The first line should tell a stranger they're in the right place."),
            ("Answers the worries first", "Are you insured? Registered? Will the price change? Saying it before they ask is what turns a visitor into a call."),
            ("Makes contact one tap away", "Call and WhatsApp buttons that stay in reach on a phone, and a short form for people who'd rather not ring."),
            ("Shows up on Google", "Each service gets its own clear page, written around what people search, with Search Console and your Google Business Profile set up and linked."),
        ]),
        examples("Websites I've written and built", "Real projects, clearly labelled.",
            "One is live, one is about to launch and one is a concept I made to show a local business what's possible.",
            ["settle", "jc", "dh"], cls="section-grey"),
        ticks("What you get", "Everything included, nothing rented.", "", [
            "A new website if you don't have one, or a rebuild of an old or slow one",
            "Every word written for you, around your customers' questions",
            "Built for phones first, and fast on a weak signal",
            "Custom-coded, with no monthly website-builder fees",
            "Call, WhatsApp and enquiry form, tested end to end",
            "A page for each service, written to be found on Google",
            "Google Search Console, a sitemap and analytics set up",
            "Landing pages for a single ad, when you need one",
            "Your domain kept in your own name, so you always own it",
        ], cls=""),
        custom("""      <div class="discovery-inline">
        <div>
          <p class="kicker">Free discovery project</p>
          <p class="cta-title">See your website before you pay a cent.</p>
          <p>I'll build a one-page website for your business, with a preview link you can open on your phone and click through. If you like it, we talk about the rest. If not, no hard feelings and no invoice.</p>
        </div>
        <div class="cta-actions">
          <a href="#contact" class="btn btn-ink" data-need="need-discovery">Start my free website <svg class="ic"><use href="#i-arrow"/></svg></a>
        </div>
      </div>""", cls="section-marker"),
        steps(STD_STEPS),
    ],
    faq=[
        ("How much does a website cost?", "It depends on how many pages you need and what goes on them, so there's no one price list. After the free check you get a fixed price in writing, and nothing starts until you're happy with it. You can also see a one-page version of your site for free first."),
        ("How long does it take?", "A one-page site can usually be ready to preview within days of getting your details. Bigger sites take longer. You get a date along with your fixed price."),
        ("Can you redesign my Wix or WordPress site?", "Yes. Usually I rebuild it rather than patch it, because that's often quicker and cheaper. Two of the concepts in my work turned six and sixteen Wix pages into one clear page each."),
        ("Do you only make websites for businesses in Dublin?", "No. I'm based in Dublin and work with businesses across Ireland and the UK. Everything can be done over WhatsApp, phone or a video call."),
        ("Will I be able to make changes?", "Most changes, like new photos, prices or a new service, are quick: send them on WhatsApp and I'll make them. You're never locked into a builder you have to pay for every month."),
        ("I don't have good photos. Is that a problem?", "Not at all. I use licensed stock photos or simple graphics until you have your own, and they're never labelled as your work. Real job photos go in as soon as you have them."),
    ],
    related=["website-not-getting-enquiries", "copywriting", "google-ads", "facebook-instagram-ads"],
)

# 4. Email marketing -----------------------------------------------------------
EMAIL_MOCK = """      <div class="mail-demo">
        <figure class="mail-mock">
          <div class="mail-bar"><span class="mail-dot"></span><span class="label">Inbox</span></div>
          <div class="mail-body">
            <p class="mail-subject">Sarah, is your boiler ready for winter?</p>
            <p class="mail-from"><span class="mail-av">K</span><span><b>Kelly Heating</b> to Sarah</span></p>
            <p>Hi Sarah,</p>
            <p>It's been a year since we serviced your boiler. The first cold night is the worst time to find out it isn't working, and by then everyone's booked up.</p>
            <p>Book your service now and you'll skip the winter queue. It's the same fixed price as last year, €95.</p>
            <p><span class="mail-btn">Pick a day that suits you →</span></p>
            <p>Thanks,<br>Kevin</p>
          </div>
          <figcaption class="label">Example email · not from a real client</figcaption>
        </figure>
        <ul class="notes mail-notes">
          <li><span class="pin">1</span><div><h4>Their name, their boiler</h4><p>The subject line is about her, not about the business. That's what gets it opened.</p></div></li>
          <li><span class="pin">2</span><div><h4>A reason to act now</h4><p>“Everyone's booked up” is true every winter, and it's the honest reason to book early.</p></div></li>
          <li><span class="pin">3</span><div><h4>No surprises</h4><p>The price is in the email, so there's nothing to ring and ask about.</p></div></li>
          <li><span class="pin">4</span><div><h4>One button</h4><p>One clear thing to do, and it's easy to do on a phone.</p></div></li>
        </ul>
      </div>"""

PAGES["email-marketing"] = dict(
    title="Email Marketing for Small Businesses in Ireland | Mervin Ilyaz",
    desc="Email marketing for tradespeople and small businesses in Ireland: follow-ups for quotes that went quiet, yearly service reminders and emails that bring past customers back.",
    crumb="Email marketing",
    service="Email marketing",
    eyebrow="Email marketing · Dublin and across Ireland",
    h1=["Emails that bring", "customers *back*."],
    lead="The cheapest customer is one who has already hired you, and most small businesses never contact them again. A reminder when the yearly service is due, a follow-up on a quote that went quiet, a note before the busy season: a few well-written emails bring work in without spending a cent on ads.",
    need="need-email", cta_label="Ask about email",
    wa="Hi Mervin, I'd like to ask about email marketing. My business is: ",
    sections=[
        points("Where email earns its keep", "Five emails most businesses never send.", "", [
            ("The quote follow-up", "Most quotes that go quiet aren't a no. They're a “not yet”. A friendly follow-up a few days later wins back jobs you'd have written off."),
            ("The yearly reminder", "Boiler services, gutter clears, chimney sweeps, car valets. If the job comes round every year, an email at the right time books it before a competitor does."),
            ("The seasonal nudge", "Before the first cold snap, before summer, before the Christmas rush. A short email when people start thinking about the job."),
            ("The welcome", "When someone enquires, a quick email that says what happens next, who they'll deal with and how pricing works. It sets you apart before you've even met."),
            ("The win-back", "A note to customers you haven't heard from in a while, with a real reason to come back."),
        ]),
        custom(EMAIL_MOCK, cls="section-grey", head=("An example", "What one of these emails looks like.", "Every line has a job. Here's why each part is there.")),
        ticks("What you get", "Written, set up and measured.", "", [
            "Emails written for your customers, in your voice",
            "Your list set up in Mailchimp, MailerLite or whatever you already use",
            "Sign-up forms on your website, so the list keeps growing",
            "Automatic emails: a welcome, a quote follow-up and a yearly reminder",
            "Set up to follow GDPR, with an easy unsubscribe in every email",
            "Your domain set up properly, so emails land in the inbox, not spam",
            "Subject lines tested against each other",
            "Plain numbers: opens, clicks, replies and bookings",
        ], cls=""),
        steps(STD_STEPS),
    ],
    faq=[
        ("I don't have an email list. Can I still do this?", "Yes. Most businesses have more contacts than they think, in old invoices, quote requests and enquiry forms. We start with the customers you're allowed to email, and add a sign-up form to your website so the list grows from there."),
        ("How often should I send emails?", "Only when there's something useful to say: a reminder, a seasonal tip or a genuine offer. For most trades, once a month or less is plenty. The automatic emails, like the yearly reminder, go out on their own."),
        ("Will my emails end up in spam?", "Not if it's set up properly. I set up your domain so email providers can check the emails really come from you, keep the list clean and write emails people want to open, which all help them reach the inbox."),
        ("Which email platform should I use?", "Whichever suits your list and budget. Mailchimp, MailerLite and Brevo all work well for small businesses, and several have a free plan for smaller lists. If you already use one, we'll keep it."),
        ("What does it cost?", "After the free check you get a fixed price in writing for writing and setting up the emails. The platform itself may be free or a small monthly fee, paid directly by you."),
    ],
    related=["copywriting", "facebook-instagram-ads", "marketing-for-plumbers", "websites"],
)

# 5. Copywriting ---------------------------------------------------------------
PAGES["copywriting"] = dict(
    title="Copywriter in Dublin for Websites, Ads &amp; Emails | Mervin Ilyaz",
    desc="Direct-response copywriter in Dublin writing websites, ads, emails and leaflets for small businesses and tradespeople across Ireland. Free copy check, marked up in red pen.",
    crumb="Copywriting",
    service="Copywriting",
    eyebrow="Copywriting · Dublin and across Ireland",
    h1=["A copywriter for", "words that get", "a *reply*."],
    lead="Most small business websites describe the business. Good copy talks about the customer: the problem they have right now, why you're the safe choice, and exactly what to do next. I trained in direct-response copywriting, which means every line has one job: getting the right person to get in touch.",
    need="need-copy", cta_label="Get my copy checked",
    wa="Hi Mervin, I'd like a free copy check. My business is: ",
    sections=[
        rewrites("Lines I'd cross out", "You'll find these on most small business websites.",
            "Here's what I'd write instead. These are examples, not taken from any one business.", [
            ("The opening line", "We are a family-run business with over 20 years of experience.", "Every competitor says this. Use a fact only you have.", "Fitting kitchens around Naas since 2004, and we still answer our own phone."),
            ("The price", "Quality workmanship at competitive prices.", "Nobody believes “competitive”. Tell them how pricing works.", "You get a fixed price in writing before we start. It doesn't change when we open up the wall."),
            ("The last line", "Contact us today for more information.", "Say exactly what happens next.", "Send a photo of the problem on WhatsApp and get a price back the same day."),
        ]),
        points("How I write", "Four rules behind every page, ad and email.", "", [
            ("Research before writing", "Your reviews, your competitors' Google listings and what your customers type into Google. The best lines usually come from the customer's own words."),
            ("Lead with the outcome", "People don't want “GRP roofing”. They want a roof that stays dry. The result they want goes first."),
            ("Answer “can I trust them?” early", "Insured, registered, trading since, fixed price. The facts that take away the risk go near the top, before the customer thinks to ask."),
            ("One clear next step", "“Contact us” tells nobody what happens next. “Book a free roof survey” or “Send a photo for a price” does."),
        ]),
        ticks("What I write", "Every place a customer meets your business.", "", [
            "Website pages and landing pages",
            "Service pages written around what people search on Google",
            "Facebook, Instagram and Google ad copy and hooks",
            "Emails: welcomes, follow-ups, reminders and newsletters",
            "WhatsApp replies and quote follow-ups you can reuse",
            "Google Business Profile descriptions and posts",
            "Flyers, leaflets and van signage",
            "Rewrites of what you already have",
        ], cls="section-grey"),
        examples("Example", "Copy that ranks and gets read.",
            "A live client, where the writing had to work for Google and for people.", ["settle"], cls=""),
        steps(STD_STEPS),
    ],
    faq=[
        ("Can you rewrite what I already have?", "Yes, and it's often the quickest win. Send me your website or an ad and I'll mark it up in red pen, then rewrite the parts that matter most, starting with the headline and opening lines."),
        ("Do you write for Google, as well as for people?", "Yes. Pages are written around what your customers actually search, with clear titles and headings, without stuffing in keywords. Writing for people first is also what Google rewards."),
        ("How do you learn enough about my business?", "A short call or a few voice notes on WhatsApp, plus your reviews, your competitors and the questions customers ask you. You check every word before anything goes live."),
        ("Do you only write for tradespeople?", "Mostly, but not only. Settle in Ireland, a live client, is a relocation service for people moving to Ireland. If your customers have a problem and you solve it, the same approach works."),
        ("What does it cost?", "It depends on what you need written. After the free check you get a fixed price in writing, and nothing starts until you're happy with it."),
    ],
    related=["websites", "email-marketing", "facebook-instagram-ads", "google-ads"],
)

# 6. Plumbers & heating --------------------------------------------------------
PAGES["marketing-for-plumbers"] = dict(
    title="Marketing for Plumbers &amp; Heating Engineers in Ireland | Mervin Ilyaz",
    desc="Marketing for plumbers and heating engineers in Ireland: Google Business Profile, Facebook ads before the cold snap, websites that get calls and boiler service reminder emails.",
    crumb="Marketing for plumbers",
    service="Marketing for plumbers and heating engineers",
    eyebrow="For plumbers &amp; heating engineers · across Ireland",
    h1=["Marketing for plumbers", "and heating *engineers*."],
    lead="Your customers find you in two ways: in a panic when something breaks, and months ahead when the boiler service is due or the bathroom needs redoing. Most plumbers only show up for the first. I set you up for both: on Google when they search, in their feed before the first cold night, and in their inbox when the service comes round again.",
    need="need-check", cta_label="Get a free marketing check",
    wa="Hi Mervin, I'm a plumber and I'd like a free marketing check. My business is: ",
    sections=[
        points("Where your next job comes from", "Four ways people find a plumber.", "", [
            ("The emergency search", "“Plumber near me”, “boiler not working”, “burst pipe”. Someone needs you today. That's your Google Business Profile, a search ad and a page with your number at the top."),
            ("The yearly service", "Every boiler you've serviced is due again in twelve months. A reminder by email or WhatsApp before winter books it before anyone else gets a look in."),
            ("The planned job", "Bathroom refits, boiler swaps, heat pumps. People research for weeks, so Facebook and Instagram ads and a website that answers price and grant questions do the work."),
            ("Word of mouth", "Recommendations still win jobs, but people look you up before they ring. Reviews on Google and a decent website turn a name into a call."),
        ]),
        ads("An example", "A boiler-service ad, before the cold snap.",
            "A concept I wrote for JC Heating &amp; Plumbing. It hasn't been run, so there are no made-up results here.",
            [AD_FEED], cls="section-grey"),
        ticks("What I'd set up for you", "Busy all year, not just when it's freezing.", "", [
            "A Google Business Profile with your services, areas, photos and a steady flow of reviews",
            "A website or landing page with call and WhatsApp buttons at the top",
            "A quick symptom check, so people know what's wrong and ring you",
            "Google search ads for emergency jobs in the areas you cover",
            "Facebook and Instagram ads for boiler services before winter",
            "Yearly service reminders by email or WhatsApp",
            "Follow-ups for quotes that went quiet",
            "Your RGII or OFTEC registration shown where people look for it",
            "Tracking, so you know which calls came from where",
        ], cls=""),
        examples("From my work", "A heating company, about to launch.", "", ["jc"], cls="section-grey"),
        steps(STD_STEPS),
    ],
    faq=[
        ("I'm busy enough in winter. Why bother?", "Because winter doesn't last. Booking boiler services in late summer and autumn, and bringing in bathroom and boiler-replacement jobs, keeps the quieter months full too."),
        ("Should I show my RGII or OFTEC number?", "Yes. In Ireland, gas work has to be done by a Registered Gas Installer, and people with oil boilers look for OFTEC. Showing your registration near the top of your website and ads answers “can I trust them?” before they ask."),
        ("Do I need Facebook if most of my work is emergencies?", "For emergencies, Google matters more: your Business Profile, search ads and a fast website. Facebook and Instagram are better for planned work and reminders, like boiler services before winter."),
        ("I don't have any reviews yet. Is that a problem?", "Not at all. Your ads won't pretend you have them. I'll set up a simple way to ask happy customers for a Google review after every job, and real ones go in as they arrive."),
        ("Do you only work with plumbers in Dublin?", "No. JC Heating &amp; Plumbing is in Co. Wexford, and everything can be done over WhatsApp, phone or a video call, wherever you're based."),
    ],
    related=["google-ads", "facebook-instagram-ads", "email-marketing", "websites"],
)

# 7. Electricians --------------------------------------------------------------
PAGES["marketing-for-electricians"] = dict(
    title="Marketing for Electricians in Ireland | Mervin Ilyaz",
    desc="Marketing for electricians in Ireland: websites, Google Business Profile, and Facebook and Instagram ads for EV chargers, rewires, solar panels and safety certs.",
    crumb="Marketing for electricians",
    service="Marketing for electricians",
    eyebrow="For electricians · across Ireland",
    h1=["Marketing for", "*electricians*."],
    lead="People hiring an electrician worry about two things: is it safe, and will it be signed off properly. The electricians who win the job say that up front, show up when someone searches, and make it easy to send a photo for a price. That's the marketing I do.",
    need="need-check", cta_label="Get a free marketing check",
    wa="Hi Mervin, I'm an electrician and I'd like a free marketing check. My business is: ",
    sections=[
        points("Where the work is", "Jobs people plan, and jobs they need now.", "", [
            ("EV chargers", "People research chargers while the car is still on order. An ad that reaches them then, with “send a photo of where you park”, gets the job before the car arrives."),
            ("Rewires and upgrades", "Older homes, new owners, extensions and fuse board upgrades. Bigger jobs, where trust and a clear price decide who gets the call."),
            ("Solar panels and batteries", "Lots of questions about grants, payback and what's involved. A page that answers them clearly brings in people who are ready to go ahead."),
            ("Faults and call-outs", "“Electrician near me” when the power trips. Your Google Business Profile and a fast page with a call button win these."),
        ]),
        ads("An example", "An EV charger ad that catches people early.",
            "A concept I wrote for Daniel Hogan Electrical. It hasn't been run, so there are no made-up results here.",
            [AD_INSTA], cls="section-grey"),
        ticks("What I'd set up for you", "Safe, signed off, and easy to contact.", "", [
            "A Google Business Profile with your services, areas, photos and reviews",
            "A website with a clear page for each service you offer",
            "Your Safe Electric registration shown near the top",
            "“Send a photo for a price” on WhatsApp, so quoting is quick",
            "Instagram and Facebook ads for EV chargers and planned work",
            "Google search ads for call-outs in the areas you cover",
            "Answers to grant and payback questions for solar jobs",
            "Tracking, so you know which calls came from where",
        ], cls=""),
        examples("From my work", "A first website for an electrician.", "", ["dh"], cls="section-grey"),
        steps(STD_STEPS),
    ],
    faq=[
        ("Should I show that I'm Safe Electric registered?", "Yes, near the top of your website and in your ads. In Ireland, much electrical work has to be done and certified by a registered electrical contractor, and people check. Saying it first answers their biggest worry."),
        ("Is it worth advertising EV chargers?", "If you fit them, yes. People plan a charger weeks ahead while the car is on order, which gives you time to reach them with the right ad before they ask someone else."),
        ("Most of my work is word of mouth. Do I need a website?", "People who've been recommended still look you up before they ring. A clear website and a Google profile with reviews make sure that recommendation turns into a call."),
        ("I don't have photos of my work. Is that a problem?", "No. I use licensed stock photos or simple graphics until you have your own, never labelled as your jobs. Real photos go in as you take them."),
        ("Do you work outside Dublin?", "Yes. Daniel Hogan Electrical is in Co. Offaly, and everything can be done over WhatsApp, phone or a video call."),
    ],
    related=["websites", "facebook-instagram-ads", "google-ads", "copywriting"],
)

# 8. Roofers -------------------------------------------------------------------
PAGES["marketing-for-roofers"] = dict(
    title="Marketing for Roofers &amp; Gutter Firms in Ireland &amp; the UK | Mervin Ilyaz",
    desc="Marketing for roofers and gutter firms: Google ads for leaks and storm damage, websites that sell the free roof survey, and a Google Business Profile that wins local calls.",
    crumb="Marketing for roofers",
    service="Marketing for roofers and gutter firms",
    eyebrow="For roofers &amp; gutter firms · Ireland and the UK",
    h1=["Marketing for roofers", "and gutter *firms*."],
    lead="Nobody thinks about their roof until it leaks. When it does, they search, call the first roofer who looks trustworthy and ask for a survey. Your marketing has to be there at that moment, show you're insured and established, and make the survey feel free and easy to book.",
    need="need-check", cta_label="Get a free marketing check",
    wa="Hi Mervin, I'm a roofer and I'd like a free marketing check. My business is: ",
    sections=[
        points("Where the work is", "Most roofing jobs start with a search.", "", [
            ("Leaks and storm damage", "Urgent, local and searched for on a phone. Google search ads and your Business Profile win these, with a page that says how fast you can get out."),
            ("Flat roofs", "The pain people already feel: patching the same roof every winter. Lead with a roof that stays dry, not with the material."),
            ("Gutters, fascias and soffits", "Seasonal and easy to put off. A message that changes with the seasons, clearing before autumn and repairs after storms, keeps the work coming."),
            ("Full re-roofs", "Big decisions that need trust: insurance, guarantees, how long you've traded, and before-and-after photos from your own jobs."),
        ]),
        ads("An example", "An ad that repeats what they typed.",
            "A Google search ad concept I wrote for Roofit UK, kept inside Google's character limits. It hasn't been run.",
            [AD_SEARCH], cls="section-grey"),
        ticks("What I'd set up for you", "Be the roofer they trust first.", "", [
            "A Google Business Profile with your services, areas, job photos and reviews",
            "A website or landing page that sells the free roof survey",
            "Google search ads for leaks, repairs and flat roofs in your area",
            "Headlines that repeat what people search, like “Flat Roof Repairs Carlisle”",
            "Before-and-after photos from your own jobs, never stock passed off as yours",
            "Trust facts up front: insured, guarantees, years trading, call-out times",
            "Seasonal ads and emails for gutter clearing and storm repairs",
            "Tracking, so you know which calls came from where",
        ], cls=""),
        examples("From my work", "Two redesigns for roofing and gutter firms.", "", ["roofit", "borders"], cls="section-grey"),
        steps(STD_STEPS),
    ],
    faq=[
        ("Do you work with roofers in the UK?", "Yes. Roofit UK is in Carlisle and Borders Gutter Maintenance is in Langholm, Scotland. Everything can be done over WhatsApp, phone or a video call."),
        ("Should I offer a free roof survey?", "It's usually the easiest first step for a customer: free, specific and low commitment. “Contact us” tells people nothing. “Book a free roof survey” tells them exactly what happens next."),
        ("Can ads run only when there's a storm?", "Ads can be switched on, off or up quickly, so you can put more behind them when a storm is forecast and pull back when you're fully booked."),
        ("I have lots of job photos. How should I use them?", "Before-and-after pairs from your own jobs are some of the most convincing things you can show. They go on your website, your Google profile and your ads."),
        ("What does it cost?", "After the free check you get a fixed price in writing. Any ad spend is separate and paid straight to Google or Meta from your own account."),
    ],
    related=["google-ads", "websites", "facebook-instagram-ads", "copywriting"],
)


# 9. Guides: the questions small business owners type into Google -------------
def guide_cta(kicker, title, text, need, label):
    return custom(f"""      <div class="discovery-inline">
        <div>
          <p class="kicker">{kicker}</p>
          <p class="cta-title">{title}</p>
          <p>{text}</p>
        </div>
        <div class="cta-actions">
          <a href="#contact" class="btn btn-ink" data-need="{need}">{label} <svg class="ic"><use href="#i-arrow"/></svg></a>
        </div>
      </div>""", cls="section-marker")


PAGES["digital-marketing-for-small-businesses"] = dict(
    kind="guide", published="2026-12-24",
    title="Digital Marketing for Small Businesses in Ireland: Where to Start | Mervin Ilyaz",
    desc="A plain-English guide to digital marketing for small businesses and tradespeople in Ireland: what to do first, what's free, and when ads are worth paying for.",
    crumb="Digital marketing for small businesses",
    headline="Digital marketing for small businesses: where to start",
    eyebrow="Guide · Digital marketing for small businesses in Ireland",
    h1=["Digital marketing for", "small businesses:", "where to *start*."],
    lead="Digital marketing is every way a customer finds you online and decides to get in touch: Google, your website, your reviews, ads on Facebook, Instagram and Google, and the emails you send. You don't need all of it at once. Here's the order I'd do it in, starting with what's free.",
    need="need-check", cta_label="Get a free marketing check",
    wa="Hi Mervin, I'd like a free check of my marketing. My business is: ",
    sections=[
        points("In order", "Six steps, cheapest first.",
            "Most small businesses start with ads because it feels like doing something. It works better the other way round: get found for free, make your website and reviews convincing, then pay to send more people to them.", [
            ("Set up your Google Business Profile", "It's free, and it's what shows up on the map when someone searches for your trade near them, or for your business name. Fill in your services, the areas you cover, your hours and real photos, and keep the details exactly the same as on your website."),
            ("Get a website that gets calls", "It doesn't need to be big. It needs to say what you do and where in the first line, answer the worries people have before they hire you, and make it one tap to call or WhatsApp on a phone. <a href=\"../websites/\">More about websites</a>."),
            ("Ask every happy customer for a review", "Reviews help you show up on the map, and help people choose you once they find you. Send a short message with your review link on the day you finish the job, while they're still pleased."),
            ("Run Google Ads for jobs people need now", "When someone searches “emergency electrician Dublin”, they want someone today. Search ads put you at the top of that page. Start small, and only pay for searches from people ready to hire. <a href=\"../google-ads/\">More about Google Ads</a>."),
            ("Use Facebook and Instagram for planned work", "Nobody searches for a boiler service or a new bathroom until they're ready. Ads on Facebook and Instagram reach people near you before then, with a moment they recognise, like the first cold night. <a href=\"../facebook-instagram-ads/\">More about Facebook and Instagram ads</a>."),
            ("Email the customers you already have", "Past customers are the easiest ones to win again. A yearly service reminder, or a follow-up on a quote that went quiet, takes minutes to send and costs almost nothing. <a href=\"../email-marketing/\">More about email marketing</a>."),
        ]),
        prose("Keep score", "Count enquiries, not likes.", [
            "Likes, followers and website visits are easy to count, and they say very little about whether your marketing is working. What matters is how many people called, messaged or filled in a form, and what each of those enquiries cost.",
            "Ask every new customer how they found you, and set up tracking on your website for calls, forms and WhatsApp taps. After a month or two you'll know what to keep paying for and what to switch off.",
        ]),
        ticks("Free checklist", "What you can do this week, without spending a cent.", "", [
            "Claim your Google Business Profile and fill in every section",
            "Use the same business name, phone number and area everywhere: your website, Google and Facebook",
            "Put your phone number and a call button at the top of every page of your website",
            "Change your website's first line so it says what you do and where",
            "Ask your last five customers for a Google review",
            "Reply to every review, good or bad, politely",
            "Add photos of finished jobs to your Google profile",
            "Write down how every new customer found you",
        ], cls=""),
        guide_cta("Free marketing check", "Not sure where you stand?", "Send me your business name. I'll look at your Google profile, your website and any ads you're running, and tell you the three things I'd fix first.", "need-check", "Get a free marketing check"),
    ],
    faq=[
        ("What is digital marketing?", "It's marketing that happens online: showing up on Google, your website, your reviews, ads on social media and Google, and emails. For a small business, it mostly comes down to being easy to find and easy to choose when someone needs what you do."),
        ("How much should a small business spend on digital marketing?", "Start with the free parts: your Google Business Profile, reviews and a clear website. When you add ads, begin with a small test budget, and only spend more once you can see enquiries coming in and what each one cost."),
        ("Do I need to post on social media every day?", "No. People often check your Facebook or Instagram before they get in touch, so it helps to have recent photos of your work and your contact details there. That matters far more than posting every day."),
        ("Agency or freelancer: which is better for a small business?", "Either can work. An agency usually has a team, several services and a bigger minimum spend. A freelancer is one person you deal with directly. I work on my own, so you deal with me from the first message to the report, and you can see the work for free before you pay."),
        ("How long does it take to show up on Google?", "A new website or Google Business Profile usually takes a few weeks to start showing, and longer for busy searches. Ads can show as soon as they're approved. That's why many businesses run ads while their free listings build up."),
        ("Can I do it myself?", "Yes, a lot of it. The checklist above is free and takes a few evenings. Where most people get stuck is the words: what to say in an ad or on a homepage so that a stranger gets in touch. That's the part I'm best at."),
    ],
    related=["websites", "google-ads", "facebook-instagram-ads", "email-marketing"],
)

PAGES["facebook-ads-not-working"] = dict(
    kind="guide", published="2026-12-24",
    title="Facebook Ads Not Working? Why You Get Likes but No Customers | Mervin Ilyaz",
    desc="Getting likes, clicks or nothing at all from your Facebook and Instagram ads? Eight common reasons small business ads don't bring in customers, and how to fix each one.",
    crumb="Facebook ads not working?",
    headline="Facebook ads not working? Why you get likes but no customers",
    eyebrow="Guide · Facebook &amp; Instagram ads",
    h1=["Facebook ads getting", "likes but no *customers*?"],
    lead="It's the thing I hear most from small businesses: the ad got likes, a few clicks, maybe a comment, and the phone stayed quiet. It's rarely the budget. It's usually one of these eight things, and most of them take minutes to fix.",
    need="need-fix", cta_label="Get a free ad check",
    wa="Hi Mervin, my Facebook ads aren't bringing in customers. Can you take a look? My business is: ",
    sections=[
        points("Check these first", "Eight reasons your ads aren't bringing in work.", "", [
            ("You boosted a post", "Boosting is quick, but it gives you fewer choices over who sees the post and what they're asked to do. A campaign set up in Ads Manager lets you choose the goal, the area and the audience."),
            ("The goal is set to the wrong thing", "Meta gives you what you ask for. Choose engagement and you get likes. Choose traffic and you get clicks, often from people who leave straight away. If you want enquiries, choose a goal built around messages, calls or leads."),
            ("It's shown in the wrong area", "Check where your ad is actually being shown. If you cover Dublin and Kildare, there's no point paying to reach Cork. Set a distance around where you work, or list the towns and counties you cover."),
            ("The first line could be anyone's", "“Quality work at competitive prices” doesn't stop anyone scrolling. Open with a moment your customer recognises, like “Roof leaking again?” or “Boiler making that noise again?”"),
            ("It doesn't ask for anything", "Every ad needs one clear next step: send a WhatsApp, book a free survey, send a photo for a price. If people have to work out how to contact you, most won't bother."),
            ("The click lands in the wrong place", "An ad about boiler servicing that sends people to your homepage makes them hunt. Send them to a page about that one service, with your number at the top, or let them message you straight from the ad."),
            ("Messages wait too long for a reply", "Someone who messages three businesses usually books the first one that answers. If you can't reply during a job, set up an instant reply that says when you'll get back to them and asks what they need."),
            ("Nobody's counting the enquiries", "Reach, likes and clicks are what Facebook shows you first, and they say little about money. Count messages, calls and form enquiries, and work out what each one cost. That tells you which ad to keep."),
        ]),
        rewrites("Before and after", "The same ads, rewritten.", "Small changes to the words often do more than a bigger budget.", [
            ("Plumber · first line", "We offer a wide range of plumbing and heating services at competitive prices.", "Could be any plumber, anywhere.", "The first cold night is the worst time to find out your boiler isn't working."),
            ("Roofer · first line", "Professional roofing services. Call today for a quote.", "Nothing a customer would recognise.", "Roof leaking again? Book a free roof survey."),
            ("Electrician · next step", "Contact us for more information.", "Asks for nothing in particular.", "Getting an electric car? Send a photo of your fuse board for a price on a home charger."),
        ]),
        prose("When it isn't the ad", "Check what happens after the click.", [
            "Sometimes the ad is fine and the problem comes after the click: a slow website, no reviews, or a phone that goes to voicemail. If people click but don't get in touch, look at where the ad sends them. <a href=\"../website-not-getting-enquiries/\">Why websites don't get enquiries</a>.",
            "Some jobs also suit Google better than Facebook. When people need you today, for a burst pipe or a leaking roof, they search, so <a href=\"../google-ads/\">Google Ads</a> usually work better for those.",
        ], cls=""),
        guide_cta("Free ad check", "Send me your ad. I'll mark it up for free.", "Send a screenshot of the ad, or just your business name. I'll send back the three changes I'd make first, marked up in red pen.", "need-fix", "Get a free ad check"),
    ],
    faq=[
        ("Why do my Facebook ads get likes but no messages?", "Usually because the post was boosted or the campaign was set up for engagement, so Facebook found people who like posts. Choose a goal built around messages or leads, and give people one clear thing to do."),
        ("How long should I give an ad before changing it?", "Long enough for a fair number of people to see it, often a week or two depending on your budget. Changing an ad every day makes it hard to tell what's working. It's better to test two or three versions side by side."),
        ("Is my budget too small?", "Sometimes, but more money behind the wrong ad just gets you more of the wrong result. Fix the goal, the area and the first line first, then decide whether to spend more."),
        ("Should I stop Facebook ads and try Google instead?", "It depends on the job. Google suits urgent work that people search for. Facebook and Instagram suit planned work, like a boiler service before winter or a new bathroom. Many trades do best with both."),
        ("Can you look at my ads for free?", "Yes. Send me a screenshot of the ad, or your business name, and I'll send back the three changes I'd make first."),
    ],
    related=["facebook-instagram-ads", "google-ads", "copywriting", "website-not-getting-enquiries"],
)

PAGES["website-not-getting-enquiries"] = dict(
    kind="guide", published="2026-12-24",
    title="Website Not Getting Enquiries? Why Visitors Don't Call | Mervin Ilyaz",
    desc="People visit your website but don't call, message or fill in the form? Eight common reasons small business websites don't get enquiries, and how to fix each one.",
    crumb="Website not getting enquiries?",
    headline="Website not getting enquiries? Why visitors don't call",
    eyebrow="Guide · Websites",
    h1=["Website getting visits", "but no *calls*?"],
    lead="If people find your website but don't get in touch, something is putting them off or slowing them down. Usually it's one of these eight things, and you can check every one of them on your own phone in five minutes.",
    need="need-site", cta_label="Get a free website check",
    wa="Hi Mervin, my website isn't getting enquiries. Can you take a look? My website is: ",
    sections=[
        points("Check on your phone", "Eight reasons visitors leave without calling.",
            "Open your website on your phone, on mobile data rather than Wi-Fi, and go through these as if you were a customer.", [
            ("It's slow to load", "Most people will see your site on a phone, often on a weak signal. If the first screen takes more than a few seconds, many will go back and try the next business. Oversized photos and website-builder extras are the usual cause."),
            ("The first line doesn't say what you do or where", "“Welcome to our website” tells a stranger nothing. “Boiler repairs and servicing in Bunclody” tells them they're in the right place at a glance."),
            ("The phone number is hard to find", "Your number, a call button and a WhatsApp button should be at the top of every page, and stay in reach on a phone as people scroll."),
            ("It doesn't answer their worries", "Are you insured? Registered? Do you cover my area? Will the price change? If the answers aren't there, people ring someone whose site does say so."),
            ("There's no proof", "Reviews, photos of real jobs and the places you've worked show that you're real and that you do good work. Stock photos on their own don't."),
            ("Every service is crammed onto one page", "Someone looking for a rewire doesn't want to read about alarms and lighting first. A clear page for each main service is easier to read, and easier for Google to show for the right search."),
            ("The form is too long", "Ask for a name, a way to reply and what they need. Every extra box loses people, especially on a phone."),
            ("It looks out of date", "Old prices, a phone number that no longer works, or a copyright date from years ago make people wonder whether you're still trading."),
        ]),
        rewrites("Before and after", "The first line, rewritten.", "The first line is the one almost everyone reads. It should tell a stranger they've found the right business.", [
            ("Heating engineer", "Welcome to our website.", "Tells a stranger nothing.", "Boiler repairs and servicing in Bunclody."),
            ("Electrician", "Your trusted partner for all your electrical needs.", "Could be anyone, anywhere.", "Electrics done safely. Signed off properly."),
            ("Roofer", "Quality roofing solutions.", "Nothing a customer would search for.", "A flat roof that stays dry for 30 years. Not one you patch every winter."),
        ]),
        prose("When it isn't the website", "Check how people find you, too.", [
            "If hardly anyone visits at all, the problem is getting found, not the website. That's where your Google Business Profile, your reviews, a page for each service and, if you need calls quickly, <a href=\"../google-ads/\">Google Ads</a> come in. <a href=\"../digital-marketing-for-small-businesses/\">Where to start with digital marketing</a>.",
            "And if people do call but don't book, look at how quickly you answer and how you quote. A good website can't fix a missed call.",
        ], cls=""),
        guide_cta("Free website check", "See a better version of your website, free.", "Send me your website. I'll tell you the three changes I'd make first, and if you'd like, I'll build a one-page version for free so you can see the difference before you pay anything.", "need-site", "Get a free website check"),
    ],
    faq=[
        ("Why does my website get visitors but no enquiries?", "Usually because it's slow on a phone, doesn't say clearly what you do and where, or makes people hunt for your number. Check those three first."),
        ("How do I know how many people visit my website?", "Google Search Console is free and shows how often your site appears on Google and how many people click through. An analytics tool shows what visitors do once they arrive. I set both up on every website I build."),
        ("Should I fix my website or rebuild it?", "If the words and layout are the problem, rewriting the first screen and the contact buttons can make a big difference quickly. If it's slow, hard to change or on a builder you pay for every month, a rebuild is often quicker and cheaper than patching."),
        ("Is Wix or WordPress bad for a small business?", "No, both can work well. The problems usually come from how the site was set up: too many pages, heavy photos and vague words. Two of the concepts in my work turned six and sixteen Wix pages into one clear page each."),
        ("Can you look at my website for free?", "Yes. Send me the link and I'll send back the three changes I'd make first. I can also build a one-page version for free, so you can see the difference before you pay anything."),
    ],
    related=["websites", "copywriting", "google-ads", "digital-marketing-for-small-businesses"],
)


# 10. About: who Mervin Ilyaz is, in plain facts Google can quote -------------
ABOUT_FACTS = [
    ("Name", "Mervin Ilyaz"),
    ("Work", "Digital marketer, and founder of Mervin Ilyaz Digital Marketing"),
    ("Based in", "Dublin, Ireland"),
    ("Works with", "Tradespeople, local services and small businesses across Ireland and the UK"),
    ("Services", "<a href=\"../facebook-instagram-ads/\">Facebook and Instagram ads</a>, <a href=\"../google-ads/\">Google Ads</a>, <a href=\"../websites/\">websites</a>, <a href=\"../email-marketing/\">email marketing</a> and <a href=\"../copywriting/\">copywriting</a>"),
    ("Background", "Trained in direct-response copywriting"),
    ("Website", "<a href=\"../\">mervinilyaz.com</a>"),
    ("Contact", "WhatsApp <a href=\"https://wa.me/353851307006\">+353 85 130 7006</a> · <a href=\"mailto:mervinilyaz@outlook.com\">mervinilyaz@outlook.com</a>"),
    ("Google profile", f"<a href=\"{GOOGLE_PROFILE}\" target=\"_blank\" rel=\"noopener\">Mervin Ilyaz Digital Marketing on Google Maps</a>"),
]
ABOUT_FACTS_HTML = "\n".join(f"          <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in ABOUT_FACTS)

PAGES["about"] = dict(
    kind="about",
    title="About Mervin Ilyaz | Digital Marketer in Dublin, Ireland",
    desc="Mervin Ilyaz is a digital marketer based in Dublin, Ireland, and the founder of Mervin Ilyaz Digital Marketing. He writes and runs ads, builds websites and writes copy for tradespeople and small businesses.",
    crumb="About Mervin Ilyaz",
    eyebrow="Digital marketer · Dublin, Ireland",
    h1=["About", "*Mervin Ilyaz*."],
    lead="Mervin Ilyaz is a digital marketer based in Dublin, Ireland, and the founder of Mervin Ilyaz Digital Marketing. He writes and runs Facebook, Instagram and Google ads, builds websites and writes every word in them, for tradespeople and small businesses across Ireland and the UK.",
    need="need-check", cta_label="Get a free ad &amp; copy check",
    wa="Hi Mervin, I'd like a free ad and copy check. My business is: ",
    sections=[
        section(f"""      <div class="about-grid about-facts">
        <div class="about-media">
          <figure class="about-photo has-img">
            <img src="../images/mervin.webp" alt="Mervin Ilyaz, digital marketer in Dublin" width="800" height="1000">
          </figure>
        </div>
        <div class="about-copy">
          <p class="kicker">Quick facts</p>
          <h2>Mervin Ilyaz, at a glance.</h2>
          <dl class="facts">
{ABOUT_FACTS_HTML}
          </dl>
        </div>
      </div>"""),
        prose("In my own words", "Hi, I'm Mervin.", [
            "I'm a digital marketer based in Dublin. I trained in direct-response copywriting: writing words that have one job, which is getting the right person to take action. Everything else I do is built on that. An ad, an email, a website and a Google listing are just different places to put the right words in front of the right people.",
            "I work with small businesses: tradespeople, local services and owners who are brilliant at what they do but don't have time to write their own ads. You deal with me directly, from the first message to the first enquiry and after it.",
            "I'd rather show you than tell you, so every new client can start with a free check of their ads or website, or a free discovery project, and see the work before paying anything.",
        ]),
        ticks("What I work on", "Skills and tools.", "", [
            "Direct-response copywriting", "Meta ads: Facebook and Instagram", "Google Ads", "Hook and offer testing",
            "Landing pages", "Google Business Profile", "Local SEO", "Google Analytics",
            "Email marketing", "WhatsApp follow-up", "Social content",
        ], cls=""),
        examples("My work", "Websites and ads I've written.",
            "Every project is labelled for what it is: a live client, a site about to launch, or a concept made to show a business what's possible.",
            ["settle", "jc", "dh", "roofit", "borders"], cls="section-grey"),
    ],
    faq=[
        ("Who is Mervin Ilyaz?", "Mervin Ilyaz is a digital marketer based in Dublin, Ireland. He runs Mervin Ilyaz Digital Marketing, which writes and runs ads, builds websites and writes copy for tradespeople and small businesses."),
        ("Where is Mervin Ilyaz based?", "Dublin, Ireland. He works with businesses across Ireland and the UK, mostly over WhatsApp, phone or video call."),
        ("What does Mervin Ilyaz Digital Marketing do?", "Facebook and Instagram ads, Google Ads, websites, email marketing and copywriting, mainly for tradespeople and local businesses."),
        ("Is Mervin Ilyaz Digital Marketing an agency?", "No, it's one person. You deal with Mervin directly, from the first message to the first enquiry and after it."),
        ("How do I contact Mervin Ilyaz?", "On WhatsApp at +353 85 130 7006, by email at mervinilyaz@outlook.com, or with the form on this page."),
    ],
    related=["websites", "facebook-instagram-ads", "google-ads", "copywriting"],
)


# ---------- template ----------
def faq_html(items):
    ds = "\n".join(f"""        <details>
          <summary><span>{q}</span></summary>
          <p>{a}</p>
        </details>""" for q, a in items)
    return f"""  <section class="section" id="faq">
    <div class="wrap faq-grid">
      <header class="section-head">
        <p class="kicker">FAQ</p>
        <h2>Questions people ask first.</h2>
      </header>
      <div class="faq">
{ds}
        <p class="faq-cta"><span>Still got a question?</span> <a class="text-link" href="#contact" data-need="need-check">Ask it here <svg class="ic"><use href="#i-arrow"/></svg></a> <a class="text-link wa-only" href="#contact" data-wa="Hi Mervin, I've a quick question: ">Or on WhatsApp <svg class="ic"><use href="#i-arrow"/></svg></a></p>
      </div>
    </div>
  </section>"""


def related_html(slugs):
    cards = "\n".join(f"""        <li><a href="../{s}/"><h3>{LINKS[s]}</h3><p>{BLURBS[s]}</p><svg class="ic"><use href="#i-arrow"/></svg></a></li>""" for s in slugs)
    return f"""  <section class="section section-grey related-section">
    <div class="wrap">
      <p class="label related-label">Keep reading</p>
      <ul class="related">
{cards}
      </ul>
    </div>
  </section>"""


def contact_html(need):
    form = CONTACT_FORM
    # tick the right option for this page
    form = form.replace(' checked>', '>', 1)
    form = form.replace(f'id="{need}" value=', f'id="{need}" checked value=', 1) if f'id="{need}"' in form else CONTACT_FORM
    return f"""  <section class="section section-ink" id="contact">
    <div class="wrap contact-grid">
      <div class="contact-copy">
        <p class="kicker">Free ad &amp; copy check</p>
        <h2>Send me what you've got. I'll mark it up for free.</h2>
        <p class="section-intro">Send me an ad you're running, your website or just your business name. I'll go through it and send back the three changes I'd make first. Or ask for a free discovery project and see the work before you pay. WhatsApp is quickest, or use the form. I'll reply <span data-config="replyTime">as soon as possible</span>.</p>
        <div class="contact-actions">
          <a href="https://wa.me/353851307006" class="btn btn-wa" data-wa="Hi Mervin, I'd like a free ad and copy check. My business is: ">
            <svg class="ic ic-fill"><use href="#i-wa"/></svg> WhatsApp <span data-config="whatsappDisplay">+353 85 130 7006</span>
          </a>
          <a href="mailto:mervinilyaz@outlook.com" class="contact-email" data-email>
            <svg class="ic"><use href="#i-mail"/></svg> <span data-config="email">mervinilyaz@outlook.com</span>
          </a>
        </div>
      </div>

      {form}
    </div>
  </section>"""


def footer_html(prefix):
    svc = "".join(f'<a href="{prefix}{s}/">{LINKS[s].replace(" &amp; ", " &amp; ")}</a>' for s in ["facebook-instagram-ads", "google-ads", "websites", "email-marketing", "copywriting"])
    trades = "".join(f'<a href="{prefix}{s}/">{t}</a>' for s, t in [("marketing-for-plumbers", "Plumbers &amp; heating"), ("marketing-for-electricians", "Electricians"), ("marketing-for-roofers", "Roofers &amp; gutters")])
    guides = "".join(f'<a href="{prefix}{s}/">{t}</a>' for s, t in [("digital-marketing-for-small-businesses", "Digital marketing: where to start"), ("facebook-ads-not-working", "Facebook ads not working?"), ("website-not-getting-enquiries", "Website not getting enquiries?")])
    return svc, trades, guides


def page_html(slug, p):
    url = f"{SITE}{slug}/"
    h1 = " ".join(f'<span class="h1-line">{pen(line)}</span>' for line in p["h1"])
    business = {"@type": "ProfessionalService", "@id": SITE + "#business", "name": "Mervin Ilyaz Digital Marketing", "url": SITE,
                "telephone": "+353851307006", "address": {"@type": "PostalAddress", "addressLocality": "Dublin", "addressCountry": "IE"},
                "hasMap": GOOGLE_PROFILE, "sameAs": [GOOGLE_PROFILE]}
    if p.get("kind") == "guide":
        main = {"@type": "Article", "@id": url + "#article", "headline": p["headline"], "description": p["desc"].replace("&amp;", "&"),
                "url": url, "mainEntityOfPage": url, "inLanguage": "en-IE", "image": SITE + "images/og-image.png",
                "datePublished": p["published"], "dateModified": p.get("modified", p["published"]),
                "author": {"@type": "Person", "@id": SITE + "#mervin", "name": "Mervin Ilyaz", "url": SITE},
                "publisher": business}
    elif p.get("kind") == "about":
        main = {"@type": "AboutPage", "@id": url + "#page", "url": url, "name": p["title"].replace("&amp;", "&"),
                "description": p["desc"], "inLanguage": "en-IE",
                "mainEntity": {"@type": "Person", "@id": SITE + "#mervin", "name": "Mervin Ilyaz", "givenName": "Mervin", "familyName": "Ilyaz",
                               "jobTitle": "Digital Marketer", "image": SITE + "images/mervin.webp", "url": url,
                               "description": p["desc"], "worksFor": business,
                               "address": {"@type": "PostalAddress", "addressLocality": "Dublin", "addressCountry": "IE"},
                               "knowsAbout": ["Facebook advertising", "Instagram advertising", "Google Ads", "Email marketing", "Copywriting",
                                              "Direct-response copywriting", "Web design", "Local SEO", "Google Business Profile"]}}
    else:
        main = None
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            main or {"@type": "Service", "@id": url + "#service", "name": p["service"], "serviceType": p["service"],
             "url": url, "description": p["desc"].replace("&amp;", "&"),
             "provider": {"@type": "ProfessionalService", "@id": SITE + "#business", "name": "Mervin Ilyaz Digital Marketing", "url": SITE,
                          "telephone": "+353851307006", "address": {"@type": "PostalAddress", "addressLocality": "Dublin", "addressCountry": "IE"},
                          "hasMap": GOOGLE_PROFILE, "sameAs": [GOOGLE_PROFILE]},
             "areaServed": [{"@type": "Country", "name": "Ireland"}, {"@type": "Country", "name": "United Kingdom"}]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": p["crumb"].replace("&amp;", "&"), "item": url}]},
        ],
    }
    sections = "\n\n".join(p["sections"])
    svc, trades, guides = footer_html("../")
    return f"""<!DOCTYPE html>
<html lang="en-IE">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{p["title"]}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{p["desc"]}">
<meta name="theme-color" content="#FFFFFF">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if p.get('kind') == 'guide' else 'website'}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Mervin Ilyaz Digital Marketing">
<meta property="og:locale" content="en_IE">
<meta property="og:title" content="{p["title"]}">
<meta property="og:description" content="{p["desc"]}">
<meta property="og:image" content="{SITE}images/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Mervin Ilyaz Digital Marketing logo: the letters MI underlined in red pen">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
<link rel="icon" href="../favicon.ico" sizes="48x48">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900&family=Caveat:wght@600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Schibsted+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<script>if(!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches))document.documentElement.classList.add("motion");if("scrollRestoration" in history)history.scrollRestoration="manual";try{{var n=performance.getEntriesByType("navigation")[0];if(n&&n.type==="reload"&&location.hash)history.replaceState(null,"",location.pathname+location.search);}}catch(e){{}}</script>
<link rel="stylesheet" href="../styles.css?v={VERSION}">
</head>
<body id="top" class="inner-page">

{SPRITE}

<a class="skip-link" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>

<header class="site-header">
  <div class="wrap header-inner">
    <a href="../" class="brand" aria-label="Mervin Ilyaz Digital Marketing, home">
      {BRAND_MARK}
      <span class="brand-text">
        <span class="brand-name" data-config="name">Mervin Ilyaz</span>
        <span class="brand-sub">Digital Marketing</span>
      </span>
    </a>
    <nav class="main-nav" id="mainNav" aria-label="Main">
      <a href="../#services">Services</a>
      <a href="../#work">Work</a>
      <a href="../about/">About</a>
      <a href="#faq">FAQ</a>
      <a href="#contact" class="btn btn-ink btn-sm" data-need="need-check">Free ad check</a>
    </nav>
    <button class="nav-toggle" id="navToggle" type="button" aria-expanded="false" aria-controls="mainNav">Menu</button>
  </div>
</header>

<main id="main">

  <section class="hero page-hero">
    <div class="wrap">
      <nav class="crumbs label" aria-label="Breadcrumb"><a href="../">Home</a><span aria-hidden="true">/</span><span aria-current="page">{p["crumb"]}</span></nav>
      <p class="label hero-eyebrow">{p["eyebrow"]}</p>
      <h1>{h1}</h1>
      <div class="hero-foot">
        <p class="lead">{p["lead"]}</p>
        <div class="hero-ctas">
          <a href="#contact" class="btn btn-ink" data-need="{p["need"]}">{p["cta_label"]} <svg class="ic"><use href="#i-arrow"/></svg></a>
          <a href="#contact" class="btn btn-wa wa-only" data-wa="{p["wa"]}"><svg class="ic ic-fill"><use href="#i-wa"/></svg> WhatsApp</a>
        </div>
      </div>
    </div>
  </section>

{sections}

{faq_html(p["faq"])}

{related_html(p["related"])}

{contact_html(p["need"])}

</main>

<footer class="site-footer">
  <div class="wrap">
    <div class="footer-links">
      <nav aria-label="Services"><p class="label">Services</p>{svc}</nav>
      <nav aria-label="Who I work with"><p class="label">Who I work with</p>{trades}</nav>
      <nav aria-label="Free guides"><p class="label">Free guides</p>{guides}</nav>
    </div>
    <div class="footer-inner">
      <p>© <span id="year">2026</span> <span data-config="brand">Mervin Ilyaz Digital Marketing</span> · Ads, email, websites and copy for small businesses, <span data-config="town">Dublin</span></p>
      <nav aria-label="Footer">
        <a href="../">Home</a>
        <a href="../#work">Work</a>
        <a href="../about/">About</a>
        <a href="#contact">Contact</a>
        <a href="{GOOGLE_PROFILE}" target="_blank" rel="noopener">Google profile</a>
      </nav>
    </div>
  </div>
</footer>

<div class="dock hide" id="dock">
  <a href="#contact" class="dock-check" data-need="{p["need"]}">{p["cta_label"]} <svg class="ic"><use href="#i-arrow"/></svg></a>
  <a href="#contact" class="dock-wa wa-only" data-wa="{p["wa"]}" aria-label="Message me on WhatsApp"><svg class="ic ic-fill"><use href="#i-wa"/></svg><span>WhatsApp</span></a>
</div>

<script src="../script.js?v={VERSION}"></script>
</body>
</html>
"""


def build():
    for slug, p in PAGES.items():
        out = ROOT / slug / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page_html(slug, p), encoding="utf-8")
        words = len(re.sub(r"<[^>]+>", " ", "\n".join(p["sections"]) + p["lead"] + " ".join(a for _, a in p["faq"])).split())
        print(f"{slug:30s} {words:5d} words")
    # sitemap
    today = "2026-12-24"
    urls = [(SITE, today)] + [(f"{SITE}{s}/", today) for s in PAGES]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n" for u, d in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("sitemap:", len(urls), "urls")


if __name__ == "__main__":
    build()
