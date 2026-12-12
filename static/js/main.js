const toggle = document.getElementById("menuToggle");
const links = document.getElementById("navLinks");
toggle?.addEventListener("click", () => {
  toggle.setAttribute("aria-expanded", String(links.classList.toggle("open")));
});
function closeMenu() {
  links?.classList.remove("open");
  toggle?.setAttribute("aria-expanded", "false");
}

function closeNavDropdowns() {
  document.querySelectorAll(".nav-dropdown.open").forEach((dropdown) => {
    dropdown.classList.remove("open");
    dropdown.querySelector(".nav-dropdown-toggle")?.setAttribute("aria-expanded", "false");
  });
}

document.querySelectorAll(".nav-dropdown-toggle").forEach((button) => {
  button.addEventListener("click", (event) => {
    event.stopPropagation();
    const dropdown = button.closest(".nav-dropdown");
    const willOpen = !dropdown.classList.contains("open");
    closeNavDropdowns();
    if (willOpen) {
      dropdown.classList.add("open");
      button.setAttribute("aria-expanded", "true");
    }
  });
});

document.addEventListener("click", (event) => {
  closeNavDropdowns();
  if (!event.target.closest(".topbar")) closeMenu();
});
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  closeNavDropdowns();
  if (links?.classList.contains("open")) {
    closeMenu();
    toggle.focus();
  }
});

const fitProbe = document.createElement("span");
fitProbe.style.cssText = "position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;pointer-events:none;";
document.body.appendChild(fitProbe);

function textBeforeBreak(el, br) {
  let text = "";
  for (let node = el.firstChild; node && node !== br; node = node.nextSibling) {
    text += node.textContent;
  }
  return text.replace(/\s+/g, " ").trim();
}

function measureText(source, text, fontSize) {
  const style = getComputedStyle(source);
  fitProbe.style.font = style.font;
  fitProbe.style.letterSpacing = style.letterSpacing;
  fitProbe.style.fontSize = fontSize;
  fitProbe.textContent = text;
  return fitProbe.getBoundingClientRect().width;
}

function availableWidth(el) {
  const parent = el.parentElement;
  if (!parent) return el.clientWidth;
  const parentStyle = getComputedStyle(parent);
  const display = parentStyle.display;
  if (display !== "flex" && display !== "inline-flex") return el.clientWidth;

  let taken = 0;
  for (const child of parent.children) {
    if (child === el) continue;
    const childStyle = getComputedStyle(child);
    taken += child.getBoundingClientRect().width;
    taken += parseFloat(childStyle.marginLeft) + parseFloat(childStyle.marginRight);
  }
  const gapValue = parentStyle.columnGap && parentStyle.columnGap !== "normal" ? parentStyle.columnGap : parentStyle.gap;
  const gap = parseFloat(gapValue) || 0;
  const gaps = Math.max(0, parent.children.length - 1) * gap;
  const pad = parseFloat(parentStyle.paddingLeft) + parseFloat(parentStyle.paddingRight);
  return Math.max(0, parent.clientWidth - pad - taken - gaps);
}

function layoutServiceLabels() {
  document.querySelectorAll(".sc-services").forEach((list) => {
    const items = [...list.querySelectorAll(":scope > li")];
    if (!items.length || list.clientWidth === 0) return;

    const base = parseFloat(getComputedStyle(items[0]).fontSize);
    const minSize = 9.5;

    items.forEach((item) => {
      const label = item.querySelector("span");
      if (!label || label.clientWidth === 0) return;
      const br = label.querySelector("br");
      const head = br ? textBeforeBreak(label, br) : label.textContent.replace(/\s+/g, " ").trim();
      const available = availableWidth(label);
      let needed = measureText(item, head, base + "px");
      let size = base;

      if (needed > available + 0.5) {
        size = Math.max(minSize, base * ((available - 1) / needed));
        while (size > minSize && measureText(item, head, size + "px") > available + 0.5) {
          size = Math.max(minSize, Math.round((size - 0.1) * 100) / 100);
        }
        needed = measureText(item, head, size + "px");
      }

      if (needed <= available + 0.5) {
        const sizeValue = size < base - 0.05 ? size.toFixed(2) + "px" : "";
        if (label.style.fontSize !== sizeValue) label.style.fontSize = sizeValue;
        br?.classList.remove("is-flow");
        return;
      }

      if (label.style.fontSize) label.style.fontSize = "";
      br?.classList.add("is-flow");
    });
  });
}

