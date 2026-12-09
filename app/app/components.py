"""PharmaMind AI - reusable interface components.

Everything here only builds HTML or SVG strings from numbers it is given. No Streamlit, no RDKit.
That keeps it testable and means no component can invent a value: it draws what it receives.
HTML strings contain no blank lines (Markdown would break them)."""
import html
import math

esc = html.escape

# Published validation figures from this project (see the Research page for their source).
CUTOFF = 0.4
N_TRAIN = 356
CV_RMSE = 0.89             # scaffold-grouped cross-validation, the more cautious of two environments (0.81 and 0.89)
EXT_RMSE_IN = 1.00         # BindingDB external test, similarity >= 0.4 (n = 44)
EXT_RMSE_OUT = 1.41        # BindingDB external test, similarity < 0.4 (n = 94)

NAV = [("Home", "/", "home"), ("Compound Screening", "/screening", "screening"),
       ("Research", "/research", "research"), ("About", "/about", "about")]

ICONS = {
    "target": "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='5'/><circle cx='12' cy='12' r='1.4'/>",
    "leaf": "<path d='M5 19C5 10 11 4 20 4c0 9-6 15-15 15z'/><path d='M5 19L14 10'/>",
    "chart": "<path d='M4 20V4M4 20h16'/><path d='M8 16l4-5 3 3 5-7'/>",
    "shield": "<path d='M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z'/><path d='M8.5 12l2.5 2.5L16 9.5'/>",
    "flask": "<path d='M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3'/>",
    "hex": "<path d='M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z'/><path d='M12 12l7.8-4.5M12 12v9M12 12L4.2 7.5'/>",
    "upload": "<path d='M12 16V4M7 9l5-5 5 5'/><path d='M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3'/>",
    "alert": "<path d='M12 4l9 16H3z'/><path d='M12 10v4M12 17.2v.1'/>",
}


def theme_q(dark):
    """Query string that carries the colour mode across page links."""
    return "?theme=dark" if dark else ""


def icon(name):
    return f"<span class='pm-ico'><svg viewBox='0 0 24 24' aria-hidden='true'>{ICONS[name]}</svg></span>"


def _logo():
    return ("<svg width='30' height='30' viewBox='0 0 30 30' aria-hidden='true'>"
            "<path d='M15 2.5l10.8 6.25v12.5L15 27.5 4.2 21.25V8.75z' fill='#0B2B22'/>"
            "<path d='M15 8.5c-4.5 1-6.5 5-5.6 9.6 4.6-.6 7.6-4 8-8.3-.7-.7-1.6-1.1-2.4-1.3z' fill='#C9A66B'/>"
            "<circle cx='20' cy='20' r='2.2' fill='#7FD1AE'/></svg>")


def nav_html(active="home", q=""):
    links = "".join(
        f"<a href='{href}{q}' target='_self'{' class=\"on\" aria-current=\"page\"' if key == active else ''}>{label}</a>"
        for label, href, key in NAV)
    return ("<nav class='pm-nav' aria-label='Main'>"
            f"<a class='pm-brand' href='/{q}' target='_self'>{_logo()}<span>PharmaMind<b> AI</b></span></a>"
            f"<div class='pm-links'>{links}</div>"
            f"<a class='pm-cta' href='/screening{q}' target='_self'>Try the screening tool</a></nav>")


