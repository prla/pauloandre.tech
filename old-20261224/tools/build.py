#!/usr/bin/env python3
"""Generate static pages for pauloandre.tech. Output is plain HTML; nothing runs at serve time."""
import os, re, sys

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
OUT = REPO
SITE = "https://pauloandre.tech"
POSTHOG = open(os.path.join(os.path.dirname(__file__), "posthog_init.txt")).read()
CAL = "https://calendly.com/paulo-andre/30min"
LI = "https://www.linkedin.com/in/paulorlandre/"
HAG = "https://hagakure.substack.com/"

def curly(html):
    # typographic apostrophes in text only (attributes use double quotes, never single)
    return html.replace("'", "’")

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://pauloandre.tech/images/paulo.jpg">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">{extra_head}
<meta name="theme-color" content="#FFFFFF" id="theme-color-meta">
<script>
  (function () {{
    try {{
      var stored = localStorage.getItem('theme');
      var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
      var theme = stored === 'light' || stored === 'dark' ? stored : (prefersDark ? 'dark' : 'light');
      document.documentElement.setAttribute('data-theme', theme);
    }} catch (e) {{
      document.documentElement.setAttribute('data-theme', 'light');
    }}
  }})();
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Code:ital,wght@0,600;1,600&family=Instrument+Sans:ital,wght@0,400;0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
<script>
""".replace("{{","{").replace("}}","}") + POSTHOG + """
document.addEventListener('DOMContentLoaded', function () {{
  document.querySelectorAll('a[href*="calendly.com"]').forEach(function (link) {{
    link.addEventListener('click', function () {{
      var src = link.dataset.source || 'unknown';
      posthog.capture('book_call_clicked', {{ source: src }});
      posthog.capture('outbound_click', {{ destination: 'calendar', source: src }});
    }});
  }});
}});
</script>
</head>
<body>
""".replace("{{","{").replace("}}","}")

NAV = [("/interim", "Interim &amp; Fractional", "interim"),
       ("/track-record", "Track Record", "track-record"),
       ("/coaching", "Executive Coaching", "coaching"),
       ("/about", "About", "about"),
       ("/contact", "Contact", "contact")]

def header(active):
    links = []
    for href, label, key in NAV:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<header class="site-header">
  <div class="wrap top-bar">
    <a class="wordmark" href="/">Paulo André</a>
    <div class="top-bar-right">
      <nav class="top-nav" aria-label="Main">
        {chr(10).join('        ' + l for l in links).strip()}
      </nav>
      <button class="theme-toggle" type="button" id="theme-toggle" aria-label="Switch to dark theme">
        <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
        <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>
      </button>
    </div>
  </div>
</header>
"""

FOOT = """<footer>
  <div class="wrap footer-bar">
    <span>© 2026 Paulo André</span>
    <span class="footer-links">
      <a href="/about">About</a>
      <a href="/contact">Contact</a>
      <a href="/privacy">Privacy</a>
      <a href="https://www.linkedin.com/in/paulorlandre/" target="_blank" rel="noopener">LinkedIn</a>
      <a href="https://hagakure.substack.com/" target="_blank" rel="noopener">The Hagakure</a>
    </span>
  </div>
</footer>
<script>
(function () {
  var themeToggle = document.getElementById('theme-toggle');
  var themeColorMeta = document.getElementById('theme-color-meta');
  var THEME_COLORS = { light: '#FFFFFF', dark: '#0F141A' };
  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    if (themeColorMeta) themeColorMeta.setAttribute('content', THEME_COLORS[theme]);
    if (themeToggle) themeToggle.setAttribute('aria-label', theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
  }
  applyTheme(document.documentElement.getAttribute('data-theme') || 'light');
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  }
  if (window.matchMedia) {
    var mql = window.matchMedia('(prefers-color-scheme: dark)');
    var handler = function (e) {
      try { if (localStorage.getItem('theme')) return; } catch (err) {}
      applyTheme(e.matches ? 'dark' : 'light');
    };
    if (mql.addEventListener) mql.addEventListener('change', handler);
    else if (mql.addListener) mql.addListener(handler);
  }
})();
</script>
</body>
</html>
"""