function layoutFitLines() {
  document.querySelectorAll(".fit-line").forEach((el) => {
    if (el.clientWidth === 0) return;
    const parentSize = parseFloat(getComputedStyle(el.parentElement).fontSize);
    const minSize = Math.min(parentSize, 9.5);
    const br = el.querySelector("br");
    const head = br ? textBeforeBreak(el, br) : el.textContent.replace(/\s+/g, " ").trim();
    let needed = measureText(el.parentElement, head, parentSize + "px");
    const available = availableWidth(el);

    if (!available) return;

    let size = parentSize;
    if (needed > available + 0.5) {
      size = Math.max(minSize, parentSize * ((available - 1) / needed));
      while (size > minSize && measureText(el.parentElement, head, size + "px") > available + 0.5) {
        size = Math.max(minSize, Math.round((size - 0.1) * 100) / 100);
      }
      needed = measureText(el.parentElement, head, size + "px");
    }

    if (needed <= available + 0.5) {
      const sizeValue = size < parentSize - 0.05 ? size.toFixed(2) + "px" : "";
      if (el.style.fontSize !== sizeValue) el.style.fontSize = sizeValue;
      br?.classList.remove("is-flow");
      return;
    }

    const fallback = minSize.toFixed(2) + "px";
    if (el.style.fontSize !== fallback) el.style.fontSize = fallback;
    br?.classList.add("is-flow");
  });
}

let fitFrame = 0;
function layoutFittingText() {
  cancelAnimationFrame(fitFrame);
  fitFrame = requestAnimationFrame(() => {
    layoutServiceLabels();
    layoutFitLines();
  });
}

if (document.querySelector(".sc-services, .fit-line")) {
  const fitObserver = new ResizeObserver(layoutFittingText);
  document.querySelectorAll(".sc-services, .fit-line").forEach((el) => fitObserver.observe(el));
  document.fonts?.ready.then(layoutFittingText);
  document.fonts?.addEventListener?.("loadingdone", layoutFittingText);
  layoutFittingText();
}

// Google reviews: asked for only when the visitor gets near the section, and hidden if unavailable.
const reviewBox = document.querySelector("[data-reviews]");
if (reviewBox && "IntersectionObserver" in window) {
  const make = (tag, props = {}, ...kids) => {
    const el = Object.assign(document.createElement(tag), props);
    el.append(...kids);
    return el;
  };
  const link = (href, text) => make("a", { href, target: "_blank", rel: "noopener" }, text);
  const stars = (n) => {
    const el = make("span", { className: "review-stars" }, "★".repeat(Math.round(n)) + "☆".repeat(5 - Math.round(n)));
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", `${n} out of 5 stars`);
    return el;
  };
  const isGoogle = (u) => /^https:\/\/([\w-]+\.)*(google\.com|googleusercontent\.com)\//.test(u || "");

  const showReviews = async () => {
    const res = await fetch("/api/reviews");
    if (!res.ok) return;
    const data = await res.json();
    const list = data.reviews.filter((r) => r.text && r.author);
    if (!list.length) return;
    reviewBox.querySelector("[data-review-summary]").append(
      stars(data.rating), ` ${data.rating.toFixed(1)} from ${data.count} reviews on Google Maps, shown by relevance`);
    reviewBox.querySelector("[data-review-grid]").append(...list.map((r) => {
      const who = make("div", {}, isGoogle(r.authorUrl) ? link(r.authorUrl, r.author) : r.author, make("span", {}, r.when || ""));
      const head = make("div", { className: "review-head" });
      if (isGoogle(r.photo)) head.append(make("img", { src: r.photo, alt: "", width: 44, height: 44, loading: "lazy", referrerPolicy: "no-referrer" }));
      head.append(who);
      const source = make("p", { className: "review-source" }, isGoogle(r.url) ? link(r.url, "Google Maps") : "Google Maps");
      const text = make("p", { className: "review-text" }, r.text);
      const body = [text];
      if (r.text.length > 420) {
        text.classList.add("is-short");
        const more = make("button", { type: "button", className: "review-toggle" }, "Read full review");
        more.setAttribute("aria-expanded", "false");
        more.addEventListener("click", () => {
          const short = text.classList.toggle("is-short");
          more.textContent = short ? "Read full review" : "Show less";
          more.setAttribute("aria-label", `${more.textContent}: ${r.author}`);
          more.setAttribute("aria-expanded", String(!short));
        });
        more.setAttribute("aria-label", `Read full review: ${r.author}`);
        body.push(more);
      }
      return make("article", { className: "review-card" }, head, stars(r.rating), ...body, source);
    }));
    if (isGoogle(data.url)) reviewBox.querySelector("[data-review-link]").href = data.url;
    reviewBox.hidden = false;
  };

  // The section starts hidden, so watch the one just above it.
  const watcher = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    watcher.disconnect();
    showReviews().catch(() => {});
  }, { rootMargin: "300px" });
  watcher.observe(reviewBox.previousElementSibling);
}
