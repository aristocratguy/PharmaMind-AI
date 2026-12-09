"""PharmaMind AI - visual theme. Colours, fonts and the page CSS. No Streamlit calls here.

Palette: deep forest green, dark teal, emerald, soft mint, warm champagne/gold, warm white.
The CSS string starts with <style> and has no blank lines (a blank line makes Markdown print it as text)."""

C = {
    "forest": "#0B2B22",      # deepest green (hero, footer)
    "teal": "#0F4C45",        # dark teal
    "emerald": "#14825F",     # primary action colour
    "emerald_d": "#0E6A4C",
    "mint": "#E3F1E8",        # soft mint surface
    "mint_l": "#F0F7F2",
    "gold": "#C9A66B",        # champagne / gold accent
    "gold_l": "#F4EAD3",
    "gold_d": "#8A5F12",      # text on gold surfaces
    "bg": "#F7F8F4",          # warm white page
    "card": "#FFFFFF",
    "ink": "#10241E",
    "muted": "#52665F",
    "line": "#D8E2DA",
    "bad": "#A63A2B",
    "bad_l": "#F7E4E0",
}

FONT_LINK = (
    "<link rel='preconnect' href='https://fonts.googleapis.com'>"
    "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600"
    "&family=Source+Sans+3:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap'>"
)

