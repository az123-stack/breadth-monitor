/* ---------- v3 · Groups → Catalyst map (Dec 16, 2026; Adam: music-map.com for catalysts; "only what is heavily in play, less weight as
   time goes on, be very ruthless") ---------- breadth/catmap.py decides what is in play at the close; cmLive() applies the same 1-session
   rules to Google prices during the session, so a fresh shock joins the same day. Live can only ADD weight; fading happens at the close. */
const CM_DRV = { IBIT: "Bitcoin", USO: "Oil", UNG: "Natural gas", GLD: "Gold", CPER: "Copper", NVDA: "Nvidia", tnx: "The 10-year yield" };
const CM_TIE = { c: "Critical", m: "Major", p: "Partial", f: "Moved with it", i: "Moves the index" };
const CM_FR = [["now", "Now"], ["1", "Today"], ["3", "3 days"], ["5", "5 days"], ["10", "10 days"], ["20", "1 month"]];
// rows carry only what changes; names, ties and links of pool catalysts sit once in X.cats
const cmFull = (X, r) => typeof r === "string" ? { ...X.cats[r], w: 0, hist: [], cause: null, latest: null } : X.cats[r.id] ? { ...X.cats[r.id], ...r } : { ...r };
const cmSign = (v) => v > 0 ? 1 : v < 0 ? -1 : 0;
/* Pre-market (Dec 17, 2026; Adam: MRNA's trial news lifted biotech but the map was empty before the open: "it needs to update so I have it for
   the morning session"): before the session, the same 1-session rules run on Yahoo pre-market quotes (docs/premarket.json, refreshed every
   10 min 4:00-9:31 ET) through ROWS_OVERRIDE. Quotes with fewer than CM_PRE_BARS active minutes count as no quote (thin pre-market prints).
   Pre-market shocks are tentative: marked "Pre-market", never saved; once Google's live prices start they take over. */
