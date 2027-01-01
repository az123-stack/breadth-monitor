/* ---------- v3 · small tabs built from v1 cards (Oct 31, 2026) ----------
   Stocks → Setups (Adam: "setups as a sub tab, and we might need a sub tab under that; I want the lined-up buys setups"):
   a third row of tabs (V3_SETUPS) under Setups; only Lined-up buys for now — add [key, label, render] entries as setups move over.
   Groups → Rotation (Adam: "the where-is-the-money-going card, nothing else from that old tab for now"). */
// Nov 10, 2026 (Adam: "put the episodic pivots setup in our setups tab and add a feature where you can download those (along with the
// lined-up buys) and any other setups we end up putting in there"): each entry = [key, label, render, ticks]; ticks() returns TradingView
// sections [{name, ticks}] for the "⬇ All setups" button, so any setup added here joins the download automatically.
function lineupTicks() {
  const LC = (DATA.themes || {}).lifecycle; if (!LC || !(LC.live || []).length) return [];
  const rows = (LC.live || []).map(lineupState).filter(r => r.st);
  return [{ name: "Lined-up buys - triggered", ticks: rows.filter(r => r.st === "over").map(r => r.t) },
    { name: "Lined-up buys - in the EMAs", ticks: rows.filter(r => r.st === "zone").map(r => r.t) },
    { name: "Lined-up buys - approaching", ticks: rows.filter(r => r.st === "near").map(r => r.t) }];
}
function epRows() {
  const L = (DATA.themes || {}).lists || {}, M = stockMap(), U = UI.ep || {};
  return (L.eps || []).map(r => ({ ...r, rsr: (M[r.t] && M[r.t].rsr) ?? r.rsr, sub: r.sub || (M[r.t] || {}).sub }))
    .filter(r => U.mine !== "mine" || !!(r.theme || r.sub)).filter(r => U.when !== "1" || r.days === 0)
    .filter(r => U.hold !== "held" || (r.since ?? -1) >= 0);
}
function epTicks() {
  const R = epRows();
  return [{ name: "Episodic pivots - last session", ticks: R.filter(r => r.days === 0).map(r => r.t) },
    { name: "Episodic pivots - last 5 sessions", ticks: R.filter(r => r.days > 0).map(r => r.t) }];
}
function epV3Card() {
  const T = DATA.themes || {}, L = T.lists || {};
  UI.ep = UI.ep || { mine: lsGet("epMine", "all"), when: lsGet("epWhen", "5"), hold: lsGet("epHold", "all") };
  const U = UI.ep, live = !!LIVE_T, save = () => { lsSet("epMine", U.mine); lsSet("epWhen", U.when); lsSet("epHold", U.hold); rerenderPanel(); };
  const rows = epRows();
  const ec = [{ k: "t", h: "Ticker", l: true, asc: true }, { k: "days", h: "When", asc: true }, { k: "gap", h: "Gap" }, { k: "vx", h: "Volume<small>× 50d avg</small>" },
    { k: "since", h: "Since EP<small>close to close</small>" }, ...(live ? [{ k: null, h: "Now<small>live</small>" }] : []), { k: "rsr", h: "RS Rating" },
    { k: "dvol", h: "$ vol<small>50d, $M</small>" }, { k: "price", h: "Price" }];
  const sec = $(`<section class="card tcard"><div class="head"><h2>Episodic pivots <span class="meta">· ${rows.length} of ${(L.counts || {}).eps ?? (L.eps || []).length} big gaps on huge volume, last 5 sessions · ${longDate(T.date)} close</span></h2>
    <button class="xopen epdl">⬇ TradingView</button></div><div class="filters" style="padding:0 16px 8px"></div></section>`);
  const f = sec.querySelector(".filters");
  f.append(chips("Universe", [["all", "Whole market"], ["mine", "Only my themes"]], U, "mine", save));
  f.append(chips("When", [["5", "Last 5 sessions"], ["1", "Last session"]], U, "when", save));
  f.append(chips("Holding", [["all", "Any"], ["held", "Still above the EP close"]], U, "hold", save));
  sec.append(listTable(rows, ec, r => `${nameCell(r)}<td class="num">${r.days === 0 ? "Last session" : r.days + "d ago"}<small class="meta"> ${r.date.slice(5)}</small></td>${retCell(r.gap, "d5")}<td class="num">${r.vx == null ? "–" : r.vx.toFixed(1) + "×"}</td>${retCell(r.since, "d5")}${live ? nowCell(r) : ""}
    <td class="num ${rsTint(r.rsr)}">${r.rsr ?? "–"}</td><td class="num">${r.dvol == null ? "–" : r.dvol.toFixed(0)}</td><td class="num">${r.price?.toFixed(2) ?? "–"}</td>`, SETUP_SORT.e));
  sec.append($(`<div class="note">Stockbee / Kristjan-style episodic pivot: gap up 8–60% on 3× average volume that held +5% at the close; $5+ and $20M+ average dollar volume.
    <b>A watch list, not a buy list:</b> without checking the catalyst, these faded on average in every breadth regime in our backtest (buy the close, 5 sessions).
    The ones worth trading have a real surprise (earnings beat with raised guidance, a new contract, FDA approval): read the news, then buy the opening-range high or the first tight pullback, stop the low of the EP day.</div>`));
  sec.querySelector(".epdl").addEventListener("click", () => tsDownload("episodic-pivots", epTicks()));
  return sec;
}
// Nov 15, 2026 (Adam: "anything in v1 that's not in v3 we should bring over before I trim v1?" → Setups, Rotation cards, Stair steps +
// record volume, Biotech). The v1 renderers are reused as they are; each tab adds a ticks() so "⬇ All setups" carries it.
const tk = (rows) => [...new Set((rows || []).map(r => typeof r === "string" ? r : r && r.t).filter(Boolean))];
function bestTicks() {
  const T = DATA.themes || {}, X = T.polished || {}, L = T.launch || {};
  return [{ name: "Launch picks", ticks: tk(L.picks) },
    { name: "Best setups - leading-group EMA pullbacks", ticks: tk(X.nuzzle) },
    { name: "Best setups - high tight flags", ticks: tk(X.flags) }];
}
function launchTicks() {
  const R = ((DATA.themes || {}).launch || {}).rows || [], AB = R.filter(r => r.grade !== "C");
  return [{ name: "Launch list - curl (before the break), A/B", ticks: tk(AB.filter(r => r.stage === "curl")) },
    { name: "Launch list - early (just broke out), A/B", ticks: tk(AB.filter(r => r.stage === "early")) }];
}
function tradeTicks() {
  const T = DATA.themes || {}, S = ((T.trade_setups || {}).setups) || [];
  return [{ name: "Dip buys - reclaimed the 9/21", ticks: tk(((T.dips || {}).rows || []).filter(r => r.reclaim9 || r.reclaim21)) },
    ...S.map(x => ({ name: x.name, ticks: tk(x.top) })),
    { name: "Strength on Weakness - prime", ticks: tk(((T.sow || {}).rows || []).filter(r => r.prime)) }];
}
function momentumTicks() {
  const L = (DATA.themes || {}).lists || {};
  return [{ name: "Leaders - strongest", ticks: tk((L.strongest || []).slice(0, 25)) }, { name: "Momentum bursts", ticks: tk(L.bursts) }, { name: "Anticipation coils", ticks: tk(L.anticipation) }];
}
function hveTicks() { return [{ name: "Record volume", ticks: tk(((DATA.themes || {}).hve || {}).rows) }]; }
/* ---------- Post-thrust board (Nov 23, 2026; Adam: "track the cross between best sub-theme, where money is going and stocks lined up
   best over the next few sessions") — breadth/thrustboard.py → DATA.themes.thrustboard. Info only; ranking untested (card
   R-2026-11-23-thrust-board). Live: a stock flips to "Triggered" over its buy-stop and "Stopped" under its stop on Google prices. ---------- */
function tbLive(x) {
  const L = liveActive() ? liveRow(x.t) : null;
  const p = L && L.price > 0 ? L.price : x.price;
  const st = L && x.trigger && p > x.trigger ? (x.stop && p < x.stop ? "stopped" : "over") : L && x.stop && p < x.stop ? "stopped" : x.st;
  return { ...x, p, chg: L ? L.chg : null, live: !!L, st };
}
function tbRows() {
  const X = (DATA.themes || {}).thrustboard; if (!X) return [];
  return X.groups.flatMap(g => g.stocks.map(s => ({ ...tbLive(s), g: g.g, rank: g.rank })));
}
function thrustTicks() {
  const R = tbRows();
  return [{ name: "Post-thrust - triggered", ticks: R.filter(r => r.st === "over").map(r => r.t) },
    { name: "Post-thrust - set up (EMA dip or tight)", ticks: R.filter(r => r.st === "zone" || r.st === "tight").map(r => r.t) },
    { name: "Post-thrust - extended, wait", ticks: R.filter(r => r.st === "extended").map(r => r.t) }];
}
function renderThrustBoard(app) {
  const X = (DATA.themes || {}).thrustboard;
  if (!X) { app.append($('<div class="card empty">The post-thrust board appears after the next data run.</div>')); return; }
  app.append(liveBar());
  const pc = (v) => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
  const FT = { holding: ["Holding", "act"], wobbling: ["Wobbling", "watch"], fading: ["Fading", "watch"] };
  const ft = X.ft ? FT[X.ft.verdict] : null;
  const head = X.thrust
    ? `<div class="rbanner ${ft ? ft[1] : "act"}"><b>Day ${X.day} of ${X.window} after the ${esc(X.label || "breadth thrust")} on ${shortDate(X.thrust_date)}</b>${ft ? ` · follow-through: <b>${ft[0]}</b> (SPY ${X.ft.spy_ok ? "above" : "below"} the thrust-day close, RSP ${X.ft.rsp_ok ? "above" : "below"}, net 4% movers ${X.ft.net4 >= 0 ? "+" : ""}${X.ft.net4}/day)` : ""}. Since the ${shortDate(X.anchor)} close: SPY ${pc(X.spy_since)}, RSP ${pc(X.rsp_since)}.</div>`
    : `<div class="rbanner watch"><b>No major breadth thrust in the last ${X.window} sessions.</b> Groups are ranked from the ${shortDate(X.anchor)} close instead; this board is built for the sessions after a thrust, so treat it as a watch list until one fires.</div>`;
  const C = X.conf, d10 = (a) => a.length ? a.map(shortDate).join(", ") : "none";
  const conf = C ? `<div class="rbanner ${C.ftd && C.two_up ? "act" : "watch"}" style="margin-top:6px"><b>Upside confirmation</b> (Minervini: "it pays to wait for upside confirmation") ·
    Follow-through day: ${C.ftd ? `<b>yes, ${shortDate(C.ftd)}</b>` : `not yet: rally day ${C.rally_day} from the ${shortDate(C.low)} low ($${C.low_px}); a +1% SPY day on higher volume counts from day 4${C.rally_day < 4 ? " (earliest " + (C.ftd_from ? shortDate(C.ftd_from) : "in " + (4 - C.rally_day) + " sessions") + ")" : ""}, and only while that low holds`} ·
    10:1 up-volume days: ${d10(C.ten_up)} · 10:1 down: ${d10(C.ten_dn)} · ${C.two_up ? "<b>two 10:1 up days in a row of signals ✓</b>" : "two 10:1 up days with no 10:1 down day between: not yet"}</div>` : "";
  const LT = X.lights || [], nG = LT.filter(l => l.ok).length;
  const lights = LT.length ? `<div class="rbanner ${nG >= LT.length - 1 ? "act" : "watch"}" style="margin-top:6px"><b>Confluence: ${nG} of ${LT.length} green</b> <span class="meta">· the thesis stays the plan; these help size it (more green = bigger)</span>
    <div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px">${LT.map(l => `<span class="tg ${l.ok ? "sow-breakout" : l.ok === false ? "sow-extended" : "sow-riding"}" title="${esc(l.detail)} (${esc(l.src)})">${l.ok ? "🟢" : "🔴"} ${esc(l.label)}</span>`).join("")}</div>
    <div class="meta" style="margin-top:4px;font-size:12px">${LT.map(l => `<b>${esc(l.label)}:</b> ${esc(l.detail)}`).join(" · ")}</div></div>` : "";
  const TL = { over: ["🟢 Triggered", "sow-breakout"], stopped: ["Stopped", "sow-extended"], zone: ["In the 9/21 EMAs", "sow-nuzzle"], tight: ["Tight range", "sow-nuzzle"], extended: ["Extended · wait", "sow-pop"], watch: ["Not set up", "sow-riding"] };
  const nTrig = tbRows().filter(r => r.st === "over").length, nSet = tbRows().filter(r => r.st === "zone" || r.st === "tight").length;
  const card = $(`<section class="card regcard"><div class="head" style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
      <h2><span class="pbv unproven">Unproven</span> Post-thrust board <span class="meta">· best groups × money flow × buyable leaders · ${tbRows().some(r => r.live) ? "live" : "as of the " + shortDate(X.date) + " close"}</span></h2>
      <div class="tsbtns"><button class="tbdl">⬇ TradingView</button></div></div>${head}${lights}${conf}
    <p class="meta" style="margin:6px 0 10px">${nTrig} triggered · ${nSet} set up · top ${X.groups.length} of ${X.n_groups} sub-themes. Group score = 40% lead vs SPY since the thrust + 20% thrust-day move + 20% money flow + 20% Theme Strength. Stocks: RS 80+, $10+, $20M+/day, above the 21 EMA; 9/21 EMA dips and tight ranges first. Rules of thumb, not a backtested ranking yet.</p></section>`);
  card.querySelector(".tbdl").addEventListener("click", () => tsDownload("post-thrust", thrustTicks()));
  for (const g of X.groups) {
    const rows = g.stocks.map(tbLive);
    const live = rows.filter(r => r.chg != null).map(r => r.chg).sort((a, b) => a - b);
    const today = live.length ? live[Math.floor(live.length / 2)] : null;
    const tr = (r) => { const L = TL[r.st] || TL.watch;
      return `<tr${r.st === "over" ? ' style="background:color-mix(in srgb, var(--good) 10%, transparent)"' : ""}>
        <td class="l"><b>${r.t}</b></td><td class="l"><span class="tg ${L[1]}">${L[0]}</span></td>
        <td class="num">$${(+r.p).toFixed(2)}${r.chg != null ? `<small class="meta" style="display:block">${pc(r.chg)}</small>` : ""}</td>
        <td class="num">${r.trigger ? `<b>$${r.trigger.toFixed(2)}</b>` : r.level ? `<small class="meta">watch $${r.level.toFixed(2)}</small>` : "–"}</td>
        <td class="num">${r.stop ? `$${r.stop.toFixed(2)}<small class="meta" style="display:block">${pc(r.stop / r.trigger - 1)}</small>` : "–"}</td>
        <td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td><td class="num">${pc(r.since)}</td><td class="num">${r.adr != null ? r.adr.toFixed(1) + "%" : "–"}</td>
        <td class="l"><small class="meta">${esc(r.plan || "")}</small></td></tr>`; };
    const sec = $(`<section class="card" style="margin-top:10px"><div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:baseline">
        <h3 style="margin:0">#${g.rank} ${esc(g.g)} <span class="meta">· score ${g.score}${g.sector ? " · " + esc(g.sector) : ""}</span></h3>
        <div class="meta">lead ${pc(g.lead)} vs SPY · thrust day ${pc(g.tday)} · ${Math.round((g.up || 0) * 100)}% up · money ${esc(g.tier || "–")} · Strength ${g.strength ?? "–"}${g.stage ? " · " + esc(g.stage) : ""}${g.buy ? " · <b>BUY</b>" : ""}${today != null ? ` · today ${pc(today)}` : ""}</div></div>
      ${rows.length ? `<div class="scroll"><table class="grid" style="margin-top:6px"><thead><tr><th class="l">Stock</th><th class="l">State</th><th>Price</th><th>Buy over</th><th>Stop<small>max 1 ADR</small></th><th>RS</th><th>Since thrust</th><th>ADR</th><th class="l">Plan</th></tr></thead><tbody>${rows.map(tr).join("")}</tbody></table></div>${g.more ? `<p class="meta">+${g.more} more qualifying names</p>` : ""}`
        : `<p class="meta" style="margin-top:6px">No RS 80+ liquid stock above its 21 EMA in this group yet: the group is leading on breadth, not on a single name.</p>`}</section>`);
    card.append(sec);
  }
  app.append(card);
}
/* ---------- Fresh RS → 21 EMA (Nov 24, 2026; Adam: "when the RS fires one or a couple times and pulls back to the EMAs, buy the touch or
   the undercut and rally") — breadth/rsfire.py → DATA.themes.rsfire. Leading groups only. Card R-2026-11-24-rs-fire-pullback. ---------- */
function rfLive(x) {
  const L = liveActive() ? liveRow(x.t) : null, p = L && L.price > 0 ? L.price : x.price;
  let st = x.st;
  if (L && x.st === "zone" && x.ema21 && p <= x.ema21) st = "touching";
  if (L && x.st === "undercut" && x.trigger && p > x.trigger) st = "triggered";
  if (L && x.stop && p < x.stop && x.st !== "zone") st = "stopped";
  return { ...x, p, chg: L ? L.chg : null, st };
}
/* ---------- Equal highs (Dec 29, 2026; Adam: "tickers within a close range of a formation of equal all time highs ... show this list in
   the setups tab ... with a filter for growth vs non growth") — breadth/eqhigh.py → DATA.themes.eqhigh.rows. Live price when the session
   is on: "Broke out" = above the ceiling (the all-time high). Growth = not in eqhigh.NON_GROWTH (utilities, insurers, banks, REITs,
   staples, rails, waste, midstream …). Info only. ---------- */
