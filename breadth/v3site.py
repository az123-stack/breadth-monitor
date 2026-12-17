"""v3 page (Oct 30, 2026; Adam: "start over on the new dashboard ... go tab by tab and rebuild it. Start with the themes tab,
put it as a sub under the 'Groups' parent, start over with a v3, and take out the AI scorecard").

v3 is rebuilt ONE TAB AT A TIME from the v1 page, keeping v1's content (v2's flaw was missing content). Instead of copying
the 670 KB v1 template, it is generated from breadth/template.html with a few checked text swaps, so every fix to a v1
card reaches v3 the same day. Each swap must match exactly once or the build fails loudly (test_v3_page_builds).

Navigation: parent tabs (row 1) → sub-tabs (row 2, sticky). Only tabs listed in NAV exist on v3; add a tab here once it
has been rebuilt and Adam has approved it.
"""
import json

from . import config
from pathlib import Path

from .site import TEMPLATE, embed

THEMEDASH_JS = Path(__file__).with_name("v3_themedash.js")
ORACLE_JS = Path(__file__).with_name("v3_oracle.js")
TABS_JS = Path(__file__).with_name("v3_tabs.js")
CATMAP_JS = Path(__file__).with_name("v3_catmap.js")

# parent key, label, [(sub-tab key = v1 renderer key, label)]
NAV = [
    # Nov 14 (Adam: "get the readout and trade stories into a new tab before Market … Brief is great")
    ("brief", "Brief", [("bbase", "Trade now"), ("bwhat", "What to trade"), ("bfront", "Front page"), ("bstories", "Trade stories"), ("readout", "Read-out")]),   # Nov 15: news-site Brief
    # Nov 4 (Adam: "add intraday and premarket tabs … under their own parent tab where breadth will also reside")
    ("market", "Market", [("breadth", "Breadth"), ("premarket", "Pre-market"), ("intraday", "Intraday"), ("mcheck", "Checklist")]),   # Nov 11: Checklist
    ("groups", "Groups", [("themes", "Themes"), ("themedash", "Theme Dash"), ("oracle", "Oracle"), ("gcat", "Catalyst map"), ("grotation", "Rotation"), ("gpop", "Pop watch"), ("gstairs", "Stair steps"), ("gbio", "Biotech"), ("grsrank", "RS ranks")]),   # Nov 24: Since the bottom removed (Adam: "not the bottom anymore")   # Nov 4: RS ranks   # Nov 4: Pop watch
    ("stocks", "Stocks", [("stocks", "Stocks"), ("sstrong", "Strongest"), ("sinplay", "In Play"), ("sheavy", "Heavy lifters"), ("sairev", "AI Revenue"), ("ssetups", "Setups"), ("sleaders", "Leadership")]),   # Nov 5: In Play   # Nov 4: Strongest (every RS 90+ name, nothing missed)   # Oct 31: Setups (third row: Lined-up buys); Rotation = money card only   # Oct 31 (Adam: "add another parent for stocks and start building that out")
]

NAV_JS = """const V3_NAV = %s;
const TABS = V3_NAV.flatMap(p => p[2]);
const TAB_ALIAS = { browse: "themes" };
const tabOf = (k) => TAB_ALIAS[k] || k;
const parentOf = (k) => (V3_NAV.find(p => p[2].some(s => s[0] === k)) || V3_NAV[0])[0];"""

NAV_RENDER = r"""  const ptabs = $(`<nav class="ptabs" role="tablist" aria-label="Sections">${V3_NAV.map(([k, l]) => `<button role="tab" data-p="${k}">${l}</button>`).join("")}</nav>`);
  app.append(ptabs);
  const tabs = $(`<nav class="tabs" role="tablist">${TABS.map(([k, l]) => `<button role="tab" data-tab="${k}">${l}</button>`).join("")}</nav>`);
  app.append(tabs);
  ptabs.querySelectorAll("button").forEach(b => b.addEventListener("click", (e) => {
    const P = V3_NAV.find(p => p[0] === b.dataset.p); const want = lsGet("v3sub-" + P[0], P[2][0][0]);
    const s = P[2].some(x => x[0] === want) ? want : P[2][0][0];
    NAV_BY_HAND = e.isTrusted; try { tabs.querySelector(`button[data-tab="${s}"]`).click(); } finally { NAV_BY_HAND = false; } }));"""

NAV_SHOW = """    tabs.querySelectorAll("button").forEach(b => b.setAttribute("aria-selected", b.dataset.tab === TAB));
    const P = parentOf(TAB); lsSet("v3sub-" + P, TAB); lsSet("v3tab", TAB);
    ptabs.querySelectorAll("button").forEach(b => b.setAttribute("aria-selected", b.dataset.p === P));
    tabs.querySelectorAll("button").forEach(b => { b.hidden = parentOf(b.dataset.tab) !== P; });"""

