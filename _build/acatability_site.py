"""Builds every page under acatability/ plus robots.txt, sitemap.xml and
llms.txt. Edit the words here, then run from the repo root:
    python3 _build/acatability_site.py
(GitHub Pages skips folders starting with "_", so this file is not published.)
Styles live in acatability/site.css (the app's Macaron Stationery look), the cat in acatability/cat.js."""
import json, os, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://qurek.biz"
TODAY = "2026-12-07"
# Out since 24 Nov 2026. Every "get the app" link goes here.
APP_STORE_URL = "https://apps.apple.com/app/id6805119917"

def esc(s): return html.escape(s, quote=True)

# Apple's official black "Download on the App Store" badge, unchanged. Apple's
# marketing guidelines: at least 40 px tall, clear space a quarter of its
# height (the 12px cta-row gap at 48px), one per page, never recoloured,
# tilted or animated. The footer carries Apple's credit line.
def badge(h=48):
    return (f'<a class="app-badge" href="{APP_STORE_URL}"><img src="/acatability/img/app-store-badge.svg" '
            f'width="{round(h * 119.66407 / 40)}" height="{h}" alt="Download on the App Store" /></a>')

SPARK_DEF = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><symbol id="spark" viewBox="0 0 24 24"><path d="M12 2C12.8 8 16 11.2 22 12 16 12.8 12.8 16 12 22 11.2 16 8 12.8 2 12 8 11.2 11.2 8 12 2Z" fill="#FFE08A" stroke="#46203A" stroke-width="1.6" stroke-linejoin="round"/></symbol></defs></svg>"""

def spark(cls="spark-i"): return f'<svg class="{cls}" aria-hidden="true"><use href="#spark"/></svg>'

def ui(name, cls="", w=None):
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="/acatability/img/ui/{name}.svg" alt="" aria-hidden="true"' + (f' width="{w}"' if w else "") + " />"

PAW = '<img src="/acatability/img/ui/paw.svg" alt="" width="26" height="26" />'

ICON = {
    "journal": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M9 9h6M9 13h4"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "clock": '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    "friends": '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 19c.6-3.4 3-5 6-5s5.4 1.6 6 5M15 14.5c2.6-.3 5 1 5.6 4"/>',
    "gift": '<rect x="4" y="9" width="16" height="11" rx="2"/><path d="M3 9h18M12 9v11M12 9c-2-4-6-4-6-1.5S10 9 12 9c2 0 6 1 6-1.5S14 5 12 9z"/>',
    "star": '<path d="M12 3l2.2 5 5.3.5-4 3.6 1.2 5.3L12 14.7 7.3 17.4l1.2-5.3-4-3.6 5.3-.5z"/>',
    "widget": '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="16" height="7" rx="2"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    "lock": '<rect x="5" y="10" width="14" height="10" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    "book": '<path d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 6v14"/>',
    "tag": '<path d="M4 12V5a1 1 0 0 1 1-1h7l8 8-8 8z"/><circle cx="8.5" cy="8.5" r="1.5"/>',
    "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.01"/>',
    "press": '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M8 9h8M8 13h5"/>',
}

# One pastel per area, like the app: journal/heart = strawberry, minutes = sky,
# friends/bell = lavender, gifts/star = butter, privacy = mint.
TONE = {"journal": "", "heart": "", "clock": "sky", "friends": "lav", "gift": "butter", "star": "butter",
        "widget": "sky", "bell": "lav", "lock": "mint", "book": "peach", "tag": "butter", "question": "lav", "press": "sky"}

def icon(name, cls="icon"):
    tone = TONE.get(name, "")
    if tone: cls += " " + tone
    return f'<div class="{cls}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg></div>'

ORG = {"@type": "Organization", "@id": f"{BASE}/#org", "name": "Qurek Limited", "url": f"{BASE}/",
       "email": "info@qurek.biz", "address": {"@type": "PostalAddress", "addressCountry": "GB"}}

APP_DESC = ("An app for iPhone and iPad where you keep small daily self-care habits with friends. Each day you check in with a "
            "private journal, a few things you're grateful for and your journalling or meditation minutes. Friends in "
            "your pact see that you showed up, plus only what you choose to share. A cat cheers you on. Free on your "
            "own; one plan brings up to four friends in, and they join free.")

APP = {
    "@type": "MobileApplication", "@id": f"{BASE}/acatability/#app", "name": "Acatability",
    # Aida (GEO), 3 Dec 2026: the App Store name, so search and AI tie the store page to this site.
    "alternateName": "Acatability: Self Care Buddy", "sameAs": [APP_STORE_URL],
    "description": APP_DESC, "operatingSystem": "iOS, iPadOS", "applicationCategory": "LifestyleApplication",
    "url": f"{BASE}/acatability/", "downloadUrl": APP_STORE_URL, "image": f"{BASE}/acatability/icon.png",
    "screenshot": [f"{BASE}/acatability/img/{n}.jpg" for n in ("check-in", "pact", "today", "history", "recap")],
    "author": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
    "offers": [
        {"@type": "Offer", "name": "Solo", "price": "0", "priceCurrency": "GBP"},
        {"@type": "Offer", "name": "Pact, monthly", "price": "4.99", "priceCurrency": "GBP"},
        {"@type": "Offer", "name": "Pact, yearly", "price": "34.99", "priceCurrency": "GBP"},
        {"@type": "Offer", "name": "Founding Pact, one payment", "price": "40.00", "priceCurrency": "GBP", "priceValidUntil": "2026-12-31"},
    ],
}

NAV = [("/acatability/how-it-works/", "How it works"), ("/acatability/pricing/", "Pricing"),
       ("/acatability/faq/", "FAQ"), ("/acatability/guides/", "Guides")]

def crumbs_ld(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (p, n) in enumerate(trail)]}

def page(path, title, desc, body, ld=(), current=None, og_type="website", scripts=""):
    url = BASE + path
    graph = {"@context": "https://schema.org", "@graph": [ORG, *ld]}
    nav = "\n".join(
        f'        <li><a href="{p}"{" aria-current=\"page\"" if p == current else ""}>{n}</a></li>' for p, n in NAV)
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta name="theme-color" content="#FFF6F1" media="(prefers-color-scheme: light)" />
  <meta name="theme-color" content="#2A1622" media="(prefers-color-scheme: dark)" />
  <meta property="og:site_name" content="Acatability" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:image" content="{BASE}/acatability/img/og.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/png" href="/acatability/icon.png" />
  <link rel="apple-touch-icon" href="/acatability/icon.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Chewy&family=Fredoka:wght@600;700&family=Nunito:wght@700;800;900&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/acatability/site.css" />
  <script type="application/ld+json">
{json.dumps(graph, indent=2, ensure_ascii=False)}
  </script>
</head>
<body>
  {SPARK_DEF}
  <header class="site-head">
    <div class="wrap">
      <a class="logo" href="/acatability/"><img src="/acatability/icon.png" width="36" height="36" alt="" /><span class="logo-word">Acatability</span></a>
      <ul class="nav">
{nav}
      </ul>
    </div>
  </header>

  <main>
{body}
  </main>

  <footer class="site-foot">
    <div class="wrap">
      <div class="paws" aria-hidden="true">{PAW}{PAW}{PAW}</div>
      <nav aria-label="Footer">
        <a href="/acatability/">Home</a>
        <a href="/acatability/how-it-works/">How it works</a>
        <a href="/acatability/pricing/">Pricing</a>
        <a href="/acatability/faq/">FAQ</a>
        <a href="/acatability/guides/">Guides</a>
        <a href="/acatability/press/">Press kit</a>
        <a href="https://niacod.github.io/acatability-legal/privacy">Privacy</a>
        <a href="https://niacod.github.io/acatability-legal/terms">Terms</a>
        <a href="mailto:info@qurek.biz">Contact</a>
      </nav>
      <p>Acatability is made by <a href="/">Qurek Limited</a>, a company registered in England and Wales, company number 17352866. Registered office: Bartle House, 9 Oxford Court, Manchester, M2 3WQ.</p>
      <p class="small">Apple, the Apple logo, iPhone, iPad and App Store are trademarks of Apple Inc., registered in the U.S. and other countries.</p>
      <p class="small"><a href="https://fazier.com" target="_blank" rel="noopener"><img src="https://fazier.com/api/v1//public/badges/launch_badges.svg?badge_type=launched&theme=light" width="120" alt="Fazier badge" loading="lazy" /></a></p>
    </div>
  </footer>
{scripts}</body>
</html>
"""

