// Runs on Cloudflare for two paths only (see run_worker_first in wrangler.jsonc):
//   /contact/thanks/   emails the contact form to us
//   /assets/video/*    answers partial ("Range") requests, which iPhones and Safari need to play video
// Every other page is served directly as a static file.

const TO = "sumit@crestlinetax.com";
const FROM = { email: "website@crestlinetax.com", name: "Crestline website" };

const clean = (v, max) => String(v ?? "").replace(/\r\n?/g, "\n").trim().slice(0, max);
const oneLine = (v, max) => clean(v, max).replace(/\s+/g, " ");

function problem(message, status) {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Message not sent | Crestline Tax &amp; Accounting</title></head><body style="font:17px/1.6 system-ui,sans-serif;color:#0b1f3a;max-width:560px;margin:12vh auto;padding:0 24px"><h1 style="font-size:26px">Your message was not sent</h1><p>${message}</p><p>You can also call <a href="tel:+18043014498">(804) 301-4498</a> or email <a href="mailto:${TO}">${TO}</a>.</p><p><a href="/contact/">Back to the contact page</a></p></body></html>`;
  return new Response(html, {
    status,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" },
  });
}

async function video(request, env) {
  const res = await env.ASSETS.fetch(request);
  const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("Range") || "");
  const headers = new Headers(res.headers);
  headers.set("Accept-Ranges", "bytes");
  if (request.method !== "GET" || res.status !== 200 || !m || (!m[1] && !m[2])) {
    return new Response(res.body, { status: res.status, headers });
  }
  const data = await res.arrayBuffer();
  const size = data.byteLength;
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (start >= size || start > end) {
    return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
  }
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
  headers.set("Content-Length", String(end - start + 1));
  return new Response(data.slice(start, end + 1), { status: 206, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/assets/video/")) return video(request, env);
    if (request.method !== "POST") return env.ASSETS.fetch(request);

    const origin = request.headers.get("Origin");
    if (origin && origin !== url.origin) return problem("Please send the form from our contact page.", 403);

    let form;
    try {
      form = await request.formData();
    } catch {
      return problem("We couldn't read the form. Please try again.", 400);
    }

    const thanks = Response.redirect(`${url.origin}/contact/thanks/`, 303);
    if (clean(form.get("company-website"), 200)) return thanks; // spam trap field

    const name = oneLine(form.get("name"), 120);
    const email = oneLine(form.get("email"), 200);
    const phone = oneLine(form.get("phone"), 60);
    const service = oneLine(form.get("service"), 120);
    const message = clean(form.get("message"), 5000);

    if (!name || !message || !/^[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+$/.test(email)) {
      return problem("Please fill in your name, a valid email address and a message.", 400);
    }

    try {
      await env.EMAIL.send({
        to: TO,
        from: FROM,
        replyTo: email,
        subject: `Website message from ${name}`,
        text: [
          `Name: ${name}`,
          `Email: ${email}`,
          `Phone: ${phone || "not given"}`,
          `Interested in: ${service || "not given"}`,
          "",
          message,
          "",
          "Sent from the contact form on crestlinetax.com. Reply to this email to answer them.",
        ].join("\n"),
      });
    } catch (e) {
      console.error("contact email failed", e.code); // no visitor details in logs
      return problem("Something went wrong on our side. Please try again in a few minutes.", 502);
    }
    return thanks;
  },
};