CSS = """
/* Nov 15 2026 (Adam: "the brief and trade stories in a cleaner format, almost like a news website"): Brief → Front page / Trade stories */
.news { max-width: 1180px; margin: 0 auto; }
.masthead { text-align: center; border-bottom: 3px double var(--text-primary); padding: 6px 0 10px; margin: 4px 0 18px; }
.masthead .mh-name { font-family: Newsreader, Georgia, "Times New Roman", serif; font-weight: 700; font-size: clamp(30px, 5vw, 46px); letter-spacing: -0.5px; line-height: 1.05; }
.masthead .mh-sub { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; border-top: 1px solid var(--border); margin-top: 8px; padding-top: 6px;
  font-size: 12px; text-transform: uppercase; letter-spacing: 0.8px; color: var(--text-secondary); }
.news-grid { display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 32px; }
@media (max-width: 900px) { .news-grid { grid-template-columns: minmax(0, 1fr); } }
.nkick { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: var(--s2); }
.nkick .nk2 { color: var(--text-muted); font-weight: 600; }
.lead h1, .art h1 { font-family: Newsreader, Georgia, serif; font-weight: 700; font-size: clamp(28px, 4.2vw, 42px); line-height: 1.08; letter-spacing: -0.4px; margin: 6px 0 10px; }
.ndeck { font-family: Newsreader, Georgia, serif; font-size: 20px; line-height: 1.45; color: var(--text-secondary); margin: 0 0 14px; }
.nbyline { font-size: 12.5px; color: var(--text-muted); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 7px 0; margin-bottom: 18px; }
.nbody { font-family: Newsreader, Georgia, serif; font-size: 18.5px; line-height: 1.62; max-width: 720px; }
.nbody p { margin: 0 0 14px; }
.nbody ul { margin: 0 0 16px; padding-left: 22px; } .nbody li { margin: 0 0 8px; }
.nbody a { color: var(--s1); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 2px; }
.nbody h3.nsec, .art h3.nsec { font-family: Inter, system-ui, sans-serif; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.9px;
  margin: 26px 0 8px; padding-top: 10px; border-top: 1px solid var(--border); color: var(--text-primary); }
.rail h4 { font-size: 12px; text-transform: uppercase; letter-spacing: 1px; margin: 0 0 10px; padding-bottom: 6px; border-bottom: 2px solid var(--text-primary); }
.rail section { margin-bottom: 26px; }
.rail .ri { padding: 10px 0; border-bottom: 1px solid var(--border); cursor: pointer; }
.rail .ri:last-child { border-bottom: none; }
.rail .ri b.rt { display: block; font-family: Newsreader, Georgia, serif; font-size: 17.5px; line-height: 1.25; margin: 3px 0; }
.rail .ri:hover b.rt, .ncard:hover h2 { text-decoration: underline; text-decoration-thickness: 1px; }
.rail .ri small { color: var(--text-secondary); line-height: 1.4; display: block; }
.rail .ri.on b.rt { color: var(--s1); }
.ncal { display: grid; grid-template-columns: 54px 1fr; gap: 2px 10px; font-size: 13.5px; }
.ncal .d { font-weight: 700; } .ncal .w { color: var(--text-secondary); font-size: 12.5px; }
.npill { display: inline-block; font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.7px; padding: 2px 7px; border-radius: 3px; }
.npill.building { background: color-mix(in srgb, var(--good) 18%, transparent); color: var(--good); }
.npill.peaking { background: color-mix(in srgb, var(--warning) 22%, transparent); color: color-mix(in srgb, var(--warning) 70%, var(--text-primary)); }
.npill.fading { background: color-mix(in srgb, var(--critical) 16%, transparent); color: var(--critical); }
.npill.resolved { background: var(--neutral-mid); color: var(--text-muted); }
.ngrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0 28px; }
.ncard { padding: 18px 0; border-top: 1px solid var(--border); cursor: pointer; }
.ncard.top { grid-column: 1 / -1; border-top: none; padding-top: 4px; }
.ncard h2 { font-family: Newsreader, Georgia, serif; font-weight: 700; font-size: 25px; line-height: 1.15; margin: 6px 0 8px; }
.ncard.top h2 { font-size: clamp(30px, 4vw, 40px); }
.ncard p { font-family: Newsreader, Georgia, serif; font-size: 17px; line-height: 1.5; color: var(--text-secondary); margin: 0 0 8px; }
.ncard .nchg { font-size: 13.5px; color: var(--text-primary); } .ncard .meta { font-size: 12px; }
.npod { border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; margin: 0 0 18px; background: color-mix(in srgb, var(--s1) 6%, transparent); }
.npod-h { font-weight: 700; font-size: 15px; margin-bottom: 2px; } .npod-t { font-size: 13px; margin-bottom: 6px; }
.npod audio { width: 100%; margin: 6px 0; }
.npod-l { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: 13px; } .npod-l a { color: var(--s1); font-weight: 600; text-decoration: none; }
.nback { background: none; border: none; color: var(--s1); font: inherit; font-weight: 600; cursor: pointer; padding: 0; margin: 0 0 12px; }
.art { max-width: 760px; }
.art .storycard { border: none; background: none; box-shadow: none; padding: 0; margin: 0; }
.art .storycard > summary { display: none; }
.art .stbody { font-family: Newsreader, Georgia, serif; font-size: 18px; line-height: 1.6; }
.art .stbody .sth { font-family: Inter, system-ui, sans-serif; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.9px; margin: 26px 0 8px; padding-top: 10px; border-top: 1px solid var(--border); }
.art .stbody .stpart > b { display: block; font-family: Inter, system-ui, sans-serif; font-size: 14px; margin: 14px 0 4px; }
.art .stbody table, .art .stbody .htiles { font-family: Inter, system-ui, sans-serif; font-size: 14px; }
.art .stbody .sttl li { margin: 0 0 10px; }
.nearlier .ri { display: grid; grid-template-columns: 66px 1fr; gap: 8px; align-items: baseline; }
/* Catalyst map (Dec 16 2026) */
.cmhead { padding: 12px 14px; margin-bottom: 12px; } .cmh { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; align-items: center; } .cmh h2 { margin: 0; font-size: 17px; }
.cmsum { font-size: 14px; color: var(--text-secondary); } .cmh .filters { display: flex; gap: 8px; flex-wrap: wrap; } .cmlv { color: var(--critical); font-weight: 700; }
.cmfr { margin-top: 10px; } .cmrules { margin-top: 8px; } .cmrules summary { cursor: pointer; font-size: 13px; color: var(--s1); } .cmrules div { margin-top: 6px; max-width: 1000px; line-height: 1.5; }
.cmbody { display: grid; grid-template-columns: minmax(0, 1fr) 330px; gap: 12px; align-items: start; margin-bottom: 12px; } .cmmap { padding: 0; overflow: hidden; } .cmsvg { display: block; }
.cmside { padding: 14px; max-height: 800px; overflow: auto; } .cmside h2 { font-size: 16px; margin: 0 0 8px; } .cmside h3 { font-size: 13px; margin: 16px 0 4px; } .cmside p { font-size: 13.5px; line-height: 1.5; margin: 0 0 10px; } .cmback { margin-bottom: 10px; }
.cml line { stroke: var(--text-muted); opacity: .38; } .cml line.opp { stroke: var(--s2); stroke-dasharray: 6 4; opacity: .6; } .cml line.x { stroke-dasharray: 1.5 4; stroke-linecap: round; opacity: .7; }
.cmc, .cms { cursor: pointer; outline: none; } .cmc text, .cms text { text-anchor: middle; font-family: Inter, system-ui, sans-serif; pointer-events: none; }
.cmc rect { fill: var(--text-primary); } .cmc text { fill: var(--surface-1); font-weight: 700; } .cmc.live rect { fill: var(--critical); } .cmc.live text { fill: #fff; }
.cms rect { fill: var(--surface-1); stroke: var(--border); } .cms text { fill: var(--text-primary); font-weight: 600; } .cms.multi rect { stroke: var(--text-primary); stroke-width: 1.6; } .cms.sel rect { stroke: var(--s1); stroke-width: 2.5; }
.cms.u1 rect { fill: color-mix(in srgb, var(--good) 14%, var(--surface-1)); } .cms.u2 rect { fill: color-mix(in srgb, var(--good) 34%, var(--surface-1)); }
.cms.d1 rect { fill: color-mix(in srgb, var(--critical) 14%, var(--surface-1)); } .cms.d2 rect { fill: color-mix(in srgb, var(--critical) 34%, var(--surface-1)); }
.cmc:focus-visible rect, .cms:focus-visible rect { stroke: var(--s1); stroke-width: 3; }
.cmsvg.hot .cml line { opacity: .06; } .cmsvg.hot .cml line.on { opacity: .95; } .cmsvg.hot g[data-id] { opacity: .22; } .cmsvg.hot g[data-id].on { opacity: 1; }
.cmkey { display: flex; flex-wrap: wrap; gap: 4px 16px; padding: 8px 12px 10px; font-size: 12px; border-top: 1px solid var(--grid); } .cmkey i { display: inline-block; width: 22px; border-top: 2px solid var(--text-muted); vertical-align: middle; margin-right: 5px; } .cmkey .k2 { border-top: 2px dashed var(--s2); } .cmkey .k3 { border-top: 2px dotted var(--text-muted); } .cmkey .km { border: 1.6px solid var(--text-primary); border-radius: 4px; padding: 0 4px; font-size: 11px; }
.cmlist { display: flex; flex-direction: column; } .cmrow { display: flex; justify-content: space-between; align-items: center; gap: 8px; font: inherit; text-align: left; color: inherit; background: none; border: 0; border-bottom: 1px solid var(--grid); padding: 8px 4px; cursor: pointer; min-height: 44px; } .cmrow:hover { background: var(--surface-0); }
.cmn b { display: block; font-size: 13.5px; } .cmn small { font-size: 12px; } .cmw { display: flex; align-items: center; gap: 8px; flex: none; font-size: 13px; } .cmsp polyline { fill: none; stroke: var(--s1); stroke-width: 1.6; } .cmsp line { stroke: var(--text-muted); stroke-dasharray: 2 3; stroke-width: 1; }
.cmcs { padding-left: 18px; font-size: 13.5px; line-height: 1.5; } .cmcs li { margin-bottom: 8px; } .cmgone { line-height: 1.7; } .cmtab { margin-bottom: 12px; } .cmtab .head { padding: 12px 14px; } .cmtab .head h2 { font-size: 16px; margin: 0; } .cmtab .tkl { color: inherit; text-decoration: none; } .cmtab .tkl:hover { text-decoration: underline; } .cmgo, .cmnews a { color: var(--s1); } .cmwhy { white-space: normal; min-width: 180px; max-width: 320px; }
@media (max-width: 900px) { .cmbody { grid-template-columns: minmax(0, 1fr); } .cmside { max-height: none; } }
/* v3 (Oct 30 2026): parent tabs → sub-tabs */
.ptabs { display: flex; gap: 6px; margin: 0 0 6px; overflow-x: auto; scrollbar-width: none; }
.ptabs::-webkit-scrollbar { display: none; }
.ptabs button { flex: none; background: none; border: 1px solid var(--border); border-radius: 999px; padding: 6px 16px; font: inherit;
  font-size: 14px; font-weight: 600; color: var(--text-secondary); cursor: pointer; }
.ptabs button[aria-selected="true"] { background: var(--text-primary); border-color: var(--text-primary); color: var(--surface-0); }
/* third row (Stocks → Setups → Lined-up buys …) */
.tabs3 { display: flex; gap: 6px; flex-wrap: wrap; margin: 4px 0 12px; }
.tabs3 button { background: none; border: 1px solid var(--border); border-radius: 8px; padding: 5px 12px; font: inherit; font-size: 13px;
  font-weight: 600; color: var(--text-secondary); cursor: pointer; }
.tabs3 button[aria-selected="true"] { border-color: var(--s1); color: var(--s1); background: color-mix(in srgb, var(--s1) 10%, transparent); }
.v3tag { font-size: 11px; font-weight: 700; letter-spacing: .04em; padding: 2px 7px; border-radius: 999px; vertical-align: middle;
  border: 1px solid var(--border); color: var(--text-secondary); margin-left: 6px; }
.xopen.revflag { display: none; }
/* wider on desktop (Adam, Oct 30: "the entire thing looks narrow") */
.wrap { max-width: min(1760px, 96vw); }
/* light / dark switch */
.modesw { display: inline-flex; border: 1px solid var(--border); border-radius: 999px; overflow: hidden; }
.modesw button { background: none; border: 0; padding: 6px 12px; font: inherit; font-size: 13px; font-weight: 600; color: var(--text-secondary); cursor: pointer; }
.modesw button[aria-pressed="true"] { background: var(--text-primary); color: var(--surface-0); }
/* compact long / short side cards */
.pulse.p3 { margin-bottom: 12px; }
.pside3 { padding: 10px 14px; }
.pside3 .head { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.pside3 .kicker { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: var(--text-muted); }
.pside3 .p3v { font-family: "JetBrains Mono", ui-monospace, monospace; font-size: 20px; font-weight: 800; }
.pside3 .p3v small { font-size: 12px; color: var(--text-muted); font-weight: 600; }
.pside3 .p3lbl { font-size: 13px; font-weight: 600; }
.pside3 .p3m { flex: 1 1 80px; min-width: 60px; margin: 0; height: 6px; }
.pside3 .p3spark { flex: none; }
.p3parts { display: flex; flex-wrap: wrap; gap: 4px 6px; margin-top: 8px; }
.p3chip { font-size: 12px; padding: 2px 8px; border-radius: 999px; border: 1px solid var(--border); color: var(--text-secondary); white-space: nowrap; cursor: help; }
.p3chip b { font-family: "JetBrains Mono", ui-monospace, monospace; margin-right: 3px; color: var(--text-primary); }
.p3chip.full { border-color: var(--good); } .p3chip.part { border-color: var(--warning); }
.p3chip .meta { margin-left: 3px; }
/* Theme Dash */
.tdhead { padding: 12px 14px; margin-bottom: 12px; }
.tdbar { display: flex; height: 26px; border-radius: 6px; overflow: hidden; font-size: 12.5px; font-weight: 600; }
.tdbar > div { display: flex; align-items: center; padding: 0 10px; white-space: nowrap; min-width: 90px; color: #fff; }
.tdbar .tdbh { background: var(--good); } .tdbar .tdbl { background: var(--critical); justify-content: flex-end; }
.tdbar b { margin-right: 4px; font-family: "JetBrains Mono", ui-monospace, monospace; }
.tdsub { margin: 6px 0 8px; }
.tdhead .filters { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.tdbody { display: grid; grid-template-columns: 1fr minmax(380px, 44%); gap: 12px; align-items: start; }
.tdchart { position: sticky; top: 52px; padding: 10px; display: flex; flex-direction: column; height: calc(100vh - 70px); min-height: 420px; }
.tdch-h { display: flex; justify-content: space-between; gap: 8px; align-items: flex-start; margin-bottom: 8px; }
.tdch-t { font-size: 18px; } .tdch-b { display: flex; gap: 6px; flex: none; } .tdch-b .xopen { text-decoration: none; }
.tdtv { flex: 1; width: 100%; border: 0; border-radius: 8px; background: var(--surface-0); }
.tdcols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.tdcol-h { font-weight: 700; font-size: 13.5px; padding: 0 0 6px; margin-bottom: 6px; border-bottom: 2px solid var(--border); }
.tdcol-h.hcol { border-color: var(--good); } .tdcol-h.lcol { border-color: var(--critical); }
.tdgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 8px 14px; }
.tdg { padding: 6px 0 8px; border-bottom: 1px solid var(--grid); }
.tdg-h { display: flex; justify-content: space-between; gap: 8px; align-items: baseline; margin-bottom: 4px; }
.tdg-n { font-weight: 600; font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tdg-h .meta { font-size: 11.5px; white-space: nowrap; }
.tdchips { display: flex; flex-wrap: wrap; gap: 4px; }
.tdchip { font: inherit; font-size: 12px; font-weight: 600; padding: 2px 7px; border-radius: 6px; border: 1px solid var(--border); background: var(--surface-0);
  color: var(--text-primary); cursor: pointer; display: inline-flex; gap: 4px; align-items: baseline; }
.tdchip small { font-family: "JetBrains Mono", ui-monospace, monospace; font-size: 10.5px; font-weight: 500; color: var(--text-secondary); }
.tdchip.u1 { background: color-mix(in srgb, var(--good) 12%, var(--surface-0)); } .tdchip.u2 { background: color-mix(in srgb, var(--good) 28%, var(--surface-0)); }
.tdchip.d1 { background: color-mix(in srgb, var(--critical) 12%, var(--surface-0)); } .tdchip.d2 { background: color-mix(in srgb, var(--critical) 28%, var(--surface-0)); }
.tdchip:hover { border-color: var(--text-muted); } .tdchip.on { outline: 2px solid var(--s1); outline-offset: 1px; }
.tdnone { padding: 8px 0; }
.tdmore { font: inherit; font-size: 11.5px; color: var(--text-muted); background: none; border: 1px dashed var(--border); border-radius: 6px; padding: 2px 7px; cursor: pointer; }
.tdrest { display: contents; } .tdrest[hidden] { display: none; } .tdrest .tdchip { opacity: .8; }
.orsubs a { margin-right: 4px; font-size: 12px; }
.orpick { margin: 16px 0 12px; padding: 10px 14px; } .orpick .head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; } .orpick h2 { font-size: 16px; margin: 0; }
.orpickctl { display: flex; gap: 8px; align-items: center; } .orpickctl select { font: inherit; font-size: 13px; padding: 5px 8px; border-radius: 8px; border: 1px solid var(--border); background: var(--surface-0); color: var(--text-primary); max-width: 320px; }
@media (max-width: 520px) { .tdch-h { flex-wrap: wrap; } }
/* Oracle */
.orhead { padding: 12px 14px; margin-bottom: 12px; } .orhead h2 { font-size: 16px; margin: 0 0 8px; }
.orhead .filters { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; } .orsub, .orov { margin-top: 8px; } .orq { min-width: 280px; }
.orbkbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 8px; } .orbkctl { display: inline-flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.orbknew { min-width: 170px; padding: 6px 9px; border: 1px solid var(--border); border-radius: 8px; background: transparent; color: inherit; font: inherit; } .orbkbox { flex-basis: 100%; } .orbkbox textarea { display: block; width: 100%; margin: 6px 0; font: 12px ui-monospace, monospace; }
.orbkc { white-space: nowrap; } .orbkp { font-size: 11px; padding: 2px 7px; margin: 1px 2px; border-radius: 10px; border: 1px solid var(--border); background: transparent; color: var(--text-muted); cursor: pointer; }
.orbkp.on { background: color-mix(in srgb, #2f6fdf 18%, transparent); border-color: #2f6fdf; color: inherit; font-weight: 600; }
.orbkt { display: inline-block; font-size: 10px; padding: 0 6px; margin-left: 5px; border-radius: 8px; background: color-mix(in srgb, #2f6fdf 15%, transparent); }
.orpickbk { margin-top: 6px; }
.oracc { display: inline-block; font-size: 11px; font-weight: 600; padding: 1px 6px; border-radius: 4px; margin-right: 4px; background: color-mix(in srgb, var(--up) 18%, transparent); color: var(--up); white-space: nowrap; }
.oracc.running { background: color-mix(in srgb, var(--s2, #d95926) 18%, transparent); color: var(--s2, #d95926); } .oracc.st { background: var(--surface-2, rgba(127,127,127,.15)); color: inherit; font-weight: 500; }
.orvs small { display: block; } .oraccnote { margin-top: 8px; max-width: 1100px; }
.orpager { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 10px; } .orpager button[disabled] { opacity: .4; cursor: default; }
.orgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px; }
.orchart { padding: 10px 12px; position: relative; }
.orch-h { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; margin-bottom: 6px; } .orch-h .meta { font-size: 11.5px; }
.orsvg { width: 100%; height: 260px; display: block; overflow: visible; }
.oraxis { position: absolute; left: 14px; right: 12px; top: 38px; height: 260px; pointer-events: none; }
.oraxis span { position: absolute; left: 0; transform: translateY(-50%); font-size: 10.5px; color: var(--text-muted); background: var(--surface-1); padding: 0 3px; border-radius: 3px; }
.msc .filters { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0; }
.mst1 th small { display: block; font-weight: 400; color: var(--text-muted); font-size: 10.5px; } .mst1 .msn { display: block; font-size: 11px; max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mst1 td.msbig { font-weight: 700; } .msscroll { max-height: max(420px, calc(100vh - 260px)); overflow: auto; } .msscroll table { border-collapse: separate; border-spacing: 0; } .msscroll thead th { position: sticky; top: 0; background: var(--surface-1); z-index: 1; }
.msdeal { font-size: 10px; padding: 0 4px; border-radius: 6px; background: color-mix(in srgb, #c49a1a 28%, transparent); }
.orxaxis { position: relative; height: 16px; margin-top: 3px; border-top: 1px solid var(--grid); }
.orxaxis span { position: absolute; top: 2px; transform: translateX(-50%); font-size: 10.5px; color: var(--text-muted); white-space: nowrap; }
.orgridl { stroke: var(--grid); stroke-width: 1; vector-effect: non-scaling-stroke; }
.orzero { stroke: var(--text-muted); stroke-width: 1; stroke-dasharray: 2 3; vector-effect: non-scaling-stroke; }
.orl { fill: none; stroke-width: 1.6; opacity: .9; vector-effect: non-scaling-stroke; cursor: pointer; transition: opacity .12s; }
.orl.dim { opacity: .12; } .orl.on { opacity: 1; stroke-width: 3; }
.orspy { fill: none; stroke: var(--text-secondary); stroke-width: 1.6; stroke-dasharray: 5 4; vector-effect: non-scaling-stroke; pointer-events: none; }
.ormed { fill: none; stroke: var(--text-primary); stroke-width: 2.6; vector-effect: non-scaling-stroke; pointer-events: none; }
.orrank { display: flex; flex-wrap: wrap; gap: 4px 10px; margin-top: 8px; font-size: 12px; }
.orrank span { cursor: pointer; display: inline-flex; align-items: center; gap: 4px; padding: 1px 4px; border-radius: 4px; }
.orrank span.on, .ortable tr.on td { background: color-mix(in srgb, var(--s1) 14%, transparent); }
.orrank i, .orsw { display: inline-block; width: 10px; height: 3px; border-radius: 2px; vertical-align: middle; margin-right: 6px; }
/* Oct 31 (Adam: "make this table scrollable, I can't see the graphs past ~17 names"): the table scrolls inside its own box with the
   header pinned, so the charts above stay on screen while you hover rows */
.ortable .scroll { max-height: max(280px, calc(100vh - 560px)); overflow: auto; overscroll-behavior: contain; }
.ortable .scroll table { border-collapse: separate; border-spacing: 0; }
.ortable .scroll thead th { position: sticky; top: 0; z-index: 2; background: var(--surface-1, var(--bg, #fff)); box-shadow: 0 1px 0 var(--border); }
.pwn { white-space: nowrap; line-height: 1.7; } .pwn .tg { font-size: 11px; }
.eodban { margin: 0 0 12px; padding: 9px 14px; border-radius: 10px; border: 1px solid color-mix(in srgb, var(--warning) 45%, transparent);
  background: color-mix(in srgb, var(--warning) 10%, transparent); font-size: 14px; }
.eodtag { display: inline-block; margin-left: 6px; font-size: 11px; font-weight: 600; letter-spacing: 0; text-transform: none; padding: 1px 7px;
  border-radius: 999px; color: var(--warning); border: 1px solid color-mix(in srgb, var(--warning) 45%, transparent); vertical-align: middle; }
.sgun td { background: color-mix(in srgb, var(--warning) 7%, transparent); } .sgno { color: var(--warning); font-size: 12px; }
.ipcard .p3chip.ipk-news, .ipcard .p3chip.ipk-earnings { border-color: var(--accent); } .ipcard .p3chip.ipk-breakdown { color: var(--critical); }
.ipcard .p3chip.ipk-today { color: var(--good); font-weight: 600; } .aircard td small.meta { white-space: normal !important; } .aircard td:nth-child(3) { min-width: 300px; max-width: 380px; } .ipcard td.l small.meta { white-space: nowrap; }
.ortable .head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.ortable td.orsel { font-weight: 700; } .ortable tr[data-t] { cursor: pointer; } .orspyrow td { border-top: 2px solid var(--border); }
@media (max-width: 900px) { .orgrid { grid-template-columns: 1fr; } .orsvg, .oraxis { height: 200px; } }
@media (max-width: 900px) { .tdbody { grid-template-columns: 1fr; } .tdchart { position: static; height: 420px; min-height: 0; order: -1; } .tdcols { grid-template-columns: 1fr; } }
@media (max-width: 520px) { .p3chip .meta { display: none; } .p3chip { font-size: 11.5px; padding: 1px 7px; } .pside3 .p3lbl { flex-basis: 100%; order: 5; } }
</style>"""

