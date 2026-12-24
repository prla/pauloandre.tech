// Serves a clean-Markdown representation of the homepage (and the 404
// page) to requests that prefer text/markdown over text/html, per
// https://acceptmarkdown.com. Keep HOME_MARKDOWN in sync with
// index.html by hand. There's no build step to generate it.

const HOME_MARKDOWN = `# Paulo André

I coach people who lead engineering and product teams.

You can have all the AI in the world.
It won't make you any better at leading.

We talk, one to one, about whatever is hardest right now.
I ask, I listen, and we cut through the noise until you see it clearly and know what you'll do about it.

I've done the job too. Engineer, VP, CTO.
When something I've been through can help, I share it.

[More than a hundred people](https://pauloandre.tech/testimonials) so far, at places like Spotify, Adobe, Hotjar and Todoist.
More than a thousand conversations.

If that sounds useful, let's [get on a call](https://cal.com/paulo-andre/intro) or [write to me](mailto:paulo@pauloandre.tech).

Berlin · [LinkedIn](https://www.linkedin.com/in/paulorlandre/) · [Substack](https://hagakure.substack.com)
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