function eqRows() {
  const X = (DATA.themes || {}).eqhigh; if (!X) return null;
  return X.rows.map(r => { const L = liveActive() ? liveRow(r.t) : null, p = L && L.price ? L.price : r.c;
    return { ...r, p, live: !!(L && L.price), offL: p / r.ath - 1 }; });
}
function eqTicks() {
  const R = eqRows() || [];
  return [{ name: "Equal highs - growth", ticks: R.filter(r => r.growth).map(r => r.t) }, { name: "Equal highs - non-growth", ticks: R.filter(r => !r.growth).map(r => r.t) }];
}
// Leaders · spike pullbacks and undercuts (Jan 1, 2027; Adam's SentinelOne chart: "we should have alerted this undercut to me").
// breadth/absleaders.py → DATA.themes.absleaders. Live: on a name that was on watch at the last close, today's low under the last
// session's low = undercut; price back over that low = rally (entry at the reclaim, stop today's low). Alerts: scheduled task.
function lbLive(r) {
  const L = typeof liveRow === "function" && liveActive() ? liveRow(r.t) : null;
  if (!L || !(L.price > 0)) return { ...r, live: false, p: r.c, st: r.watch ? "watch" : "" };
  const p = L.price, lo = L.low != null && L.low > 0 ? Math.min(L.low, p) : (L.open ? Math.min(L.open, p) : p);
  let st = r.watch ? "watch" : "";
  if (r.watch && r.level && lo < r.level) st = p > r.level * 1.001 ? "rally" : "undercut";
  const hi = L.high != null && L.high > 0 ? Math.max(L.high, p) : null;
  const pos = hi != null && hi > lo ? (p - lo) / (hi - lo) : null;   // where price sits in today's range (0 = low, 1 = high)
  return { ...r, live: true, p, dlo: lo, dhi: hi, pos, st };
}
function leaderRows() { return (((DATA.themes || {}).absleaders || {}).rows || []).map(lbLive); }
function leaderTicks() {
  const R = leaderRows();
  return [{ name: "Leaders - undercut rallied", ticks: R.filter(r => r.st === "rally").map(r => r.t) },
    { name: "Leaders - undercutting", ticks: R.filter(r => r.st === "undercut").map(r => r.t) },
    { name: "Leaders - watch (spike pullback)", ticks: R.filter(r => r.st === "watch").map(r => r.t) },
    { name: "Absolute leaders", ticks: R.filter(r => r.tier === "abs").map(r => r.t) },
    { name: "Leaders", ticks: R.filter(r => r.tier !== "abs").map(r => r.t) }];
}
function renderLeaders(app) {
  const X = (DATA.themes || {}).absleaders;
  if (!X || !X.rows) { app.append($('<div class="card empty">Leaders appear after the next data run.</div>')); return; }
  app.append(liveBar());
  UI.lb = UI.lb || { f: lsGet("lbF", "alerts") };
  const U = UI.lb, C = X.cfg || {}, S = X.stats || {}, R0 = leaderRows();
  const nA = R0.filter(r => r.st).length, nAbs = R0.filter(r => r.tier === "abs").length;
  const R = R0.filter(r => U.f === "all" || (U.f === "abs" ? r.tier === "abs" : r.st));
  const money = (x) => x == null ? "–" : "$" + (+x).toFixed(2);
  const TL = { rally: ["🟢 Undercut rallied: entry at the reclaim", "sow-breakout"], undercut: ["🟠 Undercutting: wait for the reclaim", "sow-pop"], watch: ["👀 Watch: pulled back from a spike", "sow-nuzzle"] };
  const rule = (r) => r.pos == null ? "" : r.pos >= 0.5 ? ` · <b style="color:var(--success)">top half of today's range (${Math.round(r.pos * 100)}%)</b>` : ` · <b style="color:var(--danger)">bottom half (${Math.round(r.pos * 100)}%): if it closes there, sell at the close</b>`;
  const stopOf = (r) => Math.min(r.dlo, r.level * (1 - 0.3 * (r.adr || 0)));   // backtest stop: today's low, but never closer than 0.3 ADR under the entry
  const plan = (r) => r.st === "rally" ? `buy ~${money(r.level)} · stop ${money(stopOf(r))} (${((1 - stopOf(r) / r.level) * 100).toFixed(1)}%: today's low or 0.3 ADR under entry, whichever is lower)${rule(r)}<br><span class="meta">Rule: a rally day that closes in the bottom half of its range → sell at the close. Why: in the backtest those weak closes averaged +0.25R if held but +0.46R if sold at the close; top-half closes averaged +1.29R held.</span>`
    : r.st === "undercut" ? `reclaim ${money(r.level)} = entry · stop = today's low ${money(r.dlo)} (or ${money(r.level * (1 - 0.3 * (r.adr || 0)))} if that is lower)`
    : r.st === "watch" ? `undercut line ${money(r.level)} (last low)` : (r.today === "rallied" ? "rallied at the close" : "");
  const seg = (key, opts) => `<span class="seg" style="display:inline-flex;gap:4px">${opts.map(([v, l]) => `<button class="xopen" data-${key}="${v}" aria-pressed="${U[key] === v}" style="${U[key] === v ? "background:var(--text-primary);color:var(--surface-0)" : ""}">${l}</button>`).join("")}</span>`;
  const ra = S.rally || {}, bo = S.breakout || {};
  const card = $(`<section class="card regcard"><h2 style="margin:0 0 6px">Leaders · spike pullbacks and undercuts <span class="meta">· ${R0.length} leaders (${nAbs} absolute) as of ${shortDate(X.date)}</span></h2>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:6px 0 10px">${seg("f", [["alerts", `Watch & alerts ${nA}`], ["abs", `Absolute ${nAbs}`], ["all", "All leaders"]])}
      <button class="xopen lbdl" style="margin-left:auto">⬇ Leaders</button></div>
    ${R.length ? `<div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">Group</th><th>RS</th><th>Leader days</th><th>Price</th><th>Off high</th><th class="l">Spike</th><th>Pullback</th><th>8 EMA</th><th class="l">State</th><th class="l">Plan</th></tr></thead><tbody>${
      R.map(r => { const tl = TL[r.st]; return `<tr><td class="l"><a class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a>${r.tier === "abs" ? ' <small title="Absolute leader">★</small>' : ""}</td><td class="l">${esc(r.sub || "–")}</td>
        <td class="num ${typeof rsTint === "function" ? rsTint(r.rs) : ""}">${r.rs}</td><td class="num">${Math.round((r.p85 || 0) * 100)}%</td>
        <td class="num">${money(r.p)}${r.live ? ' <small class="meta">live</small>' : ""}</td><td class="num">${((r.off || 0) * 100).toFixed(1)}%</td>
        <td class="l">${r.spike_date ? `<small>+${Math.round(r.spike_ret * 100)}% ${shortDate(r.spike_date)}</small>` : "–"}</td><td class="num">${r.pull != null ? (r.pull * 100).toFixed(1) + "%" : "–"}</td>
        <td class="num">${money(r.e8)}</td><td class="l">${tl ? `<span class="tg ${tl[1]}">${tl[0]}</span>` : r.today === "rallied" ? '<span class="tg sow-riding">Rallied at the close</span>' : '<small class="meta">leader</small>'}</td>
        <td class="l"><small>${plan(r)}</small></td></tr>`; }).join("")}</tbody></table></div>`
      : '<div class="empty" style="padding:10px 0">No leader is pulling back from a spike right now. Switch to “All leaders” to see the list.</div>'}
    <p class="meta" style="margin:8px 0 0"><b>Leader</b> = RS ${C.rs}+ now and RS 85+ on ${Math.round(C.p85 * 100)}%+ of the last 60 sessions (“Leader days”), within ${Math.round(C.off * 100)}% of the 52-week high, above the 50 EMA, $10+, $20M+/day. ★ <b>Absolute</b> = RS ${C.abs_rs}+, ${Math.round(C.abs_p85 * 100)}%+ of sessions, within ${Math.round(C.abs_off * 100)}% of the high, rising 50 EMA.
    <b>Watch</b> = a spike day (up ${Math.round(C.spike * 100)}%+ or ${C.spike_adr} ADRs on ${C.spike_vol}× volume) in the last ${C.spike_win} sessions, then a pullback of ${C.pull_adr}+ ADR to within ${C.near8_adr} ADR of the 8 EMA. <b>Undercut</b> = today's low under the last session's low; <b>rally</b> = back above it: buy the reclaim; stop = today's low or 0.3 ADR under the entry, whichever is lower (the low is often only ~1% away); sell on a close under the 10 EMA or after 20 sessions. <b>Close rule</b>: if the rally day closes in the bottom half of its range, sell at the close (with it: +1.05R, 72% win; without: +1.02R, 53% win).
    Backtest (2 years): undercut & rally ${ra.avg_r >= 0 ? "+" : ""}${ra.avg_r}R a trade, ${Math.round(ra.win * 100)}% win, n ${ra.n} over ${ra.dates} dates (t ${ra.t}); buying the breakout over the prior high on the same names ${bo.avg_r}R. Phone alerts: scheduled task “Market Monitor · leader undercut alerts”, hourly 10:05–4:05 ET.</p></section>`);
  card.querySelectorAll("button[data-f]").forEach(b => b.addEventListener("click", () => { U.f = b.dataset.f; lsSet("lbF", U.f); rerenderPanel(); }));
  card.querySelector(".lbdl").addEventListener("click", () => tsDownload("leaders", leaderTicks()));
  app.append(card);
}
function renderEqHigh(app) {
  const X = (DATA.themes || {}).eqhigh, R0 = eqRows();
  if (!X || !R0) { app.append($('<div class="card empty">Equal highs appear after the next data run.</div>')); return; }
  UI.eq = UI.eq || { f: lsGet("eqF", "growth"), rs: lsGet("eqRs", "80") };
  const U = UI.eq, C = X.cfg || {};
  const R = R0.filter(r => (U.f === "all" || (U.f === "growth") === r.growth) && (r.rs || 0) >= +U.rs);
  const nG = R0.filter(r => r.growth).length, nN = R0.length - nG;
  const st = (r) => r.offL > 0 ? '<span class="tg sow-breakout">🟢 Broke out</span>' : r.offL >= -0.02 ? '<span class="tg sow-pop">At the ceiling</span>' : '<span class="tg sow-riding">Basing below</span>';
  const mth = (m) => { const [y, mo] = m.split("-"); return new Date(+y, +mo - 1, 1).toLocaleString("en-US", { month: "short" }) + " " + y; };
  const seg = (key, opts) => `<span class="seg" style="display:inline-flex;gap:4px">${opts.map(([v, l]) => `<button class="xopen" data-${key}="${v}" aria-pressed="${U[key] === v}" style="${U[key] === v ? "background:var(--text-primary);color:var(--surface-0)" : ""}">${l}</button>`).join("")}</span>`;
  const card = $(`<section class="card regcard"><h2 style="margin:0 0 6px">Equal highs <span class="meta">· within ${Math.round((C.max_off || .08) * 100)}% of an all-time high tested ${C.min_tests || 2}+ times · ${R0.length} stocks</span></h2>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:6px 0 10px">${seg("f", [["growth", `Growth ${nG}`], ["non", `Non-growth ${nN}`], ["all", "All"]])}
      ${seg("rs", [["80", "RS 80+"], ["0", "Any RS"]])}<button class="xopen eqdl" style="margin-left:auto">⬇ Equal highs</button></div>
    ${R.length ? `<div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">Group</th><th>RS</th><th>Price</th><th>Ceiling (ATH)</th><th>Off ceiling</th><th class="l">Tests</th><th>vs 21 EMA</th><th class="l">State</th></tr></thead><tbody>${
      R.map(r => `<tr><td class="l"><a class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a></td><td class="l">${esc(r.sub || "–")}</td><td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td>
        <td class="num">$${(+r.p).toFixed(2)}${r.live ? ' <small class="meta">live</small>' : ""}</td><td class="num">$${(+r.ath).toFixed(2)} <small class="meta">${mth(r.ath_m)}</small></td>
        <td class="num">${(r.offL * 100).toFixed(1)}%</td><td class="l"><small>${r.n}×: ${r.tests.map(mth).join(", ")}</small></td>
        <td class="num">${r.e21 != null ? (r.e21 >= 0 ? "+" : "") + (r.e21 * 100).toFixed(1) + "%" : "–"}</td><td class="l">${st(r)}</td></tr>`).join("")}</tbody></table></div>`
      : '<div class="empty" style="padding:10px 0">No stocks match these filters.</div>'}
    <p class="meta" style="margin:8px 0 0">A ceiling = months whose high came within ${Math.round((C.band || .05) * 100)}% of the all-time high, at least ${C.gap_m || 3} months apart (Yahoo history + our bars, so old peaks like 2021 count). The setup is a close above the ceiling on volume; a short flag just under it is the cleaner entry. Our backtest: all-time-high breakouts averaged +0.27R in strong markets, +0.09R post-thrust. Non-growth = utilities, insurers, banks, REITs, staples, rails, waste, midstream and similar steady groups.</p></section>`);
  card.querySelectorAll("button[data-f]").forEach(b => b.addEventListener("click", () => { U.f = b.dataset.f; lsSet("eqF", U.f); rerenderPanel(); }));
  card.querySelectorAll("button[data-rs]").forEach(b => b.addEventListener("click", () => { U.rs = b.dataset.rs; lsSet("eqRs", U.rs); rerenderPanel(); }));
  card.querySelector(".eqdl").addEventListener("click", () => tsDownload("equal-highs", [{ name: "Equal highs - " + (U.f === "all" ? "all" : U.f === "growth" ? "growth" : "non-growth"), ticks: R.map(r => r.t) }]));
  app.append(card);
}
function rsfireTicks() {
  const R = (((DATA.themes || {}).rsfire || {}).rows || []).map(rfLive);
  return [{ name: "Fresh RS - undercut/reclaim", ticks: R.filter(r => ["reclaimed", "undercut", "triggered"].includes(r.st)).map(r => r.t) },
    { name: "Fresh RS - 21 EMA zone", ticks: R.filter(r => r.st === "zone" || r.st === "touching").map(r => r.t) }];
}
function renderRsFire(app) {
  const X = (DATA.themes || {}).rsfire;
  if (!X) { app.append($('<div class="card empty">Fresh RS → 21 EMA appears after the next data run.</div>')); return; }
  app.append(liveBar());
  const S = X.stats, ST = { thrust: "post-thrust", strong: "strong breadth", mixed: "mixed breadth", weak: "weak breadth" };
  const sel = (DATA.themes || {}).selector, eff = sel ? sel.state : X.state;
  const fit = { strong: "Focus", mixed: "Focus", thrust: "Selective", weak: "Avoid" }[eff] || "Selective";
  const row = (k) => ["thrust", "strong", "mixed", "weak"].map(s => { const v = S[k][s]; return `<td class="num"${s === eff ? ' style="outline:2px solid var(--warning);outline-offset:-2px"' : ""}>${v[0] >= 0 ? "+" : ""}${v[0].toFixed(2)}R<small class="meta" style="display:block">${Math.round(v[1] * 100)}% · n ${v[2]}</small></td>`; }).join("");
  const TL = { reclaimed: ["🟢 Reclaimed: buy the open", "sow-breakout"], triggered: ["🟢 Reclaim triggered", "sow-breakout"], undercut: ["Undercut: wait for reclaim", "sow-pop"],
    touching: ["🔵 At the 21 EMA now", "sow-nuzzle"], zone: ["Pulling toward the 21 EMA", "sow-nuzzle"], touched: ["Touched today", "sow-riding"], stopped: ["Stopped", "sow-extended"] };
  const R = (X.rows || []).map(rfLive);
  const pc = (v) => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
  const card = $(`<section class="card regcard"><div class="head" style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
      <h2><span class="pbv ${fit === "Focus" ? "act" : fit === "Avoid" ? "avoid" : "watch"}">${fit} in ${ST[eff] || "this market"}</span> Fresh RS → 21 EMA <span class="meta">· leading groups · ${R.length} names · data ${shortDate(X.date)}</span></h2>
      <div class="tsbtns"><button class="rfdl">⬇ TradingView</button></div></div>
    <p class="meta" style="margin:6px 0">A stock in a top-30% group whose RS line (vs SPY) made a new 1- or 3-month high <b>1–3 times</b> in the last 20 sessions, then makes its <b>first pullback to the 21 EMA</b>. Two entries: buy the <b>touch</b> of the 21 EMA (stop 1 ADR under), or wait for an <b>undercut</b> of 0.3+ ADR and buy the <b>reclaim</b> (close back over the 21 EMA and the prior high; stop under the undercut low). Exit after 5 sessions or trail the 10 EMA. Outside leading groups it doesn't work; after 4+ RS highs the undercut fails.</p>
    <div class="scroll"><table class="grid"><thead><tr><th class="l">5-session result by market</th><th>Post-thrust</th><th>Strong</th><th>Mixed</th><th>Weak</th></tr></thead>
      <tbody><tr><td class="l">Touch 21 EMA <small class="meta">(proven, t 3.3)</small></td>${row("touch")}</tr><tr><td class="l">Undercut + reclaim <small class="meta">(promising, small samples)</small></td>${row("undercut")}</tr></tbody></table></div>
    ${eff === "weak" ? '<div class="rbanner watch" style="margin-top:8px"><b>Weak breadth today:</b> the touch version lost money in weak markets (−0.15R). Watch the list; trade it when breadth improves to mixed or strong.</div>' : ""}</section>`);
  card.querySelector(".rfdl").addEventListener("click", () => tsDownload("fresh-rs-21ema", rsfireTicks()));
  card.append($(R.length ? `<section class="card" style="margin-top:10px"><div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">Group</th><th class="l">State</th><th>Price</th><th>21 EMA</th><th>Buy</th><th>Stop</th><th>RS</th><th>RS highs</th><th class="l">Plan</th></tr></thead><tbody>${R.map(r => { const L = TL[r.st] || TL.zone;
      return `<tr><td class="l"><b>${r.t}</b></td><td class="l"><small>${esc(r.g)}</small></td><td class="l"><span class="tg ${L[1]}">${L[0]}</span></td>
        <td class="num">$${(+r.p).toFixed(2)}${r.chg != null ? `<small class="meta" style="display:block">${pc(r.chg)}</small>` : ""}</td><td class="num">$${(+r.ema21).toFixed(2)}</td>
        <td class="num">${r.st === "reclaimed" ? "open" : r.trigger ? "$" + r.trigger.toFixed(2) : "–"}</td><td class="num">${r.stop ? "$" + r.stop.toFixed(2) : "–"}</td>
        <td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td><td class="num">${r.fires}<small class="meta" style="display:block">last ${shortDate(r.fire_date)}</small></td><td class="l"><small class="meta">${esc(r.plan)}</small></td></tr>`; }).join("")}</tbody></table></div></section>`
    : '<div class="card empty" style="margin-top:10px">No fresh RS leaders in leading groups are pulling back to the 21 EMA right now.</div>'));
  app.append(card);
}

/* ---------- Base watch (Nov 27, 2026; Adam: "a tab to watch these, move it to the top, Tier A and Tier B") —
   breadth/basewatch.py → DATA.themes.basewatch; list in data/base_watch.csv. Live price re-checks the state with the same rules. ---------- */