PULSE_V3 = r"""function pulseCard(T) {   // v3: compact long / short sides (Adam, Oct 30: "take up much less space heightwise")
  const P = T.pulse, H = T.pulse_hist || [];
  const side = (kind) => {
    const v = P[kind], label = P[kind + "_label"], parts = P[kind + "_parts"];
    const col = kind === "long" ? (v >= 6 ? "var(--good)" : v >= 4 ? "var(--warning)" : "var(--critical)")
                                : (v >= 6 ? "var(--critical)" : v >= 4 ? "var(--warning)" : "var(--text-muted)");
    const vals = H.map(h => h[kind]), w = 110, h = 24, n = Math.max(vals.length - 1, 1);
    const pts = vals.map((x, i) => `${(i / n * w).toFixed(1)},${(h - 2 - x / 10 * (h - 4)).toFixed(1)}`).join(" ");
    const spark = vals.length > 2 ? `<svg class="p3spark" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-label="${kind} score, last ${vals.length} days"><title>Last ${vals.length} trading days</title><polyline points="${pts}" fill="none" stroke="${col}" stroke-width="1.8"/></svg>` : "";
    const chip = (p) => `<span class="p3chip ${p.pts >= p.max ? "full" : p.pts > 0 ? "part" : ""}" title="${esc(p.value)} · ${esc(p.note)}"><b>${p.pts}/${p.max}</b>${esc(p.name)}<span class="meta">${esc(p.value)}</span></span>`;
    return `<div class="card pside3"><div class="head"><span class="kicker">${kind === "long" ? "Long side" : "Short side"}</span>
      <b class="p3v" style="color:${col}">${v}<small>/10</small></b><span class="p3lbl">${esc(label)}</span>
      <div class="meter p3m"><i style="width:${v * 10}%;background:${col}"></i></div>${spark}</div>
      <div class="p3parts">${parts.map(chip).join("")}</div></div>`;
  };
  return $(`<section class="pulse p3">${side("long")}${side("short")}</section>`);
}
function pulseCardV1(T) {"""