const CM_PRE_BARS = 3;
const cmPre = () => !liveActive() && typeof PM !== "undefined" && !!PM && PM.date === etToday() && PM.date > ((DATA.themes || {}).date || "") && nyClock().mins < 0;
function cmPMRows() { const R = pmRows(); Object.keys(R).forEach(t => { if (!t.startsWith("^") && (R[t].bars || 0) < CM_PRE_BARS) delete R[t]; }); return R; }
function cmWithPM(fn) { const keep = ROWS_OVERRIDE; ROWS_OVERRIDE = cmPMRows(); try { return fn(); } finally { ROWS_OVERRIDE = keep; } }
function cmLive(X, pre = false) {
  const rows = X.rows.map(r => cmFull(X, r)), C = X.cfg, spy = pre || liveActive() ? liveRow("SPY") : null, day = pre ? PM.date : LIVE && LIVE.spyDate;
  if (!spy) return rows;
  const out = rows.slice(), fired = [];
  const test = (r) => {
    if (r.kind !== "group") return null;
    const sg = Object.fromEntries(r.links.map(l => [l[0], l[4]]));
    const ex = r.core.map(t => { const L = liveRow(t); return L ? (L.chg - spy.chg) * (sg[t] || 1) : null; }).filter(v => v != null);
    if (ex.length < 3 || ex.length < r.core.length * 0.6 || !r.sd) return null;
    const b = ex.reduce((a, v) => a + v, 0) / ex.length, z = b / r.sd, tg = ex.filter(v => cmSign(v) === cmSign(b)).length / ex.length;
    let s = Math.abs(z) >= C.z && Math.abs(b) >= C.g1 && tg >= C.together ? Math.min(Math.abs(z), C.cap) * tg * (r.coh ?? 1) : 0;
    const D = r.dsd && r.drv ? liveRow(r.drv) : null, dz = D ? D.chg / r.dsd : 0;
    if (D && Math.abs(dz) >= C.z && Math.abs(D.chg) >= 0.03 && Math.abs(z) >= 0.75 && cmSign(z) === cmSign(dz) && tg >= C.drv) s = Math.max(s, Math.min(Math.abs(dz), C.cap) * tg);
    return s >= C.keep ? { s, b, tg, d: D ? D.chg : null } : null;
  };
  [...rows, ...X.watch.map(r => cmFull(X, r))].forEach(r => { const h = test(r); if (!h) return;
    fired.push({ r, dir: cmSign(h.b) });
    const shock = { date: day, ago: 0, k: 1, mv: h.b, tg: h.tg, drv: h.d, live: true, pre };
    const old = out.find(x => x.id === r.id);
    if (old) { if (h.s > old.w) Object.assign(old, { w: h.s, shock, cause: null, latest: old.latest || old.cause }); else old.alsoLive = true; }
    else out.push({ ...r, w: h.s, shock, next: [], cause: null, extra: [], hist: [], since: day, driver: r.drv }); });
  const owned = (t, d) => fired.some(({ r, dir }) => r.drv === t || r.links.some(l => l[0] === t && l[2] !== "p" && dir * l[4] === d));
  const hits = Object.entries(X.big || {}).map(([t, [name, sd, peers]]) => { const L = liveRow(t); if (!L || !sd) return null;
    const e = L.chg - spy.chg, z = e / sd; if (Math.abs(z) < C.z || Math.abs(e) < C.s1 || owned(t, cmSign(e))) return null;
    const seen = peers.map(p => [...p, liveRow(p[0])]).filter(p => p[3]), got = seen.filter(p => cmSign(e) * (p[3].chg - spy.chg) >= Math.max(0.01, p[2] || 0));
    // pre-market: many look-alikes have no quote yet, so the count needed shrinks with the share quoted (never under 3)
    const need = pre ? Math.max(3, Math.ceil(C.follow_n * seen.length / peers.length)) : C.follow_n;
    if (got.length < need || got.length / seen.length < C.follow) return null;
    return { t, name, L, e, got, n: seen.length, s: Math.min(Math.abs(z), C.cap) * (0.5 + 0.5 * got.length / seen.length) }; }).filter(Boolean)
    .sort((a, b) => Math.abs(b.e) * (b.L.marketcap || 1) - Math.abs(a.e) * (a.L.marketcap || 1));
  const K = X.mkt, mem = [...new Set((((DATA.intraday || {}).members || {}).SPX || []).map(m => m[0]))], ms = mem.map(t => [t, liveRow(t)]).filter(m => m[1]);   // the whole market, live
  if (K && K.sd && ms.length >= mem.length * 0.6 && ms.length > 100) {
    const z = spy.chg / K.sd, d = cmSign(spy.chg), tg = ms.filter(m => cmSign(m[1].chg) === d).length / ms.length, s = Math.min(Math.abs(z), C.cap) * tg;
    if (Math.abs(z) >= K.z && Math.abs(spy.chg) >= K.min && tg >= K.share && s >= C.keep) {
      const tot = ms.reduce((a, m) => a + (m[1].marketcap || 0), 0), con = ms.filter(m => m[1].marketcap).map(([t, L]) => [t, L.marketcap / tot * L.chg * 100 * d, L.chg]).filter(c => c[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, K.n);
      const row = { id: "market", kind: "market", name: `Whole market ${d > 0 ? "rally" : "drop"}`, w: s, what: "Nearly everything is moving together, so this is bigger than any one group.", core: [], next: [], cause: null, latest: null, extra: [], hist: [], since: day,
        shock: { date: day, ago: 0, k: 1, mv: spy.chg, tg, drv: null, live: true, pre }, links: con.map(c => [c[0], Math.round(45 + 55 * c[1] / con[0][1]), "i", null, d, `${c[2] > 0 ? "up" : "down"} ${Math.abs(c[2] * 100).toFixed(1)}%, ${d > 0 ? "adding" : "costing"} the S&P about ${c[1].toFixed(2)}%`]) };
      const i = out.findIndex(x => x.id === "market"); if (i < 0) out.push(row); else if (cmSign(out[i].shock.mv) !== d || row.w > out[i].w) out[i] = row; } }
  const done = new Set();
  hits.forEach(h => { const dup = done.has(h.t); h.got.forEach(p => done.add(p[0])); if (dup || h.s < C.keep) return;
    const row = { id: "x-" + h.t, kind: "stock", t: h.t, driver: h.t, name: `${h.name} ${h.L.chg > 0 ? "jump" : "drop"}`, w: h.s, next: [], cause: null, extra: [], hist: [], since: day,
      what: `One heavyweight's own move. Shown because ${h.got.length} of its ${h.n} closest look-alikes are moving with it.`, core: h.got.map(p => p[0]),
      shock: { date: day, ago: 0, k: 1, mv: h.L.chg, tg: h.got.length / h.n, drv: null, live: true, pre },
      links: h.got.map(p => [p[0], Math.round(Math.min(p[1] / C.full, 1) * 100), "f", p[1], cmSign(h.L.chg), `${p[3].chg > 0 ? "up" : "down"} ${Math.abs(p[3].chg * 100).toFixed(1)}% with it today`]).sort((a, b) => b[1] - a[1]) };
    const i = out.findIndex(x => x.id === row.id); if (i < 0) out.push(row); else if (row.w > out[i].w) out[i] = row; });
  return out.sort((a, b) => b.w - a.w).slice(0, C.max);
}
// the driver is named only when it really moved and its stocks went with it; otherwise the story is the group's own move
const cmDrv = (r) => r.kind === "group" && r.shock.drv != null && CM_DRV[r.driver] && cmSign(r.shock.drv) === cmSign(r.shock.mv) && Math.abs(r.shock.drv) >= (r.driver === "tnx" ? 0.05 : 0.02);
const cmDir = (r) => cmSign(r.shock.pull != null ? r.shock.drv : r.shock.mv);
function cmShock(r) {
  const s = r.shock, p = (v) => Math.abs(v * 100).toFixed(1) + "%", when = s.win ? (s.k === 1 ? "that session" : `over the last ${s.k} sessions`) : s.live ? "today" : s.k === 5 ? `over the 5 sessions to ${shortDate(s.date)}` : `on ${shortDate(s.date)}`;
  if (r.kind === "market") return `The S&P 500 (SPY) ${s.mv > 0 ? "rose" : "fell"} ${p(s.mv)} ${when}, with ${Math.round(s.tg * 100)}% of its stocks going the same way`;
  if (s.pull != null) return `${CM_DRV[r.driver] || r.driver} ${s.drv > 0 ? "rose" : "fell"} ${p(s.drv)} ${when}, ${s.pull > 0 ? "adding" : "taking"} about ${Math.abs(s.pull).toFixed(1)}% ${s.pull > 0 ? "to" : "off"} the S&P by itself. As a group its stocks ${s.mv > 0 ? "beat" : "lagged"} SPY by ${p(s.mv)}`;
  if (r.kind === "stock") return `${esc(r.name.replace(/ (jump|drop|earnings|run|slide)$/, ""))} ${s.mv > 0 ? "rose" : "fell"} ${p(s.mv)} ${when}; ${r.core.length} of its closest look-alikes went with it`;
  const grp = `its stocks ${s.mv > 0 ? "beat" : "lagged"} SPY by ${p(s.mv)}, ${Math.round(s.tg * 100)}% of them the same way`;
  if (cmDrv(r)) return `${CM_DRV[r.driver]} ${s.drv > 0 ? "rose" : "fell"} ${r.driver === "tnx" ? Math.abs(s.drv).toFixed(2) + " points" : p(s.drv)} ${when}; ${r.links.some(l => l[4] < 0) ? `winners and losers split by ${p(s.mv)} vs SPY, ${Math.round(s.tg * 100)}% of them the expected way` : grp}`;
  return `${r.links.some(l => l[4] < 0) ? `Winners and losers split by ${p(s.mv)} vs SPY` : grp[0].toUpperCase() + grp.slice(1)} ${when}`;
}
const cmAge = (r) => r.shock.win ? (r.kind === "group" && !cmDrv(r) && r.shock.pull == null ? `${pct(r.shock.mv)} vs SPY` : `${r.driver === "tnx" ? (r.shock.drv > 0 ? "+" : "") + r.shock.drv.toFixed(2) + " points" : pct(r.shock.drv != null ? r.shock.drv : r.shock.mv)}`) : r.shock.live ? (r.shock.pre ? "Pre-market" : "Firing now") : r.shock.ago === 0 ? "Last session" : r.shock.ago === 1 ? "1 session ago" : `${r.shock.ago} sessions ago`;
/* Deterministic force layout: same inputs → same map. Nodes {id, w, h, cat, x, y}; links [a, b, strength 0-100]. */
function cmLayout(nodes, links, W, H, centre) {
  const ix = Object.fromEntries(nodes.map((n, i) => [n.id, i])), E = links.map(([a, b, s]) => [ix[a], ix[b], s]).filter(e => e[0] != null && e[1] != null);
  const rnd = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return ((h >>> 0) % 10007) / 10007; };
  const raw = nodes.filter(n => n.cat), kin = (a, b) => { const A = new Set(links.filter(l => l[0] === a.id).map(l => l[1])); return links.filter(l => l[0] === b.id && A.has(l[1])).length; };
  const cats = raw.slice(0, 1), left = raw.slice(1); while (left.length) { const last = cats[cats.length - 1]; let k = 0; left.forEach((n, i) => { if (kin(last, n) > kin(last, left[k])) k = i; }); cats.push(left.splice(k, 1)[0]); }   // neighbours that share stocks sit side by side
  const cx = W / 2, cy = H / 2;
  cats.forEach((n, i) => { const a = -Math.PI / 2 + i * 2 * Math.PI / Math.max(cats.length - (centre ? 1 : 0), 1), k = n.id === centre ? 0 : 0.34; n.x = cx + Math.cos(a) * W * k; n.y = cy + Math.sin(a) * H * k; });
  const home = {}; E.forEach(([a, b]) => { const s = nodes[a].cat ? b : a, c = nodes[a].cat ? a : b; (home[s] = home[s] || []).push(c); });
  nodes.forEach((n, i) => { if (n.cat) return; const hs = home[i] || []; const mx = hs.length ? hs.reduce((a, j) => a + nodes[j].x, 0) / hs.length : cx, my = hs.length ? hs.reduce((a, j) => a + nodes[j].y, 0) / hs.length : cy;
    const a = rnd(n.id) * 2 * Math.PI; n.x = mx + Math.cos(a) * 60; n.y = my + Math.sin(a) * 60; });
  if (centre && ix[centre] != null) { nodes[ix[centre]].x = cx; nodes[ix[centre]].y = cy; }
  const base = Math.sqrt(W * H / Math.max(nodes.length, 12)), N = nodes.length, ITER = 320;
  for (let it = 0; it < ITER; it++) {
    const t = 1 - it / ITER, dx = new Float64Array(N), dy = new Float64Array(N);
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      let x = nodes[i].x - nodes[j].x, y = (nodes[i].y - nodes[j].y) * 1.5, d2 = x * x + y * y + 1; const both = nodes[i].cat && nodes[j].cat;
      const f = base * base * (both ? 14 : nodes[i].cat || nodes[j].cat ? 1.1 : 0.7) / d2, q = Math.min(f, both ? 26 : 12); const d = Math.sqrt(d2);
      dx[i] += x / d * q; dy[i] += y / d * q; dx[j] -= x / d * q; dy[j] -= y / d * q; }
    E.forEach(([a, b, s]) => { const x = nodes[b].x - nodes[a].x, y = nodes[b].y - nodes[a].y, d = Math.sqrt(x * x + y * y) || 1, want = base * (0.9 + (100 - s) / 100 * 1.4);
      const f = (d - want) * 0.06; dx[a] += x / d * f; dy[a] += y / d * f; dx[b] -= x / d * f; dy[b] -= y / d * f; });
    nodes.forEach((n, i) => { if (n.id === centre) { n.x = cx; n.y = cy; return; }
      dx[i] += (cx - n.x) * 0.006; dy[i] += (cy - n.y) * 0.009; const m = Math.hypot(dx[i], dy[i]) || 1, cap = 4 + 22 * t; n.x += dx[i] / m * Math.min(m, cap); n.y += dy[i] / m * Math.min(m, cap); });
    if (it > ITER * 0.4) cmApart(nodes, centre, 0.5);
    nodes.forEach(n => { n.x = Math.max(n.w / 2 + 4, Math.min(W - n.w / 2 - 4, n.x)); n.y = Math.max(n.h / 2 + 4, Math.min(H - n.h / 2 - 4, n.y)); });
  }
  for (let k = 0; k < 120; k++) { const moved = cmApart(nodes, centre, 1);
    nodes.forEach(n => { n.x = Math.max(n.w / 2 + 4, Math.min(W - n.w / 2 - 4, n.x)); n.y = Math.max(n.h / 2 + 4, Math.min(H - n.h / 2 - 4, n.y)); }); if (!moved) break; }
  return nodes;
}
function cmApart(nodes, centre, k) {   // labels never overlap
  let moved = false;
  for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) { const a = nodes[i], b = nodes[j];
    const ox = (a.w + b.w) / 2 + 5 - Math.abs(a.x - b.x), oy = (a.h + b.h) / 2 + 5 - Math.abs(a.y - b.y); if (ox <= 0.01 || oy <= 0.01) continue; moved = true;
    const fa = a.id === centre ? 0 : b.id === centre ? 1 : a.cat && !b.cat ? 0.15 : b.cat && !a.cat ? 0.85 : 0.5;
    if (ox < oy) { const s = a.x < b.x ? -1 : 1; a.x += s * ox * fa * k; b.x -= s * ox * (1 - fa) * k; } else { const s = a.y < b.y ? -1 : 1; a.y += s * oy * fa * k; b.y -= s * oy * (1 - fa) * k; } }
  return moved;
}
const cmWrap = (s, n) => { const out = [""]; s.split(" ").forEach(w => { const l = out[out.length - 1]; if (l && (l + " " + w).length > n) out.push(w); else out[out.length - 1] = l ? l + " " + w : w; }); return out; };
let CM_PAINT = null;
function renderCatMap(app) {
  const X = (DATA.themes || {}).catmap;
  if (!X || !X.rows) { app.append($('<div class="card empty">The catalyst map appears after the next data run.</div>')); return; }
  UI.cm = UI.cm || { sel: null, fr: lsGet("cmFrame", "now") }; if (!CM_FR.some(f => f[0] === UI.cm.fr)) UI.cm.fr = "now";
  const U = UI.cm; let lb = liveBar(); app.append(lb);
  const head = $('<section class="card cmhead"></section>'), body = $('<section class="cmbody"><div class="card cmmap"></div><div class="card cmside"></div></section>'), foot = $('<div class="cmfoot"></div>');
  app.append(head); app.append(body); app.append(foot);
  const box = body.querySelector(".cmmap"), side = body.querySelector(".cmside");
  let rows = [], S = {}, lastKey = "", PMR = null;
  const cmWithRows = (R, fn) => { const keep = ROWS_OVERRIDE; ROWS_OVERRIDE = R; try { return fn(); } finally { ROWS_OVERRIDE = keep; } };
  if (typeof PM !== "undefined" && !PM && !PM_ERR && !PM_BUSY && nyClock().mins < 0 && nyClock().mins > -330) fetchPM();   // 4:00 ET on
  const winK = () => U.fr === "now" || U.fr === "1" ? 0 : +U.fr;   // 3+ sessions: colours and numbers show the whole window, at the close
  const col = (m) => winK() ? m.win : m.chg, lim = () => winK() ? 0.03 * Math.sqrt(winK()) : 0.03;
  const colName = () => winK() ? `${winK()} sessions` : liveActive() ? "Today" : "Last";
  const meta = (t) => { const s = S[t], o = X.other[t], L = liveActive() ? liveRow(t) : PMR ? cmWithRows(PMR, () => liveRow(t)) : null; return { name: s ? s.name : o ? o.name : "", rs: s ? s.rsr : null, d5: s ? s.d5 : o ? o.d5 : null, win: winK() ? (X.rets[t] || [])[X.ks.indexOf(winK())] ?? null : null, chg: L ? L.chg : s ? s.today : o ? o.today : null, sub: s ? s.sub : "" }; };
  const conn = (t) => rows.flatMap(r => { const l = r.links.find(l => l[0] === t) || (r.t === t ? [t, 100, "f", null, 1, "the stock itself"] : null), e = (r.extra || []).find(e => e[0] === t);
    return l ? [{ r, l }] : e ? [{ r, l: [t, Math.round(Math.min(Math.abs(e[1]) / X.cfg.full, 1) * 50), "x", e[1], cmSign(e[1]), "trades like it; no business link on file"] }] : []; }).sort((a, b) => b.l[1] - a.l[1]);
  const multi = () => { const n = {}; rows.forEach(r => r.kind !== "market" && r.links.forEach(l => { if (l[1] >= 45) (n[l[0]] = n[l[0]] || []).push(l[1]); })); return Object.entries(n).filter(([, v]) => v.length > 1).sort((a, b) => b[1].length - a[1].length || b[1].reduce((x, y) => x + y) - a[1].reduce((x, y) => x + y)).map(x => x[0]); };
  const draw = () => {
    const W = Math.max(box.clientWidth - 2, 300), phone = W < 560, H = phone ? 600 : Math.max(560, Math.min(760, window.innerHeight - 170));
    const selR = rows.find(r => r.id === U.sel), selT = !selR && U.sel && U.sel.startsWith("$") ? U.sel.slice(1) : null;
    let cats = rows, per = phone ? (rows.length > 9 ? 2 : 4) : rows.length <= 9 ? 11 : rows.length <= 16 ? 7 : 4, pick = new Set(), links = [];
    if (selR) { selR.links.slice(0, phone ? 18 : 34).forEach(l => pick.add(l[0])); (selR.extra || []).forEach(e => pick.add(e[0])); cats = rows.filter(r => r === selR || r.links.some(l => pick.has(l[0]) && l[1] >= 45)); }
    else if (selT) { const cs = conn(selT).map(c => c.r); cats = cs; pick.add(selT); cs.forEach(r => r.links.slice(0, phone ? 5 : 9).forEach(l => pick.add(l[0]))); }
    else { rows.forEach(r => r.links.filter(l => l[1] >= 45).slice(0, per).forEach(l => pick.add(l[0]))); multi().slice(0, phone ? 5 : 16).forEach(t => pick.add(t)); }
    rows.forEach(r => { if (r.t && cats.includes(r) && !selT) pick.delete(r.t); });
    cats.forEach(r => { r.links.forEach(l => { if (pick.has(l[0]) && (l[1] >= 45 || r === selR || l[0] === selT)) links.push([r.id, l[0], l[1], l[4], l[2]]); });
      (r.extra || []).forEach(e => { if (pick.has(e[0]) && (r === selR || e[0] === selT)) links.push([r.id, e[0], Math.round(Math.min(Math.abs(e[1]) / X.cfg.full, 1) * 50), cmSign(e[1]), "x"]); }); });
    const mx = Math.max(...rows.map(r => r.w), 1), nodes = [];
    cats.forEach(r => { const fs = (phone ? 11 : 12.5) + (phone ? 3 : 6) * Math.min(r.w / mx, 1), ln = cmWrap(r.name, phone ? 13 : 17); nodes.push({ id: r.id, cat: r, fs, ln, w: Math.max(...ln.map(s => s.length)) * fs * 0.58 + 30, h: ln.length * fs * 1.18 + 12 }); });
    [...pick].forEach(t => { const m = meta(t), n = links.filter(l => l[1] === t).length, fs = (phone ? 10.5 : 12) + (n > 1 ? 1 : 0) + (t === selT ? 4 : 0); nodes.push({ id: t, fs, m, n, w: t.length * fs * 0.66 + 14, h: fs + 9 }); });
    cmLayout(nodes, links, W, H, selR ? selR.id : selT);
    const P = Object.fromEntries(nodes.map(n => [n.id, n]));
    const tintOf = (c) => c == null ? "n" : c >= lim() ? "u2" : c > 0 ? "u1" : c <= -lim() ? "d2" : c < 0 ? "d1" : "n";
    box.innerHTML = `<svg class="cmsvg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of catalysts in play and the stocks tied to each">
      <g class="cml">${links.map(([a, b, s, sg, tie]) => `<line data-a="${esc(a)}" data-b="${esc(b)}" class="${tie === "x" ? "x" : ""}${sg < 0 && P[a].cat.kind === "group" ? " opp" : ""}" x1="${P[a].x.toFixed(1)}" y1="${P[a].y.toFixed(1)}" x2="${P[b].x.toFixed(1)}" y2="${P[b].y.toFixed(1)}" stroke-width="${(0.7 + s / 100 * 2).toFixed(1)}"/>`).join("")}</g>
      ${nodes.map(n => n.cat ? `<g class="cmc${n.cat.shock.live ? " live" : ""}" data-id="${esc(n.id)}" tabindex="0" role="button" aria-label="${esc(n.cat.name)}" transform="translate(${n.x.toFixed(1)},${n.y.toFixed(1)})"><rect x="${-n.w / 2}" y="${-n.h / 2}" width="${n.w}" height="${n.h}" rx="${Math.min(n.h / 2, 14)}"/><text font-size="${n.fs.toFixed(1)}">${n.ln.map((s, i) => `<tspan x="0" y="${((i - (n.ln.length - 1) / 2) * n.fs * 1.18 + n.fs * 0.35).toFixed(1)}">${i === 0 ? (cmDir(n.cat) > 0 ? "▲ " : "▼ ") : ""}${esc(s)}</tspan>`).join("")}</text></g>`
        : `<g class="cms ${tintOf(col(n.m))}${n.n > 1 ? " multi" : ""}${n.id === selT ? " sel" : ""}" data-id="$${esc(n.id)}" tabindex="0" role="button" aria-label="${esc(n.id)}" transform="translate(${n.x.toFixed(1)},${n.y.toFixed(1)})"><title>${esc(n.id)} · ${esc(n.m.name)} · ${pct(col(n.m))} · RS ${n.m.rs ?? "–"}</title><rect x="${-n.w / 2}" y="${-n.h / 2}" width="${n.w}" height="${n.h}" rx="5"/><text font-size="${n.fs}" y="${(n.fs * 0.35).toFixed(1)}">${esc(n.id)}</text></g>`).join("")}</svg>
      <div class="cmkey meta"><span><i class="k1"></i>moves with it</span><span><i class="k2"></i>loses when it gains</span>${selR || selT ? '<span><i class="k3"></i>trades like it, no known business link</span>' : ""}<span><b class="km">MU</b> tied to 2+</span>${rows.some(r => r.kind === "market") ? "<span>Whole market lines = the stocks that moved the index most</span>" : ""}<span>Thicker line = stronger link · colour = ${winK() ? `last ${winK()} sessions` : liveActive() ? "today, live" : PMR ? "pre-market" : "last session"}</span></div>`;
    const svg = box.querySelector("svg"), hot = (id) => { const k = id && id.replace(/^\$/, ""), near = new Set([k]); svg.classList.toggle("hot", !!id); svg.querySelectorAll("line").forEach(l => { const on = l.dataset.a === k || l.dataset.b === k; l.classList.toggle("on", on); if (on) { near.add(l.dataset.a); near.add(l.dataset.b); } });
      svg.querySelectorAll("g[data-id]").forEach(g => g.classList.toggle("on", near.has(g.dataset.id.replace(/^\$/, "")))); };
    svg.addEventListener("pointerover", (e) => { if (e.pointerType === "touch") return; const g = e.target.closest("g[data-id]"); hot(g ? g.dataset.id : null); });
    svg.addEventListener("pointerleave", () => hot(null));
    svg.addEventListener("focusin", (e) => { const g = e.target.closest("g[data-id]"); if (g) hot(g.dataset.id); });
    const go = (e) => { const g = e.target.closest("g[data-id]"); if (g) pickIt(g.dataset.id === U.sel ? null : g.dataset.id); };
    svg.addEventListener("click", go); svg.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(e); } });
  };
  const spark = (h) => { if (!h || h.filter(v => v > 0.05).length < 2) return ""; const m = Math.max(...h, X.cfg.keep), w = 64, n = h.length - 1; return `<svg class="cmsp" width="${w}" height="18" viewBox="0 0 ${w} 18" aria-hidden="true"><line x1="0" x2="${w}" y1="${17 - X.cfg.keep / m * 15}" y2="${17 - X.cfg.keep / m * 15}"/><polyline points="${h.map((v, i) => `${(i / n * w).toFixed(1)},${(17 - v / m * 15).toFixed(1)}`).join(" ")}"/></svg>`; };
  const news = (c, lab) => c && c.txt ? `<p class="cmnews"><b>${lab}${c.date ? `, ${c.date.length > 7 ? shortDate(c.date) : c.date}` : ""}:</b> ${esc(c.txt)} <span class="meta">${c.url && /^https?:/.test(c.url) ? `<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.src || "source")} ↗</a>` : esc(c.src || "")}</span></p>` : "";
  const panel = () => {
    const r = rows.find(r => r.id === U.sel), t = !r && U.sel && U.sel.startsWith("$") ? U.sel.slice(1) : null, back = '<button class="xopen cmback">← Whole map</button>';
    if (r) { const same = r.shock.live || r.shock.win ? [] : rows.filter(x => x !== r && x.shock.date === r.shock.date);
      side.innerHTML = `${back}<h2>${esc(r.name)}</h2><p>${esc(r.what)}</p><p><b>Why it's on:</b> ${cmShock(r)}.</p>
        ${news(r.cause, "Headline around then") || `<p class="cmnews meta">No matching headline on file for this move. The price move is measured; the reason isn't confirmed.</p>`}${news(r.latest, "Latest")}
        ${(r.next || []).length ? `<p><b>Next:</b> ${r.next.map(n => `${shortDate(n.date)} ${esc(n.name)}`).join(" · ")}</p>` : ""}
        ${(r.hard || []).length ? `<p><b>${r.shock.mv > 0 ? "Rose" : "Fell"} hardest:</b> ${r.hard.map(h => `${esc(h[0])} ${pct(h[1])}`).join(" · ")}</p>` : ""}
        ${r.kind === "market" && r.cause ? '<p class="meta">The cause in the name is the likeliest one in that evening\'s write-up, not a proven fact.</p>' : ""}
        <p class="meta">${r.shock.win ? `Strength ${r.w.toFixed(1)} over this window (no fading).` : `Weight ${r.w.toFixed(1)}, off the map under ${X.cfg.keep}. ${cmAge(r)}.`}${same.length ? ` Fired the same day: ${same.map(x => `<a href="#" class="cmgo" data-id="${esc(x.id)}">${esc(x.name)}</a>`).join(", ")}.` : ""}</p>`;
    } else if (t) { const m = meta(t), cs = conn(t);
      side.innerHTML = `${back}<h2>${esc(t)} <span class="meta">${esc(m.name)}</span></h2><p class="meta">${m.sub ? esc(m.sub) + " · " : ""}RS ${m.rs ?? "–"} · ${pct(m.chg)} ${liveActive() ? "today" : "last session"} · ${pct(m.d5)} 5D</p>
        ${cs.length ? `<ul class="cmcs">${cs.map(({ r, l }) => `<li><a href="#" class="cmgo" data-id="${esc(r.id)}"><b>${esc(r.name)}</b></a> <span class="meta">link ${l[1]}</span><br>${esc(l[5])}${l[4] < 0 && r.kind === "group" ? " <b>(loses when it gains)</b>" : ""}</li>`).join("")}</ul>` : "<p>Not tied to anything in play right now.</p>"}
        <a href="#" class="xopen tkl" data-t="${esc(t)}">Open ${esc(t)} details</a>`;
    } else side.innerHTML = `<h2>${U.fr === "now" ? 'In play <span class="meta">heaviest first</span>' : `What moved stocks <span class="meta">${U.fr === "1" ? (liveActive() ? "today, live" : shortDate(X.date)) : `last ${U.fr} sessions`}</span>`}</h2>${rows.length ? `<div class="cmlist">${rows.map(r => `<button class="cmrow" data-id="${esc(r.id)}"><span class="cmn"><b>${cmDir(r) > 0 ? "▲" : "▼"} ${esc(r.name)}</b><small class="${r.shock.live ? "cmlv" : "meta"}">${cmAge(r)}</small></span><span class="cmw">${spark(r.hist)}<b>${r.w.toFixed(1)}</b></span></button>`).join("")}</div>` : '<p class="meta">Nothing big enough in this time frame. That is a real answer, not an error.</p>'}
      ${X.gone.length && U.fr === "now" ? `<h3>Just dropped off</h3><p class="meta cmgone">${X.gone.map(g => `${esc(g.name)} <small>${shortDate(g.date)}</small>`).join(" · ")}</p>` : ""}`;
  };
  const tables = () => {
    const r = rows.find(r => r.id === U.sel); foot.innerHTML = "";
    if (r) { const all = [...r.links, ...(r.extra || []).map(e => [e[0], Math.round(Math.min(Math.abs(e[1]) / X.cfg.full, 1) * 50), "x", e[1], cmSign(e[1]), "trades like it; no business link on file"])];
      const c = $(`<section class="card ortable cmtab"><div class="head"><h2>${esc(r.name)} · ${all.length} stocks <span class="meta">strongest link first</span></h2><button class="xopen">⬇ TradingView list</button></div><div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th title="Half business tie, half how closely it trades with the catalyst">Link</th><th class="l">Why it's tied</th><th class="l">Tie</th><th title="Correlation with the catalyst over ${X.window} sessions, market taken out. Minus = it has been trading the other way than its business suggests">Trades with it</th><th>RS</th><th>${colName()}</th><th>5D</th><th class="l">Also tied to</th></tr></thead><tbody>
        ${all.map(l => { const m = meta(l[0]), also = conn(l[0]).filter(x => x.r !== r && x.l[1] >= 45); return `<tr><td class="l"><a href="#" class="tkl" data-t="${esc(l[0])}"><b>${esc(l[0])}</b></a><small class="meta" style="display:block">${esc(m.name)}</small></td><td class="num"><b>${l[1]}</b></td><td class="l cmwhy">${esc(l[5])}${l[4] < 0 && r.kind === "group" && l[2] !== "x" ? ' <span class="tg ptail">loses when it gains</span>' : ""}</td><td class="l">${CM_TIE[l[2]] || "None known"}</td><td class="num">${l[3] == null ? (l[2] === "i" ? "–" : "too new") : l[3].toFixed(2)}</td><td class="num">${m.rs ?? "–"}</td><td class="num ${tint(col(m), lim() * 1.3)}">${pct(col(m))}</td><td class="num ${tint(m.d5, 0.1)}">${pct(m.d5)}</td><td class="l">${also.map(x => `<a href="#" class="cmgo" data-id="${esc(x.r.id)}">${esc(x.r.name)}</a>`).join(", ") || '<span class="meta">–</span>'}</td></tr>`; }).join("")}</tbody></table></div></section>`);
      c.querySelector("button").addEventListener("click", () => tsDownload("catalyst-" + r.id.replace(/[^a-z0-9-]/gi, ""), [{ name: r.name, ticks: all.map(l => l[0]) }])); foot.append(c); return; }
    const ms = multi(); if (!ms.length || U.sel) return;
    foot.append($(`<section class="card ortable cmtab"><div class="head"><h2>Pulled by more than one <span class="meta">${ms.length} stocks tied to 2+ catalysts in play</span></h2></div><div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th>Catalysts</th><th>RS</th><th>${colName()}</th><th>5D</th><th class="l">Tied to</th></tr></thead><tbody>${ms.slice(0, 60).map(t => { const m = meta(t), cs = conn(t).filter(c => c.l[1] >= 45);
      return `<tr><td class="l"><a href="#" class="tkl" data-t="${esc(t)}"><b>${esc(t)}</b></a><small class="meta" style="display:block">${esc(m.name)}</small></td><td class="num">${cs.length}</td><td class="num">${m.rs ?? "–"}</td><td class="num ${tint(col(m), lim() * 1.3)}">${pct(col(m))}</td><td class="num ${tint(m.d5, 0.1)}">${pct(m.d5)}</td><td class="l">${cs.map(c => `<a href="#" class="cmgo" data-id="${esc(c.r.id)}">${esc(c.r.name)}</a> <small class="meta">${esc(c.l[5])}</small>`).join("<br>")}</td></tr>`; }).join("")}</tbody></table></div></section>`));
  };
  const pickIt = (id) => { U.sel = id; draw(); panel(); tables(); };
  const paint = () => {
    const nlb = liveBar(); lb.replaceWith(nlb); lb = nlb;
    S = Object.fromEntries((getT().stocks || []).map(s => [s.t, s]));
    const pre = cmPre(); PMR = pre ? cmPMRows() : null;
    const run = (Y) => pre ? cmWithRows(PMR, () => cmLive(Y, true)) : cmLive(Y);
    rows = U.fr === "now" ? run(X) : U.fr === "1" && (liveActive() || pre) ? run({ ...X, rows: [], watch: Object.keys(X.cats) }) : (X.frames[U.fr] || []).map(r => cmFull(X, r));
    if (U.sel && !U.sel.startsWith("$") && !rows.some(r => r.id === U.sel)) U.sel = null;
    const fires = rows.filter(r => r.shock.live);
    head.querySelector(".cmsum").innerHTML = `<b>${rows.length}</b> ${U.fr === "now" ? "" : rows.length === 1 ? "catalyst " : "catalysts "}${U.fr === "now" ? `in play ${liveActive() ? "right now" : pre ? `pre-market (${(PM.asof || "").slice(11, 16)} ET quotes)` : "at the " + shortDate(X.date) + " close"}` : U.fr === "1" ? `moved stocks ${liveActive() ? "today so far" : pre ? "pre-market so far" : "on " + shortDate(X.date)}` : `moved stocks over the last ${U.fr} sessions, to the ${shortDate(X.date)} close`}${fires.length ? ` · <span class="cmlv">${fires.length} ${pre ? "firing pre-market (tentative until the open)" : "firing today"}</span>` : ""}`;
    const key = U.fr + U.sel + rows.map(r => r.id + r.w.toFixed(1)).join(); if (key !== lastKey || !box.querySelector("svg")) { lastKey = key; draw(); }
    else box.querySelectorAll(".cms").forEach(g => { const c = col(meta(g.dataset.id.slice(1))); g.classList.remove("u1", "u2", "d1", "d2", "n"); g.classList.add(c == null ? "n" : c >= lim() ? "u2" : c > 0 ? "u1" : c <= -lim() ? "d2" : c < 0 ? "d1" : "n"); });
    panel(); tables();
  };
  const C = X.cfg;
  head.innerHTML = `<div class="cmh"><div><h2>Catalyst map</h2><div class="cmsum"></div></div><div class="filters"><input type="search" list="cmtk" placeholder="Find a stock" aria-label="Find a stock"><datalist id="cmtk">${[...new Set(Object.values(X.cats).flatMap(r => r.links.map(l => l[0])))].sort().map(t => `<option value="${esc(t)}">`).join("")}</datalist><button class="xopen cmtv">⬇ TradingView lists</button></div></div>
    <div class="filters cmfr"></div>
    <details class="cmrules"><summary>How something gets on, and off</summary><div class="meta"><b>On:</b> a real shock its stocks reacted to: a ${C.z}+ normal-day move vs SPY with ${Math.round(C.together * 100)}%+ of them going the same way (one session, or a bigger slide over five), a ${C.z}+ normal-day move in the driver itself (bitcoin, oil, gas, gold, copper, the 10-year yield, Nvidia) that its stocks followed, one heavyweight stock dragging its look-alikes, or the whole market: SPY ${X.mkt.z}+ normal days with ${Math.round(X.mkt.share * 100)}%+ of the S&P 500 the same way.
      <b>Off:</b> the weight halves every ${C.half} sessions while the move is still going and every ${C.quiet} once it goes quiet; under ${C.keep} it's gone. A new shock resets it. Up to ${C.max} can show; the rest of the ${X.pool}-theme watch pool stays hidden. During the session live prices can add a shock; fading is counted at the close.
      <b>Time frames:</b> Now is the fading list. Today to 1 month (3, 5, 10, 20 sessions) don't fade: they show what hit inside that window and stuck, so a pop that was given back drops out.
      <b>Link</b> = half how much the business depends on it (our judgement), half how closely the stock has traded with it over ${X.window} sessions with the market taken out. This shows what is moving stocks; it isn't a tested buy signal.</div></details>`;
  head.querySelector(".cmfr").append(chips("Time frame", CM_FR, U, "fr", () => { lsSet("cmFrame", U.fr); U.sel = U.sel && U.sel.startsWith("$") ? U.sel : null; paint(); }));
  const find = head.querySelector("input"), look = () => { const t = find.value.trim().toUpperCase(); if (!t) return; if (S[t] || X.other[t] || conn(t).length) { find.value = ""; pickIt("$" + t); } };
  find.addEventListener("change", look);
  head.querySelector(".cmtv").addEventListener("click", () => tsDownload("catalyst-map", rows.map(r => ({ name: r.name, ticks: [...(r.t ? [r.t] : []), ...r.links.filter(l => l[1] >= 45).slice(0, 25).map(l => l[0])] }))));
  const nav = (e) => { const b = e.target.closest(".cmrow, .cmgo"); if (b) { e.preventDefault(); pickIt(b.dataset.id); if (b.closest(".cmfoot") || window.matchMedia("(max-width: 900px)").matches) box.scrollIntoView({ behavior: "smooth", block: "start" }); } else if (e.target.closest(".cmback")) pickIt(null); };
  side.addEventListener("click", nav); foot.addEventListener("click", nav);
  if (box.clientWidth) paint(); else requestAnimationFrame(paint);
  let w0 = 0; new ResizeObserver(() => { const w = box.clientWidth; if (w && w0 && Math.abs(w - w0) > 24) draw(); w0 = w || w0; }).observe(box);
  CM_PAINT = () => { if (!document.body.contains(box)) return false; paint(); return true; };
}