EXTRA_HEAD = {"index.html": """
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Paulo André",
  "url": "https://pauloandre.tech",
  "image": "https://pauloandre.tech/images/paulo.jpg",
  "jobTitle": "Interim and fractional CTO / VP Engineering; executive coach",
  "description": "Independent technology executive and executive coach based in Berlin. Interim and fractional CTO / VP Engineering when product and engineering aren't delivering what the business needs.",
  "address": { "@type": "PostalAddress", "addressLocality": "Berlin", "addressCountry": "DE" },
  "knowsAbout": ["Interim CTO", "Fractional CTO", "Interim VP of Engineering", "Engineering leadership", "Product and engineering organizations", "Executive coaching for technology leaders"],
  "sameAs": ["https://www.linkedin.com/in/paulorlandre/", "https://hagakure.substack.com/"]
}
</script>"""}

def page(fname, title, desc, active, main):
    slug = "" if fname == "index.html" else fname[:-5]
    canon = SITE + "/" + slug
    html = HEAD.replace("{title}", title).replace("{desc}", curly(desc)).replace("{canon}", canon).replace("{extra_head}", EXTRA_HEAD.get(fname, "")) + header(active) + "\n<main>\n" + curly(main) + "\n</main>\n\n" + FOOT
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(html)

def book(source, label):
    return f'<a href="{CAL}" class="cta" target="_blank" rel="noopener" data-source="{source}">{label} →</a>'

# ---------------- shared content ----------------

RESULTS = """<table class="results">
  <caption class="sr-only">Results before and after</caption>
  <thead><tr><th scope="col">Metric</th><th scope="col">Before</th><th scope="col">After</th></tr></thead>
  <tbody>
    <tr><th scope="row">Email open rates</th><td>5–10%</td><td>40–50%</td></tr>
    <tr><th scope="row">Email reply rates</th><td>Near zero</td><td>2.8–7.8% (best accounts)</td></tr>
    <tr><th scope="row">Releases</th><td>Occasional big-bang</td><td>Continuous, roughly 3× as often</td></tr>
  </tbody>
</table>"""

CASE_BODY = """<p class="case-meta">Chief Technology Officer, leading product and engineering · 2024–2025 · B2B SaaS, sales prospecting · US, remote</p>

<h2>Business context</h2>
<p>Resquared sells a prospecting platform. Customers use it to run cold-email campaigns to local businesses in the US and Canada. What a customer gets out of it comes down to one chain: emails delivered, opened, replied to, turned into leads. If any link breaks, nothing else the product does matters.</p>

<h2>Diagnosis</h2>
<p>When I joined, the chain was broken at the first link. Open rates were 5-10% and replies were close to zero. The sending infrastructure had been built for warm email, and the domains it depended on were burned.</p>
<p>The team wasn't in a position to fix it fast. A key feature had been in progress for months with nothing shipped. Most of the work lived in people's heads and private messages. Releases were big-bang, and one person tested everything by hand. Engineers worked largely in isolation, both from each other and from the rest of the company.</p>

<h2>Intervention</h2>
<ul>
  <li>Made the work visible and set a shared rhythm for planning and delivery.</li>
  <li>Introduced automated testing and deployment, removing a release bottleneck and reducing the organization's dependence on one person.</li>
  <li>Made people changes where the new way of working needed different skills.</li>
  <li>On deliverability, I got it wrong first: I trusted our internal approach for too long. Once outside experts confirmed it was the wrong approach, we rebuilt sending on rotating domains and many coordinated mailboxes, designed to scale by adding capacity rather than re-architecting.</li>
</ul>

<h2>Results</h2>
<ul>
  <li>Open rates went from 5-10% to 40-50%, and reply rates from near zero to 2.8-7.8% for our best accounts, at tens of thousands of emails a day.</li>
  <li>Release frequency roughly tripled and cycle time roughly halved, moving from occasional big-bang releases, gated by one person testing by hand, to continuous deployment. Commitments to customers and sales became dates the business could rely on: the stuck feature, the new infrastructure and a full UI redesign all shipped on time and in full.</li>
  <li>People who stayed after I left say the way of working kept running without me.</li>
</ul>

<h2>Business significance</h2>
<p>The improvements restored a fundamental part of the product's value proposition: helping customers reach prospective buyers and generate conversations.</p>
<p>They did not, however, translate into renewed business growth. Fixing the product was necessary, but it wasn't sufficient to address the company's broader commercial challenges.</p>
<p>That experience reinforced a principle I bring to every engagement: understanding what the business needs to achieve must precede deciding what to change in product and engineering.</p>"""