def write(rel, text):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f: f.write(text)

SHOTS = [
    ("today", "Today", "Today: Persik the cat cheers under bunting, day 9, and you showed up today"),
    ("check-in", "Check in", "The daily check-in: an intention, a journal prompt from your cat, and Done for today"),
    ("pact", "Your pact", "The Pact tab: you and Priya on the sofa, 2 of 2 showed up today, 4 together days this month"),
    ("history", "Your days", "Your days: a calendar with a paw on every day you showed up"),
    ("recap", "Recap", "Recap: 6 days you showed up last week, with a Play button, plus month and year"),
    ("me", "Me", "Me: your cat's name and colour, cat sounds and settings"),
]

def phone(name, alt, eager=False):
    lazy = "" if eager else ' loading="lazy"'
    return f'<img class="phone" src="/acatability/img/{name}.jpg" width="600" height="1300" alt="{esc(alt)}"{lazy} />'

def heading(text, sub=None, eyebrow=None, hid=None):
    idattr = f' id="{hid}"' if hid else ""
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    s = f'<p class="lede">{sub}</p>' if sub else ""
    return f'<div class="section-head center">{eb}<h2{idattr}>{text}</h2>{s}</div>'

def page_title(icon_name, text):
    return (f'<div class="page-title">{icon(icon_name, "tile")}<h1>{text}</h1>'
            f'{ui("bow", "bow", 38)}</div>')

# ---------------------------------------------------------------- FAQ data
FAQS = [
    ("What is Acatability?", "An app for iPhone and iPad where you keep small daily self-care habits with friends. You check in each day with a private journal, a few good things and your minutes. Friends see you showed up. A cat cheers you on."),
    ("Is Acatability free?", "Yes, on your own, for good. Check-ins, your whole history, recaps and your cat are free. A pact with friends is £4.99 a month or £34.99 a year, with a 14-day free trial."),
    ("How many friends can join my pact?", "Up to 4, so 5 of you in total. Friends join with a 6-digit invite code."),
    ("Do my friends have to pay?", "No. One person pays. Everyone they invite joins free."),
    ("Can my friends read my journal?", "No. Your journal is never shown to anyone. Friends see that you checked in, plus only what you choose to share, like your gratitude or minutes."),
    ("What do I do each day?", "Check in: write a line or two, list a few things you're grateful for, and tap how many minutes you journalled or meditated. It takes about 5 minutes."),
    ("What if I miss a day?", "Nothing bad happens. Your total days stay, and your cat never tells you off. Just check in the next day."),
    ("Does it send notifications?", "Only if you say yes. Then your cat says hi once a day, only on days you haven't checked in. You can also hear when a friend checks in: just their name."),
    ("Is Acatability therapy or a medical app?", "No. It's a daily habit app, not a treatment. If you're struggling, please talk to a doctor. In the UK and Ireland you can call Samaritans free on 116 123."),
    ("Is it on Android?", "Not yet. Acatability is made for iPhone and iPad."),
    ("Where do I get Acatability?", "On the App Store. It's free to download."),
    ("Where is my data kept?", "On servers in London. No ads, no tracking. Only anonymous usage counts, and you can turn them off. You can delete your account any time in the app."),
    ("Who makes Acatability?", "Qurek Limited, a small company in England and Wales. Say hi at info@qurek.biz."),
]

def faq_html(items):
    return "\n".join(f"""          <details>
            <summary>{esc(q)}</summary>
            <p>{esc(a)}</p>
          </details>""" for q, a in items)