MODE_BTN_OLD = '<button class="xopen themebtn" title="Light / dark / follow the device">Theme: <span class="themelbl"></span></button>'
MODE_BTN_NEW = '<div class="modesw" role="group" aria-label="Light or dark mode"><button data-m="light">☀ Light</button><button data-m="dark">☾ Dark</button></div>'
MODE_JS_OLD = '  { const MODES = ["auto", "light", "dark"], lbl = app.querySelector(".themelbl");\n    const apply = (m) => { if (m === "auto") document.documentElement.removeAttribute("data-theme"); else document.documentElement.setAttribute("data-theme", m); lbl.textContent = m[0].toUpperCase() + m.slice(1); };\n    let m = lsGet("theme", "auto"); apply(m);\n    app.querySelector(".themebtn").addEventListener("click", () => { m = MODES[(MODES.indexOf(m) + 1) % 3]; lsSet("theme", m); apply(m); }); }'
MODE_JS_NEW = r"""  { const sw = app.querySelector(".modesw");   // v3: plain Light / Dark switch; first visit follows the device
    const apply = (m) => { document.documentElement.setAttribute("data-theme", m); sw.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.m === m)); };
    let m = lsGet("theme", "auto"); if (m !== "light" && m !== "dark") { try { m = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"; } catch (e) { m = "light"; } }
    apply(m);
    sw.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; lsSet("theme", b.dataset.m); apply(b.dataset.m); }); }"""

