// Google Analytics events for the actions that matter: bookings, calls, emails, form messages.
// The Google tag comes from GA_ID in build.py. No form answers beyond the chosen service are sent.
(() => {
  const send = (name, params) => {
    if (typeof window.gtag === "function") window.gtag("event", name, { transport_type: "beacon", ...params });
  };

  const place = (el) => {
    if (el.closest(".mobile-bar")) return "mobile bar";
    if (el.closest("header")) return "header";
    if (el.closest("footer")) return "footer";
    if (el.closest(".sidebar")) return "sidebar";
    if (el.closest(".mid-cta")) return "banner";
    if (el.closest(".hero2, .page-hero")) return "top of page";
    return "page";
  };

  const eventFor = (href) => {
    if (/^https:\/\/cal\.com\//.test(href)) return "book_click";
    if (/^tel:/.test(href)) return "call_click";
    if (/^mailto:/.test(href)) return "email_click";
    if (/google\.com\/maps/.test(href)) return /reviews/.test(href) ? "review_click" : "directions_click";
    if (/\.vcf($|\?)/.test(href)) return "save_contact_click";
    if (/^https?:\/\/([\w-]+\.)*(linkedin|facebook|instagram|x)\.com(\/|$)/.test(href)) return "social_click";
    return "";
  };

  document.addEventListener("click", (e) => {
    const el = e.target.closest("a[href], button");
    if (!el) return;
    const label = (el.getAttribute("aria-label") || el.textContent).replace(/\s+/g, " ").trim().slice(0, 60);
    const name = el.tagName === "A" ? eventFor(el.href) : "";
    if (name) send(name, { button_text: label, location: place(el) });
    else if (el.matches(".btn, .dc-btn, .bio-link") && el.type !== "submit") send("button_click", { button_text: label, location: place(el) });
  }, true);

  // A message counts only once the thank-you page loads after a real submission from this browser.
  const KEY = "crestline-form-sent";
  document.querySelector('form[name="contact"]')?.addEventListener("submit", (e) => {
    try { sessionStorage.setItem(KEY, e.target.elements.service?.value || "not given"); } catch {}
  });
  if (location.pathname.startsWith("/contact/thanks")) {
    try {
      const service = sessionStorage.getItem(KEY);
      if (service) {
        sessionStorage.removeItem(KEY);
        send("generate_lead", { lead_source: "contact form", service });
      }
    } catch {}
  }

  document.querySelectorAll("video").forEach((v) => {
    const title = v.getAttribute("aria-label") || v.title || location.pathname;
    v.addEventListener("play", () => send("video_start", { video_title: title }), { once: true });
    v.addEventListener("ended", () => send("video_complete", { video_title: title }), { once: true });
  });
})();
