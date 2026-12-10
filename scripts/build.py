"""Builds the owl review SVGs: stepper images (one per state, outlined chips, state-colored borders)
and the progress bars shown under the Reviewing stepper while a review runs."""
import colorsys, pathlib, sys
OUT = pathlib.Path(sys.argv[1])
C = {"done": "#2ea043", "active": "#388bfd", "pending": "#8c959f", "warn": "#db6d28", "skip": "#8957e5"}
NARROW = set("iljtf.,:;'|!·() ")
def tw(s, size=12):
    w = 0
    for ch in s:
        if ch in NARROW: w += 0.30
        elif ch.isupper() or ch in "mwMW": w += 0.68
        elif ch.isdigit(): w += 0.56
        else: w += 0.54
    return w * size
H, PADX, GAP, ARW, OWL = 24, 10, 6, 14, 20
STYLE = ('.t{font:500 12px -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:#1f2328}'
         '.m{fill:#59636e}@media (prefers-color-scheme:dark){.t{fill:#e6edf3}.m{fill:#9198a1}}')
def svg(w, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" role="img" '
            f'aria-label="{label}"><style>{STYLE}</style>{body}</svg>')

def chip(x, label, color, dashed=False):
    w = tw(label) + 2 * PADX
    dash = ' stroke-dasharray="3 2"' if dashed else ""
    return (f'<rect x="{x+0.75:.2f}" y="2.75" width="{w-1.5:.2f}" height="{H-5.5:.2f}" rx="9.25" fill="none" '
            f'stroke="{color}" stroke-width="1.5"{dash}/>'
            f'<text x="{x+w/2:.2f}" y="{H/2+4.2:.2f}" text-anchor="middle" class="t">{label}</text>'), w
def arrow(x):
    y = H / 2
    return f'<path d="M{x+2} {y}h{ARW-6}m-3.5 -3.5l3.5 3.5l-3.5 3.5" fill="none" stroke="#8c959f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>', ARW
def build(name, steps):
    parts, x = [f'<text x="0" y="{H/2+6.5:.2f}" font-size="{OWL}">🦉</text>'], OWL + 6
    for i, (label, kind) in enumerate(steps):
        if i: s, w = arrow(x); parts.append(s); x += w + 2
        s, w = chip(x, label, C["pending" if kind == "dashed" else kind], kind == "dashed"); parts.append(s); x += w + 2
    (OUT / f"{name}.svg").write_text(svg(int(x + 1), " → ".join(l for l, _ in steps), "".join(parts)))

# Progress bar: one segment per review step (done green, current a running rainbow, to do outlined),
# then the step and the time left. GitHub caches images by URL, so each step and time is its own file.
STEPS = ["checking the build", "reviewing", "verifying findings", "posting"]
MINUTES = [45, 40, 35, 30, 25, 20, 15, 10, 5, 3, 1]
SEG, SEG_GAP, SEG_H, RUN_S = 30, 4, 8, 3
def rainbow_stops(n=24):
    # Two hue cycles across a double-width strip, so sliding it one segment width loops seamlessly.
    stops = []
    for k in range(2 * n + 1):
        r, g, b = colorsys.hls_to_rgb((k % n) / n, 0.6, 0.85)
        stops.append(f'<stop offset="{k/(2*n):.4f}" stop-color="#{round(r*255):02x}{round(g*255):02x}{round(b*255):02x}"/>')
    return "".join(stops)
def progress(name, step, when, steps=STEPS):
    parts, x, y = [], 0, (H - SEG_H) / 2
    for i in range(1, len(steps) + 1):
        if i < step:
            parts.append(f'<rect x="{x}" y="{y}" width="{SEG}" height="{SEG_H}" rx="4" fill="{C["done"]}"/>')
        elif i == step:
            parts.append(f'<clipPath id="c"><rect x="{x}" y="{y}" width="{SEG}" height="{SEG_H}" rx="4"/></clipPath>'
                         f'<g clip-path="url(#c)"><rect class="run" x="{x-SEG}" y="{y}" width="{2*SEG}" height="{SEG_H}" fill="url(#rb)"/></g>')
        else:
            parts.append(f'<rect x="{x+0.5}" y="{y+0.5}" width="{SEG-1}" height="{SEG_H-1}" rx="3.5" fill="none" stroke="{C["pending"]}"/>')
        x += SEG + SEG_GAP
    x += 6
    label = f"Step {step} of {len(steps)} · {steps[step-1]}"
    w = int(x + tw(f"{label}  ·  {when}") * 1.15 + 10)
    body = (f'<style>.run{{animation:run {RUN_S}s linear infinite}}@keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX({SEG}px)}}}}'
            '@media (prefers-reduced-motion:reduce){.run{animation:none}}</style>'
            f'<defs><linearGradient id="rb" x1="0" x2="1" y1="0" y2="0">{rainbow_stops()}</linearGradient></defs>'
            + "".join(parts) + f'<text x="{x}" y="{H/2+4.2:.2f}" class="t">{label}<tspan class="m">  ·  {when}</tspan></text>')
    (OUT / f"{name}.svg").write_text(svg(w, f"{label}, {when}", body))

S = ("Start", "done")
build("reviewing", [S, ("Reviewing", "active"), ("Verdict", "dashed")])
build("approved", [S, ("Reviewed", "done"), ("Approved", "done")])
for n in range(1, 10):
    build(f"address-{n}", [S, ("Reviewed", "done"), (f"{n} to address", "warn")])
build("address-9plus", [S, ("Reviewed", "done"), ("9+ to address", "warn")])
build("commented", [S, ("Reviewed", "done"), ("Commented", "warn")])
build("head-moved", [S, ("Head moved", "skip"), ("Next pass", "dashed")])
build("merged-first", [S, ("Merged first", "skip")])
build("closed-first", [S, ("Closed first", "skip")])
build("skipped", [S, ("Skipped", "skip")])
for bracket in ("10-20", "30-45"):
    progress(f"progress-1-{bracket}", 1, f"back in {bracket} min")
for step in range(2, len(STEPS) + 1):
    for m in MINUTES:
        progress(f"progress-{step}-{m}", step, f"~{m} min left")
# Six-step bar (p6-<step>-<minutes>): the review-consensus phases an author would recognize.
STEPS6 = ["checking the build", "independent review", "cross-checking", "reproducing", "fixing", "verdict"]
for step in range(1, len(STEPS6) + 1):
    for m in MINUTES:
        progress(f"p6-{step}-{m}", step, f"~{m} min left", STEPS6)
# Five-step bar (p5-<step>-<minutes>), plain words; p6-* stays for notes and reviews already posted.
STEPS5 = ["preparing", "reviewing", "double-checking", "proving and fixing", "writing the verdict"]
for step in range(1, len(STEPS5) + 1):
    for m in MINUTES:
        progress(f"p5-{step}-{m}", step, f"~{m} min left", STEPS5)
(OUT / "owl.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" role="img" aria-label="owl"><text x="12" y="19" font-size="20" text-anchor="middle">🦉</text></svg>\n')
print(len(list(OUT.iterdir())), "files")