EXPERIENCE = """<ul class="roles">
  <li><span class="role">Chief Technology Officer</span> <span class="org">Resquared</span> <span class="years">2024–2025</span>
    <span class="what">Owned product and engineering end to end, and set up a product-led growth motion from scratch. See the <a href="/track-record">case study</a>.</span></li>
  <li><span class="role">Fractional CTO</span> <span class="org">Inflow</span> <span class="years">2022–2023</span>
    <span class="what">Set up hiring, delivery and tech-debt practices as the company grew.</span></li>
  <li><span class="role">VP Engineering</span> <span class="org">Sharpist</span> <span class="years">2020–2021</span>
    <span class="what">Reported to the CEO as part of the leadership team. Took a team of seven from releasing every few months to bi-weekly mobile releases and continuous backend delivery, and built the company's business-intelligence and data infrastructure with Sales.</span></li>
  <li><span class="role">VP Engineering, and interim VP Product</span> <span class="org">TourRadar</span> <span class="years">2018–2020</span>
    <span class="what">Reported to the CEO during a Series C and owned a ~50-person engineering organization and its multi-million-euro budget. Doubled engineering within a year, tripled deployment frequency, and for four months also owned product strategy and prioritization.</span></li>
  <li><span class="role">Director of Engineering</span> <span class="org">HelloFresh</span> <span class="years">2015–2018</span>
    <span class="what">Grew with the company to 200+ engineers and its IPO, from senior engineer to leading about 50 engineers across two tribes.</span></li>
</ul>"""

LOGOS = """<div class="logos">
  <div class="logos-row">
    <img class="logo" src="/images/logos/adobe.svg" alt="Adobe" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/adverity.svg" alt="Adverity" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/amboss.svg" alt="AMBOSS" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/deliveryhero.svg" alt="Delivery Hero" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/enigma.svg" alt="Enigma" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/hotjar.svg" alt="Hotjar" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/spotify.svg" alt="Spotify" loading="lazy" decoding="async">
    <img class="logo" src="/images/logos/todoist.svg" alt="Todoist" loading="lazy" decoding="async">
  </div>
</div>"""

CREDENTIAL = "Since 2021 I've run around 900 coaching sessions with 85 leaders across 30 companies, including several years as resident leadership coach at Hotjar. I trained as a coach with the NeuroLeadership Institute."

def fig(quote, who, role):
    return f"""<figure>
  <blockquote><p>{quote}</p></blockquote>
  <figcaption><strong>{who}</strong>, {role}</figcaption>
</figure>"""

T_CHRISTIAN = fig("I worked with Paulo for about a year while Journi's engineering team was growing past the point where I could lead everyone directly. He helped me figure out what to let go of, define the VP Engineering role we needed, and hand over team lead positions without trying to clone myself. He is practical, direct, and very good at asking the questions I had been avoiding.", "Christian Papauschek", "Co-Founder &amp; CTO, Journi")
T_DOMENIC = fig("His focus is first and foremost on me and my specific situation, and he offers suggestions only where they genuinely apply.", "Domenic Vossen", "former Director of Engineering, Spotify")
T_CLINT = fig("I've known Paulo for a long time. It started with him coaching managers who reported to me at Hotjar. […] If you're a leader who wants to build your own judgment rather than borrow someone else's, I recommend working with Paulo.", "Clint Calleja", "Senior Director of Engineering, Contentsquare")
T_NADIA = fig("Our goal was simple: give every Head at Todoist a space to work on their personal and team goals, while sparking more curiosity about coaching within their own leadership styles. […] Paulo brought serious experience and raised the bar for our team. What stood out most, though, was his ability to uncover core themes while deeply understanding Todoist's core values and how to elevate our egalitarian culture.", "Nadia Vatalidis", "Head of People, Todoist · sponsor of the leadership-coaching pilot for Todoist's Heads")
T_RIZWAN = fig("I chose management, and Paulo guided me through the transition, helping me become the leader I actually wanted to be, not just one shaped by management books.", "Mohammad Rizwan", "former Director of Product, Hotjar / Contentsquare")