def faq_ld(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

GET_APP = f"""
    <section id="join" aria-labelledby="join-title">
      <div class="wrap narrow">
        <div class="card tinted center">
          <h2 id="join-title">Your cat is waiting</h2>
          <p class="muted">Free on your own. Bring friends any time.</p>
          <div class="cta-row"><a class="button" href="{APP_STORE_URL}">Get the app</a></div>
        </div>
      </div>
    </section>"""

CAT_JS = """  <script src="/acatability/cat.js"></script>
  <script>
    // The app's cat: tap for a trick and a new line in the speech bubble
    // (typed letter by letter, like in the app). Swatches change his
    // colour.
    (function () {
      // The hero's two cats touching heads, like the app's sign-in.
      if (document.getElementById("cat-r")) {
        new AcatCat(document.getElementById("cat-r"), { color: "grey", mood: "happy", nuzzle: true });
        new AcatCat(document.getElementById("cat-l"), { color: "calico", mood: "happy", nuzzle: true });
      }
      var cat = new AcatCat(document.getElementById("cat"), { color: "calico" });
      var bubble = document.getElementById("bubble");
      var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      var tricks = ["wave", "clap", "jump", "purr"], next = 0;
      var lines = ["Meow!", "Did you check in today?", "Bring a friend. I'll cheer for two.", "Purr...", "I never tell you off.", "Meow! Pick my colour."];
      var line = 0, typing = null;
      function say(text) {
        clearInterval(typing);
        if (still) { bubble.textContent = text; return; }
        var i = 0;
        bubble.textContent = "";
        typing = setInterval(function () {
          bubble.textContent = text.slice(0, ++i);
          if (i >= text.length) clearInterval(typing);
        }, 38);
      }
      document.getElementById("cat-stage").addEventListener("click", function () {
        cat.play(tricks[next]);
        next = (next + 1) % tricks.length;
        line = (line + 1) % lines.length;
        say(lines[line]);
      });
      document.querySelectorAll(".swatches button").forEach(function (b) {
        b.addEventListener("click", function () {
          document.querySelectorAll(".swatches button").forEach(function (o) { o.setAttribute("aria-pressed", "false"); });
          b.setAttribute("aria-pressed", "true");
          cat.setColor(b.getAttribute("data-color"));
          cat.play("jump");
          say("Ooh, " + b.getAttribute("aria-label").toLowerCase() + "!");
        });
      });
      var seen = false;
      new IntersectionObserver(function (es) {
        if (seen || !es[0].isIntersecting) return;
        seen = true;
        setTimeout(function () { cat.play("wave"); next = 1; say("Meow! Tap me."); }, 400);
      }).observe(document.getElementById("cat-stage"));
    })();
  </script>
"""

SWATCHES = """<div class="swatches" role="group" aria-label="Pick a cat colour">
            <button type="button" data-color="grey" style="--c:#B0A8B9" aria-label="Grey" aria-pressed="false"></button>
            <button type="button" data-color="orange" style="--c:#F5A764" aria-label="Orange" aria-pressed="false"></button>
            <button type="button" data-color="white" style="--c:#FFFAF5" aria-label="White" aria-pressed="false"></button>
            <button type="button" data-color="black" style="--c:#4B3B49" aria-label="Black" aria-pressed="false"></button>
            <button type="button" data-color="calico" style="--c:conic-gradient(#F5A764 0 35%, #FFFAF5 0)" aria-label="Calico" aria-pressed="true"></button>
            <button type="button" data-color="tabby" style="--c:repeating-linear-gradient(90deg,#DCAA7E 0 5px,#B07650 5px 8px)" aria-label="Tabby" aria-pressed="false"></button>
          </div>"""

def feature(ic, title, text):
    return f'<div class="card feature">{icon(ic)}<h3>{title}</h3><p>{text}</p></div>'

FEATURES = [
    ("journal", "Private journal", "A few lines a day. Nobody else can ever read them."),
    ("heart", "Gratitude", "Notice the good, even on rough days."),
    ("clock", "Minutes", "Log journalling or meditation. Tap 1, 5, 10."),
    ("friends", "A pact of 5", "See who checked in. Send a paw. Nudge a friend."),
    ("gift", "Cat gifts", "Some days your cat brings a gift. 30 to find."),
    ("star", "Your recap", "Your week, month and year as a little story. Free."),
    ("widget", "Widget", "Your cat on your home screen. Naps until you check in."),
    ("bell", "Gentle hellos", "One a day, only if you want it. Never a telling-off."),
]

PRICE_CARDS = """<div class="grid three">
          <div class="card price-card">
            <h3>Solo</h3>
            <p class="price">Free</p>
            <p class="muted">For good. Check-ins, your whole history, recaps, your cat.</p>
          </div>
          <div class="card price-card best">
            <span class="tag ribbon-tag">For friends</span>
            <h3>Pact</h3>
            <p class="price">£4.99<small> / month</small></p>
            <p class="muted">Or £34.99 a year. You + 4 friends, who join free.</p>
          </div>
          <div class="card price-card gold">
            <h3>Founding Pact</h3>
            <p class="price">£40<small> once</small></p>
            <p class="muted">One payment, yours for good. On sale until 31 Dec 2026.</p>
          </div>
        </div>"""

# ---------------------------------------------------------------- Home
home_body = f"""
    <section class="hero">
      <div class="wrap">
        <div class="hero-card">
          <div class="bunting" aria-hidden="true"></div>
          {ui("sparkle", "spark", 18)}{ui("sparkle", "spark", 14)}{ui("sparkle", "spark", 14)}
          <h1 class="sticker">Acatability</h1>
          <p class="h1">Tiny habits for your mind. Kept with friends.</p>
          <p class="lede">5 calm minutes a day: journal, gratitude, meditation. Your friends see you showed up. A cat cheers you on.</p>
          <div class="cta-row">
            {badge()}
            <a class="button ghost" href="/acatability/how-it-works/">See how it works</a>
          </div>
          <div class="scene">
            <div class="scene-in">
              <div class="duo-wrap">
                <div class="cushion" aria-hidden="true"></div>
                <div class="duo" role="img" aria-label="Two cats touching heads">
                  <div class="duo-cat right"><canvas id="cat-r"></canvas></div>
                  <div class="duo-cat left"><canvas id="cat-l"></canvas></div>
                  {ui("heart", "duo-heart")}
                </div>
                <p class="speech">Meow! I saved you a spot.</p>
              </div>
            </div>
            <span class="die">{ui("paw")}Out now for iPhone and iPad</span>
          </div>
        </div>
      </div>
    </section>

    <section aria-labelledby="steps-title">
      <div class="wrap">
        {heading("3 steps. That's it.", eyebrow="How it works", hid="steps-title")}
        <div class="steps">
          <figure class="step">
            <div class="num">1</div>
            <h3>Check in</h3>
            <p>Write, list a few good things, log your minutes. Only you read it.</p>
            {phone("check-in", "The daily check-in: an intention, a journal prompt from your cat, and Done for today")}
          </figure>
          <figure class="step">
            <div class="num">2</div>
            <h3>Bring your friends</h3>
            <p>Send a code. Up to 4 friends join your pact, free.</p>
            {phone("pact", "The Pact tab: you and Priya on the sofa, 2 of 2 showed up today, 4 together days this month")}
          </figure>
          <figure class="step">
            <div class="num">3</div>
            <h3>Keep it going</h3>
            <p>Show up daily. Your cat goes wild.</p>
            {phone("today", "Today: Persik the cat cheers under bunting, day 9, and you showed up today")}
          </figure>
        </div>
        <p class="swipe-hint">Swipe for more</p>
      </div>
    </section>

    <section aria-labelledby="cat-title">
      <div class="wrap narrow">
        <div class="card washi center meet">
          {heading("Meet your cat", sub="6 colours. You pick the name. Go on, tap.", hid="cat-title")}
          <div class="stage-wrap">
            <p class="bubble" id="bubble" aria-live="polite">Meow!</p>
            <button class="stage" id="cat-stage" type="button" aria-label="The Acatability cat. Tap for a trick">
              <canvas id="cat" aria-hidden="true"></canvas>
            </button>
          </div>
          {SWATCHES}
        </div>
      </div>
    </section>

    <section aria-labelledby="inside-title">
      <div class="wrap">
        {heading("Small, soft and a bit silly", eyebrow="What's inside", hid="inside-title")}
        <div class="grid four">
          {"".join(feature(*f) for f in FEATURES)}
        </div>
      </div>
    </section>

    <section aria-labelledby="peek-title">
      <div class="wrap">
        {heading("Peek inside", sub="Real screens from the app.", eyebrow="Screenshots", hid="peek-title")}
        <div class="gallery">
          {"".join(f'<figure class="shot">{phone(n, alt)}<figcaption>{cap}</figcaption></figure>' for n, cap, alt in SHOTS)}
        </div>
        <p class="swipe-hint">Swipe for more</p>
      </div>
    </section>

    <section aria-labelledby="recap-title">
      <div class="wrap">
        <div class="split">
          <div>
            <p class="eyebrow">Recap</p>
            <h2 id="recap-title">Your week, as a little story</h2>
            <p class="lede">Days you showed up. Minutes on yourself. Good things you noticed.</p>
            <ul class="ticks">
              <li>Week, month and year.</li>
              <li>Free for everyone.</li>
              <li>Share a picture: numbers and favourites only. Never your journal.</li>
            </ul>
          </div>
          {phone("recap", "Recap: 6 days you showed up last week, with a Play button, plus month and year")}
        </div>
      </div>
    </section>

    <section aria-labelledby="private-title">
      <div class="wrap narrow">
        <div class="card mint">
          {icon("lock")}
          <h2 id="private-title">Your words stay yours</h2>
          <p class="lede">Friends see that you showed up. Never what you wrote.</p>
          <ul class="ticks">
            <li>Your journal is never shown to anyone.</li>
            <li>You pick what friends see: gratitude, minutes, or nothing.</li>
            <li>No ads. No tracking. No personal analytics.</li>
            <li>Stored in London. Delete your account any time.</li>
          </ul>
        </div>
      </div>
    </section>

    <section aria-labelledby="price-title">
      <div class="wrap">
        {heading("Free on your own. For good.", sub="One plan brings up to 4 friends in. They join free.", eyebrow="Pricing", hid="price-title")}
        {PRICE_CARDS}
        <p class="center" style="margin-top:18px"><a href="/acatability/pricing/">Full pricing and the 14-day free trial</a></p>
      </div>
    </section>

    <section aria-labelledby="faq-title">
      <div class="wrap narrow">
        {heading("Quick questions", hid="faq-title")}
        <div class="faq">
{faq_html([FAQS[4], FAQS[3], FAQS[6], FAQS[9]])}
        </div>
        <p class="center" style="margin-top:18px"><a href="/acatability/faq/">All questions</a></p>
      </div>
    </section>
{GET_APP}"""

write("acatability/index.html", page(
    "/acatability/", "Acatability: self-care habits with friends, and a cat",
    "Acatability is an app for iPhone and iPad where you keep small daily self-care habits with friends: a private journal, gratitude and meditation minutes. Friends see you showed up, and a cute cat cheers you on. Free on your own.",
    home_body,
    ld=[{"@type": "WebSite", "@id": f"{BASE}/acatability/#site", "name": "Acatability", "url": f"{BASE}/acatability/",
         "publisher": {"@id": f"{BASE}/#org"}, "inLanguage": "en-GB"}, APP],
    scripts=CAT_JS))

# ---------------------------------------------------------------- How it works
def split(eyebrow, hid, title, lede, ticks, img, alt, flip=False):
    t = "".join(f"<li>{x}</li>" for x in ticks)
    return f"""
    <section aria-labelledby="{hid}">
      <div class="wrap">
        <div class="split{' flip' if flip else ''}">
          <div>
            <p class="eyebrow">{eyebrow}</p>
            <h2 id="{hid}">{title}</h2>
            <p class="lede">{lede}</p>
            <ul class="ticks">{t}</ul>
          </div>
          {phone(img, alt)}
        </div>
      </div>
    </section>"""

how_body = f"""
    <div class="wrap">
      <p class="crumbs"><a href="/acatability/">Home</a> · How it works</p>
      {page_title("book", "How it works")}
      <p class="lede">One small check-in a day. Your friends. Your cat. Here's every bit of it.</p>
    </div>
{split("Every day", "checkin-title", "The daily check-in", "About 5 minutes. Morning or night.", [
    "Write a line or two. Only you can read it.",
    "List a few things you're grateful for.",
    "Tap your minutes: journalling or meditation.",
    "Stuck? Ask for a prompt. Want focus? Set an intention.",
], "check-in", "The check-in page: an intention to share with Priya, a journal prompt, and Done for today")}
{split("Together", "pact-title", "Your pact", "A small group that shows up for each other.", [
    "Up to 5 of you. Friends join with a code, free.",
    "See who checked in, and when.",
    "Send a paw. Nudge someone, once a day.",
    "Count the days you all checked in.",
], "pact", "The Pact tab: you and Priya on the sofa, 2 of 2 showed up today", flip=True)}
{split("Your cat", "cat-title", "A cat in your corner", "Cheers when you show up. Never tells you off.", [
    "6 colours. You choose the name.",
    "Meows, purrs, and a hiss if you pull his tail. He forgives you.",
    "Some days he brings a gift. 30 to find.",
    "Day 1, 7, 30 and 365: a big thank-you.",
], "today", "Today: your cat celebrating a check-in under bunting")}
{split("Looking back", "history-title", "History and recaps", "Every day you showed up, in one place.", [
    "List or calendar. Search anything.",
    "Open a day to read it again.",
    "Week, month and year recaps, free.",
], "history", "Your days: a calendar with a paw on every day you showed up", flip=True)}
    <section aria-labelledby="extras-title">
      <div class="wrap">
        {heading("Little extras", hid="extras-title")}
        <div class="grid three">
          {feature("bell", "Gentle hellos", "Off until you say yes. One a day, only if you haven't checked in.")}
          {feature("widget", "Home-screen widget", "Your cat naps until you check in, then cheers.")}
          {feature("lock", "Private by design", "No ads, no tracking. Your journal is never shared.")}
        </div>
        <div class="cta-row" style="margin-top:28px">{badge()}<a class="button ghost" href="/acatability/pricing/">See pricing</a></div>
      </div>
    </section>"""

write("acatability/how-it-works/index.html", page(
    "/acatability/how-it-works/", "How Acatability works: daily check-ins with friends",
    "How Acatability works: a 5-minute daily check-in (private journal, gratitude, meditation minutes), a pact of up to 5 friends, a cat that cheers you on, and free recaps.",
    how_body, ld=[APP, crumbs_ld([("/acatability/", "Acatability"), ("/acatability/how-it-works/", "How it works")])],
    current="/acatability/how-it-works/"))

# ---------------------------------------------------------------- Pricing
def price_card(name, price, small, note, ticks, best=False, tag=None, gold=False):
    t = "".join(f"<li>{x}</li>" for x in ticks)
    tg = f'<span class="tag ribbon-tag">{tag}</span>' if tag else ""
    return f"""<div class="card price-card{' best' if best else ''}{' gold' if gold else ''}">{tg}<h2 class="h3">{name}</h2><p class="price">{price}<small>{small}</small></p><p class="muted">{note}</p><ul class="ticks">{t}</ul></div>"""

pricing_faq = [
    ("Is there a free trial?", "Yes, the first time you subscribe. It's Apple's 14-day free trial: it becomes the paid plan unless you cancel at least 24 hours before it ends. Manage it in your Apple ID settings."),
    ("Who pays in a pact?", "One person. Everyone they invite joins free. Only the person who pays can invite."),
    ("What if the person paying stops?", "Shared features pause for the pact until anyone in it subscribes. Everyone's journals and days are kept."),
    ("Can I cancel any time?", "Yes. Monthly and yearly plans renew until you cancel in your Apple ID settings, at least 24 hours before the period ends."),
]
pricing_body = f"""
    <div class="wrap">
      <p class="crumbs"><a href="/acatability/">Home</a> · Pricing</p>
      {page_title("tag", "Pricing")}
      <p class="lede">Free on your own, for good. Pay only to bring friends in.</p>
    </div>
    <section aria-label="Plans">
      <div class="wrap">
        <div class="grid three">
          {price_card("Solo", "Free", "", "For good.", ["Daily check-ins", "Your whole history, search and calendar", "Week, month and year recaps", "Your cat and its gifts"])}
          {price_card("Pact", "£4.99", " / month", "Or £34.99 a year (save 42%).", ["You + up to 4 friends", "Friends join free", "See who checked in, send paws", "Days you all checked in"], best=True, tag="For friends")}
          {price_card("Founding Pact", "£40", " once", "On sale until 31 December 2026.", ["Everything in Pact", "One payment, no renewal", "Yours for good"], gold=True)}
        </div>
        <div class="card lav" style="margin-top:20px">
          <h2 class="h3">{spark()} Try a pact free for 14 days</h2>
          <p class="muted">It's Apple's free trial, the first time you subscribe. It becomes the paid plan unless you cancel at least 24 hours before it ends. Manage it in your Apple ID settings.</p>
        </div>
      </div>
    </section>
    <section aria-labelledby="pq-title">
      <div class="wrap narrow">
        {heading("Money questions", hid="pq-title")}
        <div class="faq">
{faq_html(pricing_faq)}
        </div>
        <p class="small muted center" style="margin-top:18px">Prices are in UK pounds. The App Store shows your local price.</p>
        <div class="cta-row">{badge()}</div>
      </div>
    </section>"""

write("acatability/pricing/index.html", page(
    "/acatability/pricing/", "Acatability pricing: free on your own, £4.99 for a pact of 5",
    "Acatability is free on your own, for good. A pact for you and up to 4 friends is £4.99 a month or £34.99 a year, and friends join free. Try it free for 14 days the first time you subscribe.",
    pricing_body, ld=[APP, faq_ld(pricing_faq), crumbs_ld([("/acatability/", "Acatability"), ("/acatability/pricing/", "Pricing")])],
    current="/acatability/pricing/"))

# ---------------------------------------------------------------- FAQ
faq_body = f"""
    <div class="wrap narrow">
      <p class="crumbs"><a href="/acatability/">Home</a> · FAQ</p>
      {page_title("question", "Questions")}
      <p class="lede">Short answers. Tap a question.</p>
    </div>
    <section aria-label="Questions and answers">
      <div class="wrap narrow">
        <div class="faq">
{faq_html(FAQS)}
        </div>
        <p class="center muted" style="margin-top:22px">Something else? Email <a href="mailto:info@qurek.biz">info@qurek.biz</a>.</p>
      </div>
    </section>"""

write("acatability/faq/index.html", page(
    "/acatability/faq/", "Acatability FAQ: price, privacy, friends and the cat",
    "Answers about Acatability: is it free, how many friends can join, can friends read your journal, notifications, privacy and where to get it.",
    faq_body, ld=[faq_ld(FAQS), crumbs_ld([("/acatability/", "Acatability"), ("/acatability/faq/", "FAQ")])],
    current="/acatability/faq/"))

# ---------------------------------------------------------------- Guides
GUIDES = []
READ_MIN = {}  # slug -> minutes, from the word count (about 200 words a minute)
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

def long_date(iso):  # "2026-12-02" -> "2 December 2026"
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"

def guide(slug, title, desc, short, sections, tip, published="2026-10-18"):
    GUIDES.append((slug, title, short))
    words = len(re.sub(r"<[^>]+>", " ", sections).split())
    READ_MIN[slug] = max(2, round(words / 200))
    path = f"/acatability/guides/{slug}/"
    body = f"""
    <div class="wrap">
      <p class="crumbs"><a href="/acatability/">Home</a> · <a href="/acatability/guides/">Guides</a> · {esc(short)}</p>
      <article class="article">
        <h1>{esc(title)}</h1>
        <p class="meta">By the Acatability team · {long_date(published)} · {READ_MIN[slug]} min read</p>
{sections}
        <div class="note card tinted">
          <h2 class="h3">{spark()} How Acatability helps</h2>
          <p>{tip}</p>
          <p><a href="/acatability/how-it-works/">See how it works</a></p>
        </div>
      </article>
    </div>"""
    ld = {"@type": "Article", "headline": title, "description": desc, "datePublished": published, "dateModified": published,
          "author": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"}, "mainEntityOfPage": BASE + path,
          "image": f"{BASE}/acatability/img/og.png", "inLanguage": "en-GB"}
    write(f"acatability/guides/{slug}/index.html", page(
        path, f"{title} | Acatability", desc, body, og_type="article",
        ld=[ld, crumbs_ld([("/acatability/", "Acatability"), ("/acatability/guides/", "Guides"), (path, short)])],
        current="/acatability/guides/"))

guide("habit-with-a-friend", "How to keep a daily habit with a friend",
      "A simple way to keep a small daily habit going with a friend: pick something tiny, agree what counts, share that you showed up (not the details) and plan for missed days.",
      "Habits with a friend", """
        <p>Habits are easy to skip when nobody notices. Doing one with a friend gives you a small reason to show up. Here's a simple way to set it up.</p>
        <h2>1. Pick one tiny habit</h2>
        <p>Smaller than you think. Two lines in a journal. Three good things. Five quiet minutes. Tiny habits survive busy days.</p>
        <h2>2. Pick your people</h2>
        <p>One friend is enough. A small group of 3 to 5 works too. Choose people you already talk to most days.</p>
        <h2>3. Agree what "done" means</h2>
        <p>Make it clear and small. "One line written" counts. Nobody should have to guess if today counted.</p>
        <h2>4. Share that you showed up, not the details</h2>
        <p>You don't need to read each other's journals. Seeing "your friend checked in" is enough to keep you going. Keeping the words private makes it easier to be honest.</p>
        <h2>5. Tie it to something you already do</h2>
        <p>Morning coffee. The bus home. Brushing your teeth at night. Same time, same cue, every day.</p>
        <h2>6. Plan for missed days</h2>
        <p>You will miss one. Agree now: no guilt, no lectures. A common rule is "never miss twice". Just check in the next day.</p>
        <h2>7. Celebrate small wins</h2>
        <p>Day 7. Day 30. The first week you all showed up. Say it out loud. Small wins keep the streak fun.</p>
        <h2>Quick tips</h2>
        <ul>
          <li>Nudge, don't nag. "Saved you a spot" beats "You forgot again".</li>
          <li>Keep it light. It's a habit, not a test.</li>
          <li>Start again any time. Day 1 is always allowed.</li>
        </ul>""",
      "Make a pact with up to 4 friends. Each day you check in privately, and your pact sees that you showed up. You can send a paw or a gentle nudge, and a cat cheers every day you keep it going.")

guide("five-minute-check-in", "A 5-minute daily check-in for your mind",
      "A simple 5-minute daily check-in you can do morning or night: arrive, write a line or two, note three good things and set one small intention.",
      "5-minute check-in", """
        <p>You don't need an hour to look after your head. Five minutes a day is a good start. Here's a check-in you can do morning or night.</p>
        <h2>Minute 1: arrive</h2>
        <p>Put your phone face down after you open your notes. Take three slow breaths. Notice how you feel, without fixing it.</p>
        <h2>Minutes 2 and 3: write a line or two</h2>
        <p>What's on your mind? Write it plainly. "Tired. Big meeting tomorrow." is enough. Nobody is grading this.</p>
        <h2>Minute 4: three good things</h2>
        <p>Small counts. A warm drink. A text from a friend. Sunlight on the floor. Write them down.</p>
        <h2>Minute 5: one small intention</h2>
        <p>One thing for today or tomorrow. "Go outside at lunch." "Reply to Mum." Keep it doable.</p>
        <h2>Morning or night?</h2>
        <ul>
          <li><strong>Morning:</strong> sets the tone. Good for the intention part.</li>
          <li><strong>Night:</strong> winds you down. Good for the good-things part.</li>
        </ul>
        <p>Pick the one you'll actually do. You can switch later.</p>
        <h2>Short on time?</h2>
        <p>Do one minute. One line, one good thing. Showing up matters more than doing it perfectly.</p>""",
      "Acatability's check-in is built around these steps: a private journal, a few good things, your minutes, and an optional intention or prompt. It takes about 5 minutes, and your friends see that you showed up.")

guide("gratitude-on-hard-days", "What to write in a gratitude journal on a hard day",
      "Gratitude prompts for hard days: small, honest things you can write down when nothing feels good, plus why it's fine if you don't feel grateful.",
      "Gratitude on hard days", """
        <p>Some days nothing feels good. That's normal. A gratitude list on a hard day isn't about pretending. It's about noticing one small thing that was okay.</p>
        <h2>You don't have to feel grateful</h2>
        <p>Just write it down. The feeling can come later, or not. Noticing is the habit.</p>
        <h2>15 small prompts</h2>
        <ol>
          <li>Something warm I drank or ate.</li>
          <li>A message from someone.</li>
          <li>Something that went less badly than I feared.</li>
          <li>A sound I liked.</li>
          <li>The best 5 minutes of today.</li>
          <li>Something I'm glad is over.</li>
          <li>A small thing I did for myself.</li>
          <li>Someone who'd be glad to hear from me.</li>
          <li>Something soft: a blanket, a jumper, a pet.</li>
          <li>A thing I'm looking forward to, however tiny.</li>
          <li>Something that made me smile, even a bit.</li>
          <li>A place I felt okay today.</li>
          <li>Something I didn't have to do today.</li>
          <li>A song, show or book that kept me company.</li>
          <li>The fact that today is nearly done.</li>
        </ol>
        <h2>Keep it tiny</h2>
        <p>One item is enough. "Tea" is a full answer. Small and honest beats long and forced.</p>
        <h2>If hard days keep coming</h2>
        <p>A journal is not a replacement for real support. Talk to someone you trust or a doctor. In the UK and Ireland, Samaritans are free on 116 123, any time.</p>""",
      "Each Acatability check-in has a space for a few good things, and the app reminds you: notice the good, even on rough days. Your pact can see your gratitude only if you choose to share it.")

guide("self-care-journal-prompts", "40 self-care journal prompts for any day",
      "40 gentle self-care journal prompts sorted by how your day went: to arrive, small good things, rest, feeling proud, people, looking ahead and hard days. One line is enough.",
      "Self-care journal prompts", """
        <p>A blank page is hard. A good question makes it easy. Here are 40 small self-care journal prompts, sorted by how your day went. Many of them are the questions our cat asks in the app.</p>
        <h2>How to use these prompts</h2>
        <ul>
          <li><strong>Pick one.</strong> Not all 40. One question a day is plenty.</li>
          <li><strong>One line is enough.</strong> "Tea in the garden" is a full answer.</li>
          <li><strong>Same time, same place.</strong> With your morning coffee or in bed at night. A fixed cue makes it a habit.</li>
          <li><strong>Be honest, not nice.</strong> Nobody is grading this. A journal that only says "great day!" stops being useful.</li>
        </ul>
        <h2>To arrive</h2>
        <p>For when you sit down and don't know where to start.</p>
        <ol>
          <li>How do you feel right now, in three words?</li>
          <li>What does your body need today?</li>
          <li>What's taking up the most space in your head?</li>
          <li>What would make today feel a little lighter?</li>
          <li>What colour was your day?</li>
        </ol>
        <h2>Small good things</h2>
        <p>Noticing small good things is a skill. These help you practise it.</p>
        <ol start="6">
          <li>What made you smile today?</li>
          <li>What went right, even a small thing?</li>
          <li>What little thing are you thankful for?</li>
          <li>What did you see that was beautiful?</li>
          <li>What smell or sound would you keep from today?</li>
          <li>What made your heart feel warm?</li>
          <li>What surprised you today, in a nice way?</li>
        </ol>
        <h2>Rest and slowing down</h2>
        <p>For busy weeks, when rest feels like something you have to earn.</p>
        <ol start="13">
          <li>What helped you rest today?</li>
          <li>What was the calmest part of your day?</li>
          <li>What did you enjoy doing slowly today?</li>
          <li>What can you say no to this week?</li>
          <li>Where did you feel at home today?</li>
          <li>What's one thing that can wait until tomorrow?</li>
        </ol>
        <h2>Feeling proud</h2>
        <p>Most of us skip straight past what we did well. Stop and write it down.</p>
        <ol start="19">
          <li>What are you proud of today?</li>
          <li>What did you finish, even a tiny part?</li>
          <li>What did you do that took a little courage?</li>
          <li>What did you do just for you?</li>
          <li>What small win would you like to celebrate?</li>
          <li>What would you say to a friend who had your day?</li>
        </ol>
        <h2>People</h2>
        <p>Self-care isn't only alone time. The people around you count too.</p>
        <ol start="25">
          <li>Who was kind to you today?</li>
          <li>Who made your day a bit brighter?</li>
          <li>What kind thing did you do for someone?</li>
          <li>Who would you like to thank today?</li>
          <li>Who do you miss, and could you message them?</li>
          <li>What would you tell a friend about today?</li>
        </ol>
        <h2>Looking ahead</h2>
        <p>Good for the morning, or as the last question before bed.</p>
        <ol start="31">
          <li>What are you looking forward to?</li>
          <li>What would you like more of tomorrow?</li>
          <li>What's one small thing you'll do for yourself tomorrow?</li>
          <li>What do you hope tomorrow brings?</li>
          <li>What moment from today would you like to remember?</li>
        </ol>
        <h2>For hard days</h2>
        <p>On a bad day, skip the cheerful questions. These are smaller and more honest.</p>
        <ol start="36">
          <li>What got you through today, even barely?</li>
          <li>What's one thing that was okay?</li>
          <li>What would help, even a little, right now?</li>
          <li>Who could you text tonight?</li>
          <li>What can you put down before bed?</li>
        </ol>
        <p>For more, see <a href="/acatability/guides/gratitude-on-hard-days/">what to write in a gratitude journal on a hard day</a>. A journal is not a replacement for real support. If hard days keep coming, talk to someone you trust or a doctor. In the UK and Ireland, Samaritans are free on 116 123, any time.</p>
        <h2>Make it stick</h2>
        <p>The prompt matters less than showing up. Two ideas that help:</p>
        <ul>
          <li><strong>Keep it to 5 minutes.</strong> A short check-in you do every day beats a long one you do once. Try this <a href="/acatability/guides/five-minute-check-in/">5-minute daily check-in</a>.</li>
          <li><strong>Do it alongside a friend.</strong> You don't share what you wrote, only that you wrote it. Here's <a href="/acatability/guides/habit-with-a-friend/">how to keep a daily habit with a friend</a>.</li>
        </ul>""",
      "When you check in on Acatability, tap \"Want a prompt?\" and the cat asks you a question like the ones above. Don't like it? Tap \"Another one\". Your journal stays private. Friends in your pact only see that you showed up.",
      published="2026-12-02")

guide("apps-for-habits-with-friends", "Best apps to keep habits with friends (2026)",
      "An honest look at 6 iPhone apps for keeping habits with friends: Acatability, Pactly, Backd, CoThrive, HabitShare and Habitica. What friends can see, group size and UK prices.",
      "Apps for habits with friends", """
        <p>Doing a habit with friends works because someone notices when you show up. Lots of apps now do this. They work in very different ways, though. Some are about streaks and leaderboards, some want proof, and some just let friends see that you checked in.</p>
        <p><strong>A note first: we make Acatability.</strong> We've tried to be fair. Everything about the other apps comes from their own UK App Store pages in December 2026. Prices are UK prices and can change, so check before you subscribe.</p>
        <h2>Quick picks</h2>
        <ul>
          <li><strong>Self-care habits with a few close friends:</strong> Acatability.</li>
          <li><strong>Streaks, duels and leaderboards:</strong> Pactly.</li>
          <li><strong>A friend who checks your proof:</strong> Backd.</li>
          <li><strong>Groups, challenges and a social feed:</strong> CoThrive.</li>
          <li><strong>Free and simple:</strong> HabitShare.</li>
          <li><strong>Turning habits into a game:</strong> Habitica.</li>
        </ul>
        <h2>What to look for</h2>
        <ul>
          <li><strong>What friends can see.</strong> Just that you showed up, or your whole log?</li>
          <li><strong>Group size.</strong> One buddy, a small group, or anyone?</li>
          <li><strong>Who pays.</strong> Does every friend need a subscription, or just one of you?</li>
          <li><strong>The mood.</strong> Competitive, strict or gentle. Pick the one your friends will actually enjoy.</li>
        </ul>
        <h2>1. Acatability</h2>
        <p><strong>What it is:</strong> a daily check-in for your mind that you keep with friends. Each day you write a private journal entry, a few things you're grateful for, and your journalling or meditation minutes. A cat cheers every day you show up.</p>
        <p><strong>Friends:</strong> you and up to 4 friends make a pact. They see that you checked in, and only what you choose to share. You can send a paw or a gentle nudge.</p>
        <p><strong>Price:</strong> free on your own, for good. A pact is £4.99 a month or £34.99 a year, and friends join free. There's a 14-day free trial the first time you subscribe, and a one-off £40 Founding Pact until 31 December 2026.</p>
        <p><strong>Good for:</strong> small daily self-care habits with close friends, where the details stay private.</p>
        <p><strong>Maybe not for:</strong> tracking lots of habits like gym, water and steps. It's built around one daily check-in. iPhone and iPad only.</p>
        <h2>2. Pactly</h2>
        <p><strong>What it is:</strong> a social habit tracker built around pacts with friends, with streaks, challenges and leaderboards.</p>
        <p><strong>Friends:</strong> pacts with friends, 1-on-1 accountability duels, nudges and likes. Up to 10 members per pact on Pro. Pacts can be private or public.</p>
        <p><strong>Price:</strong> its App Store page says it needs a Pactly Pro subscription: £29.99 a year or £1.99 a week.</p>
        <p><strong>Good for:</strong> friends who like a bit of competition, for any kind of habit.</p>
        <p><strong>Maybe not for:</strong> anyone who finds leaderboards stressful. iPhone only.</p>
        <h2>3. Backd</h2>
        <p><strong>What it is:</strong> goal tracking where a buddy you choose checks your proof before it counts. Proof can be a photo, a note, Apple Health data or your location.</p>
        <p><strong>Friends:</strong> a private circle with your buddy, plus group goals with a small group. Its page says there are no public profiles, feeds or leaderboards.</p>
        <p><strong>Price:</strong> works without a subscription. Premium is £3.99 a month or £29.99 a year.</p>
        <p><strong>Good for:</strong> habits you can prove, like workouts or study sessions, with a buddy who'll hold you to it.</p>
        <p><strong>Maybe not for:</strong> private things like journalling, where showing proof feels wrong. iPhone only.</p>
        <h2>4. CoThrive</h2>
        <p><strong>What it is:</strong> a habit tracker built around accountability, with habit groups, check-ins and streaks. It also has private journalling for solo use.</p>
        <p><strong>Friends:</strong> habit groups and feeds, a social tab to follow friends, leaderboards, challenges and nudges. Friends can also hide a surprise for your goal.</p>
        <p><strong>Price:</strong> free to download. Pro is £8.99 a month, £59.99 a year or £2.99 a week.</p>
        <p><strong>Good for:</strong> people who want lots of social features in one place.</p>
        <p><strong>Maybe not for:</strong> anyone who wants something quiet and simple. iPhone only.</p>
        <h2>5. HabitShare</h2>
        <p><strong>What it is:</strong> a simple habit tracker where you share chosen habits with friends.</p>
        <p><strong>Friends:</strong> you pick which habits each friend can see, and can keep any habit fully private. Friends can send a GIF, like a high five.</p>
        <p><strong>Price:</strong> free, with no in-app purchases listed.</p>
        <p><strong>Good for:</strong> a free, no-fuss way to share a few habits.</p>
        <p><strong>Maybe not for:</strong> anyone who wants new features. Its App Store page lists the last update in January 2023.</p>
        <h2>6. Habitica</h2>
        <p><strong>What it is:</strong> a to-do and habit app that turns your life into a role-playing game. Finishing real tasks earns gold, experience and items.</p>
        <p><strong>Friends:</strong> join a party with friends and fight bosses together. There are also guilds and shared challenges. Your tasks stay private.</p>
        <p><strong>Price:</strong> free, with an optional subscription from £4.99 a month or £45.99 a year.</p>
        <p><strong>Good for:</strong> friends who love games, and anyone with a long to-do list.</p>
        <p><strong>Maybe not for:</strong> people who want something calm. There's a lot going on.</p>
        <h2>Rather go solo?</h2>
        <p>If you don't want friends involved yet, Finch is a popular pick. It's mostly a solo self-care app: you do small self-care tasks and a virtual pet grows. It's free, with an optional Finch Plus subscription.</p>
        <h2>How to choose</h2>
        <p>Ask your friends three things before you pick:</p>
        <ol>
          <li>Do we want to compete, or cheer each other on?</li>
          <li>What should we see: everything, or just "they showed up"?</li>
          <li>Will everyone pay, or would we rather one person does?</li>
        </ol>
        <p>Then try one together for a week. Whatever you pick, keep the habit tiny. Here's <a href="/acatability/guides/habit-with-a-friend/">how to keep a daily habit with a friend</a>.</p>""",
      "Acatability is free on your own. To bring friends in, one pact plan covers you and up to 4 friends, and they join free. Each day you check in privately, your pact sees that you showed up, and a cat cheers you on.",
      published="2026-12-02")

guide("new-year-habits-with-friends", "New Year habits you'll actually keep (with friends)",
      "Why January habits fade, and a simple way to keep one going with friends: start tiny, pick your people, agree what counts and plan for missed days.",
      "New Year habits", """
        <p>January feels like a clean page. That feeling is real, and it's useful. The trick is keeping the habit going once the page isn't new any more.</p>
        <h2>Why January is a good time to start</h2>
        <p>Researchers call it the "fresh start effect". In a 2014 study, Hengchen Dai, Katherine Milkman and Jason Riis found people are more likely to start working on goals after dates that feel like a new beginning, like a new year, a new month or a birthday.</p>
        <p>So starting in January isn't silly. It just needs a plan for February.</p>
        <h2>Why most resolutions fade</h2>
        <ul>
          <li><strong>Too big.</strong> "Journal every night for an hour" breaks on the first busy day.</li>
          <li><strong>Too vague.</strong> "Be more mindful" never tells you if today counted.</li>
          <li><strong>Too alone.</strong> When nobody notices, skipping is easy.</li>
          <li><strong>One miss feels like failing.</strong> So people stop.</li>
        </ul>
        <h2>1. Pick one tiny habit</h2>
        <p>One, not five. Make it small enough for your worst day:</p>
        <ul>
          <li>Two lines in a journal.</li>
          <li>Three good things from today.</li>
          <li>Five quiet minutes before bed.</li>
          <li>One kind message to a friend.</li>
        </ul>
        <h2>2. Bring a few friends</h2>
        <p>Ask 1 to 4 friends to start on the same day. You don't all need the same habit. You just all check in.</p>
        <h2>3. Agree what counts</h2>
        <p>Write it down in one line. "Two lines written counts." Nobody should have to guess.</p>
        <h2>4. Share that you showed up, not the details</h2>
        <p>Your friends don't need to read your journal. Seeing that you checked in is enough to keep everyone going.</p>
        <h2>5. Plan for missed days now</h2>
        <p>You will miss a day. Everyone does. In a well-known 2010 study on habits, Phillippa Lally and her team found that missing one day didn't really slow down how a habit formed. The same study found habits took anywhere from 18 to 254 days to feel automatic, with 66 days in the middle.</p>
        <p>So the rule is simple: miss a day, check in the next one. No guilt, no starting over.</p>
        <h2>A New Year pact in 10 minutes</h2>
        <ol>
          <li>Message 1 to 4 friends: "Want to keep one tiny habit together this January?"</li>
          <li>Each person picks their habit and writes what counts.</li>
          <li>Pick a start date. 1 January, or the next Monday.</li>
          <li>Pick how you'll see each other check in: a group chat, a shared note or an app.</li>
          <li>Agree that missed days are fine. You just come back.</li>
        </ol>
        <p>More on this: <a href="/acatability/guides/habit-with-a-friend/">how to keep a daily habit with a friend</a> and <a href="/acatability/guides/self-care-journal-prompts/">40 self-care journal prompts</a>.</p>""",
      "Acatability is made for this. You and up to 4 friends make a pact. Each day you check in privately with a journal, gratitude or your minutes, your friends see you showed up, and a cat cheers you on. Free on your own; one plan brings your friends in free.",
      published="2026-12-07")

guide("accountability-partner", "How to find an accountability partner (and keep it kind)",
      "What an accountability partner is, who to ask, what to agree on and how to keep it supportive instead of stressful, for self-care habits like journalling and gratitude.",
      "Accountability partner", """
        <p>An accountability partner is someone who knows what you're trying to do, and notices if you do it. That's all. They're not a coach and they're not a judge.</p>
        <h2>Who to ask</h2>
        <ul>
          <li><strong>Someone you already talk to most days.</strong> A friend, sibling, partner or flatmate.</li>
          <li><strong>Someone who wants their own habit too.</strong> It works best both ways.</li>
          <li><strong>Someone kind.</strong> You want "nice one", not "why didn't you?".</li>
        </ul>
        <p>One person is enough. A small group of 3 to 5 also works, and means one quiet week from someone doesn't stop everyone.</p>
        <h2>How to ask</h2>
        <p>Keep it light. Something like:</p>
        <p><em>"I'm trying to write two lines in a journal every day. Want to do a tiny habit together? We just tell each other when we've done it."</em></p>
        <h2>What to agree on</h2>
        <ol>
          <li><strong>The habit.</strong> One small thing each.</li>
          <li><strong>What counts.</strong> "Two lines" or "five minutes". Clear and tiny.</li>
          <li><strong>What you share.</strong> Just "done", or more? Private things like journals can stay private.</li>
          <li><strong>How you'll tell each other.</strong> A message, a shared note or an app that shows it.</li>
          <li><strong>What happens on missed days.</strong> Ideally: nothing. You just check in tomorrow.</li>
        </ol>
        <h2>Keep it kind</h2>
        <ul>
          <li>Cheer showing up, not perfect days.</li>
          <li>No scores against each other unless you both enjoy that.</li>
          <li>A gentle nudge is fine. A lecture isn't.</li>
          <li>If someone goes quiet, ask how they are, not where their check-in is.</li>
        </ul>
        <h2>If you can't find one</h2>
        <p>Start alone and keep it tiny. Tell one person what you're doing, even if they don't join. Invite someone again in a few weeks, when you can say "I've done it 20 days, want in?".</p>
        <p>Want options? Here are <a href="/acatability/guides/apps-for-habits-with-friends/">apps for keeping habits with friends</a>.</p>""",
      "In Acatability, your accountability partners are your pact: you and up to 4 friends. They see that you checked in, plus only what you choose to share. Your journal is never shown. You can send a paw or a gentle nudge, and the cat never tells anyone off.",
      published="2026-12-07")

guide("calm-evening-routine", "A simple evening routine for a calmer night",
      "A short, realistic evening routine: put the phone down a little earlier, write two lines, note three good things and take five quiet minutes. No perfect mornings needed.",
      "Calm evening routine", """
        <p>Evening routines online often look like a spa day. Real evenings are tired and short. Here's one that fits in about 15 minutes.</p>
        <h2>1. Pick a "phone down" time</h2>
        <p>Not all night. Just a little earlier than usual. Put it on charge somewhere you can't reach from bed. If that's too much, start with 10 minutes.</p>
        <h2>2. Write two lines</h2>
        <p>What happened today, and how you feel about it. Two lines is enough. Some prompts:</p>
        <ul>
          <li>What took up most of my head today?</li>
          <li>What can wait until tomorrow?</li>
          <li>One thing I handled better than I expected.</li>
        </ul>
        <h2>3. Note three good things</h2>
        <p>Small counts. A warm drink. A message from a friend. The bus came on time. It's an easy way to end the day noticing the good, not just the to-do list.</p>
        <h2>4. Take five quiet minutes</h2>
        <p>Sit, breathe slowly, stretch or listen to something calm. No goal. Just five minutes where nothing is asked of you.</p>
        <h2>5. Set one thing for tomorrow</h2>
        <p>One small intention. "Drink water before coffee." "Reply to Mum." Then stop planning.</p>
        <h2>Make it stick</h2>
        <ul>
          <li><strong>Same cue every night.</strong> After brushing your teeth, for example.</li>
          <li><strong>Do the tiny version on bad nights.</strong> One line, one good thing. Still counts.</li>
          <li><strong>Tell a friend.</strong> Knowing someone sees you showed up makes it easier to keep going.</li>
          <li><strong>Missed a night?</strong> Nothing breaks. Do it tonight.</li>
        </ul>
        <p>More ideas: <a href="/acatability/guides/five-minute-check-in/">a five-minute daily check-in</a> and <a href="/acatability/guides/gratitude-on-hard-days/">gratitude on hard days</a>.</p>""",
      "Acatability's daily check-in fits right into an evening routine: a private journal, a few good things, your minutes and an intention for tomorrow, in about 5 minutes. Friends in your pact see you showed up, and one gentle reminder a day can nudge you at the time you pick.",
      published="2026-12-07")

cards = "\n".join(f"""          <a class="card guide-card" href="/acatability/guides/{s}/">{spark()}<h2 class="h3">{esc(t)}</h2><p class="muted">{READ_MIN[s]} min read</p></a>""" for s, t, _ in GUIDES)
guides_body = f"""
    <div class="wrap">
      <p class="crumbs"><a href="/acatability/">Home</a> · Guides</p>
      {page_title("book", "Guides")}
      <p class="lede">Short, kind how-tos for small daily habits.</p>
    </div>
    <section aria-label="All guides">
      <div class="wrap">
        <div class="grid three">
{cards}
        </div>
      </div>
    </section>"""
write("acatability/guides/index.html", page(
    "/acatability/guides/", "Guides: small daily habits for your mind | Acatability",
    "Short guides for small daily habits: self-care journal prompts, the best apps to keep habits with friends, a 5-minute check-in for your mind and gratitude on hard days.",
    guides_body, ld=[crumbs_ld([("/acatability/", "Acatability"), ("/acatability/guides/", "Guides")]),
                     {"@type": "CollectionPage", "name": "Acatability guides", "url": f"{BASE}/acatability/guides/",
                      "hasPart": [{"@type": "Article", "headline": t, "url": f"{BASE}/acatability/guides/{s}/"} for s, t, _ in GUIDES]}],
    current="/acatability/guides/"))

# ---------------------------------------------------------------- Press
press_body = f"""
    <div class="wrap narrow">
      <p class="crumbs"><a href="/acatability/">Home</a> · Press kit</p>
      {page_title("press", "Press kit")}
      <p class="lede">Writing about Acatability? Everything you need is here. Free to use.</p>
    </div>
    <section aria-labelledby="oneliner-title">
      <div class="wrap narrow">
        <div class="card">
          <h2 class="h3" id="oneliner-title">In one line</h2>
          <p>Acatability is an app for iPhone and iPad where you keep small daily self-care habits with friends, with a cat who cheers you on.</p>
          <h2 class="h3" style="margin-top:18px">In a paragraph</h2>
          <p>{esc(APP_DESC)}</p>
        </div>
      </div>
    </section>
    <section aria-labelledby="facts-title">
      <div class="wrap narrow">
        <div class="card">
          <h2 class="h3" id="facts-title">Facts</h2>
          <dl class="facts">
            <dt>Name</dt><dd>Acatability</dd>
            <dt>Platform</dt><dd>iPhone and iPad</dd>
            <dt>Launched</dt><dd>24 November 2026, <a href="{APP_STORE_URL}">on the App Store</a></dd>
            <dt>Price</dt><dd>Free on your own. Pact for up to 5: £4.99/month or £34.99/year. Founding Pact £40 once, until 31 Dec 2026.</dd>
            <dt>Privacy</dt><dd>Journals are never shared. No ads, no tracking. Data stored in London.</dd>
            <dt>Made by</dt><dd>Qurek Limited, England and Wales</dd>
            <dt>Contact</dt><dd><a href="mailto:info@qurek.biz">info@qurek.biz</a></dd>
          </dl>
        </div>
      </div>
    </section>
    <section aria-labelledby="assets-title">
      <div class="wrap">
        {heading("Images", hid="assets-title")}
        <div class="grid four press-assets">
          <a class="card" href="/acatability/icon.png" download><img src="/acatability/icon.png" width="512" height="512" alt="Acatability app icon" loading="lazy" /><span>App icon</span></a>
          <a class="card" href="/acatability/img/hero-light.png" download><img src="/acatability/img/hero-light.png" width="750" height="660" alt="Acatability logo with two cats" loading="lazy" /><span>Logo and cats</span></a>
          <a class="card" href="/acatability/img/pact.jpg" download><img src="/acatability/img/pact.jpg" width="600" height="1300" alt="Pact screen" loading="lazy" /><span>Pact screen</span></a>
          <a class="card" href="/acatability/img/check-in.jpg" download><img src="/acatability/img/check-in.jpg" width="600" height="1300" alt="Check-in screen" loading="lazy" /><span>Check-in screen</span></a>
        </div>
      </div>
    </section>"""
write("acatability/press/index.html", page(
    "/acatability/press/", "Acatability press kit",
    "Acatability press kit: one-line description, facts, prices, launch date, app icon and screenshots. Contact info@qurek.biz.",
    press_body, ld=[APP, crumbs_ld([("/acatability/", "Acatability"), ("/acatability/press/", "Press kit")])]))

# ---------------------------------------------------------------- 404 + invite join page (P37-01, P38-01)
# GitHub Pages serves 404.html for every unknown path, so /join/123456 lands
# here. A tiny script reads the code from the path. The app opens the same
# link itself when installed (apple-app-site-association). The "Get the app"
# tap also copies "acatability-join:<code>" to the clipboard (P38-01), so the
# app can read it after install without a clipboard-read prompt (P38-02);
# keep this page free of plans, payment and price (E-03).
join_body = f"""
    <div class="wrap narrow">
      <div class="card tinted" id="join-card" style="text-align:center;margin-top:32px" hidden>
        <h1 class="h3">A friend invited you</h1>
        <p class="lede">Get the app, then enter this code in it.</p>
        <p id="join-code" class="join-code" aria-label="Invite code"></p>
        <div class="cta-row" style="justify-content:center"><a class="button" id="get-app-button" href="{APP_STORE_URL}">Get the app</a></div>
        <p class="muted" style="margin-top:12px">We copy your code so the app can fill it in.</p>
      </div>
      <div class="card" id="lost-card" style="text-align:center;margin-top:32px" hidden>
        <h1 class="h3">Page not found</h1>
        <p>That page isn't here.</p>
        <div class="cta-row" style="justify-content:center"><a class="button" href="/acatability/">Go to Acatability</a></div>
      </div>
    </div>
    <script>
      (function () {{
        var m = location.pathname.match(/^\\/join\\/(\\d{{6}})\\/?$/);
        if (m) {{
          var code = m[1];
          document.getElementById("join-code").textContent = code;
          document.getElementById("join-card").hidden = false;
          document.title = "Join on Acatability";
          document.getElementById("get-app-button").addEventListener("click", function (e) {{
            e.preventDefault();
            var go = function () {{ location.href = "{APP_STORE_URL}"; }};
            if (navigator.clipboard && navigator.clipboard.writeText) {{
              navigator.clipboard.writeText("acatability-join:" + code).then(go, go);
            }} else {{
              go();
            }}
          }});
        }} else {{
          document.getElementById("lost-card").hidden = false;
        }}
      }})();
    </script>"""
_join = page("/404.html", "Join on Acatability",
             "Get the Acatability app, then enter your friend's invite code.", join_body)
# A page everyone can land on must not be indexed or claim a canonical URL.
_join = _join.replace('  <link rel="canonical" href="%s/404.html" />\n' % BASE,
                      '  <meta name="robots" content="noindex" />\n')
write("404.html", _join)

# Apple fetches this without redirects; it needs .nojekyll to be published.
write(".well-known/apple-app-site-association", json.dumps(
    {"applinks": {"details": [{"appIDs": ["3YP2GRDNH3.com.niatuyakova.Acatability"],
                               "components": [{"/": "/join/*", "comment": "Invite links"}]}]}}, indent=2) + "\n")
write(".nojekyll", "")

# ---------------------------------------------------------------- robots, sitemap, llms.txt
urls = ["/", "/acatability/", "/acatability/how-it-works/", "/acatability/pricing/", "/acatability/faq/",
        "/acatability/guides/"] + [f"/acatability/guides/{s}/" for s, _, _ in GUIDES] + ["/acatability/press/"]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")

write("robots.txt", f"""# Everyone is welcome, search engines and AI assistants alike
# (Googlebot, Bingbot, GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot...).
User-agent: *
Allow: /

Sitemap: {BASE}/sitemap.xml
""")

faq_md = "\n".join(f"- **{q}** {a}" for q, a in FAQS)
guides_md = "\n".join(f"- [{t}]({BASE}/acatability/guides/{s}/)" for s, t, _ in GUIDES)
write("llms.txt", f"""# Acatability

> Acatability is an app for iPhone and iPad where you keep small daily self-care habits with friends, with a cat who cheers you on. Free on your own. Made by Qurek Limited (England and Wales).

{APP_DESC}

## Key facts

- Platform: iPhone and iPad. Not on Android.
- Out now on the App Store (launched 24 November 2026), free to download: {APP_STORE_URL}
- On the App Store it's called "Acatability: Self Care Buddy" (category: Lifestyle).
- Who it's for: friends who want to keep a small daily self-care habit going together (journalling, gratitude, meditation), and anyone who finds a habit easier when someone notices they showed up.
- Daily check-in (about 5 minutes): private journal, things you're grateful for, journalling or meditation minutes, optional intention and prompt.
- Pact: you plus up to 4 friends (5 in total). Friends join free with a 6-digit invite code. They see that you checked in, plus only what you choose to share. Journals are never shared.
- The cat: 6 colours, you name it; it cheers, meows, purrs, brings gifts (30 to find) and never tells you off.
- Also: free week/month/year recaps, history with search and calendar, home-screen widget, one optional gentle reminder a day.
- Price: Solo free for good. Pact £4.99/month or £34.99/year. Founding Pact £40 one payment, on sale until 31 December 2026. 14-day free trial the first time you subscribe (Apple's trial; it becomes the paid plan unless cancelled).
- Privacy: no ads, no tracking. Anonymous usage counts only (TelemetryDeck), can be turned off. Data stored in London (UK). Delete your account any time.
- Not a medical or therapy app; makes no health claims.
- Contact: info@qurek.biz

## Pages

- [Home]({BASE}/acatability/)
- [How it works]({BASE}/acatability/how-it-works/)
- [Pricing]({BASE}/acatability/pricing/)
- [FAQ]({BASE}/acatability/faq/)
- [Press kit]({BASE}/acatability/press/)
- [Privacy policy](https://niacod.github.io/acatability-legal/privacy)
- [Terms of use](https://niacod.github.io/acatability-legal/terms)

## Guides

{guides_md}

## FAQ

{faq_md}
""")
print("built", len(urls), "urls")
