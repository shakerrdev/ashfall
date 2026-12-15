const root = document.body.dataset.root;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const el = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};
const store = {
  get(key, fallback) { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } },
  set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch {} },
};
const format = n => n.toLocaleString("en-US").replace("-", "−");
const signed = n => (n > 0 ? "+" : "") + format(n);

$(".theme").addEventListener("click", () => {
  const html = document.documentElement;
  const dark = html.dataset.theme ? html.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  html.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem("theme", html.dataset.theme); } catch {}
});

const menu = $(".menu");
const setMenu = open => {
  document.documentElement.classList.toggle("nav-open", open);
  menu.setAttribute("aria-expanded", open);
  menu.textContent = open ? "Close" : "Menu";
};
menu.addEventListener("click", () => setMenu(menu.getAttribute("aria-expanded") !== "true"));
const current = $(".side [aria-current]");
if (current) $(".side").scrollTop = current.offsetTop - 200;

const search = (() => {
  const input = el("input", { type: "search", placeholder: "Search the wiki", autocomplete: "off" });
  input.setAttribute("aria-label", "Search the wiki");
  const list = el("ol");
  const hint = el("p", { textContent: "Try a vehicle, a town, a material or a disease." });
  const dialog = el("dialog", { className: "search" }, input, hint, list);
  document.body.append(dialog);
  let index, selected = 0;

  const marked = (text, words) => {
    const safe = words.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|");
    return text.split(new RegExp(`(${safe})`, "gi")).map((part, i) => i % 2 ? el("mark", { textContent: part }) : part);
  };
  const snippet = (text, words) => {
    const low = text.toLowerCase();
    const at = Math.min(...words.map(w => low.indexOf(w)).filter(i => i >= 0));
    const from = Number.isFinite(at) ? Math.max(0, at - 50) : 0;
    const start = from ? text.indexOf(" ", from) + 1 : 0;
    return (start ? "… " : "") + text.slice(start, start + 170) + (text.length > start + 170 ? " …" : "");
  };
  const select = i => {
    const links = $$("a", list);
    if (!links.length) return;
    selected = (i + links.length) % links.length;
    links.forEach((a, n) => a.setAttribute("aria-selected", n === selected));
    links[selected].scrollIntoView({ block: "nearest" });
  };
  const run = () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    list.replaceChildren();
    hint.hidden = words.length > 0;
    if (!words.length || !index) return;
    const hits = [];
    for (const entry of index) {
      let score = 0;
      for (const w of words) {
        const page = entry.page.indexOf(w), head = entry.head.indexOf(w), text = entry.low.indexOf(w);
        if (page < 0 && head < 0 && text < 0) { score = 0; break; }
        score += (page === 0 ? 14 : page > 0 ? 8 : 0) + (head === 0 ? 10 : head > 0 ? 7 : 0) + (text >= 0 ? 2 : 0);
        if (page >= 0 && !entry.data[2]) score += 6;
      }
      if (score) hits.push([score, entry]);
    }
    hits.sort((a, b) => b[0] - a[0]);
    for (const [, { data: [page, url, id, title, text] }] of hits.slice(0, 30)) {
      const name = el("strong", {}, ...marked(title || page, words));
      if (title) name.append(el("small", { textContent: page }));
      const link = el("a", { href: root + url + (id ? "#" + id : "") }, name, el("span", {}, ...marked(snippet(text, words), words)));
      link.addEventListener("click", () => dialog.close());
      list.append(el("li", {}, link));
    }
    if (!hits.length) {
      hint.hidden = false;
      hint.textContent = `Nothing found for “${input.value.trim()}”. Try one word, or the English name.`;
    }
    select(0);
  };
  const open = async () => {
    if (dialog.open) return;
    setMenu(false);
    dialog.showModal();
    input.select();
    if (index) return;
    try {
      const data = await (await fetch(root + "search.json")).json();
      index = data.map(d => ({ data: d, page: d[0].toLowerCase(), head: d[3].toLowerCase(), low: d[4].toLowerCase() }));
      run();
    } catch {
      hint.hidden = false;
      hint.textContent = "The search index didn't load. Check your connection and reload the page.";
    }
  };
  input.addEventListener("input", run);
  dialog.addEventListener("click", event => event.target === dialog && dialog.close());
  dialog.addEventListener("keydown", event => {
    if (event.key === "ArrowDown") select(selected + 1);
    else if (event.key === "ArrowUp") select(selected - 1);
    else if (event.key === "Enter") $$("a", list)[selected]?.click();
    else return;
    event.preventDefault();
  });
  return open;
})();
$$("[data-search]").forEach(b => b.addEventListener("click", search));
document.addEventListener("keydown", event => {
  const typing = event.target.closest("input, select, textarea");
  if ((event.key === "/" && !typing) || (event.key === "k" && (event.ctrlKey || event.metaKey))) {
    event.preventDefault();
    search();
  }
});