# (what v1 says, what v3 says instead, why)
SWAPS = [
    # Oct 31: on Theme Dash, live refreshes repaint the groups in place so the TradingView chart isn't reloaded
    ('function rerenderPanel() {\n  const panel = document.querySelector(".panel"); if (!panel) return;\n',
     'function rerenderPanel() {\n  const panel = document.querySelector(".panel"); if (!panel) return;\n'
     '  if (paneRepaint()) return;\n',
     "Theme Dash repaints in place on live refresh"),
    ('const paneRepaint = () => false;', 'const paneRepaint = () => { const f = TAB === "themedash" ? TD_PAINT : TAB === "gcat" ? CM_PAINT : null; if (!f || !f()) return false;\n'
     '  VIEW_VER++; if (PANES[TAB]) PANES[TAB].ver = VIEW_VER; return true; };', "Theme Dash and the Catalyst map update in place"),
    ('const TABS = [["readout", "Read-out"], ["breadth", "Breadth"], ["premarket", "Pre-market"], ["intraday", "Intraday"], ["themes", "Themes"],\n'
     '  ["rotation", "Rotation"], ["biotech", "Biotech"], ["setups", "Setups"], ["stocks", "Stocks"], ["stories", "Trade Stories"]];\n'
     'const TAB_ALIAS = { best: "setups", trades: "setups", launch: "setups", browse: "themes" };\n'
     'const tabOf = (k) => TAB_ALIAS[k] || k;',
     None, "v3 navigation (filled in by build)"),
    ('let TAB = "readout";', 'let TAB = "bbase"; try { const v = localStorage.getItem("v3tab"); if (v && TABS.some(t => t[0] === v)) TAB = v; } catch (e) {}', "opens on the last tab used (first visit: Base watch, Nov 27)"),
    ('  const tabs = $(`<nav class="tabs" role="tablist">${TABS.map(([k, l]) => `<button role="tab" data-tab="${k}">${l}</button>`).join("")}</nav>`);\n'
     '  app.append(tabs);', NAV_RENDER, "parent row + sub-tab row"),
    ('    tabs.querySelectorAll("button").forEach(b => b.setAttribute("aria-selected", b.dataset.tab === TAB));',
     NAV_SHOW, "highlight parent, show only its sub-tabs"),
    ('  app.append(aiScoreCard(getT()));\n', '', "AI scorecard removed from the Themes tab (Adam, Oct 30)"),
    # Nov 4 (Adam: "take away 'browse groups and their stocks', it's duplicative"): v3 Themes = the table only
    ('  bar.querySelector(".filters").append(chips("View", [["table", "Themes & sub-themes table"], ["browse", "Browse groups and their stocks"]], UI, "tmode",\n'
     '    () => { lsSet("themesMode", UI.tmode); rerenderPanel(); }));\n', '', "Browse view chips removed"),
    ('  (UI.tmode === "browse" ? renderBrowse : renderThemes)(app);', '  renderThemes(app);', "v3 Themes always shows the table"),
    ('<title>Market Monitor</title>', '<title>Market Monitor v3</title>', "title"),
    ('<div><h1>Market Monitor</h1>', '<div><h1>Market Monitor <span class="v3tag">v3</span></h1>', "header badge"),
    ('function pulseCard(T) {', PULSE_V3, "compact long / short cards (v1 version kept as pulseCardV1)"),
    (MODE_BTN_OLD, MODE_BTN_NEW, "Light / Dark switch in the header"),
    (MODE_JS_OLD, MODE_JS_NEW, "Light / Dark switch behaviour"),
    ('  const R = { themes: renderThemesTab,', '  const R = { bbase: renderTradeNow, bwhat: renderWhatToTrade, themedash: renderThemeDash, oracle: renderOracle, gcat: renderCatMap, grotation: renderGroupRotation, ssetups: renderStockSetups, sleaders: renderLeadership, sstrong: renderStrongest, sinplay: renderInPlay, sheavy: renderHeavy, mcheck: renderChecklist, bfront: renderFrontPage, bstories: renderNewsStories, gstairs: renderStairsV3, gbio: renderBiotech, sairev: renderAIRev, breadth: renderBreadthV3, gpop: renderPopWatch, gemerge: renderEmerge, grsrank: renderRsRanks, themes: renderThemesTab,', "Theme Dash renderer"),
    ('function renderTab(panel) {', None, "Theme Dash code (v3_themedash.js) before renderTab"),
    # Nov 4 (Adam): Market health lives on Stocks → Leadership, and the stat tiles aren't needed ("I just look at the charts") →
    # v3 Breadth = regime, macro strip, washout card, signals, charts, table. v1 keeps them.
    ('  if (DATA.themes && DATA.themes.leadership) app.append(healthCard(DATA.themes.leadership));\n', '', "Breadth: Market health card off (on Leadership)"),
    ('  app.append(tl);\n  if (last.nh != null) {', '  if (last.nh != null) {', "Breadth: first tile row off"),
    ('    app.append(tl2);\n  }', '  }', "Breadth: highs / lows tiles off"),
    ('    app.append(tl3);\n  }', '  }', "Breadth: money tiles off"),
    ('  if (VT && VT.v != null) app.append(tiltTiles(VT));\n', '', "Breadth: volume tilt tiles off"),
    ('  if (last.clv_all != null) app.append(closeTiles(rows, last));\n', '', "Breadth: who-won-the-close tiles off"),
    ('  if (DX && DX.dev != null) app.append(dixTiles(DX));\n', '', "Breadth: hidden buying tiles off"),
    ('</style>', CSS, "v3 styles (first </style> only)"),
    ('family=Inter:wght@400;500;600;700&', 'family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,400;6..72,600;6..72,700&', "Newsreader serif for the Brief"),
]