CSS = """<style>
:root { --forest:#0B2B22; --teal:#0F4C45; --emerald:#14825F; --emerald-d:#0E6A4C; --mint:#E3F1E8; --mint-l:#F0F7F2; --gold:#C9A66B; --gold-l:#F4EAD3; --gold-d:#8A5F12; --bg:#F7F8F4; --ink:#10241E; --muted:#52665F; --line:#D8E2DA; --bad:#A63A2B; --bad-l:#F7E4E0; --card:#FFFFFF; --line-s:#EDF2EE; --chip:#ECEFEC; --off:#E6EEE8; --bd:#C4D4C9; --bd-mint:#CFE3D6; --bd-gold:#E3D2AC; --bd-bad:#E5B9B1; --gold-text:#6E4B0F; --bad-text:#7C2A1E; --grid:#E3EAE5; --em:#14825F; --gd:#C9A66B; --tealc:#0F4C45; --base-bar:#A8B8AF; --serif:'Newsreader',Georgia,'Times New Roman',serif; --sans:'Source Sans 3',system-ui,-apple-system,'Segoe UI',sans-serif; --mono:'JetBrains Mono',ui-monospace,Consolas,monospace; }
.stApp { background: var(--bg); color: var(--ink); font-family: var(--sans); }
.stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button, .stApp [data-testid="stMarkdownContainer"] { font-family: var(--sans); font-size-adjust: 0.53; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { font-family: var(--serif); color: var(--ink); letter-spacing: -0.01em; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], footer { display: none !important; }
.block-container { max-width: 1180px; padding: 0.6rem 1.25rem 3rem 1.25rem; }
a:focus-visible, button:focus-visible, input:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; }
.pm-nav { display: flex; align-items: center; justify-content: space-between; gap: 18px; padding: 10px 4px 14px 4px; flex-wrap: wrap; }
.pm-brand { display: flex; align-items: center; gap: 10px; text-decoration: none !important; color: var(--ink) !important; font-family: var(--serif); font-size: 22px; font-weight: 600; }
.pm-brand b { color: var(--emerald); font-weight: 600; }
.pm-links { display: flex; gap: 4px; flex-wrap: wrap; }
.pm-links a { text-decoration: none !important; color: var(--muted) !important; font-size: 15px; font-weight: 500; padding: 8px 14px; border-radius: 999px; transition: background .15s, color .15s; }
.pm-links a:hover { background: var(--mint); color: var(--ink) !important; }
.pm-links a.on { background: var(--mint); color: var(--teal) !important; font-weight: 600; }
.pm-cta, .pm-btn { display: inline-block; text-decoration: none !important; background: var(--emerald); color: #FFFFFF !important; font-weight: 600; font-size: 15px; padding: 11px 22px; border-radius: 999px; border: 1.5px solid var(--emerald); transition: background .15s, transform .15s; }
.pm-cta:hover, .pm-btn:hover { background: var(--emerald-d); transform: translateY(-1px); }
.pm-btn.ghost { background: transparent; color: #E9F4EE !important; border-color: rgba(233,244,238,.55); }
.pm-btn.ghost:hover { background: rgba(255,255,255,.1); }
.pm-btn.gold { background: var(--gold); border-color: var(--gold); color: var(--forest) !important; }
.pm-btn.gold:hover { background: #D8B982; }
.pm-hero { position: relative; overflow: hidden; border-radius: 26px; padding: 56px 56px 52px; background: linear-gradient(120deg, #0B2B22 0%, #0F4C45 100%); color: #EAF4EE; }
.pm-hero-grid { display: grid; grid-template-columns: 1.25fr 1fr; gap: 28px; align-items: center; }
.pm-eyebrow { font-size: 12.5px; font-weight: 600; letter-spacing: 2px; text-transform: uppercase; color: var(--gold); margin: 0 0 14px 0; }
.stApp .pm-hero h1 { font-family: var(--serif); font-weight: 500; font-size: 54px; line-height: 1.08; color: #F7FBF8; margin: 0 0 18px 0; padding: 0; }
.pm-hero p.sub { font-size: 18px; line-height: 1.6; color: #C9DDD3; max-width: 560px; margin: 0 0 28px 0; }
.pm-actions { display: flex; gap: 12px; flex-wrap: wrap; }
.pm-art svg { width: 100%; height: auto; display: block; }
.pm-strip { display: flex; flex-wrap: wrap; gap: 8px 26px; margin: 16px 4px 4px 4px; font-size: 13.5px; color: var(--muted); }
.pm-strip span::before { content: ''; display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: var(--gold); margin-right: 9px; }
.pm-sec { margin: 54px 0 0 0; }
.pm-sec h2 { font-size: 34px; font-weight: 500; line-height: 1.15; margin: 0 0 10px 0; padding: 0; }
.pm-sec .lead { font-size: 17px; line-height: 1.65; color: var(--muted); max-width: 720px; margin: 0 0 24px 0; }
.pm-kick { font-size: 12.5px; font-weight: 600; letter-spacing: 2px; text-transform: uppercase; color: var(--emerald); margin: 0 0 8px 0; }
.pm-grid { display: grid; gap: 16px; }
.pm-grid.c4 { grid-template-columns: repeat(4, 1fr); }
.pm-grid.c3 { grid-template-columns: repeat(3, 1fr); }
.pm-grid.c2 { grid-template-columns: repeat(2, 1fr); }
.pm-card { background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 22px 24px; box-shadow: 0 1px 2px rgba(11,43,34,.04), 0 6px 18px rgba(11,43,34,.05); }
.pm-card h3, .pm-card h4 { font-family: var(--serif); font-weight: 500; font-size: 20px; margin: 0 0 8px 0; padding: 0; color: var(--ink); }
.pm-card p { margin: 0 0 8px 0; font-size: 15px; line-height: 1.6; color: var(--muted); }
.pm-card p:last-child { margin-bottom: 0; }
.pm-card.mint { background: var(--mint-l); border-color: var(--bd-mint); }
.pm-card.gold { background: var(--gold-l); border-color: var(--bd-gold); }
.pm-card.gold h3, .pm-card.gold h4 { color: var(--gold-d); }
.pm-card.gold p, .pm-card.gold li { color: var(--gold-text); }
.pm-card.bad { background: var(--bad-l); border-color: var(--bd-bad); }
.pm-card.bad p, .pm-card.bad h4 { color: var(--bad-text); }
.pm-card ul { margin: 8px 0 0 0; padding-left: 20px; } .pm-card li { font-size: 15px; line-height: 1.6; color: var(--muted); margin-bottom: 4px; }
.pm-ico { width: 44px; height: 44px; border-radius: 12px; background: var(--mint); display: flex; align-items: center; justify-content: center; margin-bottom: 14px; }
.pm-ico svg { width: 24px; height: 24px; stroke: var(--emerald-d); fill: none; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.pm-card.gold .pm-ico { background: var(--bd-gold); } .pm-card.gold .pm-ico svg { stroke: var(--gold-d); }
.pm-flow { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0; position: relative; }
.pm-flow .st { position: relative; padding: 0 22px 0 0; }
.pm-flow .st .n { width: 38px; height: 38px; border-radius: 50%; background: var(--forest); color: var(--gold); font-family: var(--serif); font-weight: 600; font-size: 17px; display: flex; align-items: center; justify-content: center; margin-bottom: 14px; position: relative; z-index: 1; }
.pm-flow .st:not(:last-child)::after { content: ''; position: absolute; top: 19px; left: 38px; right: 0; height: 2px; background: repeating-linear-gradient(90deg, var(--gold) 0 6px, transparent 6px 12px); }
.pm-flow h4 { font-family: var(--serif); font-weight: 500; font-size: 19px; margin: 0 0 6px 0; padding: 0; }
.pm-flow p { font-size: 14.5px; line-height: 1.55; color: var(--muted); margin: 0; }
.pm-split { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.pm-foot { margin-top: 64px; background: var(--forest); color: #B9CFC4; border-radius: 22px; padding: 34px 38px; }
.pm-foot-grid { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 28px; }
.pm-foot h5 { font-family: var(--serif); font-weight: 500; font-size: 17px; color: #F2F8F4; margin: 0 0 10px 0; padding: 0; }
.pm-foot p, .pm-foot a { font-size: 14px; line-height: 1.6; color: #B9CFC4 !important; margin: 0 0 6px 0; display: block; text-decoration: none !important; }
.pm-foot a:hover { color: #FFFFFF !important; }
.pm-disc { margin-top: 24px; padding-top: 18px; border-top: 1px solid rgba(255,255,255,.14); font-size: 13px; line-height: 1.6; color: #9DB7AB; }
.pm-disc b { color: var(--gold); font-weight: 600; }
.pm-page-title { margin: 8px 0 22px 0; }
.pm-page-title h1 { font-family: var(--serif); font-weight: 500; font-size: 42px; line-height: 1.1; margin: 0 0 10px 0; padding: 0; }
.pm-page-title p { font-size: 17px; line-height: 1.6; color: var(--muted); max-width: 760px; margin: 0; }
.pm-badge { display: inline-block; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; font-weight: 600; margin-bottom: 10px; }
.pm-badge.in { background: var(--mint); color: var(--teal); }
.pm-badge.out { background: var(--gold-l); color: var(--gold-d); }
.pm-badge.bad { background: var(--bad-l); color: var(--bad-text); }
.pm-big { font-family: var(--serif); font-size: 58px; font-weight: 500; line-height: 1; color: var(--teal); margin: 4px 0 6px 0; }
.pm-big small { font-family: var(--sans); font-size: 14px; font-weight: 500; color: var(--muted); margin-left: 8px; }
.pm-big.gold { color: var(--gold-d); font-size: 40px; }
.pm-kv { display: grid; grid-template-columns: auto 1fr; gap: 6px 16px; font-size: 14.5px; margin: 12px 0 0 0; }
.pm-kv dt { color: var(--muted); } .pm-kv dd { margin: 0; color: var(--ink); font-weight: 500; text-align: right; }
.pm-mono { font-family: var(--mono); font-size: 13px; background: var(--mint-l); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; word-break: break-all; color: var(--ink); }
.pm-struct { background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; padding: 8px; }
.pm-struct svg { width: 100%; height: auto; max-height: 340px; display: block; margin: 0 auto; }
.pm-pipe { display: grid; gap: 10px; margin: 6px 0 4px 0; }
.pm-pipe .row { display: grid; grid-template-columns: 26px 1fr; gap: 12px; align-items: start; }
.pm-pipe .dot { width: 22px; height: 22px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; margin-top: 1px; }
.pm-pipe .dot.ok { background: var(--mint); color: var(--teal); } .pm-pipe .dot.warn { background: var(--gold-l); color: var(--gold-d); }
.pm-pipe .dot.skip { background: var(--chip); color: var(--muted); } .pm-pipe .dot.fail { background: var(--bad-l); color: var(--bad); }
.pm-pipe b { font-size: 14.5px; font-weight: 600; color: var(--ink); display: block; } .pm-pipe span { font-size: 13.5px; color: var(--muted); line-height: 1.5; }
.pm-table { width: 100%; border-collapse: collapse; font-size: 14px; }
.pm-table th { text-align: left; font-weight: 600; color: var(--muted); font-size: 12.5px; letter-spacing: .4px; text-transform: uppercase; padding: 8px 10px; border-bottom: 1px solid var(--line); }
.pm-table td { padding: 9px 10px; border-bottom: 1px solid var(--line-s); color: var(--ink); } .pm-table td.num { text-align: right; font-variant-numeric: tabular-nums; }
.pm-ladder { display: grid; gap: 10px; }
.pm-ladder .rung { display: grid; grid-template-columns: 34px 1fr auto; gap: 14px; align-items: center; padding: 12px 16px; border: 1px solid var(--line); border-radius: 14px; background: var(--card); }
.pm-ladder .rung.here { background: var(--mint); border-color: var(--bd-mint); }
.pm-ladder .rung .k { width: 30px; height: 30px; border-radius: 50%; background: var(--chip); color: var(--muted); font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 14px; }
.pm-ladder .rung.here .k { background: var(--emerald); color: #FFFFFF; }
.pm-ladder b { display: block; font-size: 15px; color: var(--ink); } .pm-ladder span.d { font-size: 13.5px; color: var(--muted); line-height: 1.45; }
.pm-ladder .tag { font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--chip); color: var(--muted); white-space: nowrap; }
.pm-ladder .rung.here .tag { background: var(--emerald); color: #FFFFFF; }
.pm-empty { border: 1.5px dashed var(--bd); border-radius: 18px; padding: 34px 26px; text-align: center; background: var(--card); }
.pm-empty h4 { font-family: var(--serif); font-weight: 500; font-size: 20px; margin: 10px 0 6px 0; padding: 0; } .pm-empty p { margin: 0 auto; max-width: 520px; font-size: 15px; line-height: 1.6; color: var(--muted); }
.pm-empty .pm-ico { margin: 0 auto; }
.pm-tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 6px 0 18px 0; }
.pm-tile { background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 16px 18px; }
.pm-tile .v { font-family: var(--serif); font-size: 34px; font-weight: 500; line-height: 1; color: var(--teal); } .pm-tile .l { font-size: 13px; color: var(--muted); margin-top: 8px; line-height: 1.4; }
.pm-tile.gold { background: var(--gold-l); border-color: var(--bd-gold); } .pm-tile.gold .v { color: var(--gold-d); } .pm-tile.gold .l { color: var(--gold-text); }
.pm-chart { background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 18px 20px 12px 20px; }
.pm-chart h4 { font-family: var(--serif); font-weight: 500; font-size: 18px; margin: 0 0 2px 0; padding: 0; } .pm-chart .cap { font-size: 13.5px; color: var(--muted); margin: 0 0 8px 0; line-height: 1.5; }
.pm-chart svg { width: 100%; height: auto; display: block; }
.pm-team { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.pm-team .u h4 { font-size: 18px; } .pm-team .m { display: flex; justify-content: space-between; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--line-s); font-size: 14.5px; } .pm-team .m:last-child { border-bottom: 0; } .pm-team .m span { color: var(--muted); text-align: right; font-size: 13.5px; }
.stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div { background: var(--card) !important; color: var(--ink) !important; border-radius: 12px !important; border: 1.5px solid var(--bd) !important; }
.stTextInput input { padding: .75rem 1rem; font-size: 15.5px; }
.stTextInput input:focus, .stTextArea textarea:focus { border-color: var(--emerald) !important; box-shadow: 0 0 0 3px rgba(20,130,95,.18) !important; }
[data-testid="stBaseButton-primary"] { background: var(--emerald); border: 1.5px solid var(--emerald); color: #FFFFFF; border-radius: 999px; font-weight: 600; padding: .55rem 1.6rem; }
[data-testid="stBaseButton-primary"]:hover { background: var(--emerald-d); border-color: var(--emerald-d); color: #FFFFFF; }
[data-testid="stBaseButton-secondary"] { background: var(--card); border: 1.5px solid var(--bd); color: var(--teal); border-radius: 999px; font-weight: 600; }
[data-testid="stBaseButton-secondary"]:hover { border-color: var(--emerald); color: var(--emerald-d); background: var(--mint-l); }
[data-testid="stFileUploaderDropzone"] { background: var(--card); border: 1.5px dashed var(--bd); border-radius: 16px; }
div[role="radiogroup"] label { background: var(--card); color: var(--ink); border: 1.5px solid var(--bd); border-radius: 999px; padding: 6px 16px; margin-right: 8px; }
.st-key-mode_button { display: flex; justify-content: flex-end; }
.st-key-mode_button button { width: 46px; height: 46px; min-height: 46px; padding: 0; border-radius: 50%; font-size: 21px; line-height: 1; }
.pm-panel-title { font-family: var(--serif); font-size: 26px; font-weight: 500; margin: 34px 0 4px 0; color: var(--ink); }
.pm-panel-sub { font-size: 15px; color: var(--muted); margin: 0 0 14px 0; line-height: 1.55; }
@media (max-width: 900px) {
.pm-hero { padding: 34px 26px; } .pm-hero-grid { grid-template-columns: 1fr; } .pm-art { max-width: 340px; margin: 0 auto; order: -1; }
.stApp .pm-hero h1 { font-size: 36px; } .pm-sec h2 { font-size: 28px; } .pm-page-title h1 { font-size: 33px; }
.pm-grid.c4, .pm-grid.c3, .pm-team, .pm-tiles { grid-template-columns: repeat(2, 1fr); } .pm-split, .pm-grid.c2 { grid-template-columns: 1fr; }
.pm-flow { grid-template-columns: repeat(2, 1fr); gap: 26px 0; } .pm-flow .st:nth-child(2)::after { display: none; }
.pm-foot-grid { grid-template-columns: 1fr; } .pm-foot { padding: 26px 22px; }
}
@media (max-width: 560px) {
.block-container { padding-left: .9rem; padding-right: .9rem; }
.pm-grid.c4, .pm-grid.c3, .pm-team, .pm-tiles, .pm-flow { grid-template-columns: 1fr; } .pm-flow .st::after { display: none; }
.pm-nav { justify-content: center; } .pm-links { justify-content: center; } .pm-links a { padding: 7px 11px; font-size: 14px; }
.pm-big { font-size: 46px; } .pm-ladder .rung { grid-template-columns: 30px 1fr; } .pm-ladder .tag { grid-column: 2; justify-self: start; }
.pm-hero { padding: 28px 20px; border-radius: 20px; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
</style>
"""