function bwPhase(x, p) {   // mirrors basewatch.phase_of
  if (x.state === "nodata" || !x.top) return "nodata";
  const pos = p / x.top - 1, wk = x.weeks, peak = x.peak == null ? null : Math.max(x.peak, pos);
  if (wk == null) return pos >= -0.05 ? "setting_up" : (x.recent_fail ? "failed" : "inside");
  if (wk > 26) return "trend";
  if (pos < 0 || (peak != null && peak >= 0.06 && pos <= 0.03)) return "retest";
  if (wk <= 4 && pos <= 0.15) return "breakout";
  return "trend";
}
function bwLive(x) {
  const L = liveActive() ? liveRow(x.t) : null, p = L && L.price > 0 ? L.price : x.price;
  return { ...x, p, chg: L ? L.chg : null, st: bwPhase(x, p) };
}
function renderBaseWatch(app, sink) {   // sink (Brief → Trade now): collect [key, title, count, element] instead of appending
  const X = (DATA.themes || {}).basewatch;
  if (!X) { if (!sink) app.append($('<div class="card empty">Base watch appears after the next data run.</div>')); return; }
  if (!sink) app.append(liveBar());
  const S = { setting_up: ["① Setting up", "sow-pop", "Earliest phase: at the top of the box, not out yet. Alert at the top; starter on the first weekly close above it"],
    breakout: ["② Breakout", "sow-breakout", "Fresh (≤ 4 weeks, ≤ 15% over the top): starter (half size under the Red light); add if the first pullback holds the top"],
    retest: ["③ Retest", "sow-nuzzle", "Back at the old top after the breakout: the add zone. It must CLOSE THE WEEK above the top; a weekly close back inside = failed"],
    trend: ["④ Trend · late for the box", "sow-riding", "Stage 2 under way: the box entry is gone. Buy pullbacks to the 10-week line (50-day) instead"],
    inside: ["Inside the box", "sow-riding", "Wait"], failed: ["✕ Failed: back in the box", "sow-extended", "A weekly close back inside the box invalidated the breakout. Out / don't buy; the next weekly close above the top is the new attempt"],
    nodata: ["No data yet", "sow-riding", "–"] };
  const pc = (v) => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
  const sel = (DATA.themes || {}).selector, rl = sel && sel.redlight ? sel.redlight.level : null;
  const PO = { setting_up: 0, breakout: 1, retest: 2, trend: 3, inside: 4, failed: 5, nodata: 6 };
  const R = (X.rows || []).map(bwLive).sort((a, b) => (a.tier > b.tier) - (a.tier < b.tier) || PO[a.st] - PO[b.st]);
  const table = (tier, label, blurb) => { const rows = R.filter(r => r.tier === tier); if (!rows.length) return "";
    return `<section class="card" style="margin-top:10px"><h3 style="margin:0 0 4px">${label}</h3><p class="meta" style="margin:0 0 6px">${blurb}</p><div class="scroll"><table class="grid"><thead><tr>
      <th class="l">Stock</th><th class="l">Phase</th><th>Price</th><th>Box top</th><th>vs top</th><th>Broke out</th><th>Out if</th><th>10-wk line</th><th>RS</th><th>4-wk RS</th><th>6-wk RS</th><th class="l">Group (rank)</th><th>21 EMA</th><th>Since added</th><th class="l">Plan · why</th></tr></thead><tbody>
      ${rows.map(r => { const L = S[r.st] || S.below;
        return `<tr><td class="l"><b>${r.t}</b><small class="meta" style="display:block">${esc(r.name || "")}</small></td><td class="l"><span class="tg ${L[1]}">${L[0]}</span></td>
          <td class="num">$${(+r.p).toFixed(2)}${r.chg != null ? `<small class="meta" style="display:block">${pc(r.chg)}</small>` : ""}</td>
          <td class="num">$${(+r.top).toFixed(2)}<small class="meta" style="display:block">${esc(r.top_src || "")}</small></td><td class="num">${pc(r.p / r.top - 1)}</td>
          <td class="num">${r.breakout ? shortDate(r.breakout) + `<small class="meta" style="display:block">${r.weeks} wk ago${r.attempts > 1 ? ` · try #${r.attempts}` : ""}</small>` : (r.recent_fail ? `<small class="meta">failed try</small>` : "–")}</td><td class="num"><small>week closes &lt; $${(+r.top).toFixed(2)}</small><small class="meta" style="display:block">hard stop $${(+r.stop).toFixed(2)}</small></td><td class="num">${r.sma50 ? "$" + r.sma50 : "–"}</td>
          <td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td><td class="num ${rsTint(r.rs4w)}">${r.rs4w ?? "–"}</td><td class="num ${rsTint(r.rs6w)}">${r.rs6w ?? "–"}</td>
          <td class="l"><small>${esc(r.sub || "–")}${r.sub_rank ? ` <span class="meta">#${r.sub_rank}/${r.sub_n}</span>` : ""}</small></td>
          <td class="num">${r.above21 ? "above" : "<b>below</b>"}<small class="meta" style="display:block">$${r.ema21 ?? "–"}</small></td>
          <td class="num">${r.ref_px ? pc(r.p / r.ref_px - 1) : "–"}<small class="meta" style="display:block">${shortDate(r.added)}</small></td>
          <td class="l"><small><b>${L[2]}</b>${(r.box_miss || []).length ? `<span style="display:block;color:var(--bad,#c0392b)">⚠ Not a clean box: ${esc(r.box_miss.join(", "))}</span>` : ""}<span class="meta" style="display:block">${esc(r.note)}</span></small></td></tr>`; }).join("")}</tbody></table></div></section>`; };
  const card = $(`<section class="card regcard"><div class="head" style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
      <h2>Base watch <span class="meta">· multi-year box breakouts · ${R.length} names · data ${shortDate(X.date)}</span></h2>
      <div class="tsbtns"><button class="bwdl">⬇ TradingView</button></div></div>
    <p class="meta" style="margin:6px 0">Former leaders that based for years in a box (Stage 1) and are pushing through the top (Stage 2), like Unity. Ranked on what our studies say matters: <b>4–6 week RS inside a leading sub-theme</b>, a quiet base, not a defensive group. <b>Box top = the lid: the level where 3+ weekly candle-body highs line up</b> (not one spike or wick). A breakout counts on a <b>weekly close</b> above the lid; a weekly close back inside <b>invalidates it</b>, and the next weekly close out is the new attempt (Unity: out in Aug, Oct and Nov 6, back in each time; out again Nov 27). Phases: <b>① Setting up</b> (at the top, not out yet) → <b>② Breakout</b> (≤ 4 weeks) → <b>③ Retest</b> (back at the old top: add zone) → <b>④ Trend</b> (late for the box; buy pullbacks to the 10-week line). Out if a week closes back inside the box; hard stop 8% under the lid in case it collapses mid-week.</p>
    ${rl === "red" ? '<div class="rbanner avoid"><b>Red light on:</b> half-size starters only; let breakouts prove themselves on the retest before adding.</div>' : rl === "amber" ? '<div class="rbanner watch"><b>Amber:</b> one market warning on — keep starters small.</div>' : ""}
    </section>`);
  card.querySelector(".bwdl").addEventListener("click", () => tsDownload("base-watch", [{ name: "Base watch - Tier A", ticks: R.filter(r => r.tier === "A").map(r => r.t) }, { name: "Base watch - Tier B", ticks: R.filter(r => r.tier === "B").map(r => r.t) }, { name: "Base watch - Early phase", ticks: (X.early || []).map(r => r.t) }]));
  if (sink) sink.push(["bw-about", "How to read Base watch", null, card]); else app.append(card);
  const E = (X.early || []).map(bwLive).filter(r => r.st === "setting_up" || r.st === "breakout");
  const early = E.length ? `<section class="card" style="margin-top:10px"><h3 style="margin:0 0 4px">Early phase · found by the scan</h3><p class="meta" style="margin:0 0 6px">Phase ① and ② names today with a clean box (a year+ long, 1.35×+ deep, no spike inside, daily ADR 3–10%), RS 80+, top-half group, rising 150-day. Not hand-checked: look at the weekly chart before acting. Ask Claude to promote one into Tier A/B.</p><div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">Phase</th><th>Price</th><th>Box top</th><th>vs top</th><th>Broke out</th><th>Out if</th><th>RS</th><th>4-wk RS</th><th class="l">Group (rank)</th></tr></thead><tbody>${E.map(r => { const L = S[r.st];
      return `<tr><td class="l"><b>${r.t}</b><small class="meta" style="display:block">${esc(r.name || "")}</small></td><td class="l"><span class="tg ${L[1]}">${L[0]}</span></td><td class="num">$${(+r.p).toFixed(2)}${r.chg != null ? `<small class="meta" style="display:block">${pc(r.chg)}</small>` : ""}</td><td class="num">$${(+r.top).toFixed(2)}</td><td class="num">${pc(r.p / r.top - 1)}</td><td class="num">${r.breakout ? shortDate(r.breakout) + `<small class="meta" style="display:block">${r.weeks} wk ago${r.attempts > 1 ? ` · try #${r.attempts}` : ""}</small>` : (r.recent_fail ? `<small class="meta">failed try</small>` : "–")}</td><td class="num"><small>week closes &lt; $${(+r.top).toFixed(2)}</small><small class="meta" style="display:block">hard stop $${(+r.stop).toFixed(2)}</small></td><td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td><td class="num ${rsTint(r.rs4w)}">${r.rs4w ?? "–"}</td><td class="l"><small>${esc(r.sub || "–")}${r.sub_rank ? ` <span class="meta">#${r.sub_rank}/${r.sub_n}</span>` : ""}</small></td></tr>`; }).join("")}</tbody></table></div></section>` : "";
  if (sink) {
    const A = R.filter(r => r.tier === "A"), Bt = R.filter(r => r.tier === "B"), hot = (rows) => rows.filter(r => ["setting_up", "breakout", "retest"].includes(r.st)).length;
    sink.push(["bw-a", "Base watch Tier A", `${A.length} names · ${hot(A)} in phase ①–③`, $(`<div>${table("A", "Tier A", "Best fit on every test: strong 4–6 week RS, leading group, quiet base.")}</div>`)]);
    sink.push(["bw-b", "Base watch Tier B", `${Bt.length} names · ${hot(Bt)} in phase ①–③`, $(`<div>${table("B", "Tier B", "Good, but slower or defensive — second in line.")}</div>`)]);
    if (early) sink.push(["bw-early", "Early-phase bases (scan)", `${E.length} names`, $(`<div>${early}</div>`)]);
    return;
  }
  app.append($(`<div>${table("A", "Tier A", "Best fit on every test: strong 4–6 week RS, leading group, quiet base.")}${table("B", "Tier B", "Good, but slower or defensive — second in line.")}${early}</div>`));
}

/* ---------- Trade now (Dec 5, 2026; Adam: "combine the base watch tab with these results [the EP board] to show what I should be
   trading, and have them be collapsible so I only look at one section at a time") — Brief → Trade now. One section open at a time;
   the open one is remembered. Sections: EP longs, EP shorts (+ drivers), your watchlist (data/watchlist.json), Base watch tiers. ---------- */
function renderTradeNow(app) {
  if (!PM && !PM_ERR && !PM_BUSY) fetchPM();   // also loads the EP board (docs/epboard.json)
  app.append(liveBar());
  const today = etToday(), B = EPB;
  const fresh = B && B.date === today;
  const when = B ? `${fresh ? "today" : "last board " + shortDate(B.date)} ${B.asof ? B.asof.slice(11, 16) + " ET" : ""}` : "";
  const secs = [];
  if (B) {
    const X = epParts(B), nl = (B.longs || []).filter(r => r.score >= 5).length, ns = (B.shorts || []).filter(r => r.score >= 5).length;
    const tops = (B.top || []).map(t => [...(B.longs || []), ...(B.shorts || [])].find(r => r.t === t)).filter(Boolean);
    secs.push(["ep-top", "Top EP trades · longs and shorts ranked together", `${tops.map(r => `${r.t} ${r.side === "long" ? "▲" : "▼"} ${r.ncat} cat`).join(" · ") || "none score 5+"} · ${when}`, $(`<div>${X.drivers}${X.top}${X.note}</div>`)]);
    secs.push(["ep-long", "EP longs · gap-ups on a catalyst", `${(B.longs || []).length} names · ${nl} score 5+ · ${when}`, $(`<div>${X.longs}${X.note}</div>`)]);
    secs.push(["ep-short", "EP shorts · gap-downs on bad news or a driver", `${(B.shorts || []).length} names · ${ns} score 5+${(B.drivers || []).length ? " · driver: " + B.drivers.map(d => d.name).join(", ") : ""} · ${when}`,
      $(`<div>${X.drivers}${X.shorts}${X.note}</div>`)]);
  } else {
    secs.push(["ep-long", "EP board", "loads from the pre-market workflow (4:00–9:31 AM ET)", $(`<div class="note">${PM_ERR ? "No EP board file yet." : "Loading…"}</div>`)]);
  }
  // your watchlist: live buy states from the Lined-up rules + flag highs (breadth/lifecycle.py, data/watchlist.json)
  const LC = (DATA.themes || {}).lifecycle || {}, W = (LC.live || []).filter(x => x.mine).map(lineupState);
  if (W.length) {
    const stT = (r) => { const fl = r.fhi && r.live && r.p > r.fhi && r.p <= r.fhi * (1 + (r.adr || 0));
      return r.over ? '<span class="tg sow-breakout">🟢 BUY: over yesterday\'s high</span>' : fl ? `<span class="tg sow-breakout">🟢 BUY: broke its ${r.fk}-day flag</span>`
        : r.zone ? '<span class="tg sow-nuzzle">🔵 In the 9/21 EMAs: buy-stop set</span>' : r.near ? '<span class="tg sow-pop">Near the EMAs</span>' : '<span class="tg sow-riding">Wait</span>'; };
    const buyN = W.filter(r => r.over || r.zone).length;
    secs.push(["mine", "Your watchlist", `${W.length} names · ${buyN} in a buy zone`, $(`<div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">State</th><th>Price</th><th>Buy over</th><th>Stop</th><th>Flag high</th><th>vs 9 EMA</th><th>vs 21 EMA</th><th>RS</th></tr></thead><tbody>${
      W.map(r => `<tr><td class="l"><b>${r.t}</b><small class="meta" style="display:block">${esc(r.g || "")}</small></td><td class="l">${stT(r)}</td><td class="num">$${(+r.p).toFixed(2)}</td>
        <td class="num">$${(+(r.fhi && r.p > r.fhi ? r.fhi : r.trig)).toFixed(2)}</td><td class="num">$${(+r.stop).toFixed(2)}</td><td class="num">${r.fhi ? "$" + (+r.fhi).toFixed(2) + `<small class="meta" style="display:block">${r.fk} days</small>` : "–"}</td>
        <td class="num">${r.d9 != null ? (r.d9 >= 0 ? "+" : "") + r.d9.toFixed(1) + " ADR" : "–"}</td><td class="num">${r.d21 != null ? (r.d21 >= 0 ? "+" : "") + r.d21.toFixed(1) + " ADR" : "–"}</td><td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td></tr>`).join("")
    }</tbody></table></div><p class="meta" style="margin:6px 0 0">Alerts reach your phone (⭐) when one dips into its 9/21 EMAs, clears yesterday's high, or breaks out of a tight flag. Edit the list in data/watchlist.json.</p>`)]);
  }
  renderBaseWatch(app, secs);
  const KEY = "v3-tradenow-open", openKey = lsGet(KEY, "ep-top");
  const wrap = $(`<div class="tradenow"></div>`);
  secs.forEach(([k, title, sub, el]) => {
    const d = $(`<details class="card tnsec" name="tradenow" data-k="${k}" style="margin-top:10px;padding:0"><summary style="cursor:pointer;padding:12px 14px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:baseline">
      <b style="font-size:15px">${esc(title)}</b><span class="meta">${sub ? esc(sub) : ""}</span></summary><div style="padding:0 14px 12px"></div></details>`);
    d.querySelector("div").append(el);
    if (k === openKey) d.open = true;
    d.addEventListener("toggle", () => { if (!d.open) return; lsSet(KEY, k);
      wrap.querySelectorAll("details.tnsec").forEach(o => { if (o !== d) o.open = false; }); });
    wrap.append(d);
  });
  app.append($(`<section class="card regcard"><h2 style="margin:0">Trade now <span class="meta">· EP board, your watchlist and Base watch in one place · one section open at a time</span></h2></section>`));
  const fc = focusCard(); if (fc) app.append(fc);
  app.append(wrap);
}

/* ---------- Focus list (Dec 27, 2026; Adam: "I want to make sure I don't miss tomorrow ... add them to the dashboard brief and front page so
   I don't forget") — data/watchlist.json "focus" → lifecycle.focus → DATA.themes.lifecycle.focus / focus_rows. Live buy state per name
   (lineupState: in the 9/21 EMAs, over yesterday's high, near the EMAs, or extended / wait). Shown always-open at the top of Brief → Trade now
   and in the Front page rail. No phone alerts (those stay on the watchlist tickers). ---------- */
function focusRows() {
  const LC = (DATA.themes || {}).lifecycle || {}, F = LC.focus;
  if (!F || !(F.groups || []).length) return null;
  const by = {}; [...(LC.live || []).filter(x => x.focus), ...(LC.focus_rows || [])].forEach(x => { by[x.t] = lineupState(x); });
  return { F, groups: F.groups.map(g => ({ ...g, rows: g.tickers.map(t => by[t] || { t, missing: true }) })) };
}
function focusTag(r) {
  if (r.missing) return '<span class="tg">no data yet</span>';
  const fl = r.fhi && r.live && r.p > r.fhi && r.p <= r.fhi * (1 + (r.adr || 0));
  return r.over ? '<span class="tg sow-breakout">🟢 Over yesterday\'s high</span>' : fl ? `<span class="tg sow-breakout">🟢 Broke its ${r.fk}-day flag</span>`
    : r.zone ? '<span class="tg sow-nuzzle">🔵 In the 9/21 EMAs</span>' : r.near ? '<span class="tg sow-pop">Near the EMAs</span>'
    : r.d21 != null && r.d21 > 2 ? '<span class="tg sow-riding">Extended: wait</span>' : r.d21 != null && r.d21 < -0.5 ? '<span class="tg">Below the 21 EMA</span>' : '<span class="tg sow-riding">Wait</span>';
}
// ⬇ button (Dec 27, 2026; Adam: "a button to download the tickers for the don't miss list"): TradingView watchlist file, one ###section per
// group (same format as the other ⬇ lists; import in TradingView: watchlist menu → Import list). Names in two groups are listed once, in the first.
function focusDownload() {
  const X = focusRows(); if (!X) return; const seen = new Set();
  tsDownload("dont-miss", X.groups.map(g => ({ name: g.name, ticks: g.tickers.filter(t => !seen.has(t) && seen.add(t)) })));
}
if (!window.__focusDl) { window.__focusDl = true; document.addEventListener("click", (e) => { if (e.target.closest(".focusdl")) { e.preventDefault(); focusDownload(); } }); }
function focusCard() {
  const X = focusRows(); if (!X) return null;
  const n = X.groups.reduce((k, g) => k + g.rows.filter(r => r.over || r.zone).length, 0);
  return $(`<section class="card focuscard" style="margin-top:10px;padding:12px 14px;border-left:4px solid var(--accent, #3b6fd8)">
    <h2 style="margin:0 0 4px;display:flex;flex-wrap:wrap;gap:8px;align-items:baseline">📌 Don't miss <span class="meta">· your focus list for ${X.F.for ? shortDate(X.F.for) : "the next session"} · ${n} in a buy zone now</span>
      <button class="xopen focusdl" style="margin-left:auto" title="TradingView watchlist file, one section per group">⬇ Don't-miss list</button></h2>
    ${X.groups.map(g => `<div style="margin-top:10px"><b>${esc(g.name)}</b>${g.why ? ` <span class="meta">· ${esc(g.why)}</span>` : ""}
      <div class="scroll"><table class="grid" style="margin-top:4px"><thead><tr><th class="l">Stock</th><th class="l">State</th><th>Price</th><th>Buy over</th><th>Stop</th><th>vs 21 EMA</th><th>RS</th></tr></thead><tbody>${
        g.rows.map(r => r.missing ? `<tr><td class="l"><b>${esc(r.t)}</b></td><td class="l">${focusTag(r)}</td><td colspan="5"></td></tr>` :
          `<tr><td class="l"><a class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a></td><td class="l">${focusTag(r)}</td><td class="num">$${(+r.p).toFixed(2)}</td>
           <td class="num">${r.zone || r.over ? "$" + (+r.trig).toFixed(2) : "–"}</td><td class="num">${r.zone || r.over ? "$" + (+r.stop).toFixed(2) : "–"}</td>
           <td class="num">${r.d21 != null ? (r.d21 >= 0 ? "+" : "") + r.d21.toFixed(1) + " ADR" : "–"}</td><td class="num ${rsTint(r.rs)}">${r.rs ?? "–"}</td></tr>`).join("")
      }</tbody></table></div></div>`).join("")}
    <p class="meta" style="margin:8px 0 0">Set ${X.F.set ? shortDate(X.F.set) : ""}. Buy over / stop show when a name is in its 9/21 EMAs (the Lined-up rule). Ask Claude to change the list (data/watchlist.json → focus).</p></section>`);
}
function focusRail() {
  const X = focusRows(); if (!X) return "";
  return `<section><h4>📌 Don't miss${X.F.for ? " · " + shortDate(X.F.for) : ""}</h4>${X.groups.map(g => `<div class="ri"><b class="rt" style="font-size:14px">${esc(g.name)}</b><small>${
    g.rows.map(r => `<a class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a>${r.missing ? "" : r.over || r.zone ? " 🟢" : r.near ? " 🔵" : ""}`).join(" · ")}</small></div>`).join("")}
    <small class="meta">🟢 in a buy zone · 🔵 near the EMAs · details on Brief → Trade now</small>
    <div style="margin-top:6px"><button class="xopen focusdl" title="TradingView watchlist file, one section per group">⬇ Don't-miss list</button></div></section>`;
}

/* ---------- What to trade (Nov 24, 2026; Adam: "tell me what type of setup I should be trading in any given market condition") —
   breadth/selector.py → DATA.themes.selector; v3 Brief → What to trade. ---------- */
function redLightLine(R) {
  if (!R || !R.checks || !R.checks.length) return "";
  const L = { red: ["avoid", "Red light", "both warnings on: half size, no new index longs (SPY/QQQ). Strong leaders above their 21 EMA still work, just smaller."],
    amber: ["watch", "Amber", "one warning on: don't press, keep new positions on the small side."],
    clear: ["act", "Clear", "no early warning on: size by the confluence lights."] }[R.level] || ["watch", "Unknown", "warning data missing."];
  const chk = R.checks.map(c => `${c.on ? "🔴" : "🟢"} ${esc(c.label)} <span class="meta">(${esc(c.detail)})</span>`).join(" · ");
  const vix = R.vix ? ` · ${R.vix.high ? "⚠ " : ""}VIX ${R.vix.level}${R.vix.high ? ": fear is high — in our data that came near the lows, so watch for the bottom rather than reading it as a warning" : ""}` : "";
  return `<div class="rbanner ${L[0]}" style="margin-top:6px"><b>${L[1]}</b>: ${L[2]}<br><small>${chk}${vix}</small>
    <small class="meta" style="display:block">Weak breadth and credit below its 20-day average each roughly halved SPY's worst drawdown (−8.6% and −6.0% vs −14.8%) without costing return, Mar 2025 – Nov 2026. Card R-2026-11-25-red-light.</small></div>`;
}
function renderWhatToTrade(app) {
  const X = (DATA.themes || {}).selector;
  if (!X) { app.append($('<div class="card empty">What to trade appears after the next data run.</div>')); return; }
  const V = { Focus: "act", Selective: "watch", Unproven: "unproven", Avoid: "avoid" };
  const cls = { thrust: "act", strong: "act", mixed: "watch", weak: "watch" }[X.state];
  const head = $(`<section class="card regcard"><h2>What to trade · ${shortDate(X.date)} close <span class="meta">· for the next session</span></h2>
    <div class="rbanner ${cls}"><b>${esc(X.label)}</b>${X.since != null ? ` (day ${X.since + 1} after the thrust)` : ""}: ${esc(X.headline)}</div>
    ${X.note ? `<p class="meta" style="margin:6px 0">${esc(X.note)}</p>` : ""}
    <div class="rbanner ${X.green >= 3 ? "act" : "watch"}" style="margin-top:6px"><b>Size: ${esc(X.size)}</b> · ${X.green} of ${X.lights} confluence lights green. ${esc(X.size_why)}${X.state === "weak" ? " Weak breadth caps size at small whatever the lights say." : ""}</div>
    ${redLightLine(X.redlight)}
    <p style="margin:10px 0 4px"><b>Trade these:</b> ${X.focus.length ? X.focus.map(esc).join(" · ") : "nothing has a proven edge in this market — stand aside or trade tiny"}</p>
    <p class="meta" style="margin:0">Each setup's average result in <b>${esc(X.label.toLowerCase())}</b> markets, from the dashboard's backtests (5-session trades, R = risk units). Focus ≥ +0.15R · Selective ≥ 0 · Avoid < 0 · Unproven = under 15 trades.</p></section>`);
  const rows = X.rows.map(r => `<tr><td class="l"><span class="pbv ${V[r.verdict]}">${r.verdict}</span></td><td class="l"><b>${esc(r.name)}</b><small class="meta" style="display:block">${esc(r.v3)}</small></td>
    <td class="num">${r.avg_r != null ? (r.avg_r >= 0 ? "+" : "") + r.avg_r.toFixed(2) + "R" : "–"}</td><td class="num">${r.win != null ? Math.round(r.win * 100) + "%" : "–"}</td><td class="num">${r.n || "–"}</td><td class="num">${r.today ?? "–"}</td><td class="l"><small class="meta">${esc(r.why || "")}</small></td></tr>`).join("");
  head.append($(`<div class="scroll" style="margin-top:10px"><table class="grid"><thead><tr><th class="l">Verdict</th><th class="l">Setup · where</th><th>Avg R</th><th>Win</th><th>Trades</th><th>Today</th><th class="l">Why</th></tr></thead><tbody>${rows}</tbody></table></div>`));
  if (X.if_thrust && X.if_thrust.length)
    head.append($(`<p class="meta" style="margin-top:10px"><b>If a thrust comes</b> (and holds), switch to: ${X.if_thrust.map(r => `${esc(r.name)} (${r.verdict}${r.avg_r != null ? ", " + (r.avg_r >= 0 ? "+" : "") + r.avg_r.toFixed(2) + "R" : ""})`).join(" · ")}.</p>`));
  head.append($(`<p class="meta" style="margin-top:6px">Market state uses the playbook rule: post-thrust for 25 sessions after a major breadth thrust (unless the Post-thrust board says it's failing), otherwise strong (5- and 10-day breadth ratio ≥ 1.5), weak (10-day ratio under 1) or mixed. Info only — nothing here places or ranks trades automatically.</p>`));
  app.append(head);
}
const V3_SETUPS = [
  ["thrust", "Post-thrust board", (app) => renderThrustBoard(app), thrustTicks],
  ["rsfire", "Fresh RS → 21 EMA", (app) => renderRsFire(app), rsfireTicks],
  ["leaders", "Leaders · undercuts", (app) => renderLeaders(app), leaderTicks],
  ["best", "Best setups", (app) => { if (typeof renderBest === "function") renderBest(app); }, bestTicks],
  ["lineup", "Lined-up buys", (app) => {
    const T = DATA.themes || {};
    app.append(liveBar());
    const c = lineupCard(T);
    app.append(c.children.length ? c : $('<div class="card empty">No lined-up buys today: no BUY / ready group has a liquid RS 70+ uptrend stock near its 9/21 EMAs. The list refills after each data run.</div>'));
  }, lineupTicks],
  ["ep", "Episodic pivots", (app) => {
    app.append(liveBar());
    app.append((DATA.themes || {}).lists ? epV3Card() : $('<div class="card empty">Episodic pivots appear after the next data run.</div>'));
  }, epTicks],
  ["launch", "Launch list", (app) => { app.append(liveBar()); renderLaunch(app); }, launchTicks],
  ["trades", "Trade setups", (app) => renderTrades(app), tradeTicks],
  ["eqhigh", "Equal highs", (app) => renderEqHigh(app), eqTicks],
  ["momentum", "Leaders & bursts", (app) => renderSetups(app), momentumTicks],
  ["hve", "Record volume", (app) => { app.append(liveBar()); app.append(DATA.themes && DATA.themes.hve ? hveCard(DATA.themes) : $('<div class="card empty">Record volume appears after the next data run.</div>')); }, hveTicks],
];
// Groups → Stair steps and Groups → Biotech (v1 cards, Nov 15)
function renderStairsV3(app) { if (!DATA.themes) { app.append($('<div class="card empty">Appears after the next data run.</div>')); return; } app.append(stairsCard(DATA.themes)); }
function setupsDownloadAll() {
  const secs = V3_SETUPS.flatMap(([k, l, r, ticks]) => { try { return ticks ? ticks() : []; } catch (e) { return []; } }).filter(x => x.ticks.length);
  if (!secs.length) return;
  tsDownload("all-setups", secs);
}
function renderStockSetups(app) {
  if (!DATA.themes) { app.append($('<div class="card empty">Setups appear after the next data run.</div>')); return; }
  UI.ss = UI.ss || { k: lsGet("v3setup", V3_SETUPS[0][0]) };
  if (!V3_SETUPS.some(x => x[0] === UI.ss.k)) UI.ss.k = V3_SETUPS[0][0];
  const cnt = (ticks) => { try { return (ticks ? ticks() : []).reduce((a, x) => a + x.ticks.length, 0); } catch (e) { return 0; } };
  const bar = $(`<nav class="tabs3" role="tablist" aria-label="Setup type" style="align-items:center">${V3_SETUPS.map(([k, l, r, ticks]) => `<button role="tab" data-k="${k}" aria-selected="${k === UI.ss.k}">${l} <small class="meta">${cnt(ticks)}</small></button>`).join("")}
    <button class="xopen ssall" style="margin-left:auto" title="One TradingView watchlist with every setup tab, each as its own section">⬇ All setups</button></nav>`);
  bar.querySelectorAll("button[data-k]").forEach(b => b.addEventListener("click", () => { UI.ss.k = b.dataset.k; lsSet("v3setup", UI.ss.k); rerenderPanel(); }));
  bar.querySelector(".ssall").addEventListener("click", setupsDownloadAll);
  app.append(bar);
  V3_SETUPS.find(x => x[0] === UI.ss.k)[2](app);
}
function renderGroupRotation(app) {
  if (!DATA.themes) { app.append($('<div class="card empty">Theme data isn\'t available yet. It appears after the next data run.</div>')); return; }
  app.append(moneyTodayCard());
  app.append(moneyStocksCard());
  // Nov 15 (Adam): bring v1's Rotation cards over before trimming v1
  [ignitionCard, rotationIdeasCard, moneyFlowCard, pairCard, timelineCard].forEach(f => { try { app.append(f()); } catch (e) { console.error(e); } });
}
// Oct 31 (Adam: "show inflow and outflow of dollars for the top 20 stocks in each of the periods"; then: "a single table like the
// sub-themes rotation table, with the ability to select the time frame"): DATA.themes.rotation.mstocks (rotation.money_stocks) = every
// liquid US stock ($5+, $20M+/day), top 20 per window by net $ flow (dollar volume + on up days, − on down days) or by share of its own
// trading ($100M+/day). Rows [t, net $M, share %, price %, avg $M/day, up days, $ volume vs the 50 sessions before]; window spy = SPY %.
function moneyStocksCard() {
  const M = ((DATA.themes || {}).rotation || {}).mstocks;
  if (!M || !M.windows) return $('<section class="card empty">Stock-level dollar flows appear after the next data run.</section>');
  UI.ms = UI.ms || { win: lsGet("msWin", "30"), dir: lsGet("msDir1", "in"), by: lsGet("msBy", "usd") };
  const U = UI.ms, sizeView = U.by === "size";
  if (!M.windows.some(w => String(w.k) === U.win)) U.win = String(M.windows[M.windows.length - 1].k);
  // each side holds the top 20 by dollars + the top 20 by share; Rank by only sets the order (and which column the # follows)
  const W = M.windows.find(w => String(w.k) === U.win), key = U.dir, sgn = U.dir === "in" ? -1 : 1;
  const val = (r) => sizeView ? r[2] : r[1], ord = (a, b) => U.dir === "in" ? val(b) - val(a) : val(a) - val(b);
  const rows = (W[key] || []).slice().sort(ord);
  const S = {}; (DATA.themes.stocks || []).forEach(r => { S[r.t] = r; });
  const topOf = (w) => (w[key] || []).slice().sort(ord).slice(0, M.rules.n);
  const seen = {}; M.windows.forEach(w => topOf(w).forEach(r => { (seen[r[0]] = seen[r[0]] || []).push(w.k); }));
  const fm = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}$${Math.abs(v) >= 1000 ? (Math.abs(v) / 1000).toFixed(1) + "B" : Math.round(Math.abs(v)) + "M"}`;
  const sg = (v, d = 1) => v == null ? "–" : `${v > 0 ? "+" : ""}${v.toFixed(d)}`;
  const inSide = U.dir === "in";
  const card = $(`<section class="card msc"><div class="head"><h2>Stocks: where the dollars went · last ${W.k} sessions <span class="meta">· ${rows.length} stocks: the top ${M.rules.n} by net dollar ${inSide ? "inflow" : "outflow"} plus the top ${M.rules.n} for their size, ranked ${sizeView ? "for their size" : "by dollars"}, ${shortDate(W.since)} – ${shortDate(M.date)} close</span></h2>
      <button class="xopen mstv">⬇ TradingView</button></div><div class="filters"></div>
    <p class="meta">Net $ flow = a stock's dollar volume counted <b>+</b> on days it closed up and <b>−</b> on days it closed down, added over the window.
      The table holds both lists: the biggest in dollars (giants like Apple and Microsoft trade so much that a small tilt is billions) and the biggest
      for their size (net flow as a share of everything the stock traded, stocks trading $${Math.round(M.rules.size_dv / 1e6)}M+ a day, so a mid cap being bought hard shows up).
      <b>Rank by</b> sets the order and the #; clicking a column header re-sorts the same rows.
      Every US stock $${M.rules.min_px}+ trading $${Math.round(M.rules.min_dv / 1e6)}M+ a day, no ETFs. SPY ${sg(W.spy)}% over the window. Click a ticker for details; click a column header to sort.
      <b>deal</b> = being acquired, so its flow is the deal. Describes where money went; net flow alone hasn't tested as a forward signal.</p>
    <div class="scroll msscroll"><table class="grid mst1"><thead><tr><th>#</th><th class="l">Stock</th><th class="l">Sub-theme</th><th>Change<small>${W.k} sessions</small></th><th>vs SPY</th>
      <th>Up days<small>of ${W.k}</small></th><th>$ volume<small>vs normal</small></th><th>Net $ flow<small>up − down $ volume</small></th><th>Share<small>of its trading</small></th>
      <th>Avg $ a day</th><th>RS</th><th class="l">Also top ${M.rules.n} ${sizeView ? "for size" : "in $"} in</th></tr></thead><tbody>
    ${rows.map((r, i) => { const [t, n, sh, rt, adv, up, vr] = r, st = S[t] || {}, nm = (M.names || {})[t] || st.name || "", deal = (M.deals || {})[t];
      const also = (seen[t] || []).filter(k => k !== W.k);
      return `<tr><td class="num meta">${i + 1}</td><td class="l"><a href="#" class="tkl" data-t="${esc(t)}"><b>${esc(t)}</b></a>${deal ? ` <span class="msdeal" title="${esc(deal)}">deal</span>` : ""}<small class="meta msn">${esc(nm)}</small></td>
        <td class="l">${esc(st.sub || "–")}</td><td class="num ${rt > 0 ? "up" : rt < 0 ? "dn" : ""}">${sg(rt)}%</td><td class="num ${rt - W.spy > 0 ? "up" : "dn"}">${sg(rt - W.spy)} pts</td>
        <td class="num">${up ?? "–"}/${W.k}</td><td class="num${vr != null && vr >= 1.25 ? " msbig" : ""}">${vr == null ? "–" : vr.toFixed(2) + "×"}</td>
        <td class="num ${n > 0 ? "up" : "dn"}">${fm(n)}</td><td class="num ${sh > 0 ? "up" : "dn"}">${sg(sh, 0)}%</td><td class="num">${fm(adv).replace("+", "")}</td>
        <td class="num">${st.rsr != null ? Math.round(st.rsr) : "–"}</td><td class="l meta">${also.length ? also.map(k => k + "d").join(" · ") : "–"}</td></tr>`; }).join("")}
    </tbody></table></div></section>`);
  const f = card.querySelector(".filters"), save = () => { Object.keys(AUTOSORT).forEach(k => { if (k.includes("where the dollars went")) delete AUTOSORT[k]; }); lsSet("msWin", U.win); lsSet("msDir1", U.dir); lsSet("msBy", U.by); rerenderPanel(); };
  f.append(chips("Window", M.windows.map(w => [String(w.k), w.k + " days"]), U, "win", save));
  f.append(chips("Show", [["in", "Money coming in"], ["out", "Money going out"]], U, "dir", save));
  f.append(chips("Rank by", [["usd", "Dollars"], ["size", "For its size"]], U, "by", save));
  card.querySelector(".mstv").addEventListener("click", () => tsDownload("money-flow-stocks", [{
    name: `${inSide ? "Money in" : "Money out"} ${W.k} days${sizeView ? " (for its size)" : ""}`, ticks: rows.map(r => r[0]) }]));
  return card;
}
// Stocks → Leadership (Oct 31, Adam: "a tab for Leadership and add this" = the v1 Breadth tab's Market health card)
function renderLeadership(app) {
  const X = (DATA.themes || {}).leadership;
  app.append(X ? healthCard(X) : $('<div class="card empty">Leadership data appears after the next data run.</div>'));
}
// Nov 4 (Adam, Nov 1: "NTRA is super strong and not even in our universe … these can't get missed"): Stocks → Strongest =
// DATA.themes.unseen (breadth/unseen.py): EVERY liquid RS 90+ stock (+ Oracle top 20 on 60D / 180D), not a top-N, deal / pinned buyout
// stocks left out, each tagged with the lists it IS on. "On no list" = RS 95+ or Oracle top 20 and on none of the pick / setup lists;
// "New this week" = RS crossed 95 or entered the Oracle top 20 in the last 5 sessions. Descriptive only.
function renderStrongest(app) {
  const X = (DATA.themes || {}).unseen;
  if (!X || !X.rows) { app.append($('<div class="card empty">The strongest-stocks table appears after the next data run.</div>')); return; }
  app.append(liveBar());
  UI.sg = UI.sg || { show: lsGet("sgShow", "all"), hi: lsGet("sgHi", "any"), q: "" };
  const U = UI.sg, live = liveActive(), uns = new Set(X.unseen || []);
  const newUnseen = X.rows.filter(r => (X.new_unseen || []).includes(r.t));
  if (newUnseen.length || uns.size) {
    app.append($(`<section class="card regcard"><div class="kicker">New leaders you haven't seen</div>
      ${newUnseen.length ? `<p style="margin:6px 0">${newUnseen.map(r => `<a href="#" class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a> <span class="meta">${esc(r.sub || r.name)} · ${esc(r.new.join("; "))}</span>`).join("<br>")}</p>`
        : `<p class="meta" style="margin:6px 0">No new leader this week is missing from the lists.</p>`}
      <p class="meta" style="margin:6px 0 0">${uns.size} strong stock${uns.size === 1 ? " is" : "s are"} on none of the pick or setup lists right now (RS 95+ or Oracle top 20 on 60D / 180D). Pick <b>On no list</b> below to see them all.</p></section>`));
  }
  const HI = { any: 9, h5: 0.05, h10: 0.10, h15: 0.15 };
  const q = (U.q || "").trim().toLowerCase();
  const rows = X.rows.filter(r => (U.show === "all" || (U.show === "rs95" && (r.rsr || 0) >= 95) || (U.show === "unseen" && uns.has(r.t)) || (U.show === "new" && r.new.length))
    && (r.off_hi == null || -r.off_hi <= HI[U.hi]) && (!q || r.t.toLowerCase().startsWith(q) || (r.name || "").toLowerCase().includes(q) || (q.length >= 3 && (r.sub || "").toLowerCase().includes(q))));
  const todayOf = (r) => { if (live) { const L = liveRow(r.t); if (L && L.chg != null) return L.chg; } return null; };
  const card = $(`<section class="card ortable sgcard"><div class="head"><h2>Strongest stocks <span class="meta">· ${rows.length} of ${X.rows.length} · every liquid stock with RS 90+ ($10+, $20M+ a day) plus the Oracle top 20 on 60 / 180 sessions, no top-N cut · buyout stocks pinned at a deal price left out · ${shortDate(X.date)} close</span></h2>
    <button class="xopen sgtv">⬇ TradingView</button></div><div class="filters" style="display:flex;flex-wrap:wrap;gap:8px;margin:6px 0"></div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">Ticker</th><th class="l">Sub-theme</th><th title="RS Rating and its change over 5 sessions">RS</th><th title="Average daily range, 20 sessions">ADR</th><th>Off high</th>
      ${live ? "<th>Today</th>" : ""}<th>5D</th><th>20D</th><th>60D</th><th>180D</th><th title="Average dollar volume a day">$ / day</th><th class="l">Why it's here</th><th class="l">On these lists</th></tr></thead><tbody>
    ${rows.map((r, i) => `<tr${uns.has(r.t) ? ' class="sgun"' : ""}><td class="num">${i + 1}</td><td class="l"><a href="#" class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a>${r.star ? ' <span title="RS line at a 1-year high">★</span>' : ""}${r.new.length ? ' <span class="oracc" title="' + esc(r.new.join("; ")) + '">new</span>' : ""}<small class="meta" style="display:block">${esc(r.name || "")}</small></td>
      <td class="l">${esc(r.sub || "–")}</td><td class="num" data-v="${r.rsr ?? 0}">${r.rsr ?? "–"}${r.rsr5 ? `<small class="meta"> ${r.rsr5 > 0 ? "+" : ""}${r.rsr5}</small>` : ""}</td>
      <td class="num">${r.adr == null ? "–" : r.adr.toFixed(1) + "%"}</td><td class="num">${pct(r.off_hi, 1)}</td>${live ? `<td class="num ${tint(todayOf(r), 0.03)}">${pct(todayOf(r), 1)}</td>` : ""}
      <td class="num ${tint(r.d5, 0.06)}">${pct(r.d5, 0)}</td><td class="num ${tint(r.d20, 0.12)}">${pct(r.d20, 0)}</td><td class="num ${tint(r.d60, 0.3)}">${pct(r.d60, 0)}</td><td class="num ${tint(r.r180, 0.6)}">${pct(r.r180, 0)}</td>
      <td class="num">${r.dvol == null ? "–" : "$" + Math.round(r.dvol) + "M"}</td><td class="l meta">${esc(r.why.join(" · ") || "RS 90+")}</td>
      <td class="l">${r.on.length ? r.on.map(x => `<span class="p3chip">${esc(x)}</span>`).join(" ") : '<b class="sgno">on no list</b>'}</td></tr>`).join("")}
    </tbody></table></div>
    <p class="meta" style="margin:8px 0 0">Lists checked: ${esc((X.rules.lists || []).join(", "))}. A row with <b>on no list</b> is strong but no list on the page shows it. Descriptive only: strength isn't a buy point, check the chart.</p></section>`);
  const f = card.querySelector(".filters"), save = () => { lsSet("sgShow", U.show); lsSet("sgHi", U.hi); rerenderPanel(); };
  const cnt = (k) => X.rows.filter(r => k === "rs95" ? (r.rsr || 0) >= 95 : k === "unseen" ? uns.has(r.t) : r.new.length).length;
  f.append(chips("Show", [["all", "All"], ["rs95", `RS 95+ <small>${cnt("rs95")}</small>`], ["unseen", `On no list <small>${cnt("unseen")}</small>`], ["new", `New this week <small>${cnt("new")}</small>`]], U, "show", save));
  f.append(chips("Near the high", [["any", "Any"], ["h5", "Within 5%"], ["h10", "Within 10%"], ["h15", "Within 15%"]], U, "hi", save));
  const qi = $(`<input type="search" class="orq" placeholder="Find a ticker, company or sub-theme" aria-label="Find">`); qi.value = U.q || ""; let qt = null;
  qi.addEventListener("input", () => { clearTimeout(qt); qt = setTimeout(() => { U.q = qi.value; rerenderPanel(); const n = PQ(".sgcard .orq"); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
  f.append(qi);
  card.querySelector(".sgtv").addEventListener("click", () => tsDownload("strongest-stocks", [{ name: "Strongest stocks", ticks: rows.map(r => r.t) }]));
  app.append(card);
}
// Nov 4 (Adam: "everywhere on the breadth page make it known it's a day behind"): breadth is end-of-day (Massive's free plan posts
// each session after midnight ET), so v3 puts a banner on top and a "through <date> close" tag on every card and chart.
// The macro strip is left untagged (it has its own "closes through" date from Yahoo).
function renderBreadthV3(app) {
  renderBreadth(app);
  const rows = DATA.rows || [], last = rows[rows.length - 1]; if (!last) return;
  const today = etToday(), clk = nyClock();
  const behind = last.date < today;
  const when = clk.open ? "Today's session is still trading; it gets added after midnight ET." : "Today's session gets added after midnight ET.";
  const msg = behind ? `<b>A day behind:</b> every number and chart on this tab is through the <b>${longDate(last.date)} close</b>. ${when} For today, use <b>Intraday</b> (live) or <b>Pre-market</b>.`
    : `<b>End of day:</b> numbers are through today's close (${longDate(last.date)}).`;
  const ban = $(`<div class="eodban">${msg}</div>`);
  const first = app.querySelector(".card"); if (first) first.before(ban); else app.prepend(ban);
  const tag = `<small class="eodtag" title="Breadth is end-of-day: through the ${longDate(last.date)} close">${behind ? "⏱ " : ""}through ${shortDate(last.date)} close</small>`;
  app.querySelectorAll(".card").forEach(c => {
    if (c.classList.contains("mstrip")) return;
    const el = cardTitle(c)[0] || c.querySelector(".kicker, h2, h3"); if (el && !el.querySelector(".eodtag")) el.insertAdjacentHTML("beforeend", " " + tag);
  });
}
// Nov 4 (Adam: "sub-themes pop and then I forget about them because they're not exploding anymore, but that's exactly when I need to be
// grabbing them … had relative strength but then pulled back"): Groups → Pop watch = DATA.themes.popwatch (breadth/popwatch.py). Every
// sub-theme that popped (the Runners rule on the official close) stays on the list for 25 sessions; state running / pulling back / gave it
// back; its RS 70+ uptrend members carry Lined-up-style fields, so lineupState tags them live (into the 9/21 EMAs, near, over the trigger).
function popSpark(r) {
  const v = (r.line || []).filter(x => x != null); if (v.length < 3) return "";
  const w = 120, h = 30, lo = Math.min(...v), hi = Math.max(...v), sp = hi - lo || 1, n = v.length - 1;
  const pts = v.map((x, i) => `${(i / n * w).toFixed(1)},${(h - 2 - (x - lo) / sp * (h - 4)).toFixed(1)}`).join(" ");
  const kx = (r.line_k / n * w).toFixed(1);
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-label="group index around the pop"><line x1="${kx}" x2="${kx}" y1="0" y2="${h}" class="orgridl"/><polyline points="${pts}" fill="none" stroke="var(--s1)" stroke-width="1.6"/></svg>`;
}
function renderPopWatch(app) {
  const X = (DATA.themes || {}).popwatch;
  if (!X || !X.rows) { app.append($('<div class="card empty">Pop watch appears after the next data run.</div>')); return; }
  app.append(liveBar());
  UI.pw = UI.pw || { st: lsGet("pwState", "pulling_back"), rs: lsGet("pwRs", "all"), by: lsGet("pwBy", "pull") };
  const U = UI.pw, live = liveActive(), E = X.evidence || {};
  const STN = { running: ["Still running", "sow-breakout"], pulling_back: ["Pulling back", "sow-nuzzle"], gave_back: ["Gave it back", "sow-extended"] };
  const liveMove = (g) => { const v = g.names.length ? g.names : []; const L = (((DATA.themes.oracle || {}).subs || {})[g.g] || {}).members || v.map(x => x.t);
    const ch = L.map(t => liveRow(t)).filter(r => r && r.chg != null).map(r => r.chg); return live && ch.length ? ch.reduce((a, b) => a + b, 0) / ch.length : null; };
  // Nov 4 (Adam's strategy: "sort by the greatest deviation from off post-pop high" — CROs hot two weeks ago, cooled, cheap now)
  const SORTS = { pull: (a, b) => (a.off_adr ?? 0) - (b.off_adr ?? 0), rel: (a, b) => (b.rel ?? -9) - (a.rel ?? -9), new: (a, b) => a.ago - b.ago };
  const rows = X.rows.filter(r => (U.st === "all" || r.state === U.st) && (U.rs === "all" || (r.rel || 0) >= 0)).sort(SORTS[U.by] || SORTS.pull);
  const cnt = (k) => X.rows.filter(r => k === "all" || r.state === k).length;
  const head = $(`<section class="card orhead"><h2>Pop watch <span class="meta">· sub-themes that popped in the last ${X.days} sessions, kept here while they cool off · ${shortDate(X.date)} close</span></h2>
    <div class="filters"></div>
    <div class="meta orsub"><b>Pop</b> = the same rule as the live Runners alert, on the close: 75%+ of the group up, the average member up 1.25+ of its own daily ranges,
    3+ points better than SPY, on 1.2× normal dollar volume. <b>Pulling back</b> = off its post-pop high but still above the pop day's open. <b>Vs SPY since</b> = how the group did
    against SPY after the pop day closed (above 0 = it held its relative strength). Names = its RS 70+ uptrend stocks; a tag shows when one is into the 9/21 EMAs, the Lined-up buys entry.</div>
    ${E.after_pop ? `<div class="meta oraccnote"><b>What the test says</b> (${E.from} to ${E.to}, ${E.pops} pops, Lined-up trigger rule: buy the break of the dip-day high, stop the dip low ≤ 1 ADR, 20 sessions):
      first 9/21 dips 3–${X.days} sessions after a pop made <b>${num(E.after_pop.R, 2)}R</b> a trade (n ${E.after_pop.n}), the same as dips in groups with no pop (${num(E.no_pop.R, 2)}R, n ${E.no_pop.n});
      groups still beating SPY since the pop ${num(E.held_rs.R, 2)}R vs ${num(E.lost_rs.R, 2)}R (t ${E.t_held ?? "–"}, not significant). So the pop doesn't add an edge of its own, but it doesn't hurt:
      this list is a memory so a strong group's pullback isn't missed, and the dip entry is the same tested setup as Lined-up buys. Both halves: ${num(E.after_pop.h1, 2)}R / ${num(E.after_pop.h2, 2)}R (2nd half lost, like every dip setup).</div>` : ""}
    ${(X.live_today || []).length ? `<div class="oraccnote"><b>Popping today (live alert, joins the list tonight):</b> ${X.live_today.map(r => `<b>${esc(r.g)}</b> <span class="meta">${pct(r.avg, 1)} · ${esc(r.top)}</span>`).join(" · ")}</div>` : ""}</section>`);
  const f = head.querySelector(".filters"), save = () => { lsSet("pwState", U.st); lsSet("pwRs", U.rs); lsSet("pwBy", U.by); try { delete AUTOSORT[Object.keys(AUTOSORT).find(k => k.includes("Pop watch")) || ""]; } catch (e) {} rerenderPanel(); };
  f.append(chips("State", [["pulling_back", `Pulling back <small>${cnt("pulling_back")}</small>`], ["running", `Still running <small>${cnt("running")}</small>`], ["gave_back", `Gave it back <small>${cnt("gave_back")}</small>`], ["all", `All <small>${cnt("all")}</small>`]], U, "st", save));
  f.append(chips("Sort", [["pull", "Most pulled back (in ADRs)"], ["rel", "Best vs SPY since the pop"], ["new", "Newest pop"]], U, "by", save));
  f.append(chips("Relative strength", [["all", "Any"], ["held", "Still beating SPY since the pop"]], U, "rs", save));
  app.append(head);
  const tagFor = (n) => { const s = lineupState(n); return s.zone ? `${s.over ? '<span class="tg sow-breakout">Over the trigger</span>' : '<span class="tg sow-nuzzle">Into the 9/21</span>'} ${lineupLocTag(s)}` : s.near ? '<span class="tg">Near the EMAs</span>' : lineupLocTag(s); };
  const card = $(`<section class="card ortable"><div class="head"><h2>${rows.length} group${rows.length === 1 ? "" : "s"} <span class="meta">· ${{ pull: "most pulled back first (distance off the post-pop high in the group's own daily ranges)", rel: "best vs SPY since the pop first", new: "newest pop first" }[U.by] || ""} · click a ticker for details</span></h2><button class="xopen pwtv">⬇ TradingView</button></div>
    <div class="scroll"><table class="grid"><thead><tr><th class="l">Sub-theme</th><th>Popped</th><th>Pop day</th><th class="l">State</th><th title="Group index vs its high since the pop">Off post-pop high</th><th>Vs SPY since</th>
    <th>Strength</th>${live ? "<th>Today</th>" : ""}<th class="l">Around the pop</th><th class="l">Its leaders (RS 70+ uptrend) · where they sit vs the 9/21 EMAs</th></tr></thead><tbody>
    ${rows.map(r => { const [sl, sc] = STN[r.state]; const lm = liveMove(r);
      return `<tr><td class="l"><b>${esc(r.g)}</b><small class="meta" style="display:block">${r.n} stocks${r.pops > 1 ? ` · popped ${r.pops}× in ${X.days} sessions` : ""}</small></td>
      <td class="num" data-v="${-r.ago}">${shortDate(r.pop)}<small class="meta" style="display:block">${r.ago ? r.ago + " sessions ago" : "last session"}</small></td>
      <td class="num g2">${pct(r.pop_r, 1)}</td><td class="l"><span class="tg ${sc}">${sl}</span></td>
      <td class="num" data-v="${r.off_adr ?? 0}">${pct(r.off_pk, 1)}${r.off_adr != null ? `<small class="meta" style="display:block">${Math.abs(r.off_adr).toFixed(1)} ADR</small>` : ""}</td>
      <td class="num ${tint(r.rel, 0.04)}">${pct(r.rel, 1)}</td><td class="num">${r.strength == null ? "–" : Math.round(r.strength)}</td>${live ? `<td class="num ${tint(lm, 0.02)}">${pct(lm, 1)}</td>` : ""}
      <td class="l">${popSpark(r)}</td>
      <td class="l">${r.names.length ? r.names.slice(0, 8).map(n => `<div class="pwn"><a href="#" class="tkl" data-t="${esc(n.t)}"><b>${esc(n.t)}</b></a> <small class="meta">RS ${n.rs ?? "–"} · ${pct(n.since, 0)} since</small> ${tagFor(n)}</div>`).join("") : '<span class="meta">no RS 70+ uptrend member right now</span>'}</td></tr>`; }).join("")}
    </tbody></table></div></section>`);
  card.querySelector(".pwtv").addEventListener("click", () => tsDownload("pop-watch", rows.map(r => ({ name: "Pop watch - " + r.g, ticks: r.names.map(n => n.t) }))));
  app.append(card);
}
// Nov 4 (Adam: "a place to see just the best sub-themes by RS over different time periods"): Groups → RS ranks = every sub-theme (or theme)
// with the median RS (1–99) of its stocks for each RS period side by side (live during the session), plus its rank on each period.
// Click a period column (or the Rank by chip) to rank by it. Descriptive.
function renderRsRanks(app) {
  const T = getT();
  if (!T || !T.stocks) { app.append($('<div class="card empty">Appears after the next data run.</div>')); return; }
  app.append(liveBar());
  UI.rr = UI.rr || { view: lsGet("rrView", "sub"), by: lsGet("rrBy", "rs5d"), min: lsGet("rrMin", "4"), q: "" };
  const U = UI.rr, P = Object.keys(RS_PER), SR = Object.fromEntries(T.stocks.map(s => [s.t, s]));
  if (!RS_PER[U.by]) U.by = "rs5d";
  const med = (v) => { v = v.filter(x => x != null).sort((a, b) => a - b); if (!v.length) return null; const m = v.length >> 1; return v.length % 2 ? v[m] : Math.round((v[m - 1] + v[m]) / 2); };
  const groups = (U.view === "sub" ? T.subthemes || [] : T.themes || []).map(g => {
    const mem = (g.members || []).filter(t => SR[t] && SR[t].is_stock !== false);
    const r = { name: g.theme, group: g.group || "", n: mem.length, strength: g.strength, members: mem };
    P.forEach(k => { r[k] = med(mem.map(t => SR[t][k])); });
    return r;
  }).filter(r => r.n >= +U.min);
  P.forEach(k => { const o = groups.filter(r => r[k] != null).sort((a, b) => b[k] - a[k]); o.forEach((r, i) => { r[k + "_rk"] = i + 1; }); });
  const q = (U.q || "").trim().toLowerCase();
  const rows = groups.filter(r => !q || r.name.toLowerCase().includes(q) || r.group.toLowerCase().includes(q) || r.members.some(t => t.toLowerCase() === q))
    .sort((a, b) => (b[U.by] ?? -1) - (a[U.by] ?? -1));
  const lab = (k) => RS_PER[k][0].replace(" (RS Rating)", "");
  const card = $(`<section class="card ortable rrcard"><div class="head"><h2>RS ranks · ${U.view === "sub" ? "sub-themes" : "themes"} <span class="meta">· median RS (1–99) of each group's stocks for every period, ranked by <b>${esc(lab(U.by))}</b> · ${rows.length} groups${liveActive() ? " · live" : ` · ${shortDate(T.date)} close`}</span></h2>
    <button class="xopen rrtv">⬇ TradingView</button></div>
    <div class="filters" style="display:flex;flex-wrap:wrap;gap:8px;margin:6px 0"></div>
    <div class="meta" style="margin:0 0 6px">RS for a period = where a stock's return over that period ranks against every liquid stock (99 = top 1%). The group number is the middle stock's,
      so one runner can't carry it. The small number under each value is the group's rank on that period. Reading across a row shows whether a group is getting stronger (short periods higher than long) or fading.</div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">${U.view === "sub" ? "Sub-theme" : "Theme"}</th><th>Stocks</th><th>Strength</th>
      ${P.map(k => `<th class="rrh${k === U.by ? " orsel" : ""}" data-k="${k}" style="cursor:pointer" title="Rank by ${esc(lab(k))}">RS<small>${esc(lab(k))}</small></th>`).join("")}<th class="l">Top stocks on ${esc(lab(U.by))}</th></tr></thead><tbody>
    ${rows.map((r, i) => `<tr><td class="num">${i + 1}</td><td class="l"><b>${esc(r.name)}</b>${r.group ? `<small class="meta" style="display:block">${esc(r.group)}</small>` : ""}</td><td class="num">${r.n}</td>
      <td class="num">${r.strength == null ? "–" : Math.round(r.strength)}</td>
      ${P.map(k => `<td class="num ${rsTint(r[k])}${k === U.by ? " orsel" : ""}" data-v="${r[k] ?? -1}">${r[k] ?? "–"}<small class="meta" style="display:block">#${r[k + "_rk"] ?? "–"}</small></td>`).join("")}
      <td class="l">${r.members.slice().sort((a, b) => (SR[b][U.by] ?? -1) - (SR[a][U.by] ?? -1)).slice(0, 5).map(t => `<a href="#" class="tkl" data-t="${esc(t)}">${esc(t)}</a> <small class="meta">${SR[t][U.by] ?? "–"}</small>`).join(" · ")}</td></tr>`).join("")}
    </tbody></table></div></section>`);
  const f = card.querySelector(".filters"), save = () => { lsSet("rrView", U.view); lsSet("rrBy", U.by); lsSet("rrMin", U.min); rerenderPanel(); };
  f.append(chips("View", [["sub", "Sub-themes"], ["theme", "Themes"]], U, "view", save));
  f.append(chips("Rank by", P.map(k => [k, esc(lab(k))]), U, "by", save));
  f.append(chips("Size", [["3", "3+ stocks"], ["4", "4+ stocks"], ["6", "6+ stocks"]], U, "min", save));
  const qi = $(`<input type="search" class="orq" placeholder="Find a group or ticker" aria-label="Find">`); qi.value = U.q || ""; let qt = null;
  qi.addEventListener("input", () => { clearTimeout(qt); qt = setTimeout(() => { U.q = qi.value; rerenderPanel(); const n = PQ(".rrcard .orq"); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
  f.append(qi);
  card.querySelectorAll(".rrh").forEach(th => th.addEventListener("click", (e) => { e.stopPropagation(); U.by = th.dataset.k; save(); }));
  card.querySelector("table").dataset.ownSort = "1";
  card.querySelector(".rrtv").addEventListener("click", () => tsDownload("rs-ranks-" + U.by, rows.slice(0, 15).map(r => ({ name: "RS " + lab(U.by) + " - " + r.name, ticks: r.members.slice().sort((a, b) => (SR[b][U.by] ?? -1) - (SR[a][U.by] ?? -1)) }))));
  app.append(card);
}
// Nov 5 (Adam, after a Lance Breitstein transcript on in-play stocks: "Let's have In Play under the stocks tab"): Stocks → In Play =
// DATA.themes.inplay (breadth/inplay.py): every liquid stock with news (gap ≥ max(3%, 1 ADR) on 2.5x vol), a fresh breakout / breakdown
// on 1.5x vol, a 2-ADR range day on 2x vol, or an IPO (< 120 sessions) in the last 5 sessions. Live session: adds "today" from the Google
// sheet (move ≥ 2 ADRs, or gap ≥ max(3%, 1 ADR) with paced volume ≥ 2x) using `pool` [adr, v50, sub]; before the open: Yahoo gaps.
const IP_KIND = { earnings: "Earnings", news: "News gap", breakout: "52-wk high", base: "Base breakout", breakdown: "Breakdown", range: "Range day", ipo: "IPO", today: "Today" };
function renderInPlay(app) {
  const c = nyClock(); if (typeof PM !== "undefined" && !PM && !PM_ERR && c.mins < 0 && c.mins > -330) fetchPM();
  const S = liveActive() ? "live" : (typeof PM !== "undefined" && PM && PM.date === etToday() ? "pre" : null);
  if (S !== "pre") return renderInPlayBody(app, S);
  ROWS_OVERRIDE = pmRows();
  try { return renderInPlayBody(app, S); } finally { ROWS_OVERRIDE = null; }
}
function renderInPlayBody(app, S) {
  const X = (DATA.themes || {}).inplay;
  if (!X || !X.rows) { app.append($('<div class="card empty">The In Play list appears after the next data run.</div>')); return; }
  app.append(S === "pre" ? orSessionBar("pre") : liveBar());
  UI.ip = UI.ip || { why: lsGet("ipWhy", "all"), dir: lsGet("ipDir", "all"), when: lsGet("ipWhen", "5"), rs: lsGet("ipRs", "any"), sort: lsGet("ipSort", "best"), q: "" };
  const U = UI.ip, clk = nyClock(), pace = S === "live" ? volPace(Math.min(390, clk.mins)) : null;
  // today's read per stock (live: Google; pre: Yahoo)
  const todayOf = (t) => {
    if (!S) return null;
    const L = liveRow(t), P = X.pool[t]; if (!L) return null;
    const adr = P ? P[0] : null, v50 = P ? P[1] : null;
    const rv = S === "live" && pace && v50 && L.volume ? L.volume / (v50 * pace) : null;
    const gap = S === "pre" ? L.chg : L.gap;   // before the open the whole move is the gap
    const mvA = adr ? Math.abs(L.chg) / adr : null, gapBig = gap != null && adr && Math.abs(gap) >= Math.max(0.03, adr);
    const pmOk = S !== "pre" || (L.bars == null || L.bars >= 6);
    const hot = pmOk && ((mvA != null && mvA >= 2) || (gapBig && (S === "pre" || (rv != null && rv >= 2))));
    return { chg: L.chg, gap, rv, mvA, hot };
  };
  const byT = new Map(X.rows.map(r => [r.t, r]));
  const TOPG = new Set(X.top_groups || []);
  const L0 = (t) => { const L = liveRow(t); return L && L.price != null ? L.price : null; };
  const stockBy = new Map((DATA.themes.stocks || []).map(x => [x.t, x]));
  const live = [];
  if (S) Object.keys(X.pool).forEach(t => {
    const d = todayOf(t); if (!d || !d.hot) return;
    const why = { k: "today", ago: -1, txt: `${pct(d.chg, 1)}${d.gap != null && S === "live" ? ` (gap ${pct(d.gap, 1)})` : ""}${d.mvA != null ? ` = ${d.mvA.toFixed(1)} ADRs` : ""}${d.rv ? ` on ${d.rv.toFixed(1)}x paced vol` : ""}` };
    const r0 = byT.get(t);
    const spikeNow = (d.gap != null && d.gap >= 0.10) || (d.chg != null && d.chg >= 0.20);
    if (r0) { const rw = r0.rank_why || [], add = spikeNow && !rw.includes("-Spike");
      live.push({ ...r0, why: [why, ...r0.why], kinds: ["today", ...r0.kinds], ago: -1, _t: d, rank: (r0.rank || 0) - (add ? 1 : 0), rank_why: add ? [...rw, "-Spike"] : rw }); }
    else { const s = stockBy.get(t) || {}, P = X.pool[t], sub = s.sub || P[2], px = L0(t), off = P[3] && px ? px / P[3] - 1 : null, rk = [];
      if (sub && TOPG.has(sub)) rk.push("+Leading group");
      if (off != null && off >= -0.15) rk.push("+Near 52-wk high");
      if (spikeNow) rk.push("-Spike");
      if (P[0] > 0.10) rk.push("-ADR > 10%");
      if (off != null && off <= -0.30) rk.push("-30%+ off high");
      live.push({ t, name: s.name || "", sub, rs: s.rsr != null ? Math.round(s.rsr) : null, adr: P[0] * 100, why: [why], kinds: ["today"], ago: -1, score: 0, on: [], _t: d, dir: d.chg > 0 ? "up" : "down",
        rank: rk.reduce((n, x) => n + (x[0] === "+" ? 1 : -1), 0), rank_why: rk }); }
  });
  const liveSet = new Set(live.map(r => r.t));
  let rows = [...live.sort((a, b) => Math.abs(b._t.mvA || 0) - Math.abs(a._t.mvA || 0)), ...X.rows.filter(r => !liveSet.has(r.t))];
  // Nov 7 (Adam: "score the in play so it's sorted with the best at the top"): Best first = ranking score (inplay.RANK), then newest
  if (U.sort !== "new") rows.sort((a, b) => (b.rank || 0) - (a.rank || 0) || a.ago - b.ago || (b.score || 0) - (a.score || 0) || (b.rs || 0) - (a.rs || 0));
  else rows.sort((a, b) => a.ago - b.ago || (b.score || 0) - (a.score || 0));
  const q = (U.q || "").trim().toLowerCase();
  const whySet = new Set(String(U.why).split(","));
  const RSMIN = { any: 0, r70: 70, r80: 80, r90: 90 };
  const pass = (r, skip) => (skip === "why" || whySet.has("all") || r.kinds.some(k => whySet.has(k === "earnings" ? "news" : k)))
    && (skip === "dir" || U.dir === "all" || (r._t ? (r._t.chg > 0 ? "up" : "down") : r.dir) === U.dir)
    && (skip === "when" || U.when === "5" || r.ago <= (U.when === "today" ? -1 : 0))
    && (r.rs == null ? U.rs === "any" : r.rs >= RSMIN[U.rs])
    && (!q || r.t.toLowerCase().startsWith(q) || (r.name || "").toLowerCase().includes(q) || (q.length >= 3 && (r.sub || "").toLowerCase().includes(q)));
  const shown = rows.filter(r => pass(r));
  // Nov 7, 2026 (speed): draw the top IP_PAGE rows; "Show all" draws the rest (738 rows took ~1.5 s to lay out)
  const IP_PAGE = 120, drawn = U.all || q ? shown : shown.slice(0, IP_PAGE);
  const cnt = (k) => rows.filter(r => pass(r, "why") && r.kinds.some(x => (x === "earnings" ? "news" : x) === k)).length;
  const dayLbl = (w) => w.ago < 0 ? (S === "pre" ? "pre-mkt" : "today") : w.ago === 0 ? shortDate(X.date) : shortDate(w.date);
  const whyCell = (r) => r.why.slice(0, 3).map(w => `<span class="p3chip ipk-${w.k}" title="${esc(w.txt)}">${esc(w.k === "today" && S === "pre" ? "Pre-market" : IP_KIND[w.k])}</span> <small class="meta">${esc(dayLbl(w))}: ${esc(w.txt)}</small>`).join("<br>") + (r.why.length > 3 ? `<br><small class="meta">+${r.why.length - 3} more</small>` : "");
  const card = $(`<section class="card ortable ipcard"><div class="head"><h2>In Play <span class="meta">· ${shown.length} of ${rows.length} · something is happening: news, a breakout / breakdown, a big-range day or a new listing in the last 5 sessions${S ? (S === "pre" ? " + pre-market gaps" : " + today, live") : ""} · $5+, $10M+ a day · through ${shortDate(X.date)} close</span></h2>
    <button class="xopen iptv">⬇ TradingView</button></div><div class="filters" style="display:flex;flex-wrap:wrap;gap:8px;margin:6px 0"></div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">Ticker</th><th title="Ranking score: +1 leading group, +1 within 15% of the 52-wk high; −1 spike, −1 ADR over 10%, −1 30%+ off the high">Score</th><th class="l">Sub-theme</th><th class="l">Why it's in play</th><th title="RS Rating">RS</th><th title="Average daily range, 20 sessions">ADR</th>
      ${S ? `<th>${S === "pre" ? "Pre-mkt" : "Today"}</th>${S === "live" ? '<th title="Volume so far vs the 50-day average, paced for the time of day">Rel vol<small> paced</small></th>' : ""}` : ""}
      <th title="Last official session">${shortDate(X.date)}</th><th>5D</th><th title="Biggest volume vs the 50-day average in the 5 sessions">Max rel vol</th><th>Off high</th><th title="Average dollar volume a day">$ / day</th><th class="l">Next earnings</th><th class="l">On these lists</th></tr></thead><tbody>
    ${drawn.map((r, i) => { const d = r._t || (S ? todayOf(r.t) : null); return `<tr><td class="num">${i + 1}</td><td class="l"><a href="#" class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a><small class="meta" style="display:block">${esc(r.name || "")}</small></td>
      <td class="l" data-v="${r.rank ?? -9}" style="white-space:nowrap"><b class="${(r.rank || 0) > 0 ? "up" : (r.rank || 0) < 0 ? "dn" : ""}">${(r.rank || 0) > 0 ? "+" : ""}${r.rank ?? 0}</b>${(r.rank_why || []).map(x => `<small class="meta" style="display:block;color:${x[0] === "+" ? "var(--pos)" : "var(--neg)"}">${esc(x.slice(1))}</small>`).join("")}</td>
      <td class="l">${esc(r.sub || "–")}</td><td class="l">${whyCell(r)}</td><td class="num">${r.rs ?? "–"}</td><td class="num">${r.adr == null ? "–" : (+r.adr).toFixed(1) + "%"}</td>
      ${S ? `<td class="num ${tint(d && d.chg, 0.04)}">${d ? pct(d.chg, 1) : "–"}</td>${S === "live" ? `<td class="num">${d && d.rv ? d.rv.toFixed(1) + "×" : "–"}</td>` : ""}` : ""}
      <td class="num ${tint(r.d1, 0.04)}">${pct(r.d1, 1)}</td><td class="num ${tint(r.d5, 0.08)}">${pct(r.d5, 1)}</td><td class="num">${r.rvmax == null ? "–" : r.rvmax.toFixed(1) + "×"}</td>
      <td class="num">${pct(r.off_hi, 1)}</td><td class="num">${r.dvol == null ? "–" : "$" + Math.round(r.dvol) + "M"}</td><td class="l">${r.earn_next ? shortDate(r.earn_next) : ""}</td>
      <td class="l">${(r.on || []).map(x => `<span class="p3chip">${esc(x)}</span>`).join(" ")}</td></tr>`; }).join("") || `<tr><td class="l meta" colspan="15">Nothing matches these filters.</td></tr>`}
    </tbody></table></div>
    ${drawn.length < shown.length ? `<p style="margin:8px 0 0"><button class="xopen ipall">Show all ${shown.length} (top ${drawn.length} shown; sorting a column sorts the rows shown)</button></p>` : ""}
    <p class="meta" style="margin:8px 0 0"><b>The three reasons</b> (Lance Breitstein's "broken slot machines"): <b>news</b> = a gap of at least 3% and 1 ADR on 2.5× normal volume (Earnings when the catalyst agent has a report that day); <b>technical</b> = a fresh close above the 52-week high, or out of a tight base (40 sessions within 6 ADRs), on 1.5× volume, breakdowns mirrored; <b>volatility</b> = a day's range of 2+ ADRs on 2× volume, or a listing under 120 sessions old.${S === "live" ? " <b>Today</b> = moving 2+ ADRs, or gapping ≥ 3% and 1 ADR with paced volume ≥ 2×." : S === "pre" ? " <b>Pre-market</b> = moving 2+ ADRs, or a gap ≥ 3% and 1 ADR, on steady trading (6+ active 5-minute bars)." : ""}
    <b>Score</b> (Best first): +1 its sub-theme is in the top third on 63-day return, +1 within 15% of the 52-week high; −1 a spike in the last 5 sessions (gap 10%+, day +20%+ or 20× volume), −1 ADR over 10%, −1 30%+ below the high. Built only from traits that held in both halves of the last year (in-play stocks, next open → 10 sessions): +2 did +1.2% vs SPY (56% up), −3 did −18.9% (22% up). A sorting aid, not yet a proven buy signal (card R-2026-11-07-inplay-score). <b>Where to look, not a buy signal:</b> on our data, more action alone hasn't been a swing edge (record-volume up days lagged SPY about 5% over 10 sessions; EPs without a catalyst check lost). Use it to pick which charts to open, then apply your setups. A test of "same setup, in play vs not" is queued.</p></section>`);
  const f = card.querySelector(".filters");
  const ipall = card.querySelector(".ipall"); if (ipall) ipall.addEventListener("click", () => { U.all = true; rerenderPanel(); });
  const save = () => { lsSet("ipWhy", U.why); lsSet("ipDir", U.dir); lsSet("ipWhen", U.when); lsSet("ipRs", U.rs); lsSet("ipSort", U.sort); rerenderPanel(); };
  f.append(chipsMulti("Why", [["all", "All"], ...(S ? [["today", `${S === "pre" ? "Pre-market" : "Today"} <small>${cnt("today")}</small>`]] : []), ["news", `News gap <small>${cnt("news")}</small>`], ["breakout", `52-wk high <small>${cnt("breakout")}</small>`], ["base", `Base breakout <small>${cnt("base")}</small>`], ["breakdown", `Breakdown <small>${cnt("breakdown")}</small>`], ["range", `Range day <small>${cnt("range")}</small>`], ["ipo", `IPO <small>${cnt("ipo")}</small>`]], U, "why", save));
  f.append(chips("Direction", [["all", "Both"], ["up", "Up"], ["down", "Down"]], U, "dir", save));
  f.append(chips("When", [["5", "Last 5 sessions"], ["last", `${shortDate(X.date)} or later`], ...(S ? [["today", S === "pre" ? "Pre-market only" : "Today only"]] : [])], U, "when", save));
  f.append(chips("RS", [["any", "Any RS"], ["r70", "70+"], ["r80", "80+"], ["r90", "90+"]], U, "rs", save));
  f.append(chips("Sort", [["best", "Best first"], ["new", "Newest first"]], U, "sort", save));
  const qi = $(`<input type="search" class="orq" placeholder="Find a ticker, company or sub-theme" aria-label="Find">`); qi.value = U.q || ""; let qt = null;
  qi.addEventListener("input", () => { clearTimeout(qt); qt = setTimeout(() => { U.q = qi.value; rerenderPanel(); const n = PQ(".ipcard .orq"); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
  f.append(qi);
  card.querySelector(".iptv").addEventListener("click", () => tsDownload("in-play", [{ name: "In play", ticks: shown.map(r => r.t) }]));
  app.append(card);
}
// Nov 5 (Adam: "a separate tab for AI Revenue Setups where we look for all these stocks coming back into EMAs"): Stocks → AI Revenue =
// DATA.themes.airev (breadth/airev.py): AI Monetizers pool (verified AI revenue line) + the two AI software themes + rewarded software / IT
// reports in the last 20 sessions, each run through the Lined-up buys test (`lineupState`: in the 9/21 EMAs → buy over yesterday's high,
// stop the dip low, max 1 ADR), live from the Google sheet during the session.
const AIR_SRC = { verified: ["Verified AI revenue", "sow-breakout"], theme: ["AI theme", "sow-riding"], services: ["AI services (indirect)", "sow-pop"], report: ["Rewarded report", "sow-nuzzle"] };
function renderAIRev(app) {
  const X = (DATA.themes || {}).airev;
  if (!X || !X.rows) { app.append($('<div class="card empty">The AI Revenue list appears after the next data run.</div>')); return; }
  app.append(liveBar());
  UI.air = UI.air || { show: lsGet("airShow", "ema"), src: lsGet("airSrc", "all"), kind: lsGet("airKind", "all"), trend: lsGet("airTrend", "up"), rs: lsGet("airRs", "any"), grp: lsGet("airGrp", "any") };
  const U = UI.air, live = liveActive();
  const RK = { over: 0, zone: 1, near: 2 };
  const all = X.rows.map(r => {
    const s = lineupState(r), L = live ? liveRow(r.t) : null;
    const rep = L && L.gap != null && r.adr && Math.abs(L.gap) >= Math.max(0.03, r.adr) ? L.gap : null;
    return { ...s, repToday: rep };
  });
  const srcSet = new Set(String(U.src).split(","));
  const RSMIN = { any: 0, r70: 70, r80: 80 };
  const pass = (r, skip) => (skip === "show" || U.show === "all" || (U.show === "ema" ? (r.st === "over" || r.st === "zone") : r.st != null))
    && (srcSet.has("all") || r.src.some(k => srcSet.has(k))) && (U.kind === "all" || r.kind === U.kind)
    && (U.trend === "all" || r.up) && ((r.rs || 0) >= RSMIN[U.rs]) && (U.grp === "any" || r.signal === "buy");
  const rows = all.filter(r => pass(r)).sort((a, b) => ((RK[a.st] ?? 9) - (RK[b.st] ?? 9)) || ((b.precise ? 1 : 0) - (a.precise ? 1 : 0)) || ((b.rs || 0) - (a.rs || 0)));
  const cnt = (v) => all.filter(r => { const o = U.show; U.show = v; const ok = pass(r); U.show = o; return ok; }).length;
  const stTag = (r) => r.st === "over" ? '<span class="tg sow-breakout"><b>Over the trigger</b></span>' : r.st === "zone" ? '<span class="tg sow-nuzzle">In the EMAs</span>'
    : r.st === "near" ? '<span class="tg sow-riding">Near (1 ADR above)</span>' : '<span class="meta">not in the EMAs</span>';
  const why = (r) => r.src.map(k => `<span class="tg ${AIR_SRC[k][1]}" title="${esc(k === "verified" ? r.ai_note : k === "report" && r.report ? "rewarded report " + r.report.date : "")}">${AIR_SRC[k][0]}</span>`).join(" ")
    + (r.src.includes("verified") && r.ai_in === false ? ` <small class="meta" title="${esc(r.ai_why)}">market says not yet</small>` : "")
    + (r.repToday != null ? ` <span class="tg ${r.repToday > 0 ? "sow-breakout" : "sow-extended"}">gap ${pct(r.repToday, 1)} today</span>` : "");
  const card = $(`<section class="card ortable aircard"><div class="head"><h2>AI Revenue setups <span class="meta">· ${rows.length} of ${all.length} · companies showing AI revenue, pulling back into their 9 / 21 EMAs · ${live ? "live" : shortDate(X.date) + " close"}</span></h2>
    <button class="xopen airtv">⬇ TradingView</button></div><div class="filters" style="display:flex;flex-wrap:wrap;gap:8px;margin:6px 0"></div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">Ticker</th><th class="l">Why it's here</th><th class="l">Setup</th><th title="Buy over yesterday's high">Buy over</th><th title="Dip low, max 1 ADR under the trigger">Stop</th><th>Risk</th><th title="ADRs from price to the trigger">To trigger</th>
      ${live ? "<th>Today</th>" : ""}<th>RS</th><th>5D</th><th>Off high</th><th class="l">Group (lifecycle)</th><th class="l">Last report</th><th class="l">Next earnings</th></tr></thead><tbody>
    ${rows.map((r, i) => `<tr><td class="num">${i + 1}</td><td class="l"><a href="#" class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a>${r.up ? "" : ' <small class="meta" title="21 EMA not above a rising 50">no uptrend</small>'}<small class="meta" style="display:block">${esc(r.name || "")}</small></td>
      <td class="l">${why(r)}${r.ai_note ? `<small class="meta" style="display:block;max-width:340px">${esc(r.ai_note)}</small>` : ""}</td>
      <td class="l">${stTag(r)}${r.d9 != null ? " " + lineupLocTag(r) : ""}</td>
      <td class="num">${r.trig ? "$" + r.trig.toFixed(2) : "–"}</td><td class="num">${r.stop ? "$" + r.stop.toFixed(2) : "–"}</td><td class="num">${r.risk == null ? "–" : (r.risk * 100).toFixed(1) + "%"}</td>
      <td class="num">${r.toTrig == null ? "–" : r.toTrig.toFixed(1)}</td>${live ? `<td class="num ${tint(r.chg, 0.03)}">${pct(r.chg, 1)}</td>` : ""}
      <td class="num">${r.rs ?? "–"}</td><td class="num ${tint(r.d5, 0.06)}">${pct(r.d5, 1)}</td><td class="num">${pct(r.off_hi, 1)}</td>
      <td class="l">${esc(r.g || "–")}<small class="meta" style="display:block">${r.signal === "buy" ? "<b>BUY</b> · " : ""}${esc(r.stage || "")}${r.pop ? ` · popped ${r.pop.ago} sessions ago` : ""}</small></td>
      <td class="l">${r.report ? `${shortDate(r.report.date)} <span class="${r.report.move > 0 ? "up" : "dn"}">${pct(r.report.move, 1)}</span><small class="meta"> · since ${pct(r.report.since, 0)}</small>` : ""}</td>
      <td class="l">${r.earn ? shortDate(r.earn) : ""}</td></tr>`).join("") || `<tr><td class="l meta" colspan="15">Nothing matches these filters.</td></tr>`}
    </tbody></table></div>
    <p class="meta" style="margin:8px 0 0"><b>Who's on it:</b> <b>Verified AI revenue</b> = the AI Monetizers pool (a company that reports an AI revenue number; "market says not yet" = its last big report was sold) · <b>AI theme</b> = Enterprise AI SaaS / AI Monetizers theme members · <b>AI services (indirect)</b> = consultants and IT services firms paid to build and run AI for clients (IT Services & Consulting, India IT Services, Defense IT) · <b>Rewarded report</b> = a software or IT services stock that gapped up 3%+ on 2.5× volume after a report in the last 20 sessions (the AI angle isn't checked: read the report). <b>The setup</b> is the Lined-up buys rule: a dip into the 9 / 21 EMAs, buy over yesterday's high, stop at the dip low (max 1 ADR). Its tested edge comes from the GROUP filter: in lifecycle <b>BUY</b> groups +0.85R a trade vs +0.11R elsewhere; "AI revenue" on its own isn't tested yet. Today's reporters join the list after tonight's close.</p></section>`);
  const f = card.querySelector(".filters");
  const save = () => { ["show", "src", "kind", "trend", "rs", "grp"].forEach(k => lsSet("air" + k[0].toUpperCase() + k.slice(1), U[k])); rerenderPanel(); };
  f.append(chips("Show", [["ema", `In the EMAs <small>${cnt("ema")}</small>`], ["near", `+ near <small>${cnt("near")}</small>`], ["all", `All <small>${cnt("all")}</small>`]], U, "show", save));
  f.append(chips("AI revenue", [["all", "Direct + indirect"], ["direct", "Direct (sells AI)"], ["indirect", "Indirect (builds AI for clients)"]], U, "kind", save));
  f.append(chipsMulti("Source", [["all", "All"], ["verified", "Verified AI revenue"], ["theme", "AI theme"], ["services", "AI services"], ["report", "Rewarded report"]], U, "src", save));
  f.append(chips("Trend", [["up", "Uptrend only"], ["all", "Any"]], U, "trend", save));
  f.append(chips("RS", [["any", "Any RS"], ["r70", "70+"], ["r80", "80+"]], U, "rs", save));
  f.append(chips("Group", [["any", "Any group"], ["buy", "BUY groups (tested)"]], U, "grp", save));
  card.querySelector(".airtv").addEventListener("click", () => tsDownload("ai-revenue-setups", [{ name: "AI revenue setups", ticks: rows.map(r => r.t) }]));
  app.append(card);
  // Nov 5 (Adam couldn't find ACN: it was 1 ADR over its 9 EMA, so the "In the EMAs" view hid it): every other name on the list that passes the
  // filters is shown below, closest to its EMAs first, so nothing disappears.
  if (U.show !== "all") {
    const shown = new Set(rows.map(r => r.t));
    const wait = all.filter(r => !shown.has(r.t) && pass(r, "show")).sort((a, b) => { const k = (r) => r.d9 == null ? 99 : Math.min(Math.abs(r.d9), Math.abs(r.d21)); return k(a) - k(b); });
    if (wait.length) app.append($(`<section class="card ortable aircard"><div class="head"><h2>On the list · waiting for a pullback <span class="meta">· ${wait.length} · not in the 9 / 21 EMAs right now, closest first</span></h2></div>
      <div class="scroll"><table class="grid"><thead><tr><th class="l">Ticker</th><th class="l">Why it's here</th><th class="l">Where it is</th><th title="ADRs above (+) or below (−) the 9 EMA">vs 9 EMA</th><th title="ADRs vs the 21 EMA">vs 21 EMA</th>${live ? "<th>Today</th>" : ""}<th>RS</th><th>5D</th><th>Off high</th><th class="l">Group (lifecycle)</th><th class="l">Last report</th><th class="l">Next earnings</th></tr></thead><tbody>
      ${wait.map(r => `<tr><td class="l"><a href="#" class="tkl" data-t="${esc(r.t)}"><b>${esc(r.t)}</b></a><small class="meta" style="display:block">${esc(r.name || "")}</small></td><td class="l">${why(r)}</td>
        <td class="l">${r.d9 != null ? lineupLocTag(r) : ""}</td><td class="num">${r.d9 == null ? "–" : (r.d9 >= 0 ? "+" : "") + r.d9.toFixed(1)}</td><td class="num">${r.d21 == null ? "–" : (r.d21 >= 0 ? "+" : "") + r.d21.toFixed(1)}</td>
        ${live ? `<td class="num ${tint(r.chg, 0.03)}">${pct(r.chg, 1)}</td>` : ""}<td class="num">${r.rs ?? "–"}</td><td class="num ${tint(r.d5, 0.06)}">${pct(r.d5, 1)}</td><td class="num">${pct(r.off_hi, 1)}</td>
        <td class="l">${esc(r.g || "–")}<small class="meta" style="display:block">${r.signal === "buy" ? "<b>BUY</b> · " : ""}${esc(r.stage || "")}</small></td>
        <td class="l">${r.report ? `${shortDate(r.report.date)} <span class="${r.report.move > 0 ? "up" : "dn"}">${pct(r.report.move, 1)}</span>` : ""}</td><td class="l">${r.earn ? shortDate(r.earn) : ""}</td></tr>`).join("")}
      </tbody></table></div><p class="meta" style="margin:8px 0 0">A name moves to the table above when it pulls back into its 9 / 21 EMAs. Above its 9 EMA = extended, wait; under its 21 = the pullback went too deep for this setup.</p></section>`));
  }
}
// Nov 7, 2026 (Adam: "a tab dedicated to analyzing the themes that emerge starting from the beginning of the day 11/6 … money flow, EMAs etc.
// This date may change, but I want to anchor to a bottom where themes and/or leaders begin to emerge"): Groups → Since the bottom.
// breadth/emerge.py ships compact arrays; everything is computed here so the start date is a picker (last 25 sessions) and live prices
// extend it. Descriptive only — nothing is backtested and nothing moves the picks.
function emergeCalc(X, si) {
  const P = X.pre, D = X.days, a = si - 1, live = liveActive();
  const benchR = (b) => { const c = (X.bench || {})[b]; if (!c) return null; const lr = live ? liveRow(b) : null; return (lr ? lr.price : c[c.length - 1]) / c[a] - 1; };
  const spyR = benchR(X.bench.SPY ? "SPY" : Object.keys(X.bench)[0]);
  const S = {};
  for (const [t, x] of Object.entries(X.rows)) {
    const c = x.c, lr = live ? liveRow(t) : null;
    const cs = lr ? [...c, lr.price] : c, L = cs.length - 1;
    const dvAt = (i) => i < c.length ? x.dv[i - P] : (lr && lr.volume ? lr.price * lr.volume / 1e6 : null);
    if (!c[a] || !cs[L]) continue;
    const r = cs[L] / c[a] - 1;
    let pre = 0; for (let i = Math.max(0, a - 19); i <= a; i++) pre = Math.max(pre, c[i]);
    const dd = c[a] / pre - 1, rec = pre > c[a] * 1.003 ? (cs[L] - c[a]) / (pre - c[a]) : null;
    let [e9, e21, e50] = x.e, at = {};
    const K = [2 / 10, 2 / 22, 2 / 51];
    for (let i = P; i <= L; i++) {
      if (e9 != null) e9 += K[0] * (cs[i] - e9); if (e21 != null) e21 += K[1] * (cs[i] - e21); if (e50 != null) e50 += K[2] * (cs[i] - e50);
      if (i === a) at.a = { e9, e21, e50 }; if (i === L) at.L = { e9, e21, e50 };
    }
    if (a === P - 1) at.a = { e9: x.e[0], e21: x.e[1], e50: x.e[2] };
    let net = 0, tot = 0, upd$ = 0, nd = 0, upn = 0, hi = x.hs || 0, nh = null;
    for (let i = 0; i <= a; i++) hi = Math.max(hi, c[i]);
    for (let i = a + 1; i <= L; i++) {
      const sg = cs[i] > cs[i - 1] ? 1 : cs[i] < cs[i - 1] ? -1 : 0; if (sg > 0) upn++;
      if (nh == null && cs[i] > hi) nh = i; hi = Math.max(hi, cs[i]);
      const d = dvAt(i); if (d == null) continue; net += d * sg; tot += d; if (sg > 0) upd$ += d; nd++;
    }
    const bi = Math.min(Math.max(a + 1 - P, 0), x.b50.length - 1), base = x.b50[bi];
    S[t] = { t, x, r, rel: spyR == null ? null : (1 + r) / (1 + spyR) - 1, dd, rec, pre,
      a21: at.a && at.a.e21 != null ? c[a] > at.a.e21 : null, n21: at.L && at.L.e21 != null ? cs[L] > at.L.e21 : null,
      n50: at.L && at.L.e50 != null ? cs[L] > at.L.e50 : null, n9: at.L && at.L.e9 != null ? cs[L] > at.L.e9 : null,
      net, tot, up$: upd$, nd, base, pace: base && nd ? tot / nd / base : null, ups: (L - a) ? upn / (L - a) : null,
      nh, nhDate: nh == null ? null : (nh < D.length ? D[nh] : "today"), today: lr ? lr.chg : null, cs };
  }
  const nsess = Object.values(S)[0] ? Object.values(S)[0].cs.length - 1 - a : 0;
  const mean = (v) => v.length ? v.reduce((p, q) => p + q, 0) / v.length : null;
  const med = (v) => { v = v.filter(z => z != null && isFinite(z)).sort((p, q) => p - q); if (!v.length) return null; const m = v.length >> 1; return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2; };
  const share = (v) => { v = v.filter(z => z != null); return v.length ? v.filter(Boolean).length / v.length : null; };
  const group = (name, mem, parent) => {
    const m = mem.map(t => S[t]).filter(Boolean); if (m.length < 3) return null;
    const r = mean(m.map(s => Math.max(-0.5, Math.min(1, s.r))));
    const tot = m.reduce((p, s) => p + s.tot, 0), bas = m.reduce((p, s) => p + (s.base || 0) * s.nd, 0);
    const L0 = m[0].cs.length - 1, spark = [];
    for (let i = Math.max(0, a - 10); i <= L0; i++) spark.push(mean(m.map(s => s.cs[i] / s.x.c[a])));
    const td = m.map(s => s.today).filter(z => z != null);
    return { name, parent, n: m.length, r, rel: spyR == null ? null : (1 + r) / (1 + spyR) - 1, up: share(m.map(s => s.r > 0)),
      n21: share(m.map(s => s.n21)), a21: share(m.map(s => s.a21)), n50: share(m.map(s => s.n50)),
      net: m.reduce((p, s) => p + s.net, 0), pace: bas ? tot / bas : null, up$: tot ? m.reduce((p, s) => p + s.up$, 0) / tot : null,
      nh: m.filter(s => s.nh != null).length, dd: med(m.map(s => s.dd)), rec: med(m.map(s => s.rec)), spark, sk: Math.min(10, a),
      lead: m.slice().sort((p, q) => q.r - p.r).slice(0, 4), today: td.length ? mean(td) : null, members: m.map(s => s.t) };
  };
  const mk = (src, par) => Object.entries(src).map(([g, mem]) => group(g, mem, par ? (X.parent[g] || "") : "")).filter(Boolean);
  const score = (G) => {
    const pr = (k) => { const v = G.map(g => g[k] ?? -9).slice().sort((p, q) => p - q); return (x) => v.length > 1 ? v.filter(z => z < (x ?? -9)).length / (v.length - 1) : 0.5; };
    const W = [["rel", 0.35], ["up", 0.15], ["n21", 0.15], ["up$", 0.2], ["nhs", 0.15]];
    G.forEach(g => { g.nhs = g.nh / g.n; });
    const F = W.map(([k, w]) => [k, w, pr(k)]);
    G.forEach(g => { const raw = 100 * F.reduce((p, [k, w, f]) => p + w * f(g[k]), 0); g.score = Math.round(50 + (raw - 50) * Math.min(1, g.n / 8)); });   // groups under 8 stocks shrunk toward 50
    return G;
  };
  const all = Object.values(S);
  // day by day: each session's best and worst sub-themes vs SPY (equal-weight member move that day)
  const spyC = X.bench.SPY || []; const lsp = live ? liveRow("SPY") : null; const spyCs = lsp ? [...spyC, lsp.price] : spyC;
  const daily = [];
  for (let i = a + 1; i < spyCs.length; i++) {
    const sr = spyCs[i] / spyCs[i - 1] - 1;
    const g = Object.entries(X.subs).map(([n, mem]) => { const v = mem.map(t => S[t]).filter(s => s && s.cs[i] != null && s.cs[i - 1]).map(s => s.cs[i] / s.cs[i - 1] - 1); return v.length >= 3 ? { n, v: mean(v) - sr, up: v.filter(z => z > 0).length / v.length } : null; }).filter(Boolean).sort((p, q) => q.v - p.v);
    const st = all.filter(s => s.cs[i] != null && s.cs[i - 1]).map(s => ({ t: s.t, v: s.cs[i] / s.cs[i - 1] - 1 }));
    daily.push({ d: i < D.length ? D[i] : "today", spy: sr, top: g.slice(0, 6), bot: g.slice(-3).reverse(), up: st.length ? st.filter(z => z.v > 0).length / st.length : null });
  }
  return { S, all, subs: score(mk(X.subs, true)), themes: score(mk(X.themes, false)), spyR, bench: Object.fromEntries(Object.keys(X.bench).map(b => [b, benchR(b)])),
    nsess, a, daily, mkt: { up: share(all.map(s => s.r > 0)), n21: share(all.map(s => s.n21)), a21: share(all.map(s => s.a21)), nh: all.filter(s => s.nh != null).length, n: all.length } };
}
function emSpark(g) {
  const v = g.spark.filter(z => z != null); if (v.length < 3) return "";
  const w = 110, h = 28, lo = Math.min(1, ...v), hi = Math.max(1, ...v), sp = hi - lo || 1, n = v.length - 1;
  const y = (z) => (h - 2 - (z - lo) / sp * (h - 4)).toFixed(1), kx = (g.sk / n * w).toFixed(1);
  const pts = v.map((z, i) => `${(i / n * w).toFixed(1)},${y(z)}`).join(" ");
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-label="group index, base = 1"><line x1="0" x2="${w}" y1="${y(1)}" y2="${y(1)}" class="orgridl"/><line x1="${kx}" x2="${kx}" y1="0" y2="${h}" class="orgridl"/><polyline points="${pts}" fill="none" stroke="var(--s1)" stroke-width="1.6"/></svg>`;
}
function renderEmerge(app) {
  const X = (DATA.themes || {}).emerge;
  if (!X || !X.rows) { app.append($('<div class="card empty">Since the bottom appears after the next data run.</div>')); return; }
  app.append(liveBar());
  const D = X.days, picks = D.slice(X.pre);
  UI.em = UI.em || { st: lsGet("emStart", X.start), view: lsGet("emView", "sub"), by: lsGet("emBy", "score"), sc: lsGet("emScope", "top"), rs: lsGet("emRs", "all"), sb: lsGet("emSort", "r"), sel: "", all: false };
  const U = UI.em;
  if (!picks.includes(U.st)) U.st = picks.includes(X.start) ? X.start : picks[picks.length - 1];
  const si = D.indexOf(U.st), Z = emergeCalc(X, si), live = liveActive();
  const save = () => { lsSet("emStart", U.st); lsSet("emView", U.view); lsSet("emBy", U.by); lsSet("emScope", U.sc); lsSet("emRs", U.rs); lsSet("emSort", U.sb); try { Object.keys(AUTOSORT).filter(k => k.includes("Since the bottom")).forEach(k => delete AUTOSORT[k]); } catch (e) {} rerenderPanel(); };
  const pp = (v) => v == null ? "–" : Math.round(v * 100) + "%";
  const xx = (v) => v == null ? "–" : v.toFixed(2) + "×";
  const ses = Z.nsess, M = Z.mkt;
  const head = $(`<section class="card orhead"><h2>Since the bottom <span class="meta">· since the ${shortDate(D[si - 1])} close (${shortDate(U.st)} is the first session counted) · ${ses} session${ses === 1 ? "" : "s"}${live ? " incl. today live" : ""} · data to ${shortDate(X.date)}</span></h2>
    <div class="filters"><div class="chips" role="group" aria-label="Start"><span class="meta" style="align-self:center">Since the close of</span> <select class="emstart" aria-label="Base close (the bottom)">${picks.slice().reverse().map(d => `<option value="${d}"${d === U.st ? " selected" : ""}>${shortDate(D[D.indexOf(d) - 1])}${d === X.default_start ? " (default)" : ""}</option>`).join("")}</select>
      ${U.st !== X.start ? `<button class="emreset">Back to ${shortDate(D[D.indexOf(X.start) - 1])}</button>` : ""}</div></div>
    <div class="meta orsub">Market since the base: ${Object.entries(Z.bench).map(([b, v]) => `<b>${b}</b> <span class="${tint(v, 0.02)}">${pct(v, 1)}</span>`).join(" · ")} ·
      ${pp(M.up)} of ${M.n} theme stocks up · above their 21 EMA <b>${pp(M.n21)}</b> now vs ${pp(M.a21)} at the base · <b>${M.nh}</b> at a new 3-month closing high.</div>
    <div class="meta orsub">Pick the close you think was the bottom; everything below re-counts from the next session on. <b>Emergence score</b> (0–100, ranks the groups against each other) =
      35% vs SPY since the base · 20% share of dollar volume on up days · 15% share of members up · 15% share above their 21 EMA · 15% share at a new 3-month closing high.
      It's a lens, not a tested signal: past studies here found plain RS leaders lagged after thrusts, while high-beta names paid only after deep washouts (SPY −8%+, T2108 ≤ 25). Watch who keeps scoring as the sessions add up.</div></section>`);
  const f = head.querySelector(".filters");
  head.querySelector(".emstart").addEventListener("change", (e) => { U.st = e.target.value; U.sel = ""; save(); });
  const rb = head.querySelector(".emreset"); if (rb) rb.addEventListener("click", () => { U.st = X.start; save(); });
  f.append(chips("View", [["sub", "Sub-themes"], ["theme", "Themes"]], U, "view", () => { U.sel = ""; save(); }));
  f.append(chips("Sort", [["score", "Emergence score"], ["rel", "Vs SPY"], ["flow", "Up-volume share"], ["nh", "New highs"], ["held", "Held up best into the bottom"]], U, "by", save));
  app.append(head);
  const SORT = { score: (p, q) => q.score - p.score, rel: (p, q) => (q.rel ?? -9) - (p.rel ?? -9), flow: (p, q) => (q.up$ ?? -9) - (p.up$ ?? -9), nh: (p, q) => q.nhs - p.nhs || q.rel - p.rel, held: (p, q) => (q.dd ?? -9) - (p.dd ?? -9) };
  const G = (U.view === "sub" ? Z.subs : Z.themes).slice().sort(SORT[U.by] || SORT.score);
  const rank = Object.fromEntries((U.view === "sub" ? Z.subs : Z.themes).slice().sort(SORT.score).map((g, i) => [g.name, i + 1]));
  const gtab = $(`<section class="card ortable"><div class="head"><h2>${G.length} ${U.view === "sub" ? "sub-themes" : "themes"} <span class="meta">· click a name to list its stocks below · hover a header for what it means</span></h2><button class="xopen emgtv">⬇ TradingView (top 10 groups)</button></div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">${U.view === "sub" ? "Sub-theme" : "Theme"}</th><th title="0–100 vs the other groups (see the note above)">Score</th><th title="Equal-weight member move since the base close">Since</th><th>Vs SPY</th>
      <th title="Share of members up since the base">Up</th><th title="Share above their 21 EMA now (and the change since the base)">Above 21 EMA</th><th title="Share above their 50 EMA now">Above 50</th>
      <th title="Share of the group's dollar volume traded on up days since the base">Up-$ share</th><th title="Average daily dollar volume since the base vs the 50 days before">$ vol × normal</th>
      <th title="Members at a new 3-month closing high since the base">New highs</th><th title="Median drop from the 20-day closing high into the base close (closer to 0 = held up)">Into the bottom</th>
      <th title="Median share of that drop won back since">Won back</th>${live ? "<th>Today</th>" : ""}<th class="l">Base → now</th><th class="l">Leading stocks since the base</th></tr></thead><tbody>
    ${G.map(g => `<tr${g.name === U.sel ? ' class="sel"' : ""}><td class="num">${rank[g.name]}</td><td class="l"><a href="#" class="emg" data-g="${esc(g.name)}"><b>${esc(g.name)}</b></a><small class="meta" style="display:block">${g.n} stocks${g.parent ? " · " + esc(g.parent) : ""}</small></td>
      <td class="num"><b>${g.score}</b></td><td class="num ${tint(g.r, 0.03)}">${pct(g.r, 1)}</td><td class="num ${tint(g.rel, 0.02)}">${pct(g.rel, 1)}</td><td class="num">${pp(g.up)}</td>
      <td class="num" data-v="${g.n21 ?? 0}">${pp(g.n21)}<small class="meta" style="display:block">${g.a21 == null ? "" : (g.n21 - g.a21 >= 0 ? "+" : "") + Math.round((g.n21 - g.a21) * 100) + " pts"}</small></td>
      <td class="num">${pp(g.n50)}</td><td class="num ${g.up$ == null ? "" : tint(g.up$ - 0.5, 0.15)}">${pp(g.up$)}</td><td class="num">${xx(g.pace)}</td>
      <td class="num" data-v="${g.nhs}">${g.nh}<small class="meta"> / ${g.n}</small></td><td class="num ${tint(g.dd, 0.08)}">${pct(g.dd, 1)}</td><td class="num">${g.rec == null ? "–" : Math.round(g.rec * 100) + "%"}</td>
      ${live ? `<td class="num ${tint(g.today, 0.02)}">${pct(g.today, 1)}</td>` : ""}<td class="l">${emSpark(g)}</td>
      <td class="l">${g.lead.map(s => `<a href="#" class="tkl" data-t="${esc(s.t)}"><b>${esc(s.t)}</b></a> <small class="meta">${pct(s.r, 0)}</small>`).join(" · ")}</td></tr>`).join("")}
    </tbody></table></div></section>`);
  gtab.querySelectorAll(".emg").forEach(el => el.addEventListener("click", (e) => { e.preventDefault(); U.sel = U.sel === el.dataset.g ? "" : el.dataset.g; if (U.sel) U.sc = "sel"; else if (U.sc === "sel") U.sc = "top"; save(); }));
  gtab.querySelector(".emgtv").addEventListener("click", () => tsDownload("since-the-bottom-groups", G.slice(0, 10).map(g => ({ name: shortDate(U.st) + " - " + g.name, ticks: g.lead.map(s => s.t).concat(g.members.filter(t => !g.lead.some(s => s.t === t))).slice(0, 12) }))));
  app.append(gtab);
  // stocks
  const top10 = new Set((U.view === "sub" ? Z.subs : Z.themes).slice().sort(SORT.score).slice(0, 10).flatMap(g => g.members));
  const selG = U.sel ? G.find(g => g.name === U.sel) : null;
  if (U.sc === "sel" && !selG) U.sc = "top";
  let rows = Z.all.filter(s => U.sc === "all" || (U.sc === "top" ? top10.has(s.t) : selG.members.includes(s.t)));
  if (U.rs === "80") rows = rows.filter(s => (s.x.rs || 0) >= 80);
  if (U.rs === "nh") rows = rows.filter(s => s.nh != null);
  if (U.rs === "rc") rows = rows.filter(s => s.n21 && s.a21 === false);
  const SS = { r: (p, q) => q.r - p.r, first: (p, q) => (p.nh ?? 999) - (q.nh ?? 999) || q.r - p.r, held: (p, q) => q.dd - p.dd, flow: (p, q) => (q.up$ / (q.tot || 1)) - (p.up$ / (p.tot || 1)) || q.r - p.r, pace: (p, q) => (q.pace ?? 0) - (p.pace ?? 0) };
  rows.sort(SS[U.sb] || SS.r);
  const shown = U.all ? rows : rows.slice(0, 80);
  const tag21 = (s) => s.n21 == null ? "–" : s.n21 && s.a21 === false ? '<span class="tg sow-breakout">Reclaimed</span>' : s.n21 ? '<span class="tg">Held above</span>' : s.a21 ? '<span class="tg sow-extended">Lost it</span>' : '<span class="meta">Below</span>';
  const scard = $(`<section class="card ortable"><div class="head"><h2>Stocks <span class="meta">· ${rows.length} ${U.sc === "sel" ? "in " + esc(U.sel) : U.sc === "top" ? "in the top 10 groups by score" : "theme stocks"}</span></h2><button class="xopen emstv">⬇ TradingView</button></div>
    <div class="filters"></div>
    <div class="scroll"><table class="grid"><thead><tr><th class="l">Stock</th><th class="l">Sub-theme</th><th>RS</th><th>Since</th><th>Vs SPY</th><th title="Drop from the 20-day closing high into the base close">Into the bottom</th><th title="Share of that drop won back">Won back</th>
      <th class="l" title="Close vs the 21 EMA now, compared with the base">21 EMA</th><th title="Share of its dollar volume since the base traded on up days">Up-$ share</th><th title="Average $ volume since the base vs its 50-day average">$ vol × normal</th>
      <th title="First session it closed at a new 3-month high after the base">New 3-mo high</th>${live ? "<th>Today</th>" : ""}</tr></thead><tbody>
    ${shown.map(s => `<tr><td class="l"><a href="#" class="tkl" data-t="${esc(s.t)}"><b>${esc(s.t)}</b></a><small class="meta" style="display:block">${esc(s.x.nm)}</small></td><td class="l"><small>${esc(s.x.sub || "–")}</small></td>
      <td class="num">${s.x.rs ?? "–"}</td><td class="num ${tint(s.r, 0.04)}">${pct(s.r, 1)}</td><td class="num ${tint(s.rel, 0.03)}">${pct(s.rel, 1)}</td><td class="num ${tint(s.dd, 0.1)}">${pct(s.dd, 1)}</td>
      <td class="num" data-v="${s.rec ?? -9}">${s.rec == null ? "–" : s.rec > 3 ? "300%+" : Math.round(s.rec * 100) + "%"}</td><td class="l">${tag21(s)}</td><td class="num">${s.tot ? pp(s.up$ / s.tot) : "–"}</td><td class="num">${xx(s.pace)}</td>
      <td class="num" data-v="${s.nh == null ? 0 : 999 - s.nh}">${s.nhDate ? (s.nhDate === "today" ? "today" : shortDate(s.nhDate)) : "–"}</td>${live ? `<td class="num ${tint(s.today, 0.03)}">${pct(s.today, 1)}</td>` : ""}</tr>`).join("")}
    </tbody></table></div>${rows.length > shown.length ? `<button class="xopen emall" style="margin:8px 0">Show all ${rows.length}</button>` : ""}</section>`);
  const f2 = scard.querySelector(".filters");
  f2.append(chips("Which", [["top", "Top 10 groups"], ...(selG ? [["sel", esc(U.sel)]] : []), ["all", "All theme stocks"]], U, "sc", save));
  f2.append(chips("Only", [["all", "Any"], ["80", "RS 80+"], ["nh", "Made a new 3-month high"], ["rc", "Reclaimed the 21 EMA"]], U, "rs", save));
  f2.append(chips("Sort", [["r", "Most up since"], ["first", "First to a new high"], ["flow", "Up-volume share"], ["pace", "$ volume × normal"], ["held", "Held up best"]], U, "sb", save));
  const ab = scard.querySelector(".emall"); if (ab) ab.addEventListener("click", () => { U.all = true; rerenderPanel(); });
  scard.querySelector(".emstv").addEventListener("click", () => tsDownload("since-the-bottom-stocks", [{ name: "Since " + shortDate(U.st), ticks: rows.slice(0, 120).map(s => s.t) }]));
  app.append(scard);
  // day by day
  const dcard = $(`<section class="card"><h2>Day by day <span class="meta">· which sub-themes led each session since the base (equal-weight member move minus SPY's) — the order groups show up in is the emergence story</span></h2>
    <div class="scroll"><table class="grid"><thead><tr><th class="l">Session</th><th>SPY</th><th title="Share of theme stocks up that day">Stocks up</th><th class="l">Led</th><th class="l">Lagged</th></tr></thead><tbody>
    ${Z.daily.slice().reverse().map(d => `<tr><td class="l"><b>${d.d === "today" ? "Today (live)" : shortDate(d.d)}</b></td><td class="num ${tint(d.spy, 0.01)}">${pct(d.spy, 1)}</td><td class="num">${pp(d.up)}</td>
      <td class="l">${d.top.map(g => `${esc(g.n)} <small class="g2">${num(g.v * 100, 1)}</small>`).join(" · ")}</td><td class="l"><small>${d.bot.map(g => `${esc(g.n)} <span class="r2">${num(g.v * 100, 1)}</span>`).join(" · ")}</small></td></tr>`).join("")}
    </tbody></table></div></section>`);
  app.append(dcard);
}
// Nov 8, 2026 (Adam: "the most powerful stocks moving the market up while the hyperscalers go down … a tab that shows these and the next
// tier, and which ones are pulling back into their EMAs for good setups"): Stocks → Heavy lifters. breadth/heavy.py ships closes, EMA
// 9/21/50 at the last close, ADR and Google market caps; the page ranks by market-cap $ added and tags the EMA spot, live. Info only.
function heavyCalc(X, win) {
  const live = liveActive(), out = [];
  const bc = X.bench, blr = live && bc ? liveRow("SPY") : null;
  const spyR = bc ? (blr ? blr.price : bc[bc.length - 1]) / bc[bc.length - 1 - win] - 1 : null;
  for (const [t, x] of Object.entries(X.rows)) {
    const c = x.c, lr = live ? liveRow(t) : null, last = c[c.length - 1];
    const p = lr && lr.price ? lr.price : last, base = c[c.length - 1 - win];
    if (!base || !p) continue;
    const r = p / base - 1, cap = x.cap * (lr ? p / last : 1), add = cap * (1 - 1 / (1 + r));
    // live: step each EMA one bar with today's price (as the dashboard's other live EMA tags do)
    const step = (ev, k) => ev == null ? null : (lr ? ev + 2 / (k + 1) * (p - ev) : ev);
    const e9 = step(x.e[0], 9), e21 = step(x.e[1], 21), e50 = step(x.e[2], 50), a = (x.adr || 0.02) * p;
    const hi10 = Math.max(...c.slice(-10), p), off = (p / hi10 - 1) / (x.adr || 0.02);   // ADRs under the 10-session closing high
    const lo = lr ? null : x.l, rising = x.e21p != null && x.e[1] != null ? x.e[1] > x.e21p : null;
    const d = (ev) => ev == null ? null : (p - ev) / a;
    const d9 = d(e9), d21 = d(e21), d50 = d(e50);
    let tag, cls = "";
    if (d50 != null && d50 < -0.25) tag = "Below 50 EMA", cls = "r2";
    else if (d50 != null && d50 <= 0.75 && (d21 == null || d21 < 0)) tag = "At 50 EMA";
    else if (d21 != null && d21 < -0.5) tag = "Between 21 & 50";
    else if (lo != null && e21 != null && lo < e21 && p >= e21 && d21 <= 1) tag = "Wicked 21, reclaimed";
    else if (d21 != null && Math.abs(d21) <= 0.5) tag = "At 21 EMA";
    else if (lo != null && e9 != null && lo < e9 && p >= e9 && d9 <= 1) tag = "Wicked 9, reclaimed";
    else if (d9 != null && Math.abs(d9) <= 0.5) tag = "At 9 EMA";
    else if (d21 != null && d21 > 3) tag = "Extended", cls = "meta";
    else tag = "Above 9 EMA", cls = "meta";
    const pull = ["At 9 EMA", "At 21 EMA", "At 50 EMA", "Wicked 9, reclaimed", "Wicked 21, reclaimed"].includes(tag);
    const setup = pull && r > 0 && rising !== false && off <= -1 && (tag === "At 50 EMA" || (d50 != null && d50 > 0));   // a real pullback: 1+ ADR under the 10-day closing high
    out.push({ t, x, p, r, rel: spyR == null ? null : (1 + r) / (1 + spyR) - 1, cap, add, pts: x.spx && X.spx_cap ? add / X.spx_cap * 100 : null,
      d9, d21, d50, off, tag, cls, pull, setup, rising, today: lr ? lr.chg : null });
  }
  return { rows: out, spyR };
}
function renderHeavy(app) {
  const X = (DATA.themes || {}).heavy;
  if (!X || !X.rows) { app.append($('<div class="card empty">Heavy lifters appear after the next data run (needs the Google market caps).</div>')); return; }
  app.append(liveBar());
  UI.hv = UI.hv || { win: lsGet("hvWin", "30"), top: lsGet("hvTop", "50"), only: lsGet("hvOnly", "all"), sort: lsGet("hvSort", "add"), sec: "" };
  const U = UI.hv, win = +U.win, live = liveActive();
  const save = () => { ["win", "top", "only", "sort"].forEach(k => lsSet("hv" + k[0].toUpperCase() + k.slice(1), U[k])); try { Object.keys(AUTOSORT).filter(k => k.includes("Heavy lifters")).forEach(k => delete AUTOSORT[k]); } catch (e) {} rerenderPanel(); };
  const Z = heavyCalc(X, win), all = Z.rows;
  const gain = all.filter(s => s.add > 0).sort((p, q) => q.add - p.add), drag = all.filter(s => s.add < 0).sort((p, q) => p.add - q.add);
  const spx = all.filter(s => s.x.spx), sumPts = (v) => v.reduce((p, s) => p + (s.pts || 0), 0);
  const gPts = sumPts(spx.filter(s => s.add > 0)), dPts = sumPts(spx.filter(s => s.add < 0));
  const rank = Object.fromEntries(gain.map((s, i) => [s.t, i + 1]));
  // sectors (S&P members)
  const secs = {}; spx.forEach(s => { const k = s.x.sec || "Other"; (secs[k] = secs[k] || { pts: 0, n: 0, up: 0 }); secs[k].pts += s.pts || 0; secs[k].n++; if (s.r > 0) secs[k].up++; });
  const secList = Object.entries(secs).sort((p, q) => q[1].pts - p[1].pts);
  const wlab = win === 15 ? "3 weeks" : "6 weeks";
  const head = $(`<section class="card orhead"><h2>Heavy lifters <span class="meta">· the biggest stocks adding market value over the last ${wlab} (${win} sessions) · data to ${shortDate(X.date)}${live ? " + today live" : ""}</span></h2>
    <div class="filters"></div>
    <div class="meta orsub">S&amp;P 500: SPY <b class="${tint(Z.spyR, 0.02)}">${pct(Z.spyR, 1)}</b> · gainers added <b class="g2">${num(gPts, 2)}</b> index pts, losers took <b class="r2">${num(dPts, 2)}</b> ·
      ${spx.filter(s => s.r > 0).length} of ${spx.length} members up. Biggest drags: ${drag.slice(0, 5).map(s => `<b>${esc(s.t)}</b> <span class="r2">${num(s.add, 0)}B</span>`).join(" · ")}.</div>
    <div class="meta orsub">Sectors (index pts): ${secList.map(([k, v]) => `${esc(k)} <span class="${v.pts >= 0 ? "g2" : "r2"}">${num(v.pts, 2)}</span> <small>(${Math.round(100 * v.up / v.n)}% up)</small>`).join(" · ")}</div>
    <div class="meta orsub"><b>$ added</b> = market cap × the move over the window (Google caps, S&amp;P 500 + Nasdaq-100). <b>Index pts</b> ≈ $ added ÷ total S&amp;P cap.
      <b>EMA spot</b> uses ADRs: "At 9 / 21 EMA" = within ½ ADR, "At 50" = within ¾ ADR from above-ish, "Wicked … reclaimed" = the day's low under it and the close back over, within 1 ADR (end of day only). <b>Pullback</b> = ADRs under the 10-session closing high.
      <b>★ Setup</b> = at / wicked an EMA, 1+ ADR under its 10-day closing high, up over the window, 21 EMA rising, above its 50 (or at it). Big caps move ~1–2% a day: a pullback here is a slow-money entry, not a Kristjan breakout. Nothing here is backtested.</div></section>`);
  const f = head.querySelector(".filters");
  f.append(chips("Window", [["15", "3 weeks"], ["30", "6 weeks"]], U, "win", save));
  f.append(chips("Show", [["25", "Top 25"], ["50", "Top 50 (next tier)"], ["all", "All gainers"]], U, "top", save));
  f.append(chips("Only", [["all", "Any"], ["setup", "★ Setups"], ["pull", "At an EMA"]], U, "only", save));
  f.append(chips("Sort", [["add", "$ added"], ["setup", "Setups first"], ["r", "% move"], ["rs", "RS"], ["d21", "Closest to 21 EMA"]], U, "sort", save));
  app.append(head);
  let rows = U.top === "all" ? gain : gain.slice(0, +U.top);
  if (U.only === "setup") rows = rows.filter(s => s.setup);
  if (U.only === "pull") rows = rows.filter(s => s.pull);
  if (U.sec) rows = rows.filter(s => (s.x.sec || "Other") === U.sec);
  const SS = { add: (p, q) => q.add - p.add, setup: (p, q) => (q.setup - p.setup) || (q.pull - p.pull) || q.add - p.add, r: (p, q) => q.r - p.r, rs: (p, q) => (q.x.rs || 0) - (p.x.rs || 0), d21: (p, q) => Math.abs(p.d21 ?? 99) - Math.abs(q.d21 ?? 99) };
  rows = rows.slice().sort(SS[U.sort] || SS.add);
  const nset = rows.filter(s => s.setup).length;
  const fa = (v) => v == null ? "–" : (v >= 0 ? "+" : "") + v.toFixed(1);
  const card = $(`<section class="card ortable"><div class="head"><h2>${rows.length} stocks <span class="meta">· ${nset} ★ setup${nset === 1 ? "" : "s"}${U.sec ? " · sector " + esc(U.sec) + ' <a href="#" class="hvclr">(clear)</a>' : ""} · click a sector to filter</span></h2><button class="xopen hvtv">⬇ TradingView</button></div>
    <div class="scroll"><table class="grid"><thead><tr><th>#</th><th class="l">Stock</th><th class="l">Sector · sub-theme</th><th title="Google market cap">Cap $B</th><th title="Market-cap dollars added over the window">$ added</th>
      <th title="≈ S&P 500 index points (S&P members only)">Index pts</th><th>Move</th><th>Vs SPY</th><th>RS</th>${live ? "<th>Today</th>" : ""}
      <th class="l">EMA spot</th><th title="Price vs the 9 EMA in ADRs">vs 9</th><th title="Price vs the 21 EMA in ADRs">vs 21</th><th title="Price vs the 50 EMA in ADRs">vs 50</th><th title="21 EMA higher than 5 sessions ago">21 rising</th><th title="ADRs under the 10-session closing high (how far it has pulled back)">Pullback</th><th class="l">Setup</th></tr></thead><tbody>
    ${rows.map(s => `<tr${s.setup ? ' class="sel"' : ""}><td class="num">${rank[s.t] || ""}</td><td class="l"><a href="#" class="tkl" data-t="${esc(s.t)}"><b>${esc(s.t)}</b></a><small class="meta" style="display:block">${esc(s.x.nm)}</small></td>
      <td class="l"><a href="#" class="hvsec" data-s="${esc(s.x.sec || "Other")}"><small>${esc(s.x.sec || "–")}</small></a><small class="meta" style="display:block">${esc(s.x.sub || "")}</small></td>
      <td class="num">${Math.round(s.cap).toLocaleString()}</td><td class="num g2"><b>${num(s.add, 1)}</b></td><td class="num">${s.pts == null ? "–" : num(s.pts, 3)}</td>
      <td class="num ${tint(s.r, 0.03)}">${pct(s.r, 1)}</td><td class="num ${tint(s.rel, 0.03)}">${pct(s.rel, 1)}</td><td class="num">${s.x.rs ?? "–"}</td>
      ${live ? `<td class="num ${tint(s.today, 0.015)}">${pct(s.today, 1)}</td>` : ""}
      <td class="l"><span class="${s.cls}">${s.pull ? "<b>" + s.tag + "</b>" : s.tag}</span></td><td class="num">${fa(s.d9)}</td><td class="num">${fa(s.d21)}</td><td class="num">${fa(s.d50)}</td>
      <td class="num">${s.rising == null ? "–" : s.rising ? "yes" : '<span class="r2">no</span>'}</td><td class="num">${s.off < -0.05 ? s.off.toFixed(1) + " ADR" : "at high"}</td><td class="l">${s.setup ? '<span class="tg sow-breakout">★ Setup</span>' : ""}</td></tr>`).join("")}
    </tbody></table></div></section>`);
  card.querySelectorAll(".hvsec").forEach(el => el.addEventListener("click", (e) => { e.preventDefault(); U.sec = U.sec === el.dataset.s ? "" : el.dataset.s; rerenderPanel(); }));
  const cl = card.querySelector(".hvclr"); if (cl) cl.addEventListener("click", (e) => { e.preventDefault(); U.sec = ""; rerenderPanel(); });
  card.querySelector(".hvtv").addEventListener("click", () => tsDownload("heavy-lifters", [
    { name: "Heavy lifters setups " + wlab, ticks: rows.filter(s => s.setup).map(s => s.t) },
    { name: "Heavy lifters " + wlab, ticks: rows.filter(s => !s.setup).map(s => s.t) }].filter(g => g.ticks.length)));
  app.append(card);
}
// Nov 11, 2026 (Adam: "in the market tab create another tab that's an intraday checklist figuring out which direction the action is
// pointing towards"): Market → Checklist. Live Google prices for the dashboard's stock universe (theme / S&P / Nasdaq stocks, $5+,
// $20M+/day). Each line scores +1 / 0 / −1; the verdict reads the pattern (broad rally · narrow pop · mixed · broad selling). Outside the
// session it reads the last close (items that need the open / 10 AM marks show "–"). Thresholds are judgment calls, not tested.
function checklistCalc() {
  const T = DATA.themes || {}, live = liveActive(), M = {};
  (T.stocks || []).forEach(s => { if (s.is_stock !== false && (s.price || 0) >= 5 && (s.v50 || 0) * (s.price || 0) >= 20e6) M[s.t] = s; });
  const rows = Object.values(M).map(s => { const r = live ? liveRow(s.t) : null;
    return r ? { s, chg: r.chg, gap: r.gap, fo: r.fromOpen, dv: r.volume && r.price ? r.volume * r.price : null, at10: r.at10 && r.at10.p ? r.price / r.at10.p - 1 : null }
      : (live ? null : { s, chg: s.today, gap: null, fo: null, dv: null, at10: null }); }).filter(r => r && r.chg != null && isFinite(r.chg));
  const ix = (k) => { const r = live ? liveRow(k) : null; return r ? r : null; };
  const med = (v) => { v = v.filter(x => x != null && isFinite(x)).sort((a, b) => a - b); return v.length ? v[v.length >> 1] : null; };
  const share = (v, f) => v.length ? v.filter(f).length / v.length : null;
  const n = rows.length, up = share(rows, r => r.chg > 0), m = med(rows.map(r => r.chg));
  const u4 = rows.filter(r => r.chg >= 0.04).length, d4 = rows.filter(r => r.chg <= -0.04).length;
  const spy = ix("SPY"), qqq = ix("QQQ"), iwm = ix("IWM"), vix = ix("^VIX"), tnx = ix("^TNX");
  const spyChg = spy ? spy.chg : (live ? null : ((T.bench || {}).today ?? null));
  const rs90 = rows.filter(r => (r.s.rsr || 0) >= 90), beaten = rows.filter(r => (r.s.off_hi ?? 0) <= -0.30), near = rows.filter(r => (r.s.off_hi ?? -1) >= -0.05);
  const subs = (T.subthemes || []).filter(g => (g.members || []).length >= 4), byS = {};
  rows.forEach(r => { const k = r.s.sub; if (k) (byS[k] = byS[k] || []).push(r.chg); });
  const lead = subs.slice().sort((a, b) => (b.strength || 0) - (a.strength || 0)).slice(0, 10).map(g => ({ g: g.theme, v: med(byS[g.theme] || []) })).filter(x => x.v != null);
  const leadUp = share(lead, x => x.v > 0), leadMed = med(lead.map(x => x.v));
  const upDv = rows.reduce((a, r) => a + (r.dv && r.chg > 0 ? r.dv : 0), 0), allDv = rows.reduce((a, r) => a + (r.dv && r.chg !== 0 ? r.dv : 0), 0);
  const gappers = rows.filter(r => r.gap != null && r.gap >= 0.02), gapHold = share(gappers, r => r.fo > 0);
  const at10 = rows.filter(r => r.at10 != null), late = share(at10, r => r.at10 > 0);
  const sg = (v, hi, lo) => v == null ? 0 : v >= hi ? 1 : v <= lo ? -1 : 0;
  const P = (v, d = 0) => v == null ? "–" : Math.round(v * 100 * 10 ** d) / 10 ** d + "%";
  const S = (v, d = 1) => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(d) + "%";
  const items = [
    { k: "Participation", v: `${P(up)} of ${n} stocks up · median ${S(m, 2)}`, s: sg(up, 0.6, 0.4), why: "Above 60% = broad buying; under 40% = broad selling." },
    { k: "4% movers", v: `${u4} up 4%+ vs ${d4} down 4%+`, s: u4 + d4 < 20 ? 0 : sg(u4 / Math.max(1, d4), 2, 0.5), why: "Momentum days have 2:1 or better; under 1:2 = distribution." },
    { k: "Typical stock vs SPY", v: `median ${S(m, 2)} vs SPY ${S(spyChg, 2)}`, s: m == null || spyChg == null ? 0 : (m >= spyChg - 0.002 && m > 0 ? 1 : m < 0 && spyChg > 0 ? -1 : 0), why: "Index up but the typical stock down = a narrow, cap-weighted move." },
    { k: "Leaders (RS 90+)", v: `${P(share(rs90, r => r.chg > 0))} of ${rs90.length} up · median ${S(med(rs90.map(r => r.chg)), 2)}`, s: sg(share(rs90, r => r.chg > 0), 0.6, 0.4), why: "Real rebounds lift the leaders; junk-only rallies leave them flat." },
    { k: "Leading groups (top 10 Strength)", v: `${lead.filter(x => x.v > 0).length} of ${lead.length} green · median ${S(leadMed, 2)}`, s: sg(leadUp, 0.6, 0.4), why: lead.length ? "Leaders: " + lead.slice(0, 5).map(x => `${esc(x.g)} ${S(x.v)}`).join(" · ") : "" },
    { k: "Beaten-down vs near highs", v: `30%+ off highs ${S(med(beaten.map(r => r.chg)), 2)} (${beaten.length}) vs within 5% ${S(med(near.map(r => r.chg)), 2)} (${near.length})`,
      s: (() => { const a = med(beaten.map(r => r.chg)), b = med(near.map(r => r.chg)); if (a == null || b == null) return 0; return b > 0 && a > 0 ? 1 : a > 0.01 && b <= 0 ? -1 : b < 0 && a < 0 ? -1 : 0; })(),
      why: "Both up = broad. Only the beaten-down up = a short-covering pop; leaders sold to fund it." },
    { k: "Dollar volume in rising stocks", v: allDv ? `${P(upDv / allDv)} of traded $` : "–", s: allDv ? sg(upDv / allDv, 0.6, 0.4) : 0, why: "Where the money actually traded. Needs live volume." },
    { k: "Gaps holding", v: gappers.length ? `${P(gapHold)} of ${gappers.length} gap-ups above their open` : "–", s: gappers.length >= 10 ? sg(gapHold, 0.55, 0.4) : 0, why: "Gap-and-go vs gap-and-fade. Needs the open (live only)." },
    { k: "Since 10:00 AM", v: at10.length ? `${P(late)} higher than at 10:00` : "–", s: at10.length >= 50 ? sg(late, 0.55, 0.4) : 0, why: "Buyers after the open's noise = conviction. Shows once the 10:00 snapshot exists." },
    { k: "Indexes vs open", v: [["SPY", spy], ["QQQ", qqq], ["IWM", iwm]].map(([k, r]) => r && r.fromOpen != null ? `${k} ${S(r.fromOpen, 2)}` : "").filter(Boolean).join(" · ") || "–",
      s: [spy, qqq, iwm].filter(r => r && r.fromOpen != null).reduce((a, r) => a + Math.sign(r.fromOpen), 0) >= 2 ? 1 : [spy, qqq, iwm].filter(r => r && r.fromOpen != null).reduce((a, r) => a + Math.sign(r.fromOpen), 0) <= -2 ? -1 : 0,
      why: "Trading above the open = buyers in control through the day." },
    { k: "Small caps (IWM vs SPY)", v: iwm && spy ? `${S(iwm.chg - spy.chg, 2)}` : "–", s: iwm && spy ? sg(iwm.chg - spy.chg, 0.003, -0.005) : 0, why: "Small caps leading = risk appetite spreading." },
    { k: "Fear (VIX)", v: vix ? `${S(vix.chg)} · ${vix.price.toFixed(1)}` : "–", s: vix ? sg(-vix.chg, 0.03, -0.03) : 0, why: "VIX falling = calmer, supportive." },
    { k: "10-year yield", v: tnx ? `${S(tnx.chg, 2)}` : "–", s: tnx ? sg(-tnx.chg, 0.005, -0.005) : 0, why: "Yields jumping = headwind for growth and housing." },
  ];
  const score = items.reduce((a, x) => a + x.s, 0), maxS = items.filter(x => x.v !== "–").length;
  // rotation = the beaten-down names up while the stocks near highs AND the leading groups are flat / red: money moving INTO the laggards
  const rotation = items[5].s === -1 && items[4].s === -1 && (up ?? 0) >= 0.45;
  const broad = (up ?? 0) >= 0.6 && (share(rs90, r => r.chg > 0) ?? 0) >= 0.55 && !rotation, sell = (up ?? 1) <= 0.4 && d4 > u4;
  const narrow = !sell && ((spyChg ?? 0) > 0.003 && (up ?? 0) < 0.5 || rotation);
  const verdict = broad && score >= 4 ? ["Broad rally", "g2", "Most stocks, the leaders and the money are on the same side. Pullbacks in leaders are buyable."]
    : narrow ? [rotation ? "Narrow pop · beaten-down rotation" : "Narrow pop", "", rotation ? "The beaten-down names are running while the leaders and stocks near highs sit flat or get sold to pay for it. Don't chase the pop; keep bounce trades small and buy the leaders' dips." : "The index is up on a slice of the market. Don't chase; favor leaders on dips, keep bounce trades small."]
    : sell && score <= -4 ? ["Broad selling", "r2", "Most stocks and the money are leaving. Protect open trades; new longs wait."]
    : score >= 3 ? ["Leaning up", "g2", "More checks point up than down, but not everything confirms."] : score <= -3 ? ["Leaning down", "r2", "More checks point down than up."] : ["Mixed", "", "No clear side. Smaller size, wait for the 10:00–11:00 picture."];
  return { items, score, maxS, verdict, live, n };
}
function renderChecklist(app) {
  if (!DATA.themes || !DATA.themes.stocks) { app.append($('<div class="card empty">The checklist appears after the next data run.</div>')); return; }
  app.append(liveBar());
  const Z = checklistCalc(), [vt, vc, vd] = Z.verdict;
  const dot = (s) => s > 0 ? '<span class="g2" aria-label="points up">▲</span>' : s < 0 ? '<span class="r2" aria-label="points down">▼</span>' : '<span class="meta" aria-label="neutral">●</span>';
  const card = $(`<section class="card"><h2>Intraday checklist <span class="meta">· ${Z.live ? "live, refreshes with the Google prices" : "last close (" + shortDate(DATA.themes.date) + "): live lines fill in during the session"} · ${Z.n} stocks</span></h2>
    <div style="display:flex;gap:16px;align-items:baseline;flex-wrap:wrap;margin:6px 0 10px"><div style="font-size:26px;font-weight:700" class="${vc}">${vt}</div>
      <div class="meta">score <b>${Z.score >= 0 ? "+" : ""}${Z.score}</b> of ±${Z.maxS} · ${vd}</div></div>
    <div class="scroll"><table class="grid"><thead><tr><th></th><th class="l">Check</th><th class="l">Now</th><th class="l">What it means</th></tr></thead><tbody>
    ${Z.items.map(x => `<tr><td class="num">${dot(x.s)}</td><td class="l"><b>${x.k}</b></td><td class="l">${x.v}</td><td class="l" style="white-space:normal;min-width:240px"><small class="meta">${x.why}</small></td></tr>`).join("")}
    </tbody></table></div>
    <p class="meta" style="margin:8px 0 0">Universe: the dashboard's stocks ($5+, $20M+/day) with a live Google price. Before ~10:00 ET the read is noisy (gaps, opening orders); it firms up after the 10:00 and 11:00 snapshots.
      Thresholds are judgment calls, not backtested. Related evidence: high-beta bounces lasted only after deep washouts (T2108 ≤ 25); setups paid in the 5 sessions after a breadth thrust.</p></section>`);
  app.append(card);
}
// Nov 15, 2026 (Adam: "put the brief and trade stories in a cleaner format, almost like a news website"): Brief → Front page (latest story
// chapter as the lead article, trade-story headlines, coming-up calendar, earlier editions) and Brief → Trade stories (magazine grid →
// full article). Reads docs/story.json and docs/stories.json (written by the story agents); the Read-out keeps the live tools.
let NEWS_OPEN = null;   // a front-page headline click → open that story on the Trade stories tab
const NEWS_SLOT = { am: "Morning edition", pm: "After the close", data: "8:30 data card" };
const NEWS_BR = { A: "Scenario A · money leaving", B: "Scenario B · money coming back", W: "Scenario W · whipsaw" };
function newsBody(md) {
  // "**Label:** text" paragraphs become section heads; the first plain paragraph is the deck
  const html = mdLite(md);
  return html.replace(/<p><b>([^<]{2,60}?):?<\/b>:?\s*/g, (m, lab) => `<h3 class="nsec">${lab.replace(/:$/, "")}</h3><p>`).replace(/<p>\s*<\/p>/g, "");
}
function newsLoad() {
  if (!STORYJ && !STORY_ERR && !STORY_BUSY) fetchStory().then(() => rerenderPanel());
  if (!STORIESJ && !STORIES_ERR && !STORIES_BUSY) fetchStories().then(() => rerenderPanel());
}
function newsWhen(c) { return `${longDate(c.date)} · ${NEWS_SLOT[c.slot] || c.slot}`; }
// Nov 16, 2026 (Adam: "put a button in the brief for the podcast version, I don't otherwise know where to access that" + "also have the
// date/time it updated"): Front page → "Listen" box under the byline: player for the episode (docs/podcast/episodes.json, written by
// podcast.yml), its format, length and publish time in the viewer's time zone, MP3 download and one-tap subscribe links.
let PODJ = null, POD_ERR = null, POD_BUSY = false;
const POD_FEED = "https://az123-stack.github.io/breadth-monitor/podcast/feed.xml";
async function fetchPod() {
  if (POD_BUSY) return; POD_BUSY = true; let ch = true;
  try { const r = await fetch("../podcast/episodes.json?cb=" + Date.now(), { cache: "no-store" }); if (!r.ok) throw new Error("HTTP " + r.status); const x = await r.text(); ch = newFile("pod", x) || !!POD_ERR; if (ch) PODJ = JSON.parse(x); POD_ERR = null; }
  catch (e) { POD_ERR = String(e.message || e); }
  POD_BUSY = false; if (!ch) return; bumpView(); if (TAB === "bfront") rerenderPanel();
}
setInterval(() => { if (document.visibilityState === "visible" && TAB === "bfront") fetchPod(); }, 10 * 60 * 1000);
function podWhen(iso) {
  try { return new Date(iso).toLocaleString(undefined, { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZoneName: "short" }); } catch (e) { return iso; }
}
function podBox(chDate) {
  if (!PODJ && !POD_ERR && !POD_BUSY) fetchPod();
  const eps = ((PODJ || {}).episodes || []).slice().sort((a, b) => a.date.localeCompare(b.date));
  if (!eps.length) return `<div class="npod"><div class="npod-h">🎧 Podcast</div><small class="meta">${POD_ERR ? "Couldn't load the episode list (" + esc(POD_ERR) + ")" : PODJ ? "No episodes yet: the first arrives around 8:10 AM ET on a weekday." : "Loading…"}</small></div>`;
  const ep = eps.find(e => e.date === chDate) || eps[eps.length - 1], latest = eps[eps.length - 1];
  const mins = Math.max(1, Math.round((ep.seconds || 0) / 60)), feedNoScheme = POD_FEED.replace(/^https:\/\//, "");
  const notToday = latest.date !== etToday();
  return `<div class="npod"><div class="npod-h">🎧 Listen to this brief <span class="meta">· ${esc(ep.format_name || "")} · ${mins} min</span></div>
    <div class="npod-t"><b>Updated ${esc(podWhen(ep.published))}</b> · episode for ${shortDate(ep.date)} morning</div>
    ${notToday && ep === latest ? `<small class="meta">Today's episode usually lands around 8:10 AM ET (after the morning story). This is the latest one.</small>` : ""}
    <audio controls preload="none" src="${esc(ep.url)}"></audio>
    <div class="npod-l"><a href="${esc(ep.url)}" download>⬇ MP3</a><a href="podcast://${esc(feedNoScheme)}">Apple Podcasts</a><a href="https://pca.st/subscribe/${esc(feedNoScheme)}" target="_blank" rel="noopener">Pocket Casts</a><a href="#" class="npod-copy">Copy feed URL</a></div></div>`;
}
function renderFrontPage(app) {
  newsLoad();
  const CH = ((STORYJ || {}).chapters || []).slice().sort((a, b) => (a.date + (a.slot === "am" ? "1" : a.slot === "data" ? "2" : "3")).localeCompare(b.date + (b.slot === "am" ? "1" : b.slot === "data" ? "2" : "3")));
  if (!CH.length) { app.append($(`<div class="card empty">${STORY_ERR ? "Couldn't load the story: " + esc(STORY_ERR) : "Loading the front page…"}</div>`)); return; }
  UI.news = UI.news || { i: null };
  const U = UI.news, i = U.i == null || U.i >= CH.length ? CH.length - 1 : U.i, c = CH[i];
  const md = String(c.md || ""), paras = md.split(/\n{2,}/);
  // deck = the "Where we are" paragraph without its label (first ~2 sentences)
  const first = (paras[0] || "").replace(/^\*\*[^*]+\*\*:?\s*/, "");
  const sents = first.split(/(?<=[.!?])\s+/), deck = sents.slice(0, 2).join(" ");
  // the deck already carries the first two sentences: start the body's "Where we are" after them
  const lab = ((paras[0] || "").match(/^\*\*[^*]+\*\*:?\s*/) || [""])[0], rest = sents.slice(2).join(" ");
  const bodyMd = [rest ? lab + rest : "", ...paras.slice(1)].filter(Boolean).join("\n\n");
  const SS = ((STORIESJ || {}).stories || []).filter(s => s.status !== "resolved");
  const today = etToday(), cal = [];
  SS.forEach(s => (s.catalysts || []).forEach(k => { if (k.date >= today) cal.push({ ...k, st: s.title }); }));
  const seen = new Set(), calU = cal.sort((a, b) => a.date.localeCompare(b.date)).filter(k => { const key = k.date + k.name; if (seen.has(key)) return false; seen.add(key); return true; }).slice(0, 8);
  const latest = CH[CH.length - 1], dataDate = (DATA.themes || {}).date;
  const page = $(`<div class="news">
    <header class="masthead"><div class="mh-name">The Market Monitor</div>
      <div class="mh-sub"><span>${longDate(etToday())}</span><span>${esc(NEWS_SLOT[latest.slot] || "")} · ${shortDate(latest.date)}</span><span>Official data through ${dataDate ? shortDate(dataDate) : "–"}</span></div></header>
    <div class="news-grid">
      <article class="lead">
        <div class="nkick">${esc(NEWS_SLOT[c.slot] || c.slot)} ${c.branch && NEWS_BR[c.branch] ? `<span class="nk2">· ${NEWS_BR[c.branch]}</span>` : ""}${i < CH.length - 1 ? ' <span class="nk2">· earlier edition</span>' : ""}</div>
        <h1>${esc(c.title || "Market update")}</h1>
        ${deck ? `<p class="ndeck">${mdLite(deck).replace(/^<p>|<\/p>$/g, "")}</p>` : ""}
        <div class="nbyline">${newsWhen(c)} · written by the Market Monitor story agent from the dashboard's numbers${c.written ? " · " + esc(String(c.written).slice(11, 16)) + " UTC" : ""}</div>
        ${podBox(c.date)}
        <div class="nbody">${newsBody(deck ? bodyMd : md)}</div>
        ${i < CH.length - 1 ? `<button class="nback nlatest">← Back to the latest edition</button>` : ""}
      </article>
      <aside class="rail">
        ${focusRail()}
        <section><h4>Trade stories</h4>${SS.length ? SS.map(s => `<div class="ri nstory" data-id="${esc(s.id)}"><span class="npill ${esc(s.status)}">${esc(s.status)}</span>
          <b class="rt">${esc(s.title)}</b><small>${esc(s.changed || s.summary || "")}</small></div>`).join("") : `<small class="meta">${STORIES_ERR ? esc(STORIES_ERR) : "Loading…"}</small>`}</section>
        ${calU.length ? `<section><h4>Coming up</h4><div class="ncal">${calU.map(k => `<span class="d">${shortDate(k.date)}</span><span>${esc(k.name)}${k.time ? ` <span class="w">· ${esc(k.time)}</span>` : ""}</span>`).join("")}</div></section>` : ""}
        <section class="nearlier"><h4>Earlier editions</h4>${CH.slice(-12).reverse().map(x => { const j = CH.indexOf(x); return `<div class="ri nch${j === i ? " on" : ""}" data-i="${j}"><small>${shortDate(x.date)}<br>${esc((NEWS_SLOT[x.slot] || x.slot).replace(" edition", ""))}</small><b class="rt" style="font-size:15.5px">${esc(x.title || "")}</b></div>`; }).join("")}</section>
      </aside>
    </div></div>`);
  page.querySelectorAll(".nch").forEach(el => el.addEventListener("click", () => { U.i = +el.dataset.i; rerenderPanel(); window.scrollTo({ top: 0, behavior: "smooth" }); }));
  const lb = page.querySelector(".nlatest"); if (lb) lb.addEventListener("click", () => { U.i = null; rerenderPanel(); });
  page.querySelectorAll(".nstory").forEach(el => el.addEventListener("click", () => { NEWS_OPEN = el.dataset.id; v3Go("bstories"); }));
  const pc = page.querySelector(".npod-copy"); if (pc) pc.addEventListener("click", (e) => { e.preventDefault(); try { navigator.clipboard.writeText(POD_FEED); pc.textContent = "Copied ✓"; } catch (err) { prompt("Feed URL", POD_FEED); } });
  app.append(page);
}
function v3Go(k) { try { const b = document.querySelector(`nav.tabs button[data-tab="${k}"]`); if (b) { b.click(); rerenderPanel(); window.scrollTo({ top: 0 }); return; } /* panes are cached: redraw so the chosen story opens */ } catch (e) {} rerenderPanel(); }
function renderNewsStories(app) {
  newsLoad();
  const all = ((STORIESJ || {}).stories || []);
  if (!all.length) { app.append($(`<div class="card empty">${STORIES_ERR ? "Couldn't load the trade stories: " + esc(STORIES_ERR) : "Loading the trade stories…"}</div>`)); return; }
  UI.nst = UI.nst || { open: null };
  if (NEWS_OPEN) { UI.nst.open = NEWS_OPEN; NEWS_OPEN = null; }
  const U = UI.nst, open = all.find(s => s.id === U.open), upd = (STORIESJ || {}).updated;
  const age = (s) => Math.max(0, Math.round((new Date(etToday() + "T12:00:00") - new Date(s.started + "T12:00:00")) / 864e5));
  if (open) {
    const art = $(`<div class="news"><article class="art"><button class="nback">← All trade stories</button>
      <div class="nkick"><span class="npill ${esc(open.status)}">${esc(open.status)}</span> <span class="nk2">· day ${age(open)} · since ${shortDate(open.started)} · updated ${shortDate(open.updated)}</span></div>
      <h1>${esc(open.title)}</h1><p class="ndeck">${esc(open.summary || "")}</p>
      ${open.changed ? `<div class="nbyline"><b>Latest:</b> ${esc(open.changed)}</div>` : ""}
      ${storyCardFull(open, true)}</article></div>`);
    art.querySelector(".nback").addEventListener("click", () => { U.open = null; rerenderPanel(); window.scrollTo({ top: 0 }); });
    art.querySelectorAll("[data-story]").forEach(el => el.addEventListener("click", (e) => { e.preventDefault(); U.open = el.dataset.story; rerenderPanel(); window.scrollTo({ top: 0 }); }));
    app.append(art); return;
  }
  const live = all.filter(s => s.status !== "resolved"), done = all.filter(s => s.status === "resolved");
  const card = (s, top) => `<div class="ncard${top ? " top" : ""}" data-id="${esc(s.id)}"><div class="nkick"><span class="npill ${esc(s.status)}">${esc(s.status)}</span> <span class="nk2">· day ${age(s)} · updated ${shortDate(s.updated)}</span></div>
    <h2>${esc(s.title)}</h2><p>${esc(s.summary || "")}</p>${s.changed ? `<div class="nchg"><b>Latest:</b> ${esc(s.changed)}</div>` : ""}</div>`;
  const page = $(`<div class="news"><header class="masthead"><div class="mh-name">Trade Stories</div>
      <div class="mh-sub"><span>The multi-day narratives moving groups</span><span>${live.length} open · ${done.length} resolved</span><span>Updated ${upd ? shortDate(String(upd).slice(0, 10)) : "–"}</span></div></header>
    <div class="ngrid">${live.map((s, k) => card(s, k === 0)).join("")}</div>
    ${done.length ? `<h4 style="font-size:12px;text-transform:uppercase;letter-spacing:1px;margin:26px 0 0;border-bottom:2px solid var(--text-primary);padding-bottom:6px">Resolved</h4><div class="ngrid">${done.map(s => card(s, false)).join("")}</div>` : ""}</div>`);
  page.querySelectorAll(".ncard").forEach(el => el.addEventListener("click", () => { U.open = el.dataset.id; rerenderPanel(); window.scrollTo({ top: 0 }); }));
  app.append(page);
}
