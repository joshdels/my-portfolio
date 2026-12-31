// Section palettes and a homepage card stack.
(() => {
  const header = document.querySelector(".site-header");
  const sections = [...document.querySelectorAll("[data-nav-theme]")];
  if (!header || !sections.length) return;

  const links = [...header.querySelectorAll("[data-section]")];
  const home = document.documentElement.classList.contains("home-scroll");
  const cards = home
    ? [...document.querySelectorAll("[data-home-stack] > section")]
    : [];
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const originalStyles = cards.map((card) => card.getAttribute("style"));
  let enabled = false;
  let keyboardNavigation = false;
  let frame = 0;
  let lastTheme = "light";

  // Sticky positioning supplies the overlap. Every incoming panel settles
  // directly below the navigation instead of sliding underneath it.
  function configure() {
    enabled = cards.length > 1 && !reducedMotion.matches && !keyboardNavigation;
    const headerHeight = header.getBoundingClientRect().height;
    const available = innerHeight - headerHeight;

    // Short cards pin below the navigation. Tall cards use a negative sticky
    // offset: their content scrolls normally until the bottom has been seen,
    // then that bottom edge pins to the viewport before the next card covers it.
    cards.forEach((card, index) => {
      if (originalStyles[index] === null) card.removeAttribute("style");
      else card.setAttribute("style", originalStyles[index]);
      if (!enabled) return;
      const stickyTop = Math.min(headerHeight, innerHeight - card.offsetHeight);
      Object.assign(card.style, {
        position: "sticky",
        top: `${stickyTop}px`,
        zIndex: String(index + 1),
        boxShadow: index ? "0 -18px 40px rgb(0 0 0 / 10%)" : "none",
      });
    });
    schedule();
  }

  function update() {
    frame = 0;
    // Switch exactly when a section meets the navbar's bottom edge, so the
    // palette changes on contact rather than approximating it early.
    const edge = Math.min(
      innerHeight - 1,
      header.getBoundingClientRect().bottom,
    );
    // Later cards paint over earlier ones, so inspect the stack from the top.
    // The 1px tolerance absorbs sub-pixel rounding while two stacked sticky
    // panels hand off at the navbar line.
    const active = [...sections].reverse().find((section) => {
      const rect = section.getBoundingClientRect();
      return rect.top <= edge + 1 && rect.bottom > edge;
    });
    // Hold the current palette during a momentary no-match instead of snapping
    // back to "light": that snap-and-return was the colour "bounce" seen while
    // scrolling between two panels. Only write (and transition) on real change.
    const theme = active ? active.dataset.navTheme : lastTheme;
    if (theme !== lastTheme) {
      header.dataset.theme = theme;
      lastTheme = theme;
    }
    links.forEach((link) => {
      if (active && link.dataset.section === active.id)
        link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }

  addEventListener("scroll", schedule, { passive: true });
  addEventListener("resize", configure);
  addEventListener("pageshow", configure);
  reducedMotion.addEventListener("change", configure);

  // Unstack for keyboard browsing so focus never lands behind another card.
  addEventListener("keydown", (event) => {
    if (event.key === "Tab" && !keyboardNavigation) {
      keyboardNavigation = true;
      configure();
    }
  });
  addEventListener(
    "pointerdown",
    () => {
      if (keyboardNavigation) {
        keyboardNavigation = false;
        configure();
      }
    },
    { passive: true },
  );

  // Recalculate pin positions after images or web fonts change section heights.
  if (cards.length && "ResizeObserver" in window) {
    const observer = new ResizeObserver(configure);
    cards.forEach((card) => observer.observe(card));
    observer.observe(header);
  }
  configure();
})();

// Mobile navigation: the hamburger toggles a dropdown panel. Progressive
// enhancement — with no JS the links fall back to showing inline (see CSS), so
// this only runs the open/close behaviour, closing on link tap, Escape, an
// outside click, or when the viewport grows past the mobile breakpoint.
(() => {
  const header = document.querySelector(".site-header");
  const toggle = header?.querySelector("[data-nav-toggle]");
  const panel = header?.querySelector("[data-nav-links]");
  if (!header || !toggle || !panel) return;

  const isOpen = () => header.classList.contains("nav-open");

  const setOpen = (open) => {
    header.classList.toggle("nav-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  };

  toggle.addEventListener("click", () => setOpen(!isOpen()));

  // A tap on any link navigates, so close the panel behind it.
  panel.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });

  addEventListener("keydown", (event) => {
    if (event.key === "Escape" && isOpen()) {
      setOpen(false);
      toggle.focus();
    }
  });

  document.addEventListener("click", (event) => {
    if (isOpen() && !header.contains(event.target)) setOpen(false);
  });

  // Leaving mobile width reveals the inline links, so drop the open state.
  matchMedia("(max-width: 600px)").addEventListener("change", (event) => {
    if (!event.matches) setOpen(false);
  });
})();

// Skeleton loading: reveal each project image once it has actually loaded,
// which lets the CSS shimmer placeholder fade out. Cached/complete images are
// marked immediately so they never sit hidden.
(() => {
  const frames = [...document.querySelectorAll(".project-card-image")];
  frames.forEach((frame) => {
    const img = frame.querySelector("img");
    if (!img) {
      frame.classList.add("is-loaded");
      return;
    }
    const reveal = () => frame.classList.add("is-loaded");
    if (img.complete && img.naturalWidth > 0) reveal();
    else {
      img.addEventListener("load", reveal, { once: true });
      // A broken image should not leave the shimmer running forever.
      img.addEventListener("error", reveal, { once: true });
    }
  });
})();

// Dynamic hero: a single line tying the viewer's local time to Tagum City (UTC+8),
// computed in the browser. No geolocation, no network, no stored data.
(() => {
  const el = document.querySelector("[data-hero-clock]");
  if (!el) return;
  try {
    const now = new Date();
    const hour = now.getHours();
    const greeting =
      hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";
    const time = (date, zone) =>
      date.toLocaleTimeString([], {
        hour: "numeric",
        minute: "2-digit",
        ...(zone ? { timeZone: zone } : {}),
      });
    const here = time(now);
    const tagum = time(now, "Asia/Manila");
    el.textContent =
      here === tagum
        ? `${greeting}, it's ${tagum} in Tagum City (UTC+8).`
        : `${greeting}, ${here} your time, ${tagum} in Tagum City (UTC+8).`;
    el.hidden = false;
  } catch (e) {
    /* Leave the line hidden if the browser lacks the time-zone data. */
  }
})();

// Testimonials carousel: page through the cards (two per view) with the dots.
// The track scrolls natively without JS; this builds the dots, pages on click,
// and keeps the active dot in step, so nothing breaks when JS is absent.
(() => {
  const carousel = document.querySelector("[data-testimonials]");
  if (!carousel) return;
  const track = carousel.querySelector("[data-testimonials-track]");
  const dotsBox = carousel.querySelector("[data-testimonials-dots]");
  if (!track || !dotsBox) return;

  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let dots = [];

  const pageWidth = () => track.clientWidth;
  const pageCount = () =>
    Math.max(1, Math.round(track.scrollWidth / pageWidth()));
  const current = () => Math.round(track.scrollLeft / pageWidth());

  function build() {
    const count = pageCount();
    const needed = track.scrollWidth - track.clientWidth > 1;
    carousel.classList.toggle("is-static", !needed);
    if (!needed) {
      dotsBox.replaceChildren();
      dots = [];
      return;
    }
    if (dots.length === count) return mark();
    dotsBox.replaceChildren();
    dots = Array.from({ length: count }, (_, i) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = "testimonials-dot";
      dot.setAttribute("role", "tab");
      dot.setAttribute("aria-label", `Testimonials, page ${i + 1} of ${count}`);
      dot.addEventListener("click", () =>
        track.scrollTo({
          left: i * pageWidth(),
          behavior: reduced.matches ? "auto" : "smooth",
        }),
      );
      dotsBox.append(dot);
      return dot;
    });
    mark();
  }

  function mark() {
    const active = current();
    dots.forEach((dot, i) =>
      dot.setAttribute("aria-selected", i === active ? "true" : "false"),
    );
  }

  track.addEventListener("scroll", mark, { passive: true });
  addEventListener("resize", build);
  build();
})();

// Reveal on scroll: fade and lift sections and grids in as they enter view.
// Gated on `.js`; when motion is reduced or IntersectionObserver is missing,
// everything is shown at once so nothing is ever left hidden.
(() => {
  const items = [
    ...document.querySelectorAll("[data-reveal], [data-reveal-grid]"),
  ];
  if (!items.length) return;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced || !("IntersectionObserver" in window)) {
    items.forEach((el) => el.classList.add("is-visible"));
    return;
  }
  const observer = new IntersectionObserver(
    (entries, obs) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        obs.unobserve(entry.target);
      });
    },
    { threshold: 0.15, rootMargin: "0px 0px -8% 0px" },
  );
  items.forEach((el) => observer.observe(el));
})();