def _hex(cx, cy, r):
    return [(cx + r * math.cos(math.radians(30 + 60 * k)), cy + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]


def hero_art_svg():
    """Original illustration: a leaf drawn over a fused-ring molecule on a faint hexagon lattice."""
    r = 40
    c1, c2, c3 = (150, 150), (150 + r * math.sqrt(3), 150), (150 + r * math.sqrt(3) / 2, 150 + 1.5 * r)
    o = ("<svg viewBox='0 0 420 360' role='img' aria-label='Leaf and molecular ring structure illustration'>"
         "<defs><pattern id='hx' width='52' height='90' patternUnits='userSpaceOnUse' patternTransform='scale(.9)'>"
         "<path d='M26 0l26 15v30L26 60 0 45V15z M26 60v30 M0 45l-26 15 M52 45l26 15' fill='none' stroke='rgba(255,255,255,.07)' stroke-width='1.2'/>"
         "</pattern></defs><rect width='420' height='360' fill='url(#hx)'/>")
    o += ("<path d='M70 316C38 170 175 52 372 36 384 214 258 330 70 316z' fill='rgba(201,166,107,.07)' stroke='#C9A66B' stroke-width='2' stroke-linejoin='round'/>"
          "<path d='M70 316C165 232 262 134 362 46' fill='none' stroke='#C9A66B' stroke-width='2' stroke-linecap='round'/>")
    for t in (0.22, 0.4, 0.58, 0.76):
        x = 70 + (362 - 70) * t
        y = 316 + (46 - 316) * t
        o += (f"<path d='M{x:.0f} {y:.0f} l22 {26 - 8 * t * 3:.0f}' stroke='#C9A66B' stroke-opacity='.7' stroke-width='1.6' fill='none' stroke-linecap='round'/>"
              f"<path d='M{x:.0f} {y:.0f} l-26 {-14 + 4 * t * 3:.0f}' stroke='#C9A66B' stroke-opacity='.7' stroke-width='1.6' fill='none' stroke-linecap='round'/>")
    for cx, cy in (c1, c2, c3):
        pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex(cx, cy, r))
        o += f"<polygon points='{pts}' fill='rgba(255,255,255,.04)' stroke='#EAF4EE' stroke-opacity='.9' stroke-width='2.2' stroke-linejoin='round'/>"
    bx, by = _hex(*c2, r)[5]
    cx2, cy2 = _hex(*c3, r)[1]
    o += (f"<path d='M{bx:.1f} {by:.1f} L305 96 L338 108' fill='none' stroke='#EAF4EE' stroke-opacity='.9' stroke-width='2.2' stroke-linejoin='round'/>"
          f"<path d='M{cx2:.1f} {cy2:.1f} L{cx2 - 30:.1f} {cy2 + 26:.1f}' fill='none' stroke='#EAF4EE' stroke-opacity='.9' stroke-width='2.2'/>")
    for (px, py), col, rad in [((338, 108), "#C9A66B", 9), (_hex(*c1, r)[3], "#7FD1AE", 8), (_hex(*c3, r)[2], "#7FD1AE", 8),
                               (_hex(*c2, r)[0], "#C9A66B", 7), ((cx2 - 30, cy2 + 26), "#7FD1AE", 9)]:
        o += f"<circle cx='{px:.1f}' cy='{py:.1f}' r='{rad}' fill='{col}'/>"
    return o + "</svg>"


def hero_html(q=""):
    return (
        "<section class='pm-hero'><div class='pm-hero-grid'><div>"
        "<p class='pm-eyebrow'>Malaria drug discovery &nbsp;&middot;&nbsp; Target: PfDHODH</p>"
        "<h1>Finding antimalarial leads in African medicinal plants.</h1>"
        "<p class='sub'>We use machine learning to estimate how strongly compounds from African medicinal plants "
        "might block <i>Plasmodium falciparum</i> DHODH, an enzyme the malaria parasite needs.</p>"
        f"<div class='pm-actions'><a class='pm-btn gold' href='/screening{q}' target='_self'>Try the screening tool</a>"
        f"<a class='pm-btn ghost' href='/research{q}' target='_self'>Read the methodology</a></div></div>"
        f"<div class='pm-art'>{hero_art_svg()}</div></div></section>"
        "<div class='pm-strip'><span>356 curated ChEMBL training molecules</span><span>Random Forest on Morgan fingerprints</span>"
        "<span>Scores only when similarity to training data is 0.4 or more</span></div>"
    )


def section_head(kicker, title, lead=""):
    lead_html = f"<p class='lead'>{lead}</p>" if lead else ""
    return f"<div class='pm-sec'><p class='pm-kick'>{esc(kicker)}</p><h2>{title}</h2>{lead_html}</div>"


def feature_cards_html():
    items = [
        ("target", "PfDHODH target",
         "DHODH is an enzyme the parasite uses to make pyrimidines. Without it the parasite cannot copy its DNA, so it is a promising drug target.", ""),
        ("leaf", "African natural products",
         "We looked at compounds reported from African plants that people have traditionally used against malaria.", ""),
        ("chart", "ML predictions",
         "A Random Forest model estimates pIC50, a standard way of expressing how strongly a compound blocks an enzyme.", ""),
        ("shield", "Trust-aware assessment",
         "The app only gives a score when a compound looks like the molecules the model learned from. If it does not, we say so instead of guessing.", ""),
    ]
    return "<div class='pm-grid c4'>" + "".join(
        f"<div class='pm-card'>{icon(i)}<h3>{t}</h3><p>{d}</p></div>" for i, t, d, _ in items) + "</div>"


