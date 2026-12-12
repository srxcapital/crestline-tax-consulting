// Runs on Cloudflare for three paths only (see run_worker_first in wrangler.jsonc):
//   /contact/thanks/   emails the contact form to us
//   /assets/video/*    answers partial ("Range") requests, which iPhones and Safari need to play video
//   /api/reviews       fetches our current Google reviews (needs the GOOGLE_PLACES_KEY secret)
// Every other page is served directly as a static file.

import { DurableObject } from "cloudflare:workers";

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

const PLACE_ID = "ChIJ_6rs7GoP9YgRCc-kKz_iFSM"; // Crestline's Google listing

// Google gives 1,000 free review lookups a month and charges after that. Their own daily limit
// can't be changed on our account, so we count lookups here and stop well before the free ones run out.
const LOOKUPS_PER_DAY = 30;
const LOOKUPS_PER_MONTH = 900;

export class LookupCounter extends DurableObject {
  // True if one more lookup is allowed (and counts it). Days and months follow Google's billing clock.
  take() {
    const day = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Los_Angeles" }).format(new Date());
    const month = day.slice(0, 7);
    const kv = this.ctx.storage.kv;
    const was = kv.get("count") || {};
    const now = {
      day,
      month,
      today: was.day === day ? was.today : 0,
      thisMonth: was.month === month ? was.thisMonth : 0,
    };
    if (now.today >= LOOKUPS_PER_DAY || now.thisMonth >= LOOKUPS_PER_MONTH) return false;
    now.today++;
    now.thisMonth++;
    kv.put("count", now);
    return true;
  }
}

// Google's terms don't allow storing reviews, so each request asks Google and nothing is cached.
async function reviews(request, env) {
  const reply = (body, status = 200) =>
    Response.json(body, { status, headers: { "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
  if (request.method !== "GET") return reply({ error: "method" }, 405);
  // Keep other sites and simple bots from using up the free monthly allowance.
  if (request.headers.get("Sec-Fetch-Site") !== "same-origin") return reply({ error: "origin" }, 403);
  if (!env.GOOGLE_PLACES_KEY) return reply({ error: "not set up" }, 503);
  try {
    if (!(await env.LOOKUPS.getByName("google-reviews").take())) return reply({ error: "limit reached" }, 429);
    const res = await fetch(`https://places.googleapis.com/v1/places/${PLACE_ID}?languageCode=en`, {
      headers: {
        "X-Goog-Api-Key": env.GOOGLE_PLACES_KEY,
        "X-Goog-FieldMask": "rating,userRatingCount,googleMapsUri,reviews",
      },
      signal: AbortSignal.timeout(5000),
    });
    if (!res.ok) throw new Error(`status ${res.status}`);
    const p = await res.json();
    return reply({
      rating: p.rating,
      count: p.userRatingCount,
      url: p.googleMapsUri,
      reviews: (p.reviews || []).map((r) => ({
        author: r.authorAttribution?.displayName,
        authorUrl: r.authorAttribution?.uri,
        photo: r.authorAttribution?.photoUri,
        rating: r.rating,
        when: r.relativePublishTimeDescription,
        text: r.text?.text || r.originalText?.text || "",
        url: r.googleMapsUri,
      })),
    });
  } catch (e) {
    console.error("google reviews failed", e.message);
    return reply({ error: "unavailable" }, 502);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/reviews") return reviews(request, env);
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