DARK = """<style>
:root { --bg:#0C1613; --card:#14221D; --ink:#E6F0EA; --muted:#A3B8AD; --line:#27403A; --line-s:#1F322C; --chip:#22352E; --off:#1F322C; --bd:#37524A; --bd-mint:#2C5445; --bd-gold:#5A4A25; --bd-bad:#6B3A33;
--mint:#173428; --mint-l:#12261E; --gold-l:#2B2413; --gold-d:#E3C88F; --gold-text:#DCC48F; --bad-l:#341B17; --bad-text:#F0B8AE; --teal:#86D6B4; --emerald:#1B9A72; --emerald-d:#14825F;
--grid:#27403A; --em:#2BAE82; --gd:#D2B279; --tealc:#3FA283; --base-bar:#587068; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main { background: var(--bg) !important; color: var(--ink); }
.pm-hero { border: 1px solid #24433A; }
.pm-card, .pm-chart, .pm-tile, .pm-ladder .rung { box-shadow: none; }
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--muted) !important; }
[data-testid="stAlert"], [data-testid="stAlert"] * { color: var(--ink) !important; }
[data-testid="stExpander"] details { background: var(--card); border-color: var(--line); } [data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--ink) !important; }
div[role="radiogroup"] label, div[role="radiogroup"] label * { color: var(--ink) !important; }
[data-testid="stToggle"] label, [data-testid="stToggle"] label * { color: var(--ink) !important; }
[data-baseweb="popover"] *, [data-baseweb="menu"] * { background-color: var(--card) !important; color: var(--ink) !important; }
[data-baseweb="select"] * { color: var(--ink) !important; }
[data-baseweb="select"] > div, [data-baseweb="select"] > div > div { background-color: var(--card) !important; }
.stTextInput input::placeholder { color: #7F968B !important; }
[data-testid="stFileUploaderDropzone"] * { color: var(--ink) !important; }
[data-testid="stBaseButton-secondary"] { color: var(--teal); }
[data-testid="stBaseButton-secondary"]:disabled, [data-testid="stBaseButton-primary"]:disabled { opacity: .45; }
[data-testid="stDataFrame"] { filter: invert(1) hue-rotate(180deg); }
</style>
"""


def css_block(dark=False):
    """The full block to pass to st.markdown(..., unsafe_allow_html=True)."""
    return CSS + (DARK if dark else "") + FONT_LINK