def flow_html(steps):
    """steps = [(title, text), ...]"""
    return "<div class='pm-flow'>" + "".join(
        f"<div class='st'><div class='n'>{n}</div><h4>{esc(t)}</h4><p>{tx}</p></div>"
        for n, (t, tx) in enumerate(steps, start=1)) + "</div>"


def footer_html(q=""):
    return (
        "<footer class='pm-foot'><div class='pm-foot-grid'><div>"
        "<h5>PharmaMind AI</h5><p>A machine-learning regression system that predicts inhibitory potency (pIC50) against "
        "<i>Plasmodium falciparum</i> DHODH, built to help prioritise African medicinal-plant compounds for laboratory study.</p>"
        "<p>Group 1 Health A capstone project.</p></div>"
        f"<div><h5>Explore</h5><a href='/{q}' target='_self'>Home</a><a href='/screening{q}' target='_self'>Compound Screening</a>"
        f"<a href='/research{q}' target='_self'>Research and methodology</a><a href='/about{q}' target='_self'>About</a></div>"
        "<div><h5>Data sources</h5><p>Training data: ChEMBL, target CHEMBL3486 (CC BY-SA 3.0).</p>"
        "<p>External test data: BindingDB (Gilson et al., Nucleic Acids Res., doi 10.1093/nar/gkv1072).</p></div></div>"
        "<p class='pm-disc'><b>Scientific disclaimer.</b> PharmaMind AI is a research prototype. Its output is a computational "
        "estimate of potency against one enzyme. It does not show that a compound inhibits PfDHODH in the laboratory, kills "
        "malaria parasites, is safe, or works in patients, and it must not be used for medical or treatment decisions.</p></footer>"
    )


def page_title(kicker, title, sub):
    return f"<div class='pm-page-title'><p class='pm-kick'>{esc(kicker)}</p><h1>{title}</h1><p>{sub}</p></div>"


# ------------------------------------------------------------------ number helpers
def ic50_nm(p):
    """IC50 in nM from pIC50, using pIC50 = 9 - log10(IC50 in nM). Only for a finite pIC50."""
    return 10 ** (9.0 - float(p))


def ic50_text(p):
    nm = ic50_nm(p)
    if nm < 1000:
        return f"{nm:.3g} nM"
    if nm < 1e6:
        return f"{nm / 1000:.3g} µM"
    return f"{nm / 1e6:.3g} mM"


def potency_band(p):
    if p >= 7:
        return "High predicted potency"
    if p >= 6:
        return "Moderate predicted potency"
    return "Low predicted potency"


def fold(rmse):
    return 10 ** rmse


def explanation_paragraphs(name, a, mw=None, mw_range=None, n_train=N_TRAIN):
    """Plain-language reading of one result, built only from the numbers in `a`.
    a = {'similarity', 'in_range', 'pIC50'}"""
    who = esc(name) if name else "This compound"
    sim = a["similarity"]
    out = []
    if a["in_range"]:
        out.append(f"{who} has a highest similarity of <b>{sim:.2f}</b> to the {n_train} training molecules, above the "
                   f"{CUTOFF} cut-off, so the model is allowed to score it. It predicts a pIC50 of <b>{a['pIC50']:.2f}</b>, "
                   f"which corresponds to an IC50 of about <b>{ic50_text(a['pIC50'])}</b>.")
        out.append(f"How far to trust that number: on molecules that were similar to the training data, the model's ranking "
                   f"agreed fairly well with measured values (Spearman 0.73, 44 test molecules). The typical error is about "
                   f"0.8 to 1.0 pIC50 units, which is roughly {fold(CV_RMSE):.0f}-fold to {fold(EXT_RMSE_IN):.0f}-fold in IC50. "
                   "Treat it as a rough ranking aid, not a measurement.")
    else:
        out.append(f"{who} has a highest similarity of <b>{sim:.2f}</b> to the training molecules, below the {CUTOFF} cut-off. "
                   "It is too different from what the model learned from, so <b>no score is given</b>.")
        out.append("This is deliberate. On test molecules below the cut-off, the model's ranking agreed only weakly with measured values "
                   "(Spearman 0.27, 94 molecules) and its typical error (1.41) was no better than always guessing the average (1.44), so printing a number would mislead. "
                   "A missing score does not mean the compound is inactive. It means this model cannot judge it.")
    if sim >= 0.999:
        out.append("Note: this compound is already in the training data, so the model has seen its measured value. "
                   "The prediction is not an independent test.")
    if mw is not None and mw_range and not (mw_range[0] <= mw <= mw_range[1]):
        out.append(f"Size note: the molecular weight ({mw:.0f}) is outside the range of the training molecules "
                   f"({mw_range[0]:.0f} to {mw_range[1]:.0f}), which is another reason for caution.")
    return out