REL_FILES = ["anchors.json", "agent/macro_brief.json", "story.json", "stories.json", "futures.json", "premarket.json", "epboard.json"]


def page(template_text):
    html = template_text
    for old, new, why in SWAPS:
        n = html.count(old)
        if old == "</style>":
            n = 1 if n >= 1 else 0
        if n != 1:
            raise ValueError(f"v3 build: expected the v1 template to contain this exactly once ({why}); found {n}")
        if new is None and old.startswith("function renderTab"):
            new = THEMEDASH_JS.read_text() + "\n" + ORACLE_JS.read_text() + "\n" + TABS_JS.read_text() + "\n" + CATMAP_JS.read_text() + "\n" + old
        elif new is None:
            new = NAV_JS % json.dumps([[k, l, [list(s) for s in subs]] for k, l, subs in NAV])
        html = html.replace(old, new, 1)
    # Nov 4: v3 lives in docs/v3/, the side files (pre-market quotes, futures, stories …) sit one folder up in docs/
    for f in REL_FILES:
        old = f'fetch("{f}?cb='
        if html.count(old) != 1:
            raise ValueError(f"v3 build: expected one fetch of {f} in the v1 template; found {html.count(old)}")
        html = html.replace(old, f'fetch("../{f}?cb=', 1)
    return html


def build(data):
    out = config.DOCS_DIR / "v3"
    out.mkdir(parents=True, exist_ok=True)
    html = page(TEMPLATE.read_text()).replace("/*__DATA__*/null", embed(data), 1)
    (out / "index.html").write_text(html)
    return out / "index.html"