const tip = el("div", { id: "tip", hidden: true });
document.body.append(tip);
const showTip = event => {
  const link = event.target.closest?.("[data-ref]");
  tip.hidden = !link;
  if (!link) return;
  tip.textContent = link.dataset.ref;
  const at = link.getBoundingClientRect();
  tip.style.left = Math.max(8, Math.min(at.left, innerWidth - tip.offsetWidth - 8)) + "px";
  tip.style.top = (at.top > tip.offsetHeight + 12 ? at.top - tip.offsetHeight - 8 : at.bottom + 8) + "px";
};
document.addEventListener("pointerover", showTip);
document.addEventListener("focusin", showTip);
document.addEventListener("scroll", () => { tip.hidden = true; }, { passive: true });

const shots = $$("a.shot");
if (shots.length) {
  const img = el("img"), text = el("p");
  const button = (cls, label, sign) => {
    const b = el("button", { className: cls, textContent: sign });
    b.setAttribute("aria-label", label);
    return b;
  };
  const prev = button("prev", "Previous picture", "‹"), next = button("next", "Next picture", "›"), close = button("close", "Close", "×");
  const box = el("dialog", { className: "box" }, prev, img, next, text, close);
  document.body.append(box);
  let at = 0;
  const show = i => {
    at = (i + shots.length) % shots.length;
    const { caption, credit } = shots[at].dataset;
    img.src = shots[at].href;
    img.alt = caption;
    text.replaceChildren(caption, el("small", { textContent: credit }));
  };
  shots.forEach((shot, i) => shot.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    show(i);
    box.showModal();
  }));
  prev.addEventListener("click", () => show(at - 1));
  next.addEventListener("click", () => show(at + 1));
  close.addEventListener("click", () => box.close());
  box.addEventListener("click", event => event.target === box && box.close());
  box.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft") show(at - 1);
    if (event.key === "ArrowRight") show(at + 1);
  });
}

$$("[data-video]").forEach(b => b.addEventListener("click", () => {
  const frame = el("iframe", { src: `https://www.youtube-nocookie.com/embed/${b.dataset.video}?autoplay=1`, title: b.textContent, allow: "autoplay; encrypted-media; picture-in-picture", allowFullscreen: true, referrerPolicy: "strict-origin-when-cross-origin" });
  b.parentElement.classList.add("open");
  b.replaceWith(frame);
}));

