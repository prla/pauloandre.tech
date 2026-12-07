// Serves a clean-Markdown representation of the homepage (and the 404
// page) to requests that prefer text/markdown over text/html, per
// https://acceptmarkdown.com. Keep HOME_MARKDOWN in sync with
// index.html by hand. There's no build step to generate it.

const HOME_MARKDOWN = `# Engineering is likely your biggest cost. Is it delivering what the business needs?

Interim & fractional CTO / VP Engineering. Executive coaching for technology and product leaders.

I'm Paulo André, an independent technology executive and executive coach based in Berlin. I help founders and CEOs connect engineering to the business: what it costs, what it delivers, and whether the team, the budget and the way it works fit what the company needs to achieve. Where they don't, I step in and change it.

20+ years in technology · VP Engineering · CTO

[Discuss your situation →](https://pauloandre.tech/contact)

## Featured case study: making the product deliver on its promise

As CTO of Resquared, I inherited a product that was failing its customers and an engineering team that was struggling to fix it. Resquared is a B2B SaaS prospecting platform: its customers use it to send cold email to local businesses, so their value runs through one chain, emails delivered, opened, replied to, turned into leads. The numbers below are our customers' campaigns, and the chain was breaking at the first link.

| Metric | Before | After |
|---|---|---|
| Email open rates | 5–10% | 40–50% |
| Email reply rates | Near zero | 2.8–7.8% (best accounts) |
| Releases | Occasional big-bang | Continuous, roughly 3× as often |

[Read the case study →](https://pauloandre.tech/track-record)

## Two practices

## How I look at engineering

For most technology companies, engineering is the largest line in the budget. I treat it that way.

- **Where the money goes.** What the team actually spends its time on, and how much of it moves what the business needs this year.
- **Whether the shape fits the stage.** Team size and seniority, build versus buy, in-house versus outside help, for where the company is now and where it's going.
- **How work gets done.** The operating model that decides how quickly and reliably spending turns into something customers pay for.
- **What the CEO and the board see.** Engineering reported in business terms, so decisions about it can be made with confidence.

### Interim & Fractional Leadership

When a technology leader leaves, important initiatives stall or product and engineering aren't meeting the needs of the business, I step in to understand what's happening and lead the necessary changes. [More →](https://pauloandre.tech/interim)

### Executive Coaching

I work with technology and product leaders who want to become better at making decisions, leading through others and dealing with the demands of increasingly senior roles. [More →](https://pauloandre.tech/coaching)

## Executive experience

- Chief Technology Officer, Resquared (2024–2025): owned product and engineering end to end, set up a product-led growth motion from scratch.
- Fractional CTO, Inflow (2022–2023): set up hiring, delivery and tech-debt practices as the company grew.
- VP Engineering, Sharpist (2020–2021): reported to the CEO; took a team of seven from releasing every few months to bi-weekly mobile releases and continuous backend delivery; built the business-intelligence and data infrastructure with Sales.
- VP Engineering, and interim VP Product, TourRadar (2018–2020): reported to the CEO during a Series C, owned a ~50-person engineering organization and its multi-million-euro budget, doubled engineering within a year, tripled deployment frequency.
- Director of Engineering, HelloFresh (2015–2018): grew with the company to 200+ engineers and its IPO.

## Coaching experience

Since 2021, around 900 coaching sessions with 85 leaders across 30 companies, including several years as resident leadership coach at Hotjar. Trained with the NeuroLeadership Institute. [Testimonials →](https://pauloandre.tech/testimonials)

## Contact

paulo@pauloandre.tech · [LinkedIn](https://www.linkedin.com/in/paulorlandre/) · [Book a call](https://calendly.com/paulo-andre/30min)
`;

const NOT_FOUND_MARKDOWN = `# 404: Not found

This page doesn't exist.

- [pauloandre.tech](https://pauloandre.tech/): home
- [/llms.txt](https://pauloandre.tech/llms.txt): machine-readable summary
`;

function parseAccept(header) {
  return header.split(",").map((part) => {
    const [type, ...params] = part.trim().split(";").map((s) => s.trim());
    const [maj, min] = type.toLowerCase().split("/");
    let q = 1;
    for (const p of params) {
      const [k, v] = p.split("=").map((s) => s.trim());
      if (k === "q") q = parseFloat(v);
    }
    return { maj, min, q: isNaN(q) ? 1 : q };
  });
}

function acceptQuality(header, mime) {
  const [maj, min] = mime.split("/");
  let best = 0;
  for (const entry of parseAccept(header)) {
    if (entry.q <= 0) continue;
    if ((entry.maj === maj || entry.maj === "*") && (entry.min === min || entry.min === "*")) {
      best = Math.max(best, entry.q);
    }
  }
  return best;
}

function markdownResponse(body, status) {
  return new Response(body, {
    status,
    headers: {
      "content-type": "text/markdown; charset=utf-8",
      "vary": "Accept, Accept-Encoding",
      "x-robots-tag": "noindex",
    },
  });
}

function notAcceptable() {
  return new Response("Not Acceptable", {
    status: 406,
    headers: { vary: "Accept" },
  });
}

// mdQ strictly greater than htmlQ means the client explicitly asked for
// markdown at a higher (or sole) preference. A tie (e.g. plain "Accept:
// */*" from curl or a generic bot) keeps serving HTML, since that's this
// site's default representation.
function negotiate(accept, { markdown, status, htmlResponse }) {
  const mdQ = acceptQuality(accept, "text/markdown");
  const htmlQ = acceptQuality(accept, "text/html");

  if (mdQ === 0 && htmlQ === 0) return notAcceptable();
  if (mdQ > htmlQ) return markdownResponse(markdown, status);
  return htmlResponse();
}

function withVary(response) {
  const headers = new Headers(response.headers);
  headers.set("vary", "Accept, Accept-Encoding");
  return new Response(response.body, { status: response.status, headers });
}

export default async (request, context) => {
  const url = new URL(request.url);
  const accept = request.headers.get("accept") || "*/*";

  if (url.pathname === "/") {
    return negotiate(accept, {
      markdown: HOME_MARKDOWN,
      status: 200,
      htmlResponse: async () => withVary(await context.next()),
    });
  }

  const response = await context.next();
  if (response.status !== 404) return response;

  return negotiate(accept, {
    markdown: NOT_FOUND_MARKDOWN,
    status: 404,
    htmlResponse: async () => withVary(response),
  });
};

export const config = { path: "/*" };
