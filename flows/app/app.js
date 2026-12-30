/* Sandline Air AI decision flows: the interactive page.
 * Plain browser JavaScript, no build step and no network calls. Data comes from flows-data.js,
 * which build_flows.py generates. Every piece of text is added with textContent, never as HTML.
 */
(function () {
  "use strict";

  const DATA = window.FLOW_DATA;
  const SVG_NS = "http://www.w3.org/2000/svg";
  const REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ------------------------------------------------------------------ helpers

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    setAttrs(node, attrs);
    appendAll(node, children);
    return node;
  }

  function svg(tag, attrs, children) {
    const node = document.createElementNS(SVG_NS, tag);
    setAttrs(node, attrs);
    appendAll(node, children);
    return node;
  }

  function setAttrs(node, attrs) {
    if (!attrs) {
      return;
    }
    Object.keys(attrs).forEach(function (key) {
      const value = attrs[key];
      if (value === null || value === undefined || value === false) {
        return;
      }
      if (key === "text") {
        node.textContent = String(value);
      } else if (key === "style") {
        Object.keys(value).forEach(function (prop) {
          node.style.setProperty(prop, value[prop]);
        });
      } else if (key.startsWith("on")) {
        node.addEventListener(key.slice(2), value);
      } else {
        node.setAttribute(key, value === true ? "" : String(value));
      }
    });
  }

  function appendAll(node, children) {
    if (children === null || children === undefined) {
      return;
    }
    (Array.isArray(children) ? children : [children]).forEach(function (child) {
      if (child === null || child === undefined || child === false) {
        return;
      }
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    });
  }

  function clear(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function byId(id) {
    return document.getElementById(id);
  }

  // ------------------------------------------------------------------ data index

  const LOBS = DATA.lobs.map(function (entry) {
    return entry.lob;
  });
  const FLOWS = [];
  DATA.lobs.forEach(function (entry) {
    entry.use_cases.forEach(function (uc) {
      FLOWS.push(Object.assign({ lobNumber: entry.lob.number, lobShort: entry.lob.short }, uc));
    });
  });
  const FLOW_BY_ID = new Map(FLOWS.map(function (f) {
    return [f.id, f];
  }));

  function colour(lobNumber) {
    return DATA.colours[String(lobNumber)];
  }

  function shortId(flow) {
    return flow.uc;
  }

  // ------------------------------------------------------------------ time scale

  const TICKS = DATA.ticks;

  function posToMinutes(pos) {
    const span = TICKS.length - 1;
    const f = Math.min(Math.max(pos, 0), 1) * span;
    const i = Math.min(Math.floor(f), span - 1);
    const frac = f - i;
    return TICKS[i].t + (TICKS[i + 1].t - TICKS[i].t) * frac;
  }

  function minutesToPos(minutes) {
    const span = TICKS.length - 1;
    if (minutes <= TICKS[0].t) {
      return 0;
    }
    for (let i = 0; i < span; i += 1) {
      const a = TICKS[i].t;
      const b = TICKS[i + 1].t;
      if (minutes >= a && minutes <= b) {
        return (i + (minutes - a) / (b - a)) / span;
      }
    }
    return 1;
  }

  function formatMinutes(m) {
    const abs = Math.abs(m);
    const sign = m < 0 ? "T-" : "T+";
    if (Math.round(abs) === 0) {
      return "Off-block";
    }
    if (abs >= 2880) {
      return sign + Math.round(abs / 1440) + "d";
    }
    if (abs >= 180) {
      return sign + Math.round(abs / 60) + "h";
    }
    return sign + Math.round(abs) + "m";
  }

  const PHASES = [
    { until: -475200, name: "Network and season planning" },
    { until: -1440, name: "Booking and revenue management" },
    { until: -180, name: "Check-in and bag" },
    { until: -60, name: "Security and lounge" },
    { until: -15, name: "Gate and standby" },
    { until: 0, name: "Door closure and push-back" },
    { until: 420, name: "Airborne" },
    { until: 1440, name: "Arrival and turnaround" },
    { until: Infinity, name: "After the flight: settle, learn, retrain" }
  ];

  function phaseFor(minutes) {
    const hit = PHASES.find(function (p) {
      return minutes < p.until;
    });
    return hit ? hit.name : PHASES[PHASES.length - 1].name;
  }

  function activeStages(minutes) {
    const out = [];
    FLOWS.forEach(function (flow) {
      if (flow.anchor === "business") {
        return;
      }
      flow.stages.forEach(function (stage, index) {
        const w = stage.window_min;
        if (w && minutes >= w[0] && minutes <= w[1]) {
          out.push({ flow: flow, stage: stage, index: index });
        }
      });
    });
    return out;
  }

  // ------------------------------------------------------------------ tabs and routing

  const VIEWS = ["sync", "flow", "map", "compare"];
  let hashBlocked = false;

  // Keep the address in step with the view so it can be shared. Some browsers refuse
  // history changes on file:// pages; the page still works, only the address stays put.
  function setHash(value) {
    if (hashBlocked) {
      return;
    }
    try {
      history.replaceState(null, "", "#" + value);
    } catch (err) {
      hashBlocked = err instanceof Error;
    }
  }

  function showView(name) {
    VIEWS.forEach(function (v) {
      const tab = byId("tab-" + v);
      const panel = byId("view-" + v);
      const on = v === name;
      tab.setAttribute("aria-selected", on ? "true" : "false");
      tab.tabIndex = on ? 0 : -1;
      panel.hidden = !on;
    });
    if (name === "map") {
      renderMap();
    }
  }

  function route() {
    const hash = decodeURIComponent(window.location.hash.replace("#", ""));
    if (FLOW_BY_ID.has(hash)) {
      openFlow(hash, -1, false);
      return;
    }
    if (VIEWS.includes(hash)) {
      showView(hash);
      return;
    }
    showView("sync");
  }

  function setupTabs() {
    VIEWS.forEach(function (v, i) {
      const tab = byId("tab-" + v);
      tab.addEventListener("click", function () {
        setHash(v);
        showView(v);
      });
      tab.addEventListener("keydown", function (event) {
        let next = null;
        if (event.key === "ArrowRight") {
          next = VIEWS[(i + 1) % VIEWS.length];
        } else if (event.key === "ArrowLeft") {
          next = VIEWS[(i + VIEWS.length - 1) % VIEWS.length];
        }
        if (next) {
          event.preventDefault();
          byId("tab-" + next).focus();
          byId("tab-" + next).click();
        }
      });
    });
    window.addEventListener("hashchange", route);
  }

  // ------------------------------------------------------------------ view 1: turnaround sync

  const SYNC = { pos: minutesToPos(-45), playing: false, last: 0, nodes: new Map(), links: new Map() };
  const CENTRE = { x: 500, y: 290 };

  function drawAircraft(group) {
    const g = svg("g", { transform: "translate(" + CENTRE.x + " " + CENTRE.y + ")", "aria-hidden": "true" });
    g.appendChild(svg("ellipse", { cx: 0, cy: 0, rx: 185, ry: 150, class: "ramp", fill: "none" }));
    g.appendChild(svg("text", { x: 0, y: -160, "text-anchor": "middle", class: "ramp-label", text: "AIRCRAFT STAND" }));
    // wings
    g.appendChild(svg("path", { class: "plane-wing", d: "M-10,-14 L38,-122 L62,-122 L46,-14 Z" }));
    g.appendChild(svg("path", { class: "plane-wing", d: "M-10,14 L38,122 L62,122 L46,14 Z" }));
    // engines
    g.appendChild(svg("rect", { class: "plane-body", x: 14, y: -76, width: 30, height: 12, rx: 6 }));
    g.appendChild(svg("rect", { class: "plane-body", x: 14, y: 64, width: 30, height: 12, rx: 6 }));
    // tail
    g.appendChild(svg("path", { class: "plane-wing", d: "M-112,-10 L-92,-52 L-78,-52 L-84,-10 Z" }));
    g.appendChild(svg("path", { class: "plane-wing", d: "M-112,10 L-92,52 L-78,52 L-84,10 Z" }));
    // fuselage
    g.appendChild(svg("path", { class: "plane-body", d: "M-128,-13 L104,-15 C138,-15 150,-6 156,0 C150,6 138,15 104,15 L-128,13 C-136,8 -136,-8 -128,-13 Z" }));
    g.appendChild(svg("path", { d: "M128,-8 C138,-7 144,-3 147,0 L128,0 Z", fill: "var(--card)", opacity: ".55" }));
    group.appendChild(g);
  }

  function nodePosition(i, n) {
    const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    return { x: CENTRE.x + Math.cos(angle) * 410, y: CENTRE.y + Math.sin(angle) * 236, angle: angle };
  }

  function linkPath(p) {
    const ax = CENTRE.x + Math.cos(p.angle) * 70;
    const ay = CENTRE.y + Math.sin(p.angle) * 20;
    const mx = (p.x + ax) / 2;
    const my = (p.y + ay) / 2;
    const dx = ax - p.x;
    const dy = ay - p.y;
    const cx = mx - dy * 0.18;
    const cy = my + dx * 0.18;
    return "M" + p.x.toFixed(1) + "," + p.y.toFixed(1) + " Q" + cx.toFixed(1) + "," + cy.toFixed(1) + " " + ax.toFixed(1) + "," + ay.toFixed(1);
  }

  function buildSync() {
    const root = byId("sync-svg");
    const linkLayer = svg("g");
    const planeLayer = svg("g");
    const nodeLayer = svg("g");
    root.appendChild(linkLayer);
    root.appendChild(planeLayer);
    root.appendChild(nodeLayer);
    drawAircraft(planeLayer);
    LOBS.forEach(function (lob, i) {
      const p = nodePosition(i, LOBS.length);
      const c = colour(lob.number);
      const d = linkPath(p);
      const path = svg("path", { d: d, class: "link", fill: "none", id: "link-" + lob.number });
      linkLayer.appendChild(path);
      const packet = svg("circle", { r: 4.5, fill: c, class: "packet", style: { display: "none" } });
      if (!REDUCED) {
        packet.appendChild(svg("animateMotion", { dur: (1.6 + (i % 4) * 0.25) + "s", repeatCount: "indefinite", path: d }));
      }
      linkLayer.appendChild(packet);
      const labelBelow = p.y >= CENTRE.y - 40;
      const g = svg("g", {
        class: "node off", tabindex: 0, role: "button",
        "aria-label": lob.name + ": open its flows",
        transform: "translate(" + p.x.toFixed(1) + " " + p.y.toFixed(1) + ")"
      }, [
        svg("circle", { r: 26, fill: c, class: "node-halo" }),
        svg("circle", { r: 13, fill: c, class: "node-dot" }),
        svg("text", { y: labelBelow ? 34 : -24, "text-anchor": "middle", text: lob.short }),
        svg("text", { y: labelBelow ? 49 : -39, "text-anchor": "middle", class: "node-sub", text: "" })
      ]);
      const open = function () {
        const first = FLOWS.find(function (f) {
          return f.lobNumber === lob.number;
        });
        openFlow(first.id, 0, true);
      };
      g.addEventListener("click", open);
      g.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          open();
        }
      });
      nodeLayer.appendChild(g);
      SYNC.nodes.set(lob.number, g);
      SYNC.links.set(lob.number, { path: path, packet: packet, colour: c });
    });

    const ticks = byId("sync-ticks");
    TICKS.forEach(function (t, i) {
      const major = t.t === -1440 || t.t === -45 || t.t === 0 || t.t === 420;
      ticks.appendChild(el("span", {
        class: "tick" + (major ? " major" : "") + (i % 2 === 1 ? " odd" : ""),
        style: { left: (i / (TICKS.length - 1)) * 100 + "%" },
        text: t.label
      }));
    });

    const jumps = [
      ["Season", -500000], ["Booking", -43200], ["Check-in T-24h", -1440], ["Bag drop T-3h", -180],
      ["Security T-90m", -90], ["Gate T-45m", -45], ["Door T-15m", -15], ["Airborne", 200], ["Arrival", 420],
      ["T+24h", 1440], ["After T+30d", 43200]
    ];
    const jumpBox = byId("sync-jumps");
    jumps.forEach(function (j) {
      jumpBox.appendChild(el("button", {
        type: "button", "data-m": j[1], text: j[0],
        onclick: function () {
          stopPlay();
          SYNC.pos = minutesToPos(j[1]);
          renderSync();
        }
      }));
    });

    const range = byId("sync-range");
    range.addEventListener("input", function () {
      stopPlay();
      SYNC.pos = Number(range.value) / 1000;
      renderSync();
    });
    byId("sync-play").addEventListener("click", function () {
      if (SYNC.playing) {
        stopPlay();
      } else {
        if (SYNC.pos >= 0.999) {
          SYNC.pos = 0;
        }
        SYNC.playing = true;
        SYNC.last = 0;
        byId("sync-play").classList.add("playing");
        byId("sync-play").setAttribute("aria-label", "Pause");
        window.requestAnimationFrame(tick);
      }
    });

    const bo = FLOWS.filter(function (f) {
      return f.anchor === "business";
    });
    byId("bo-count").textContent = "(" + bo.length + ")";
    const boList = byId("bo-list");
    bo.forEach(function (f) {
      boList.appendChild(el("li", null, el("button", {
        type: "button", text: f.lobShort + " " + f.uc + ": " + f.name,
        onclick: function () {
          openFlow(f.id, 0, true);
        }
      })));
    });
  }

  function stopPlay() {
    SYNC.playing = false;
    const btn = byId("sync-play");
    btn.classList.remove("playing");
    btn.setAttribute("aria-label", "Play");
  }

  function tick(now) {
    if (!SYNC.playing) {
      return;
    }
    if (SYNC.last) {
      // About 28 seconds from a season ahead to a month after the flight.
      SYNC.pos += (now - SYNC.last) / 28000;
    }
    SYNC.last = now;
    if (SYNC.pos >= 1) {
      SYNC.pos = 1;
      stopPlay();
    }
    renderSync();
    if (SYNC.playing) {
      window.requestAnimationFrame(tick);
    }
  }

  let lastSyncKey = "";

  function renderSync() {
    const minutes = posToMinutes(SYNC.pos);
    byId("sync-range").value = String(Math.round(SYNC.pos * 1000));
    byId("sync-clock").textContent = formatMinutes(minutes);
    byId("sync-phase").textContent = phaseFor(minutes);
    const active = activeStages(minutes);
    const key = active.map(function (a) {
      return a.flow.id + a.stage.id;
    }).join("|");
    document.querySelectorAll("#sync-jumps button").forEach(function (b) {
      b.classList.toggle("cur", Math.abs(minutesToPos(Number(b.getAttribute("data-m"))) - SYNC.pos) < 0.004);
    });
    if (key === lastSyncKey) {
      return;
    }
    lastSyncKey = key;
    const perLob = new Map();
    active.forEach(function (a) {
      perLob.set(a.flow.lobNumber, (perLob.get(a.flow.lobNumber) || 0) + 1);
    });
    LOBS.forEach(function (lob) {
      const n = perLob.get(lob.number) || 0;
      const node = SYNC.nodes.get(lob.number);
      const link = SYNC.links.get(lob.number);
      node.classList.toggle("on", n > 0);
      node.classList.toggle("off", n === 0);
      node.querySelector(".node-sub").textContent = n > 0 ? n + (n === 1 ? " flow" : " flows") : "";
      link.path.classList.toggle("on", n > 0);
      link.path.style.stroke = n > 0 ? link.colour : "";
      link.packet.style.display = n > 0 && !REDUCED ? "" : "none";
    });
    byId("stat-lines").textContent = perLob.size + "/" + LOBS.length;
    byId("stat-flows").textContent = String(new Set(active.map(function (a) {
      return a.flow.id;
    })).size);
    byId("stat-models").textContent = String(active.filter(function (a) {
      return Boolean(a.stage.model);
    }).length);
    renderActiveList(active);
  }

  function renderActiveList(active) {
    const list = byId("sync-list");
    clear(list);
    if (active.length === 0) {
      list.appendChild(el("li", { class: "empty", text: "No flight-timed decision at this exact moment. Move the slider or press play." }));
      return;
    }
    active.sort(function (a, b) {
      return a.flow.lobNumber - b.flow.lobNumber || a.flow.uc.localeCompare(b.flow.uc);
    });
    active.forEach(function (a) {
      const c = colour(a.flow.lobNumber);
      list.appendChild(el("li", null, el("button", {
        type: "button", style: { "--c": c },
        onclick: function () {
          openFlow(a.flow.id, a.index, true);
        }
      }, [
        el("span", { class: "al-top" }, [
          el("span", { text: a.flow.lobShort + " · " + shortId(a.flow) + " · stage " + (a.index + 1) }),
          a.stage.model ? el("span", { class: "badge-model", text: "model" }) : null
        ]),
        el("span", { class: "al-name", text: a.flow.name }),
        el("span", { class: "al-gate" }, [
          el("b", { text: a.stage.milestone + ": " }),
          a.stage.gate.question
        ])
      ])));
    });
  }

  // ------------------------------------------------------------------ view 2: flow explorer

  const EXPLORER = { id: FLOWS[0].id, stage: -1, lobFilter: null, query: "", timer: null };

  function buildPicker() {
    const chips = byId("lob-chips");
    chips.appendChild(el("button", {
      type: "button", "aria-pressed": "true", style: { "--c": "var(--ink)" }, text: "All",
      onclick: function () {
        EXPLORER.lobFilter = null;
        renderPicker();
      }
    }));
    LOBS.forEach(function (lob) {
      chips.appendChild(el("button", {
        type: "button", "aria-pressed": "false", "data-lob": lob.number,
        style: { "--c": colour(lob.number) }, text: lob.number + " " + lob.short,
        onclick: function () {
          EXPLORER.lobFilter = lob.number;
          renderPicker();
        }
      }));
    });
    byId("flow-search").addEventListener("input", function (event) {
      EXPLORER.query = event.target.value.trim().toLowerCase();
      renderPicker();
    });
  }

  function matchesQuery(flow, q) {
    if (!q) {
      return true;
    }
    const hay = [flow.name, flow.summary, flow.technique, flow.lobShort, flow.id].concat(flow.systems).join(" ").toLowerCase();
    return hay.includes(q);
  }

  function renderPicker() {
    document.querySelectorAll("#lob-chips button").forEach(function (b) {
      const lob = b.getAttribute("data-lob");
      const on = lob === null ? EXPLORER.lobFilter === null : Number(lob) === EXPLORER.lobFilter;
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    const list = byId("uc-list");
    clear(list);
    LOBS.forEach(function (lob) {
      if (EXPLORER.lobFilter !== null && EXPLORER.lobFilter !== lob.number) {
        return;
      }
      const items = FLOWS.filter(function (f) {
        return f.lobNumber === lob.number && matchesQuery(f, EXPLORER.query);
      });
      if (items.length === 0) {
        return;
      }
      list.appendChild(el("li", { class: "uc-group", style: { "--c": colour(lob.number) } }, [el("i"), lob.number + ". " + lob.short]));
      items.forEach(function (f) {
        list.appendChild(el("li", null, el("button", {
          type: "button", "aria-current": f.id === EXPLORER.id ? "true" : "false",
          onclick: function () {
            openFlow(f.id, -1, true);
          }
        }, [el("span", { text: f.uc }), el("span", { text: f.name })])));
      });
    });
  }

  function openFlow(id, stageIndex, pushHash) {
    EXPLORER.id = id;
    EXPLORER.stage = typeof stageIndex === "number" ? stageIndex : -1;
    stopFlowPlay();
    if (pushHash) {
      setHash(id);
    }
    showView("flow");
    renderPicker();
    renderFlow();
    window.scrollTo({ top: 0, behavior: REDUCED ? "auto" : "smooth" });
  }

  function list(items, cls) {
    return el("ul", { class: cls || "" }, items.map(function (t) {
      return el("li", { text: t });
    }));
  }

  const LANES = [
    ["Who acts", "actor and event", laneWho],
    ["Systems", "read or written", laneSystems],
    ["Data in", "arrives by now", laneData],
    ["Features", "known now, not yet", laneFeatures],
    ["Model", "target at this horizon", laneModel],
    ["Decision gate", "what the score changes", laneGate],
    ["Writes back", "into operations", laneWrites]
  ];

  function laneWho(stage) {
    return el("div", { class: "box grey" }, [el("b", { text: stage.actor }), el("div", { text: stage.event })]);
  }

  function laneSystems(stage) {
    return el("div", { class: "sys" }, stage.systems.map(function (s) {
      return el("span", { text: s });
    }));
  }

  function laneData(stage) {
    return el("div", { class: "box amber" }, list(stage.data_in));
  }

  function laneFeatures(stage) {
    const parts = [el("b", { class: "k k-green", text: "Known at this horizon" }), list(stage.features_known, "known")];
    if (stage.not_yet_known.length > 0) {
      parts.push(el("b", { class: "k k-red", text: "Not yet known, leakage if used" }));
      parts.push(list(stage.not_yet_known, "notyet"));
    }
    return el("div", { class: "box white" }, parts);
  }

  function laneModel(stage) {
    if (!stage.model) {
      return el("div", { class: "box none", text: "No model at this step: a rule, a review or a person decides." });
    }
    return el("div", { class: "box blue" }, [
      el("b", { class: "k", text: "Predicts" }),
      el("div", { class: "model-target", text: stage.model.target }),
      el("div", { class: "model-tech", text: stage.model.technique }),
      el("div", { class: "model-score", text: stage.model.score })
    ]);
  }

  function laneGate(stage) {
    return el("div", { class: "gate" }, [
      el("div", { class: "diamond", text: stage.gate.question }),
      el("div", { class: "branches" }, [el("div", { class: "yes", text: stage.gate.pass }), el("div", { class: "no", text: stage.gate.fail })])
    ]);
  }

  function laneWrites(stage) {
    return el("div", { class: "writes" }, stage.writes_back.map(function (w) {
      return el("div", { text: w });
    }));
  }

  function renderFlow() {
    const flow = FLOW_BY_ID.get(EXPLORER.id);
    const root = byId("flow");
    clear(root);
    const c = colour(flow.lobNumber);
    root.style.setProperty("--c", c);
    const pills = [flow.maturity, "Wave " + flow.wave, DATA.tiers[String(flow.risk_tier)],
      flow.anchor === "business" ? "Business clock" : "Flight timeline"];
    root.appendChild(el("div", { class: "flow-title" }, [
      el("div", null, [
        el("div", { class: "eyebrow", style: { color: c }, text: flow.lobNumber + ". " + flow.lobShort + " · " + flow.uc }),
        el("h2", { text: flow.name })
      ]),
      el("div", { class: "pill-row" }, pills.map(function (p) {
        return el("span", { class: "pill", text: p });
      }).concat(flow.workload ? [el("span", { class: "pill built", text: "Built in this repo" })] : []))
    ]));
    root.appendChild(el("p", { class: "summary", text: flow.summary }));
    root.appendChild(el("div", { class: "strip" }, [
      el("div", { class: "trig" }, [el("b", { text: "Trigger" }), flow.trigger]),
      el("div", { class: "own" }, [el("b", { text: "Decision owner" }), flow.decision_owner])
    ]));
    root.appendChild(buildPlayer(flow));
    root.appendChild(buildLanes(flow));
    root.appendChild(buildLadder(flow));
    root.appendChild(buildFootCards(flow));
    root.appendChild(el("h3", { class: "section-h", text: "Guard rails" }));
    root.appendChild(list(flow.guardrails, "guard"));
    if (flow.links_to.length > 0) {
      root.appendChild(el("h3", { class: "section-h", text: "Connected flows" }));
      root.appendChild(el("div", { class: "links-row" }, flow.links_to.map(function (id) {
        const other = FLOW_BY_ID.get(id);
        return el("button", {
          type: "button", style: { "--c": colour(other.lobNumber) },
          text: other.lobShort + " " + other.uc + ": " + other.name,
          onclick: function () {
            openFlow(id, -1, true);
          }
        });
      })));
    }
    root.appendChild(el("div", { class: "doc-links" }, [
      el("a", { href: flow.page, text: "This flow as a page with its swimlane picture" }),
      flow.doc_link ? el("a", { href: flow.doc_link, text: "The use case in the " + flow.lobShort + " guide" }) : null
    ]));
    applyStageFocus();
  }

  function buildPlayer(flow) {
    const play = el("button", { class: "play", type: "button", "aria-label": "Play the flow stage by stage", id: "flow-play" }, svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" }, [
      svg("path", { class: "icon-play", d: "M8 5v14l11-7z" }),
      svg("path", { class: "icon-pause", d: "M7 5h4v14H7zm6 0h4v14h-4z" })
    ]));
    play.addEventListener("click", function () {
      if (EXPLORER.timer) {
        stopFlowPlay();
      } else {
        startFlowPlay(flow);
      }
    });
    return el("div", { class: "player" }, [
      play,
      el("button", { class: "step", type: "button", text: "◀ Stage", onclick: function () {
        stopFlowPlay();
        EXPLORER.stage = EXPLORER.stage <= 0 ? flow.stages.length - 1 : EXPLORER.stage - 1;
        applyStageFocus();
      } }),
      el("button", { class: "step", type: "button", text: "Stage ▶", onclick: function () {
        stopFlowPlay();
        EXPLORER.stage = (EXPLORER.stage + 1) % flow.stages.length;
        applyStageFocus();
      } }),
      el("button", { class: "step", type: "button", text: "Show all", onclick: function () {
        stopFlowPlay();
        EXPLORER.stage = -1;
        applyStageFocus();
      } }),
      el("span", { class: "state", id: "flow-state", "aria-live": "polite" })
    ]);
  }

  function startFlowPlay(flow) {
    EXPLORER.stage = 0;
    applyStageFocus();
    byId("flow-play").classList.add("playing");
    EXPLORER.timer = window.setInterval(function () {
      if (EXPLORER.stage >= flow.stages.length - 1) {
        stopFlowPlay();
        return;
      }
      EXPLORER.stage += 1;
      applyStageFocus();
    }, 2600);
  }

  function stopFlowPlay() {
    if (EXPLORER.timer) {
      window.clearInterval(EXPLORER.timer);
      EXPLORER.timer = null;
    }
    const btn = byId("flow-play");
    if (btn) {
      btn.classList.remove("playing");
    }
  }

  function buildLanes(flow) {
    const n = flow.stages.length;
    const grid = el("div", { class: "lane-grid", id: "lane-grid", style: { "grid-template-columns": "150px repeat(" + n + ", minmax(170px, 1fr))" } });
    grid.appendChild(el("div", { class: "tl-corner", text: "Time horizon" }));
    flow.stages.forEach(function (stage, i) {
      grid.appendChild(el("div", {
        class: "tl-cell" + (i === 0 ? " first" : "") + (i === n - 1 ? " last" : ""), "data-col": i, role: "button", tabindex: 0,
        "aria-label": "Focus stage " + (i + 1) + ": " + stage.milestone,
        onclick: function () {
          stopFlowPlay();
          EXPLORER.stage = EXPLORER.stage === i ? -1 : i;
          applyStageFocus();
        },
        onkeydown: function (event) {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            event.currentTarget.click();
          }
        }
      }, [
        el("div", { class: "tl-name", text: String(i + 1).padStart(2, "0") + " · " + stage.milestone }),
        el("div", { class: "tl-dot" }),
        el("div", { class: "tl-h", text: stage.horizon })
      ]));
    });
    LANES.forEach(function (lane) {
      grid.appendChild(el("div", { class: "lane-label" }, [el("b", { text: lane[0] }), el("span", { text: lane[1] })]));
      flow.stages.forEach(function (stage, i) {
        grid.appendChild(el("div", { class: "lane-cell", "data-col": i }, lane[2](stage)));
      });
    });
    return el("div", { class: "lanes" }, grid);
  }

  function applyStageFocus() {
    const grid = byId("lane-grid");
    if (!grid) {
      return;
    }
    const flow = FLOW_BY_ID.get(EXPLORER.id);
    const s = EXPLORER.stage;
    grid.classList.toggle("focus", s >= 0);
    grid.querySelectorAll("[data-col]").forEach(function (cell) {
      cell.classList.toggle("cur", Number(cell.getAttribute("data-col")) === s);
    });
    const state = byId("flow-state");
    if (state) {
      state.textContent = s >= 0
        ? "Stage " + (s + 1) + " of " + flow.stages.length + ": " + flow.stages[s].milestone + ", " + flow.stages[s].horizon
        : "All " + flow.stages.length + " stages";
    }
    if (s >= 0) {
      const head = grid.querySelector('.tl-cell[data-col="' + s + '"]');
      if (head && head.scrollIntoView) {
        head.scrollIntoView({ block: "nearest", inline: "center", behavior: REDUCED ? "auto" : "smooth" });
      }
    }
  }

  function buildLadder(flow) {
    const rows = flow.stages.map(function (stage, i) {
      return el("tr", null, [
        el("td", null, [el("b", { text: (i + 1) + ". " + stage.milestone }), el("div", { class: "muted small", text: stage.horizon })]),
        el("td", { class: stage.model ? "tgt" : "muted", text: stage.model ? stage.model.target : "No model: rule, review or person" }),
        el("td", null, list(stage.features_known)),
        el("td", { class: "nyk" }, stage.not_yet_known.length ? list(stage.not_yet_known) : "·")
      ]);
    });
    return el("div", null, [
      el("h3", { class: "section-h", text: "Horizon ladder: one target per horizon" }),
      el("p", { class: "muted small", text: "Each horizon predicts something different with what is known at that moment. Training on a feature from the right-hand column is target leakage: great offline scores, useless in production." }),
      el("table", { class: "ladder" }, [
        el("thead", null, el("tr", null, ["Horizon", "Predicts", "Known at this horizon", "Not yet known"].map(function (h) {
          return el("th", { scope: "col", text: h });
        }))),
        el("tbody", null, rows)
      ])
    ]);
  }

  function buildFootCards(flow) {
    const wd = flow.wrong_decision;
    const costText = {
      false_positive: "False positive is costlier",
      false_negative: "False negative is costlier",
      balanced: "Both errors cost about the same"
    }[wd.costlier];
    return el("div", { class: "foot-cards" }, [
      el("div", { class: "fc kpi" }, [
        el("h3", { text: "KPIs that move" }),
        el("dl", null, flow.kpis.flatMap(function (k) {
          return [el("dt", { text: k.name }), el("dd", { text: k.example })];
        }))
      ]),
      el("div", { class: "fc cost" }, [
        el("h3", { text: "Cost of a wrong decision" }),
        el("div", { class: "scale", "aria-label": costText }, [
          el("div", { class: wd.costlier === "false_positive" || wd.costlier === "balanced" ? "heavy" : "", text: "False positive" }),
          el("div", { class: wd.costlier === "false_negative" || wd.costlier === "balanced" ? "heavy" : "", text: "False negative" })
        ]),
        el("dl", null, [
          el("dt", { text: "False positive" }), el("dd", { text: wd.false_positive }),
          el("dt", { text: "False negative" }), el("dd", { text: wd.false_negative }),
          el("dt", { text: "Threshold rule" }), el("dd", { text: wd.threshold_rule })
        ])
      ]),
      el("div", { class: "fc hitl" }, [
        el("h3", { text: "Human in the loop and fallback" }),
        el("dl", null, [
          el("dt", { text: "Human in the loop" }), el("dd", { text: flow.human_in_loop }),
          el("dt", { text: "Fallback" }), el("dd", { text: flow.fallback }),
          el("dt", { text: "Systems touched" }), el("dd", { text: flow.systems.join(", ") }),
          el("dt", { text: "Technique" }), el("dd", { text: flow.technique })
        ])
      ])
    ]);
  }

  // ------------------------------------------------------------------ view 3: horizon map

  const MAP = { hidden: new Set(), built: false };
  let tip = null;

  function showTip(event, flow, stage) {
    if (!tip) {
      tip = el("div", { class: "tip", role: "tooltip" });
      document.body.appendChild(tip);
    }
    clear(tip);
    appendAll(tip, [
      el("b", { text: flow.lobShort + " " + flow.uc + " · " + stage.milestone }),
      el("div", { text: stage.horizon }),
      el("div", { text: stage.model ? "Predicts: " + stage.model.target : "Rule, review or person" }),
      el("div", { text: "Gate: " + stage.gate.question })
    ]);
    tip.style.display = "block";
    const x = Math.min(event.clientX + 14, window.innerWidth - 340);
    tip.style.left = x + "px";
    tip.style.top = event.clientY + 14 + "px";
  }

  function hideTip() {
    if (tip) {
      tip.style.display = "none";
    }
  }

  function renderMap() {
    if (!MAP.built) {
      const legend = byId("map-legend");
      LOBS.forEach(function (lob) {
        legend.appendChild(el("button", {
          type: "button", "aria-pressed": "true", style: { "--c": colour(lob.number) },
          onclick: function (event) {
            if (MAP.hidden.has(lob.number)) {
              MAP.hidden.delete(lob.number);
            } else {
              MAP.hidden.add(lob.number);
            }
            event.currentTarget.setAttribute("aria-pressed", MAP.hidden.has(lob.number) ? "false" : "true");
            drawMap();
          }
        }, [el("i"), lob.short]));
      });
      MAP.built = true;
    }
    drawMap();
  }

  function drawMap() {
    const root = byId("map");
    clear(root);
    const grid = el("div", { class: "map-grid" });
    const axis = el("div", { class: "map-axis" });
    TICKS.forEach(function (t, i) {
      const major = t.t === -1440 || t.t === -45 || t.t === 0 || t.t === 420;
      axis.appendChild(el("span", { class: major ? "major" : "", style: { left: (i / (TICKS.length - 1)) * 100 + "%" }, text: t.label }));
    });
    grid.appendChild(axis);
    const body = el("div", { style: { position: "relative" } });
    const lines = el("div", { style: { position: "absolute", left: "300px", right: "0", top: "0", bottom: "0" } });
    TICKS.forEach(function (t, i) {
      const major = t.t === -1440 || t.t === -45 || t.t === 0;
      lines.appendChild(el("div", { class: "map-vline" + (major ? " major" : ""), style: { left: (i / (TICKS.length - 1)) * 100 + "%" } }));
    });
    lines.appendChild(el("div", { class: "map-now", title: "Time selected in Turnaround sync", style: { left: SYNC.pos * 100 + "%" } }));
    body.appendChild(lines);
    let lastLob = null;
    FLOWS.forEach(function (flow) {
      if (flow.anchor === "business" || MAP.hidden.has(flow.lobNumber)) {
        return;
      }
      const c = colour(flow.lobNumber);
      const track = el("div", { class: "map-track" });
      flow.stages.forEach(function (stage, i) {
        const a = minutesToPos(stage.window_min[0]);
        const b = minutesToPos(stage.window_min[1]);
        track.appendChild(el("button", {
          type: "button", class: "map-bar" + (stage.model ? "" : " rule"),
          style: { left: "calc(" + a * 100 + "% + 1px)", width: "max(6px, calc(" + (b - a) * 100 + "% - 2px))", "--c": c },
          "aria-label": flow.name + ", stage " + (i + 1) + ": " + stage.milestone + ", " + stage.horizon,
          onmousemove: function (event) {
            showTip(event, flow, stage);
          },
          onmouseleave: hideTip,
          onfocus: function (event) {
            const r = event.currentTarget.getBoundingClientRect();
            showTip({ clientX: r.left, clientY: r.bottom }, flow, stage);
          },
          onblur: hideTip,
          onclick: function () {
            hideTip();
            openFlow(flow.id, i, true);
          }
        }));
      });
      body.appendChild(el("div", { class: "map-row" + (lastLob !== null && lastLob !== flow.lobNumber ? " gap" : ""), style: { "--c": c } }, [
        el("div", { class: "map-label", title: flow.name }, [el("i"), flow.lobShort + " " + flow.uc + "  " + flow.name]),
        track
      ]));
      lastLob = flow.lobNumber;
    });
    grid.appendChild(body);
    root.appendChild(grid);
  }

  // ------------------------------------------------------------------ view 4: compare

  function buildCompare() {
    const a = byId("cmp-a");
    const b = byId("cmp-b");
    [a, b].forEach(function (select) {
      LOBS.forEach(function (lob) {
        const group = el("optgroup", { label: lob.number + ". " + lob.short });
        FLOWS.filter(function (f) {
          return f.lobNumber === lob.number;
        }).forEach(function (f) {
          group.appendChild(el("option", { value: f.id, text: f.uc + " " + f.name }));
        });
        select.appendChild(group);
      });
      select.addEventListener("change", renderCompare);
    });
    a.value = "05-uc3";
    b.value = "01-uc1";
    renderCompare();
  }

  function stageList(flow) {
    return el("ol", null, flow.stages.map(function (s) {
      return el("li", null, [
        el("b", { text: s.milestone + " (" + s.horizon + "): " }),
        el("span", { class: s.model ? "tgt" : "muted", text: s.model ? s.model.target : "rule, review or person" }),
        el("div", { class: "muted small", text: s.gate.question + " ✓ " + s.gate.pass + " ✗ " + s.gate.fail })
      ]);
    }));
  }

  function renderCompare() {
    const fa = FLOW_BY_ID.get(byId("cmp-a").value);
    const fb = FLOW_BY_ID.get(byId("cmp-b").value);
    const costText = { false_positive: "False positive", false_negative: "False negative", balanced: "Balanced" };
    const rows = [
      ["Trigger", function (f) { return f.trigger; }],
      ["Decision owner", function (f) { return f.decision_owner; }],
      ["Technique", function (f) { return f.technique; }],
      ["Stages and targets", stageList],
      ["Systems", function (f) { return f.systems.join(", "); }],
      ["Human in the loop", function (f) { return f.human_in_loop; }],
      ["Fallback", function (f) { return f.fallback; }],
      ["KPIs", function (f) { return f.kpis.map(function (k) { return k.name; }).join(", "); }],
      ["Costlier error", function (f) { return costText[f.wrong_decision.costlier] + ". " + f.wrong_decision.threshold_rule; }],
      ["Maturity and risk", function (f) { return f.maturity + ", Wave " + f.wave + ", " + DATA.tiers[String(f.risk_tier)]; }]
    ];
    const root = byId("compare");
    clear(root);
    const head = el("tr", null, [el("th", { scope: "col" })].concat([fa, fb].map(function (f) {
      return el("th", { scope: "col", style: { "--c": colour(f.lobNumber) } }, [el("span", { text: f.lobShort + " · " + f.uc }), f.name]);
    })));
    const body = rows.map(function (r) {
      return el("tr", null, [el("th", { scope: "row", text: r[0] })].concat([fa, fb].map(function (f) {
        return el("td", null, r[1](f));
      })));
    });
    root.appendChild(el("table", { class: "cmp" }, [el("thead", null, head), el("tbody", null, body)]));
  }

  // ------------------------------------------------------------------ start

  function start() {
    if (!DATA || !Array.isArray(DATA.lobs)) {
      document.body.appendChild(el("p", { class: "empty", text: "The flow data did not load. Keep app/flows-data.js next to app/app.js." }));
      return;
    }
    setupTabs();
    buildSync();
    buildPicker();
    buildCompare();
    renderSync();
    renderPicker();
    renderFlow();
    route();
  }

  start();
}());