const marks = $$(".toc a");
if (marks.length) {
  const heads = marks.map(a => document.getElementById(a.hash.slice(1)));
  const spy = () => {
    let here = 0;
    heads.forEach((h, i) => { if (h.getBoundingClientRect().top < 140) here = i; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) here = heads.length - 1;
    marks.forEach((a, i) => a.classList.toggle("here", i === here));
  };
  document.addEventListener("scroll", spy, { passive: true });
  spy();
}

const cellValue = cell => {
  const copy = cell.cloneNode(true);
  $$("sup", copy).forEach(s => s.remove());
  return copy.textContent.trim();
};
$$(".table table").forEach(table => {
  const body = table.tBodies[0];
  if (!body || body.rows.length < 6) return;
  [...table.tHead.rows[0].cells].forEach((th, column) => {
    if (!th.textContent.trim() || th.textContent === "Source") return;
    const button = el("button", { type: "button" }, ...th.childNodes);
    th.append(button);
    button.addEventListener("click", () => {
      const down = th.getAttribute("aria-sort") === "ascending";
      $$("th", table).forEach(h => h.removeAttribute("aria-sort"));
      th.setAttribute("aria-sort", down ? "descending" : "ascending");
      const rows = [...body.rows].map(row => {
        const text = cellValue(row.cells[column]);
        const number = parseFloat(text.replace(/(\d),(?=\d{3})/g, "$1").replace(/^[^\d-]*(?=-?\d)/, ""));
        return { row, text, number: /^[<>+~\s]*-?[\d]/.test(text) ? number : NaN };
      });
      const numeric = rows.filter(r => !Number.isNaN(r.number)).length > rows.filter(r => r.text).length / 2;
      rows.sort((a, b) => {
        if (!a.text || !b.text) return !a.text - !b.text;
        const order = numeric ? (Number.isNaN(a.number) - Number.isNaN(b.number)) || a.number - b.number : a.text.localeCompare(b.text);
        return (down ? -order : order) || 0;
      });
      body.append(...rows.map(r => r.row));
    });
  });
  if (body.rows.length > 14 && !document.body.classList.contains("page-roadmap")) {
    const filter = el("input", { type: "search", placeholder: "Filter this table" });
    filter.setAttribute("aria-label", "Filter this table");
    const count = el("output");
    filter.addEventListener("input", () => {
      const want = filter.value.toLowerCase();
      let shown = 0;
      for (const row of body.rows) {
        row.hidden = !row.textContent.toLowerCase().includes(want);
        shown += !row.hidden;
      }
      count.textContent = want ? `${shown} of ${body.rows.length} rows` : "";
    });
    table.parentElement.before(el("div", { className: "tools" }, filter, count));
  }
});

const meter = $("#meter");
if (meter) {
  const stops = [[0, -35000], [.12, -25000], [.24, -15000], [.36, -6500], [.48, 2000], [.56, 2900], [.67, 6500], [.79, 15000], [.9, 25000], [1, 35000]];
  const zombie = { "Hero 1": 15, "Hero 2": 8, "Hero 3": 3, "Hero 4": 0, "Survivor": 20, "Bandit 4": 0 };
  const death = { "Hero 1": -200, "Hero 2": -500, "Hero 3": -800, "Hero 4": -900, "Bandit 1": 300, "Bandit 2": 600, "Bandit 3": 800, "Bandit 4": 900 };
  const levelOf = h => h > 25000 ? "Hero 4" : h > 15000 ? "Hero 3" : h > 6500 ? "Hero 2" : h > 2900 ? "Hero 1" : h >= 2000 ? "Survivor" : h >= -6500 ? "Bandit 1" : h >= -15000 ? "Bandit 2" : h >= -25000 ? "Bandit 3" : "Bandit 4";
  const next = { "Hero 1": 6500, "Hero 2": 15000, "Hero 3": 25000, "Bandit 1": -6500, "Bandit 2": -15000, "Bandit 3": -25000 };
  const input = $("input", meter), tubes = $(".tubes", meter), verdict = $(".verdict", meter);
  const cells = Array.from({ length: 6 }, () => {
    const digit = el("b");
    tubes.append(el("div", { className: "tube" }, digit));
    return digit;
  });
  const update = () => {
    const t = input.value / 10000;
    const i = Math.max(1, stops.findIndex(s => s[0] >= t));
    const [t0, h0] = stops[i - 1], [t1, h1] = stops[i];
    const value = Math.round((h0 + (h1 - h0) * (t - t0) / (t1 - t0)) / 50) * 50;
    const digits = (value < 0 ? "−" : "") + Math.abs(value);
    cells.forEach((cell, n) => {
      const char = digits.padStart(6)[n];
      cell.textContent = char;
      cell.parentElement.classList.toggle("off", char === " ");
    });
    const level = levelOf(value), [side, rank] = level.split(" ");
    const z = zombie[level] ?? 5;
    const lines = [z ? `Each zombie you kill gives ${signed(z)}, counted every 15 kills.` : "Zombie kills no longer change anything."];
    if (level === "Survivor") lines.push("Killing another survivor costs 500.", "No houses yet. Go above 2,900 or below 2,000 to build.");
    else {
      const loss = Math.abs(value) > 35000 ? 1800 * Math.sign(-value) : death[level];
      lines.push(`Dying changes your humanity by ${signed(loss)}.`);
      lines.push(rank === "4" ? "You can build all four house levels, up to the mansion." : `You can build ${side.toLowerCase()} houses up to level ${rank}. ${side} ${+rank + 1} starts ${side === "Hero" ? "above" : "below"} ${format(next[level])}.`);
    }
    const name = rank ? `${side} level ${rank}` : "Survivor";
    verdict.replaceChildren(el("h2", { textContent: name }), el("ul", {}, ...lines.map(textContent => el("li", { textContent }))));
    input.setAttribute("aria-valuetext", `${value}, ${name}`);
  };
  input.addEventListener("input", update);
  update();
}

const duel = $(".duel");
if (duel) {
  const { names, rows } = JSON.parse(duel.dataset.duel);
  const choose = (label, value) => {
    const select = el("select", {}, ...names.map(n => el("option", { textContent: n.replace(/ (\d)/, " level $1"), value: n })));
    select.setAttribute("aria-label", label);
    select.value = value;
    select.addEventListener("change", update);
    return select;
  };
  const killer = choose("Killer", "Hero 1"), victim = choose("Victim", "Bandit 1");
  const result = el("output");
  duel.append("If a", killer, "kills a", victim, "the killer gets", result);
  function update() {
    const r = names.indexOf(killer.value), c = names.indexOf(victim.value);
    result.textContent = rows[r][c] ? signed(rows[r][c]) : "nothing";
    $$(".matrix .on").forEach(x => x.classList.remove("on"));
    $(".matrix").tBodies[0].rows[r].cells[c + 1].classList.add("on");
  }
  update();
}

const filters = $("#vehicle-filters");
if (filters) {
  const cards = $$("#vehicle-cards > li"), list = $("#vehicle-cards");
  const params = new URLSearchParams(location.search);
  for (const field of filters.elements) {
    if (field.type === "checkbox") field.checked = params.getAll(field.name).includes(field.value);
    else if (field.name && params.has(field.name)) field.value = params.get(field.name);
  }
  const update = () => {
    const form = new FormData(filters);
    const groups = form.getAll("group"), states = form.getAll("status"), q = form.get("q").trim().toLowerCase(), sort = form.get("sort");
    let shown = 0;
    for (const card of cards) {
      const { group, status, armed, name } = card.dataset;
      const fits = (!groups.length || groups.includes(group)) && (!states.length || states.includes(status)) && (!form.has("armed") || armed === "1") && name.includes(q);
      card.hidden = !fits;
      shown += fits;
    }
    const order = !sort ? cards : [...cards].sort((a, b) => sort === "name" ? a.dataset.name.localeCompare(b.dataset.name) : b.dataset[sort] - a.dataset[sort]);
    list.append(...order);
    $("#vehicle-count").textContent = shown ? `${shown} vehicle${shown === 1 ? "" : "s"}` : "No vehicle matches. Remove a filter.";
    for (const [key, value] of [...form]) if (!value) form.delete(key);
    const query = new URLSearchParams(form).toString();
    history.replaceState(null, "", (query ? "?" + query : location.pathname) + location.hash);
  };
  filters.addEventListener("input", update);
  filters.addEventListener("submit", event => event.preventDefault());
  update();
}

const planner = $("#planner");
if (planner) {
  const plan = JSON.parse(planner.dataset.plan), need = $(".need", planner), boxes = $$("fieldset input", planner);
  const state = store.get("planner", { build: ["Level 1 house"], have: [] });
  const trips = { "Rocks": ["mining run", 15], "Wood piles": ["trip with a hatchet", 15] };
  const update = () => {
    const total = {};
    for (const name of state.build) for (const [item, n] of Object.entries(plan[name] ?? {})) total[item] = (total[item] ?? 0) + n;
    need.replaceChildren(el("ul", {}, ...Object.entries(total).map(([item, n]) => {
      const box = el("input", { type: "checkbox", checked: state.have.includes(item) });
      box.addEventListener("change", () => {
        state.have = box.checked ? [...state.have, item] : state.have.filter(x => x !== item);
        store.set("planner", state);
      });
      const label = el("label", {}, box, el("b", { textContent: format(n) }), item);
      if (trips[item]) {
        const runs = Math.ceil(n / trips[item][1]);
        label.append(el("small", { textContent: `${runs} ${trips[item][0].replace(/^(\w+)( run)?/, m => runs === 1 ? m : m + "s")}` }));
      }
      return el("li", {}, label);
    })));
  };
  boxes.forEach(box => {
    box.checked = state.build.includes(box.value);
    box.addEventListener("change", () => {
      state.build = boxes.filter(b => b.checked).map(b => b.value);
      store.set("planner", state);
      update();
    });
  });
  update();
}

if (document.body.classList.contains("page-roadmap")) {
  const rows = [];
  for (const table of $$(".table table")) {
    for (const row of table.tBodies[0].rows) {
      const cell = row.cells[2], word = cell?.textContent.match(/^(done|has|partial|missing)/)?.[0];
      if (!word) continue;
      const text = cell.textContent.slice(word.length).replace(/^: /, "");
      cell.replaceChildren(el("span", { className: "status " + word, textContent: word[0].toUpperCase() + word.slice(1) }));
      if (text) cell.append(el("br"), text);
      rows.push({ row, word });
    }
  }
  const chips = el("div", { className: "chips" });
  for (const [word, label] of [["done", "Done"], ["partial", "Partial"], ["missing", "Missing"]]) {
    const box = el("input", { type: "checkbox", value: word });
    chips.append(el("label", {}, box, `${label} (${rows.filter(r => r.word === word).length})`));
  }
  chips.addEventListener("change", () => {
    const on = $$("input:checked", chips).map(b => b.value);
    rows.forEach(({ row, word }) => { row.hidden = on.length > 0 && !on.includes(word); });
  });
  $(".progress").after(chips);
}

const map = $("#map");
if (map) {
  const stage = $(".stage", map), place = $("#place"), markers = $$(".marker", map), size = 1100;
  let scale = 1, x = 0, y = 0;
  const fit = () => Math.min(map.clientWidth, map.clientHeight) / size;
  const draw = () => {
    const w = map.clientWidth, h = map.clientHeight, s = size * scale;
    x = s < w ? (w - s) / 2 : Math.min(0, Math.max(w - s, x));
    y = s < h ? (h - s) / 2 : Math.min(0, Math.max(h - s, y));
    stage.style.transform = `translate(${x}px,${y}px) scale(${scale})`;
    stage.style.setProperty("--k", 1 / scale);
    map.classList.toggle("near", scale > 1.15);
  };
  const zoom = (factor, cx = map.clientWidth / 2, cy = map.clientHeight / 2) => {
    const to = Math.min(5, Math.max(fit(), scale * factor));
    x = cx - (cx - x) * to / scale;
    y = cy - (cy - y) * to / scale;
    scale = to;
    draw();
  };
  const reset = () => { scale = fit(); x = y = 0; draw(); };
  const glide = () => { stage.classList.add("glide"); setTimeout(() => stage.classList.remove("glide"), 400); };
  const pick = (id, move) => {
    const marker = markers.find(m => m.dataset.id === id);
    markers.forEach(m => m.classList.toggle("on", m === marker));
    place.hidden = !marker;
    if (!marker) return;
    const close = el("button", { textContent: "×", type: "button" });
    close.setAttribute("aria-label", "Close");
    close.addEventListener("click", () => { pick(); history.replaceState(null, "", location.pathname); });
    place.replaceChildren(el("h2", { textContent: marker.textContent }), el("p", { textContent: marker.dataset.text }), el("a", { href: marker.dataset.href, textContent: "Read more" }), close);
    if (move) {
      glide();
      scale = Math.max(scale, 1.6);
      x = map.clientWidth / 2 - parseFloat(marker.style.left) / 100 * size * scale;
      y = map.clientHeight / 2 - parseFloat(marker.style.top) / 100 * size * scale;
      draw();
    }
  };
  const pointers = new Map();
  let moved = 0;
  map.addEventListener("pointerdown", event => {
    if (event.target.closest(".zoom, .place")) return;
    pointers.set(event.pointerId, event);
    moved = 0;
  });
  addEventListener("pointermove", event => {
    const last = pointers.get(event.pointerId);
    if (!last) return;
    const box = map.getBoundingClientRect();
    if (pointers.size === 2) {
      const other = [...pointers.values()].find(p => p.pointerId !== event.pointerId);
      const gap = p => Math.hypot(p.clientX - other.clientX, p.clientY - other.clientY);
      zoom(gap(event) / gap(last), (event.clientX + other.clientX) / 2 - box.left, (event.clientY + other.clientY) / 2 - box.top);
    } else {
      x += event.clientX - last.clientX;
      y += event.clientY - last.clientY;
      draw();
    }
    moved += Math.abs(event.clientX - last.clientX) + Math.abs(event.clientY - last.clientY);
    pointers.set(event.pointerId, event);
  });
  for (const name of ["pointerup", "pointercancel"]) addEventListener(name, event => pointers.delete(event.pointerId));
  map.addEventListener("wheel", event => {
    event.preventDefault();
    const box = map.getBoundingClientRect();
    zoom(Math.exp(-event.deltaY * (event.deltaMode ? .05 : .0016)), event.clientX - box.left, event.clientY - box.top);
  }, { passive: false });
  $(".zoom", map).addEventListener("click", event => {
    const step = event.target.dataset.zoom;
    if (step === undefined) return;
    glide();
    step === "0" ? reset() : zoom(step > 0 ? 1.5 : 1 / 1.5);
  });
  markers.forEach(m => m.addEventListener("click", () => {
    if (moved > 8) return;
    history.replaceState(null, "", "#" + m.dataset.id);
    pick(m.dataset.id);
  }));
  $("#layers").addEventListener("change", () => {
    const on = $$("#layers input:checked").map(i => i.value);
    $$("[data-kind]").forEach(n => { n.hidden = !on.includes(n.dataset.kind); });
  });
  $$(".places a").forEach(a => a.addEventListener("click", event => {
    event.preventDefault();
    history.replaceState(null, "", a.hash);
    map.scrollIntoView({ block: "center" });
    pick(a.hash.slice(1), true);
  }));
  const fromHash = () => location.hash && pick(location.hash.slice(1), true);
  addEventListener("hashchange", fromHash);
  addEventListener("resize", () => { scale = Math.max(scale, fit()); draw(); });
  reset();
  fromHash();
}