def ladder_html(current=1, notes=None):
    """The four levels of evidence. This application only ever provides level 1."""
    rungs = [
        ("Predicted potency", "A model's estimate of enzyme-level potency (pIC50) from structure alone."),
        ("Enzyme inhibition", "A laboratory assay showing the compound blocks purified PfDHODH."),
        ("Whole-parasite activity", "A cell assay showing the compound slows or kills parasites in culture."),
        ("Clinical efficacy", "Trials showing the compound is safe and works in people."),
    ]
    notes = notes or {}
    out = "<div class='pm-ladder'>"
    for i, (t, d) in enumerate(rungs, start=1):
        here = " here" if i == current else ""
        tag = notes.get(i, "Shown here" if i == current else "Not shown here")
        out += f"<div class='rung{here}'><span class='k'>{i}</span><div><b>{t}</b><span class='d'>{d}</span></div><span class='tag'>{esc(tag)}</span></div>"
    return out + "</div>"


def tiles_html(items):
    """items = [(value, label, 'good' | 'warn'), ...]"""
    return "<div class='pm-tiles'>" + "".join(
        f"<div class='pm-tile{' gold' if k == 'warn' else ''}'><div class='v'>{esc(str(v))}</div><div class='l'>{esc(lab)}</div></div>"
        for v, lab, k in items) + "</div>"


def pipeline_html(steps):
    """steps = [(label, status, detail)], status in ok / warn / skip / fail"""
    mark = {"ok": "&#10003;", "warn": "!", "skip": "&ndash;", "fail": "&times;"}
    return "<div class='pm-pipe'>" + "".join(
        f"<div class='row'><span class='dot {s}'>{mark[s]}</span><div><b>{esc(l)}</b><span>{esc(d)}</span></div></div>"
        for l, s, d in steps) + "</div>"


def kv_html(pairs):
    return "<dl class='pm-kv'>" + "".join(f"<dt>{esc(k)}</dt><dd>{esc(str(v))}</dd>" for k, v in pairs) + "</dl>"