# ---------------- pages ----------------

def build():
    os.makedirs(OUT, exist_ok=True)

    page("index.html",
         "Fractional &amp; Interim CTO / VP Engineering in Berlin · Paulo André",
         "Engineering is likely your biggest cost. Is it delivering what the business needs? Interim and fractional technology leadership, and executive coaching.",
         None, f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Interim &amp; fractional CTO / VP Engineering</p>
    <h1 class="h1-long">Engineering is likely your biggest cost. Is it delivering what the business needs?</h1>
    <div class="hero-cols">
      <div class="hero-body">
        <p class="lead-in">I'm Paulo André, an independent technology executive and executive coach.</p>
        <p>I help founders and CEOs connect engineering to the business: what it costs, what it delivers, and whether the team, the budget and the way it works fit what the company needs to achieve. Where they don't, I step in and change it.</p>
        <p class="credential">20+ years in technology · VP Engineering · CTO</p>
        <p class="actions"><a class="cta" href="/contact">Discuss your situation →</a> <a class="quiet" href="/coaching">Explore executive coaching</a></p>
      </div>
      <div class="hero-portrait">
        <img src="/images/paulo.jpg" width="900" height="900" alt="Paulo André" class="portrait" fetchpriority="high" decoding="async">
      </div>
    </div>
    <p class="logos-label">Worked with leaders from:</p>
    {LOGOS.replace(' loading="lazy"', '').replace('class="logos"', 'class="logos hero-logos"')}
  </div>
</section>

<section class="band">
  <div class="wrap narrow">
    <p class="eyebrow">Featured case study</p>
    <h2 class="section-title">Making the product deliver on its promise.</h2>
    <p>As CTO of Resquared, I inherited a product that was failing its customers and an engineering team that was struggling to fix it. Resquared is a B2B SaaS prospecting platform: its customers use it to send cold email to local businesses, so their value runs through one chain, emails delivered, opened, replied to, turned into leads. The numbers below are our customers’ campaigns, and the chain was breaking at the first link.</p>
    {RESULTS}
    <p>We rebuilt critical product infrastructure, changed how the engineering team worked and restored a fundamental part of what customers were paying for.</p>
    <p><a class="cta" href="/track-record">Read the case study →</a></p>
  </div>
</section>

<section class="band">
  <div class="wrap narrow">
    <h2 class="section-title">How I look at engineering</h2>
    <p>For most technology companies, engineering is the largest line in the budget. I treat it that way.</p>
    <dl class="situations">
      <dt>Where the money goes.</dt>
      <dd>What the team actually spends its time on, and how much of it moves what the business needs this year.</dd>
      <dt>Whether the shape fits the stage.</dt>
      <dd>Team size and seniority, build versus buy, in-house versus outside help, for where the company is now and where it's going.</dd>
      <dt>How work gets done.</dt>
      <dd>The operating model that decides how quickly and reliably spending turns into something customers pay for.</dd>
      <dt>What the CEO and the board see.</dt>
      <dd>Engineering reported in business terms, so decisions about it can be made with confidence.</dd>
    </dl>
  </div>
</section>

<section class="band">
  <div class="wrap narrow">
    <h2 class="section-title">Two practices</h2>
    <div class="practice">
      <h3>Interim &amp; Fractional Leadership</h3>
      <p>When a technology leader leaves, important initiatives stall or product and engineering aren't meeting the needs of the business, I step in to understand what's happening and lead the necessary changes.</p>
      <p><a href="/interim">Explore interim &amp; fractional leadership →</a></p>
    </div>
    <div class="practice">
      <h3>Executive Coaching</h3>
      <p>I work with technology and product leaders who want to become better at making decisions, leading through others and dealing with the demands of increasingly senior roles.</p>
      <p>I've faced many of these challenges myself as a technology executive.</p>
      <p><a href="/coaching">Explore executive coaching →</a></p>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap narrow">
    <h2 class="section-title">Executive experience</h2>
    <p class="muted">Operating roles, where I held the job.</p>
    {EXPERIENCE}
  </div>
</section>

<section class="band">
  <div class="wrap narrow">
    <h2 class="section-title">Coaching experience</h2>
    <p>{CREDENTIAL}</p>
    {T_CHRISTIAN}
    {T_CLINT}
    <p><a href="/testimonials">Read more from the leaders I've coached →</a></p>
  </div>
</section>

<section class="band closing">
  <div class="wrap narrow">
    <p class="lead-in">If you're dealing with a technology leadership or execution problem, or would simply like to establish a relationship before the need arises, I'd welcome a conversation.</p>
    <p><a class="cta" href="/contact">Get in touch →</a></p>
  </div>
</section>""")

    page("interim.html",
         "Fractional and interim CTO or VP of Engineering · Paulo André",
         "Find out why product and engineering aren't delivering what the business needs. Then do something about it. Interim and fractional CTO or VP Engineering.",
         "interim", f"""<div class="wrap narrow page">
  <p class="eyebrow">Fractional &amp; interim CTO / VP of Engineering</p>
  <h1 class="h1-long">Find out why product and engineering aren't delivering what the business needs. <span class="h1-second">Then do something about it.</span></h1>
  <p class="lede">The obvious explanation isn't always the right one. More engineers, better technology or tighter deadlines won't necessarily solve the problem.</p>
  <p>I step in as an interim or fractional technology executive to understand what's happening, determine what needs to change and take responsibility for making it happen.</p>
  <p><a class="cta" href="/contact">Discuss your situation →</a></p>

  <h2>When to bring me in</h2>
  <dl class="situations">
    <dt>The product isn't delivering what customers are paying for.</dt>
    <dd>The team is building and shipping, but the product still falls short where it matters most to customers.</dd>
    <dt>Important work isn't getting done.</dt>
    <dd>Initiatives drag on for months, commitments are repeatedly missed, and increasing the pressure isn't improving the situation.</dd>
    <dt>The organization depends too heavily on a few individuals.</dt>
    <dd>Critical decisions, technical knowledge or the ability to get work shipped sit with too few people.</dd>
    <dt>A leadership departure creates an opportunity to reset.</dt>
    <dd>The business needs someone who can take responsibility for the team immediately, understand what needs to change and determine what kind of leadership it needs next.</dd>
  </dl>

  <h2>How I work</h2>
  <dl class="situations">
    <dt>Start with the business</dt>
    <dd>I want to understand what customers pay for, how the business makes money and what it needs from product and engineering before drawing conclusions about the technology or the team.</dd>
    <dt>Find what's actually getting in the way</dt>
    <dd>I examine the technology, the work, the relationships between teams and the decisions shaping the organization. Problems that appear technical are sometimes organizational, and the reverse is also true.</dd>
    <dt>Make the necessary changes</dt>
    <dd>I don't just deliver recommendations. When the situation calls for executive intervention, I work inside the organization and take responsibility for implementing changes.</dd>
    <dt>Leave the team able to operate without me</dt>
    <dd>A successful engagement should reduce the organization's dependence on me, not increase it.</dd>
  </dl>

  <h2>Evidence</h2>
  <p>At Resquared, a B2B SaaS company in sales prospecting, the product was failing customers at the first step: emails weren't being opened. The diagnosis covered the infrastructure, the way the team worked and my own first mistake.</p>
  {RESULTS}
  <p>The improvements restored what customers were paying for. On their own, they didn't bring back growth: fixing the product was necessary, but not sufficient.</p>
  <p><a href="/track-record">Read the case study →</a></p>

  <h2>Engagement formats</h2>
  <dl class="situations">
    <dt>Diagnostic &amp; Reset</dt>
    <dd>A focused engagement to understand what's happening, identify the most consequential problems and determine what needs to change.</dd>
    <dt>Interim Executive Leadership</dt>
    <dd>Temporary executive responsibility for product and/or engineering during a leadership transition or period of significant change.</dd>
    <dt>Fractional Executive Leadership</dt>
    <dd>Ongoing senior executive leadership when the business needs experienced leadership but not a full-time appointment.</dd>
  </dl>
  <p class="muted">Engagements are measured in months, not years. Where a permanent leader is needed, I help hire and onboard them. Based in Berlin, working across Europe.</p>

  <h2>For investors, boards and executive search partners</h2>
  <p>If a company in your portfolio or professional network is experiencing problems with technology leadership, product performance or engineering execution, I'd welcome a confidential conversation.</p>
  <p>I'm also interested in establishing relationships with people who occasionally need to bring experienced technology leadership into businesses.</p>

  <div class="closing-block">
    <p class="lead-in">You don't need to have decided whether you need a CTO, a different leadership structure or another solution.</p>
    <p class="lead-in">We can start with the problem.</p>
    <p><a class="cta" href="/contact">Get in touch →</a></p>
  </div>
</div>""")

    page("track-record.html",
         "Track record · Paulo André",
         "Selected executive work: the problems, the decisions, what changed and what I learned.",
         "track-record", f"""<div class="wrap narrow page">
  <h1>Selected executive work.</h1>
  <p class="lede">Examples of the problems I've encountered, the decisions I've made, what changed as a result and what I learned along the way.</p>

  <article class="case">
    <h2 class="case-title">Resquared: making the product deliver on its promise</h2>
    {RESULTS}
    {CASE_BODY}
  </article>

  <div class="closing-block">
    <p class="lead-in">Facing something similar?</p>
    <p><a class="cta" href="/contact">Get in touch →</a></p>
  </div>
</div>""")

    page("coaching.html",
         "Executive coaching for technology and product leaders · Paulo André",
         "Develop the judgment to lead when there are no easy answers. Executive coaching for technology and product leaders.",
         "coaching", f"""<div class="wrap narrow page">
  <h1 class="h1-long">Develop the judgment to lead <span class="h1-second">when there are no easy answers.</span></h1>
  <p class="lede">I coach technology and product leaders who are navigating increasingly demanding roles.</p>
  <p>Having been a technology executive myself, I understand what it's like to make difficult decisions with incomplete information, manage competing expectations and lead through other people.</p>
  <p>My role is to help you become better at doing those things yourself.</p>

  <h2>When leaders come to me</h2>
  <ul>
    <li>You don't know where you stand with your CEO or board, and you're overworking to meet a standard nobody actually set.</li>
    <li>You're still in the weeds, doing work your team should own, and can't find the way out.</li>
    <li>You've just stepped up, and the skills that made you successful in your previous role are no longer sufficient.</li>
    <li>You're avoiding a difficult people decision, or a conversation you know you need to have.</li>
    <li>You're finding it difficult to balance the demands of your function with those of the wider business.</li>
  </ul>

  <h2>How I work</h2>
  <p>We work on the actual challenges you're facing, examining how you understand them, what assumptions you're making and what options are available to you.</p>
  <p>Sometimes I help you arrive at your own conclusions. Sometimes I offer advice based on my experience. I'm explicit about the distinction.</p>
  <p>My objective is to help you develop your own judgment, rather than become dependent on mine.</p>
  <p class="muted">We start with a 30-minute call to see whether we're a good fit. Sessions are an hour, usually every two weeks, on video or in person in Berlin. What you say stays between us, including when your company pays.</p>

  <h2>Background</h2>
  <p>I've spent 20+ years in technology, as an engineer, VP Engineering and CTO. {CREDENTIAL}</p>

  {T_CHRISTIAN}
  {T_DOMENIC}

  <p>Developing a whole leadership team? See <a href="/coaching-for-companies">coaching for companies</a>.</p>
  <p>{book("coaching-body", "Book an introductory conversation")}</p>
</div>""")

    page("coaching-for-companies.html",
         "Coaching for companies · Paulo André",
         "Help your technology leaders become better at leading. Coaching for engineering and product managers and directors.",
         "coaching", f"""<div class="wrap narrow page">
  <h1>Help your technology leaders become better at leading.</h1>
  <p class="lede">I work with companies that want their technology and product leaders to make better decisions, take greater ownership and become more effective at leading their teams.</p>

  <h2>When companies bring me in</h2>
  <ul>
    <li>Managers and directors are struggling to meet the demands of their roles.</li>
    <li>Too many decisions escalate to senior executives.</li>
    <li>Newly appointed leaders need support through their transitions.</li>
    <li>Experienced individual contributors are learning to lead through others.</li>
    <li>The business wants to develop existing leaders rather than rely exclusively on external hiring.</li>
  </ul>

  <h2>How it works</h2>
  <p>I start by understanding the company's circumstances and what its executive sponsors want to achieve.</p>
  <p>I then work individually with the participating leaders on the challenges they encounter in their roles.</p>
  <p>Individual coaching conversations remain confidential.</p>
  <p class="muted">Typically several leaders, coached one-to-one twice a month each, over six to twelve months, for a monthly fee.</p>

  {T_NADIA}
  {T_CLINT}

  <p><a href="/testimonials">Read more from leaders and sponsors →</a></p>
  <p>{book("companies-body", "Discuss your leadership team")}</p>
</div>""")

    figs = open(os.path.join(CONTENT, "testimonials.html")).read()
    page("testimonials.html",
         "Testimonials · Paulo André",
         "From the leaders I've coached, and from the people who brought me in to work with their teams.",
         "coaching", f"""<div class="wrap narrow page testimonials-page">
  <h1>Leaders, in their words</h1>
  <p class="lede">From the leaders I've coached, and from the people who brought me in to work with their teams.</p>
  {figs}
  <p>{book("testimonials-body", "Book an introductory conversation")}</p>
</div>""")

    priv = open(os.path.join(CONTENT, "privacy.html")).read()
    page("privacy.html", "Privacy · Paulo André", "What this site collects and why.", None,
         '<div class="wrap narrow page">' + priv + '</div>')

    page("about.html",
         "About · Paulo André",
         "Independent technology executive and executive coach based in Berlin.",
         "about", f"""<div class="wrap narrow page">
  <h1>About</h1>
  <p class="lede">I'm an independent technology executive and executive coach based in Berlin.</p>
  <p>I started my career as a software engineer and spent more than a decade building software before moving into management and eventually executive leadership.</p>
  <p>I've since held roles as VP Engineering and CTO, with responsibility for technology organizations at different stages of company growth.</p>

  <h2>Executive experience</h2>
  {EXPERIENCE}

  <h2>What connects my two practices</h2>
  <p>Over the course of my career, I've become increasingly interested in why organizations struggle to achieve things that appear straightforward on paper.</p>
  <p>The answer is rarely just the technology or the competence of individuals. It often lies in how people work together, how decisions are made and what the organization is asking them to achieve.</p>
  <p>My executive work and coaching practice approach these problems from different directions. One involves changing how organizations work; the other involves helping the people who lead them become better at what they do.</p>

  <h2>Coaching</h2>
  <p>{CREDENTIAL} I've worked with technology leaders from Adobe, Adverity, AMBOSS, Delivery Hero, Enigma, Hotjar, Spotify and Todoist, among others.</p>

  <h2>How I think</h2>
  <p>I read widely in systems thinking, complexity science, psychology, neuroscience and business strategy, and I write about technology, leadership and organizations in <a href="{HAG}" target="_blank" rel="noopener">The Hagakure</a>.</p>

  <p><a class="cta" href="/contact">Get in touch →</a></p>
</div>""")

    page("contact.html",
         "Contact · Paulo André",
         "Get in touch with Paulo André.",
         "contact", f"""<div class="wrap narrow page">
  <h1>Contact</h1>
  <p class="lede">Whether you're dealing with an immediate problem, considering an executive appointment or looking to establish a professional relationship, I'd welcome a conversation.</p>
  <ul class="contact-list">
    <li><span class="label">Email</span> <a href="mailto:paulo@pauloandre.tech">paulo@pauloandre.tech</a></li>
    <li><span class="label">LinkedIn</span> <a href="{LI}" target="_blank" rel="noopener">linkedin.com/in/paulorlandre</a></li>
    <li><span class="label">Calendar</span> <a href="{CAL}" target="_blank" rel="noopener" data-source="contact">Book a 30-minute call</a></li>
  </ul>
  <p class="muted">Based in Berlin. Working across Europe and the US, in person or over video.</p>
</div>""")

if __name__ == "__main__":
    build()
    print("built")