def table_html(headers, rows, num_cols=()):
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    b = "".join("<tr>" + "".join(
        f"<td class='{'num' if j in num_cols else ''}'>{esc(str(c))}</td>" for j, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table class='pm-table'><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def chart_card(title, caption, svg):
    return f"<div class='pm-chart'><h4>{esc(title)}</h4><p class='cap'>{caption}</p>{svg}</div>"


# ------------------------------------------------------------------ SVG charts
_F = "font-family='Source Sans 3, system-ui, sans-serif'"
INK, MUTED, GRID, EMERALD, GOLD, GOLD_D, TEAL = "#10241E", "#52665F", "#E3EAE5", "#14825F", "#C9A66B", "#8A5F12", "#0F4C45"


_SVG_VARS = {"#10241E": "--ink", "#52665F": "--muted", "#E3EAE5": "--grid", "#14825F": "--em", "#C9A66B": "--gd",
             "#8A5F12": "--gold-d", "#0F4C45": "--tealc", "#E6EEE8": "--off", "#A8B8AF": "--base-bar"}


def _theme(svg):
    """Swap fixed hex colours in chart attributes for CSS variables so charts follow light/dark mode."""
    import re

    def sub(m):
        attr, col = m.group(1), m.group(2).upper()
        if col in _SVG_VARS:
            return f"{attr}='var({_SVG_VARS[col]})'"
        if col == "#FFFFFF" and attr == "stroke":
            return f"{attr}='var(--card)'"
        return m.group(0)
    return re.sub(r"(fill|stroke)='(#[0-9A-Fa-f]{6})'", sub, svg)


def _short(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"


def hist_svg(edges, counts, marker=None, marker_label="", title="Training pIC50 distribution",
             xlabel="pIC50 (higher = more potent)", ylabel="molecules", xticks=None, fmt="{:g}"):
    """Histogram of training pIC50. `marker` draws the predicted value on the same axis."""
    W, H, L, R, T, B = 640, 250, 46, 14, 20, 44
    pw, ph = W - L - R, H - T - B
    lo, hi = edges[0], edges[-1]
    ymax = max(counts) or 1
    ytop = int(math.ceil(ymax / 10.0) * 10)
    sx = lambda v: L + (v - lo) / (hi - lo) * pw
    sy = lambda v: T + ph - v / ytop * ph
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='{esc(title)}'><title>{esc(title)}</title>"
    for k in range(0, ytop + 1, max(ytop // 4, 1)):
        o += f"<line x1='{L}' x2='{W - R}' y1='{sy(k):.1f}' y2='{sy(k):.1f}' stroke='{GRID}'/><text x='{L - 8}' y='{sy(k) + 4:.1f}' text-anchor='end' font-size='11' fill='{MUTED}' {_F}>{k}</text>"
    for e0, e1, c in zip(edges[:-1], edges[1:], counts):
        if c:
            o += f"<rect x='{sx(e0) + 1.5:.1f}' y='{sy(c):.1f}' width='{sx(e1) - sx(e0) - 3:.1f}' height='{ph - (sy(c) - T):.1f}' rx='3' fill='{EMERALD}' fill-opacity='.85'><title>{e0:g} to {e1:g}: {c}</title></rect>"
    ticks = xticks if xticks is not None else list(range(int(math.ceil(lo)), int(hi) + 1))
    for v in ticks:
        o += f"<text x='{sx(v):.1f}' y='{H - 22}' text-anchor='middle' font-size='11' fill='{MUTED}' {_F}>{fmt.format(v)}</text>"
    o += f"<text x='{L + pw / 2}' y='{H - 5}' text-anchor='middle' font-size='12' fill='{MUTED}' {_F}>{esc(xlabel)}</text>"
    o += f"<text x='13' y='{T + ph / 2}' transform='rotate(-90 13 {T + ph / 2})' text-anchor='middle' font-size='12' fill='{MUTED}' {_F}>{esc(ylabel)}</text>"
    if marker is not None and lo <= marker <= hi:
        x = sx(marker)
        anchor = "end" if x > W - 150 else "start"
        dx = -8 if anchor == "end" else 8
        o += (f"<line x1='{x:.1f}' x2='{x:.1f}' y1='{T - 6}' y2='{T + ph}' stroke='{GOLD_D}' stroke-width='2.2' stroke-dasharray='5 4'/>"
              f"<circle cx='{x:.1f}' cy='{T - 6}' r='4.5' fill='{GOLD_D}'/>"
              f"<text x='{x + dx:.1f}' y='{T + 6}' text-anchor='{anchor}' font-size='12.5' font-weight='600' fill='{GOLD_D}' {_F}>{esc(marker_label)}</text>")
    return _theme(o + "</svg>")


def sim_bars_svg(rows, cutoff=CUTOFF):
    """rows = [(label, similarity)], drawn sorted high to low, with the cut-off line."""
    rows = sorted(rows, key=lambda r: -r[1])
    W, L, R, T = 700, 270, 50, 30
    rh = 24
    H = T + rh * len(rows) + 34
    pw = W - L - R
    sx = lambda v: L + v * pw
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='Similarity to the training data with the {cutoff} cut-off'><title>Similarity to the training data</title>"
    for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        o += (f"<line x1='{sx(v):.1f}' x2='{sx(v):.1f}' y1='{T - 6}' y2='{T + rh * len(rows)}' stroke='{GRID}'/>"
              f"<text x='{sx(v):.1f}' y='{H - 14}' text-anchor='middle' font-size='11' fill='{MUTED}' {_F}>{v:g}</text>")
    for i, (lab, s) in enumerate(rows):
        y = T + i * rh
        col = EMERALD if s >= cutoff else GOLD
        o += (f"<text x='{L - 10}' y='{y + 15}' text-anchor='end' font-size='12' fill='{INK}' {_F}>{esc(_short(lab, 38))}</text>"
              f"<rect x='{L}' y='{y + 4}' width='{max(s * pw, 1):.1f}' height='14' rx='3' fill='{col}'><title>{esc(str(lab))}: {s:.2f}</title></rect>"
              f"<text x='{L + s * pw + 6:.1f}' y='{y + 15}' font-size='11.5' fill='{MUTED}' {_F}>{s:.2f}</text>")
    o += (f"<line x1='{sx(cutoff):.1f}' x2='{sx(cutoff):.1f}' y1='{T - 10}' y2='{T + rh * len(rows)}' stroke='{GOLD_D}' stroke-width='2' stroke-dasharray='6 4'/>"
          f"<text x='{sx(cutoff) + 6:.1f}' y='{T - 12}' font-size='12' font-weight='600' fill='{GOLD_D}' {_F}>cut-off {cutoff}</text>")
    return _theme(o + "</svg>")


def rank_bars_svg(rows, lo=None, hi=None):
    """rows = [(label, predicted pIC50)] already ranked. Optional shaded band = range of pIC50 seen in training."""
    W, L, R, T = 700, 210, 70, 14
    rh = 28
    H = T + rh * len(rows) + 40
    pw = W - L - R
    sx = lambda v: L + v / 10.0 * pw
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='Ranked predicted pIC50 values'><title>Ranked predicted pIC50</title>"
    if lo is not None and hi is not None:
        o += (f"<rect x='{sx(lo):.1f}' y='{T - 4}' width='{sx(hi) - sx(lo):.1f}' height='{rh * len(rows) + 4}' fill='{EMERALD}' fill-opacity='.07'/>"
              f"<text x='{sx(lo) + 4:.1f}' y='{H - 24}' font-size='11' fill='{TEAL}' {_F}>shaded: pIC50 range seen in training</text>")
    for v in range(0, 11, 2):
        o += (f"<line x1='{sx(v):.1f}' x2='{sx(v):.1f}' y1='{T - 4}' y2='{T + rh * len(rows)}' stroke='{GRID}'/>"
              f"<text x='{sx(v):.1f}' y='{H - 6}' text-anchor='middle' font-size='11' fill='{MUTED}' {_F}>{v}</text>")
    for i, (lab, p) in enumerate(rows):
        y = T + i * rh
        o += (f"<text x='{L - 10}' y='{y + 17}' text-anchor='end' font-size='12' fill='{INK}' {_F}>#{i + 1} {esc(_short(lab, 26))}</text>"
              f"<rect x='{L}' y='{y + 5}' width='{max(p / 10 * pw, 1):.1f}' height='16' rx='3' fill='{EMERALD}'><title>{esc(str(lab))}: pIC50 {p:.2f} (IC50 about {esc(ic50_text(p))})</title></rect>"
              f"<text x='{L + p / 10 * pw + 6:.1f}' y='{y + 17}' font-size='12' font-weight='600' fill='{TEAL}' {_F}>{p:.2f}</text>")
    return _theme(o + "</svg>")


def compare_bars_svg(items, vmax, fmt="{:.2f}", label_w=250, title="Comparison"):
    """items = [(label, value, 'good'|'warn'|'base')]"""
    W, R, T, rh = 640, 56, 8, 34
    H = T + rh * len(items) + 8
    pw = W - label_w - R
    colors = {"good": EMERALD, "warn": GOLD, "base": "#A8B8AF"}
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='{esc(title)}'><title>{esc(title)}</title>"
    for i, (lab, v, k) in enumerate(items):
        y = T + i * rh
        o += (f"<text x='{label_w - 12}' y='{y + 21}' text-anchor='end' font-size='12.5' fill='{INK}' {_F}>{esc(lab)}</text>"
              f"<rect x='{label_w}' y='{y + 6}' width='{max(v / vmax * pw, 1):.1f}' height='20' rx='4' fill='{colors[k]}'/>"
              f"<text x='{label_w + v / vmax * pw + 8:.1f}' y='{y + 21}' font-size='13' font-weight='600' fill='{INK}' {_F}>{fmt.format(v)}</text>")
    return _theme(o + "</svg>")


def funnel_svg(stages):
    """stages = [(label, count)] from the raw records down to the final molecules."""
    W, L, R, T, rh = 640, 14, 14, 6, 52
    H = T + rh * len(stages) + 4
    top = stages[0][1]
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='Data cleaning funnel'><title>Data cleaning funnel</title>"
    for i, (lab, n) in enumerate(stages):
        y = T + i * rh
        w = (W - L - R) * n / top
        last = i == len(stages) - 1
        o += (f"<rect x='{L}' y='{y + 4}' width='{w:.1f}' height='26' rx='5' fill='{EMERALD if last else TEAL}' fill-opacity='{1 if last else .88 - i * .12:.2f}'/>"
              f"<text x='{L + 12}' y='{y + 22}' font-size='14' font-weight='700' fill='#FFFFFF' {_F}>{n}</text>"
              f"<text x='{L}' y='{y + 46}' font-size='12.5' fill='{MUTED}' {_F}>{esc(lab)}</text>")
    return _theme(o + "</svg>")


def bitgrid_svg(on_bits, kept_bits, n=1024):
    """The 1,024-bit fingerprint as a 32 x 32 grid. Emerald = set and used by the model,
    gold = set but not used by the model, pale = not set."""
    on, kept = set(int(b) for b in on_bits), set(int(b) for b in kept_bits)
    cell, gap, cols = 10, 2, 32
    S = cols * (cell + gap)
    o = f"<svg viewBox='0 0 {S} {S}' role='img' aria-label='Morgan fingerprint bit grid'><title>Morgan fingerprint bit grid</title>"
    for i in range(n):
        x, y = (i % cols) * (cell + gap), (i // cols) * (cell + gap)
        if i in on:
            col = EMERALD if i in kept else GOLD
        else:
            col = "#E6EEE8"
        o += f"<rect x='{x}' y='{y}' width='{cell}' height='{cell}' rx='2' fill='{col}'/>"
    return _theme(o + "</svg>")


def range_bar_svg(value, lo, hi, label, unit=""):
    """Where one property sits against the range seen in the training molecules."""
    W, H, L, R = 520, 62, 14, 14
    span_lo, span_hi = min(lo, value) * 0.85, max(hi, value) * 1.1
    sx = lambda v: L + (v - span_lo) / (span_hi - span_lo) * (W - L - R)
    inside = lo <= value <= hi
    col = EMERALD if inside else GOLD_D
    return _theme((f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='{esc(label)} compared with the training range'>"
            f"<rect x='{L}' y='30' width='{W - L - R}' height='8' rx='4' fill='#E6EEE8'/>"
            f"<rect x='{sx(lo):.1f}' y='28' width='{sx(hi) - sx(lo):.1f}' height='12' rx='6' fill='{EMERALD}' fill-opacity='.35'/>"
            f"<circle cx='{sx(value):.1f}' cy='34' r='8' fill='{col}' stroke='#FFFFFF' stroke-width='3'/>"
            f"<text x='{sx(value):.1f}' y='18' text-anchor='middle' font-size='12.5' font-weight='600' fill='{col}' {_F}>{value:.0f}{unit}</text>"
            f"<text x='{sx(lo):.1f}' y='56' text-anchor='middle' font-size='11' fill='{MUTED}' {_F}>{lo:.0f}</text>"
            f"<text x='{sx(hi):.1f}' y='56' text-anchor='middle' font-size='11' fill='{MUTED}' {_F}>{hi:.0f}</text></svg>"))


def similarity_meter_html(sim, cutoff=CUTOFF):
    w = min(max(float(sim), 0.0), 1.0) * 100
    col = "var(--em)" if sim >= cutoff else "var(--gd)"
    return (f"<div style='position:relative;height:12px;border-radius:8px;background:var(--off);margin:16px 0 6px 0'>"
            f"<div style='height:12px;border-radius:8px;width:{w:.1f}%;background:{col}'></div>"
            f"<div style='position:absolute;top:-5px;left:{cutoff * 100:.0f}%;width:2px;height:22px;background:var(--gold-d)'></div></div>"
            f"<div style='display:flex;justify-content:space-between;font-size:12px;color:var(--muted)'><span>0</span><span>cut-off {cutoff}</span><span>1</span></div>")
