#!/usr/bin/env python3
# Builds the animated SVGs used by README.md into assets/dark and assets/light.
# Run: python3 scripts/build_assets.py   (stats.svg is built by scripts/stats.mjs)
import html, os, random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
esc = html.escape

THEMES = {
    "dark": dict(bg=("#020617", "#0a1733", "#0c1f4a"), star="#e0f2fe", star_op=1, grid="#3b82f6", horizon="#60a5fa",
                 sun="#3b82f6", sun_op=0.55, hi="#93c5fd", type="#e0f2fe", caret="#38bdf8",
                 name=("#38bdf8", "#818cf8", "#f0abfc"), card=("#0b1220", "#05080f"), edge="#1e293b",
                 sub="#94a3b8", desc="#cbd5e1", title="#e2e8f0", shine=("#ffffff", 0.07), chip_op=0.12,
                 term=("#0b1220", "#111827"), term_bar="#1f2937", prompt="#38bdf8", out="#cbd5e1", cmd="#f8fafc"),
    "light": dict(bg=("#f8fafc", "#eff6ff", "#dbeafe"), star="#1d4ed8", star_op=0.45, grid="#2563eb", horizon="#2563eb",
                  sun="#60a5fa", sun_op=0.35, hi="#1d4ed8", type="#1e3a8a", caret="#2563eb",
                  name=("#0284c7", "#4f46e5", "#c026d3"), card=("#ffffff", "#f1f5f9"), edge="#e2e8f0",
                  sub="#64748b", desc="#334155", title="#0f172a", shine=("#0f172a", 0.05), chip_op=0.08,
                  term=("#ffffff", "#f8fafc"), term_bar="#e2e8f0", prompt="#2563eb", out="#334155", cmd="#0f172a"),
}
# (dark accent pair, light accent pair)
ACCENTS = {
    "green": (("#38bdf8", "#818cf8"), ("#0284c7", "#4f46e5")),
    "violet": (("#a78bfa", "#f0abfc"), ("#7c3aed", "#c026d3")),
    "amber": (("#2dd4bf", "#38bdf8"), ("#0d9488", "#0284c7")),
    "blue": (("#818cf8", "#c084fc"), ("#4f46e5", "#9333ea")),
}


def acc(name, theme):
    return ACCENTS[name][0 if theme == "dark" else 1]


def cube(cx, cy, s, top, left, right):
    h = s * 0.5
    return (f'<polygon points="{cx},{cy-h} {cx+s*0.866},{cy} {cx},{cy+h} {cx-s*0.866},{cy}" fill="{top}"/>'
            f'<polygon points="{cx-s*0.866},{cy} {cx},{cy+h} {cx},{cy+h+s} {cx-s*0.866},{cy+s}" fill="{left}"/>'
            f'<polygon points="{cx+s*0.866},{cy} {cx},{cy+h} {cx},{cy+h+s} {cx+s*0.866},{cy+s}" fill="{right}"/>')


def bob(inner, dur, delay, dy=6):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -{dy};0 0" dur="{dur}s" '
            f'begin="-{delay}s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>{inner}</g>')


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(label)}"><title>{esc(label)}</title>{body}</svg>\n')


def card_bg(w, h, t, c1, c2, i):
    perim = 2 * (w - 2 + h - 2)
    return f'''<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['card'][0]}"/><stop offset="1" stop-color="{t['card'][1]}"/></linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['shine'][0]}" stop-opacity="0"/><stop offset="0.5" stop-color="{t['shine'][0]}" stop-opacity="{t['shine'][1]}"/><stop offset="1" stop-color="{t['shine'][0]}" stop-opacity="0"/></linearGradient>
  <clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/></clipPath>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#bg)" stroke="{t['edge']}" stroke-width="2"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="none" stroke="url(#g)" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="{perim * 0.28:.0f} {perim * 0.72:.0f}">
  <animate attributeName="stroke-dashoffset" values="0;-{perim:.0f}" dur="6s" begin="-{i * 1.5}s" repeatCount="indefinite"/>
</rect>
<g clip-path="url(#clip)"><rect x="-200" y="0" width="160" height="{h}" fill="url(#shine)" transform="skewX(-20)">
  <animate attributeName="x" values="-200;-200;{w + 200}" keyTimes="0;0.6;1" dur="5s" begin="-{i}s" repeatCount="indefinite"/></rect></g>'''


# ---------------- banner ----------------
def banner(t):
    W, H, VX, VY = 1200, 360, 600, 205
    roles = ["Full-Stack Developer", "React.js · Next.js · Node.js", "Building SecLayer @ Softaculous", "Open to exciting projects"]
    cyc, fs = 5 * len(roles), 24
    cw = fs * 0.6
    grid = "".join(f'<line x1="{VX}" y1="{VY}" x2="{VX + i * 95}" y2="{H}"/>' for i in range(-14, 15))
    moving = "".join(
        f'<line x1="0" x2="{W}" y1="{VY}" y2="{VY}">'
        + "".join(f'<animate attributeName="{a}" values="{VY};{H}" keySplines="0.55 0 1 1" calcMode="spline" keyTimes="0;1" dur="4s" begin="-{i*0.5}s" repeatCount="indefinite"/>' for a in ("y1", "y2"))
        + f'<animate attributeName="stroke-opacity" values="0;0.9" dur="4s" begin="-{i*0.5}s" repeatCount="indefinite"/></line>'
        for i in range(8))
    rnd = random.Random(7)
    stars = ""
    for _ in range(55):
        x, y, r = rnd.randint(0, W), rnd.randint(0, VY - 10), rnd.choice([0.8, 1, 1.3, 1.6])
        d = round(rnd.uniform(2, 5), 1)
        stars += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["star"]}"><animate attributeName="opacity" '
                  f'values="{0.15 * t["star_op"]:.2f};{t["star_op"]};{0.15 * t["star_op"]:.2f}" dur="{d}s" begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
    cubes = ""
    for (cx, cy, s, dur, delay, a) in [(120, 110, 34, 6, 0, "green"), (205, 210, 20, 5, 1.2, "blue"), (1080, 95, 30, 7, 0.6, "violet"),
                                       (995, 205, 22, 5.5, 2, "green"), (1135, 225, 14, 4.5, 0.3, "violet")]:
        c1, c2 = acc(a, "dark")
        cubes += bob(f'<ellipse cx="{cx}" cy="{cy + s * 2.1}" rx="{s * 0.9}" ry="{s * 0.22}" fill="{c2}" opacity="0.25"/>'
                     + cube(cx, cy, s, c1, c2, c2 + "cc"), dur, delay, 14)
    typing = ""
    for i, role in enumerate(roles):
        w = len(role) * cw
        x0 = VX - w / 2 + 12
        t0 = 5 * i / cyc
        kt = [0, t0, t0 + 1.6 / cyc, t0 + 3.6 / cyc, t0 + 4.4 / cyc, t0 + 5 / cyc, 1]
        vals = [0, 0, w, w, 0, 0, 0]
        if kt[-2] >= 1:
            kt, vals = kt[:-1], vals[:-1]
        ks = ";".join(f"{k:.4f}" for k in kt)
        end = t0 + 5 / cyc
        vis_kt = [0, t0, end, 1] if end < 0.9999 else [0, t0, 1]
        vis_kt = sorted(set(round(k, 4) for k in vis_kt))
        vis = ["1" if (t0 <= k < end) else "0" for k in vis_kt]
        typing += (f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="250" height="40" width="0">'
                   f'<animate attributeName="width" values="{";".join(f"{v:.1f}" for v in vals)}" keyTimes="{ks}" dur="{cyc}s" repeatCount="indefinite"/></rect></clipPath>'
                   f'<text x="{x0:.1f}" y="278" clip-path="url(#c{i})" class="type">{esc(role)}</text>'
                   f'<rect y="255" width="12" height="28" rx="2" fill="{t["caret"]}">'
                   f'<animate attributeName="x" values="{";".join(f"{x0 + v:.1f}" for v in vals)}" keyTimes="{ks}" dur="{cyc}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="{";".join(vis)}" keyTimes="{";".join(map(str, vis_kt))}" calcMode="discrete" dur="{cyc}s" repeatCount="indefinite"/></rect>')
    n1, n2, n3 = t["name"]
    body = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['bg'][0]}"/><stop offset="0.57" stop-color="{t['bg'][1]}"/><stop offset="1" stop-color="{t['bg'][2]}"/></linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{n1}"/><stop offset="0.35" stop-color="{n2}"/><stop offset="0.65" stop-color="{n3}"/><stop offset="1" stop-color="{n1}"/>
    <animate attributeName="x1" values="0;1;0" dur="8s" repeatCount="indefinite"/><animate attributeName="x2" values="1;2;1" dur="8s" repeatCount="indefinite"/></linearGradient>
  <radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{t['sun']}" stop-opacity="{t['sun_op']}"/><stop offset="1" stop-color="{t['sun']}" stop-opacity="0"/></radialGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
  <mask id="floor"><rect x="0" y="{VY}" width="{W}" height="{H - VY}" fill="url(#fade)"/></mask>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="{6 if t is THEMES['dark'] else 3}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <style>.type {{ font: 600 {fs}px {MONO}; fill: {t['type']}; }} .name {{ font: 800 76px {SANS}; letter-spacing: 1px; }} .hi {{ font: 500 20px {MONO}; fill: {t['hi']}; letter-spacing: 4px; }}</style>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<g>{stars}</g>
<ellipse cx="{VX}" cy="{VY}" rx="420" ry="150" fill="url(#sun)"><animate attributeName="rx" values="400;440;400" dur="6s" repeatCount="indefinite"/></ellipse>
<g mask="url(#floor)" stroke="{t['grid']}" stroke-width="1.2" stroke-opacity="0.55">{grid}{moving}</g>
<line x1="0" y1="{VY}" x2="{W}" y2="{VY}" stroke="{t['horizon']}" stroke-opacity="0.6"/>
{cubes}
<text x="{VX}" y="78" text-anchor="middle" class="hi">HI THERE, I'M</text>
<text x="{VX}" y="162" text-anchor="middle" class="name" fill="url(#name)" filter="url(#glow)">Ashutosh Tiwari</text>
{typing}'''
    return svg(W, H, "Ashutosh Tiwari - Full-Stack Developer", body)


# ---------------- section headers ----------------
HEADERS = {"about": ("About me", "green"), "experience": ("Experience", "blue"), "work": ("Featured work", "violet"),
           "stack": ("Tech stack", "amber"), "stats": ("At a glance", "green"), "contrib": ("Contributions in 3D", "blue")}


def header(t, theme, title, a):
    c1, c2 = acc(a, theme)
    W, H = 1200, 64
    tw = len(title) * 17 + 70
    body = f'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c1}" stop-opacity="0.9"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></linearGradient>
<linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c1}" stop-opacity="0"/><stop offset="0.5" stop-color="{t['title']}" stop-opacity="0.9"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></linearGradient>
<style>.h {{ font: 700 30px {SANS}; }}</style></defs>
{bob(cube(22, 16, 14, c1, c2, c2 + "aa"), 3.5, 0, 4)}
<text x="52" y="40" class="h" fill="url(#g)">{esc(title)}</text>
<rect x="{tw}" y="29" width="{W - tw}" height="2" fill="url(#ln)"/>
<rect x="{tw}" y="28" width="140" height="4" rx="2" fill="url(#sw)"><animate attributeName="x" values="{tw};{W}" dur="3.5s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.7;1" dur="3.5s" repeatCount="indefinite"/></rect>'''
    return svg(W, H, title, body)


# ---------------- project cards ----------------
CARDS = [
    ("careerpilot", "CareerPilot", "Job portal for India", ["Live jobs from company career pages,", "resume match on every job, AI cover", "letters, tracker, chat, interviews."], ["React", "Node.js", "Express", "MongoDB"], "green", "LIVE"),
    ("focushub", "FocusHub", "Productivity workspace", ["Drag-and-drop task calendar, recurring", "tasks, reminders, real-time sync and", "productivity analytics."], ["React", "Redux", "Node.js", "MongoDB"], "violet", "LIVE"),
    ("checkmate", "CheckMate Arena", "Real-time multiplayer chess", ["Server-synced clocks, Elo ratings with", "a leaderboard and a Stockfish", "(WebAssembly) computer opponent."], ["Next.js", "TypeScript", "PostgreSQL"], "amber", "LIVE"),
    ("railway", "Railway Reservation", "Train ticket booking system", ["Train search and schedules, passenger", "details, payment and PNR status, plus", "an admin panel to manage trains."], ["PHP", "MySQL", "JavaScript", "CSS"], "blue", "REPO"),
]


def project_card(t, theme, i, slug, title, sub, desc, tags, a, badge):
    W, H = 420, 210
    c1, c2 = acc(a, theme)
    chips, x = "", 24
    for tag in tags:
        w = len(tag) * 7.4 + 20
        chips += (f'<rect x="{x}" y="166" width="{w:.0f}" height="24" rx="12" fill="{c1}" fill-opacity="{t["chip_op"]}" stroke="{c1}" stroke-opacity="0.45"/>'
                  f'<text x="{x + w / 2:.0f}" y="182.5" text-anchor="middle" class="chip" fill="{c1}">{esc(tag)}</text>')
        x += w + 8
    lines = "".join(f'<text x="24" y="{104 + j * 20}" class="desc">{esc(l)}</text>' for j, l in enumerate(desc))
    body = card_bg(W, H, t, c1, c2, i) + f'''
<style>.t {{ font: 700 24px {SANS}; }} .s {{ font: 600 13px {MONO}; fill: {t['sub']}; }} .desc {{ font: 400 15px {SANS}; fill: {t['desc']}; }} .chip {{ font: 600 12px {MONO}; }} .b {{ font: 700 11px {MONO}; letter-spacing: 1.5px; }}</style>
{bob(cube(372, 34, 16, c1, c2, c2 + "99"), 4, i)}
<text x="24" y="48" class="t" fill="url(#g)">{esc(title)}</text>
<text x="24" y="72" class="s">{esc(sub)}</text>
<circle cx="{W - 84}" cy="{H - 30}" r="4" fill="{c1}"><animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
<circle cx="{W - 84}" cy="{H - 30}" r="4" fill="none" stroke="{c1}"><animate attributeName="r" values="4;11" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.8;0" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="{W - 70}" y="{H - 26}" class="b" fill="{c1}">{badge}</text>
{lines}{chips}'''
    return svg(W, H, f"{title} - {sub}", body)


# ---------------- experience timeline ----------------
JOBS = [  # chronological
    ("Talakunchi Network", "Linux System Administrator Intern", "Feb 2024 – Jun 2024", ["Built and ran a CTF platform for a", "50+ participant district event;", "hardened Nginx/Apache on Debian."], "amber", False),
    ("Softaculous Ltd.", "PHP Developer", "Jul 2025 – Present", ["Develop and manage SecLayer, a", "firewall for Linux hosting", "servers; PHP features for Webuzo."], "green", True),
    ("Akobot.ai", "Frontend Developer Intern", "Jan 2026 – Jun 2026", ["Owned the full frontend with", "Next.js 15, React, TypeScript and", "Tailwind; streaming LLM interfaces."], "violet", False),
]


def timeline(t, theme):
    W, H, LY = 1200, 350, 52
    xs = [200, 600, 1000]
    c1, c2 = acc("green", theme)
    parts = [f'''<defs><linearGradient id="ln" x1="0" y1="0" x2="1" y2="0">'''
             + "".join(f'<stop offset="{o}" stop-color="{acc(j[4], theme)[0]}"/>' for o, j in zip((0, 0.5, 1), JOBS)) + '''</linearGradient>
<linearGradient id="pulse" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'''
             + f'''<style>.co {{ font: 700 25px {SANS}; }} .ro {{ font: 600 18px {SANS}; fill: {t['title']}; }} .dt {{ font: 600 15px {MONO}; fill: {t['sub']}; }} .d {{ font: 400 17px {SANS}; fill: {t['desc']}; }} .now {{ font: 700 13px {MONO}; letter-spacing: 1.5px; }}</style></defs>
<rect x="60" y="{LY - 2}" width="{W - 120}" height="4" rx="2" fill="url(#ln)" opacity="0.8"/>
<rect x="60" y="{LY - 3}" width="120" height="6" rx="3" fill="url(#pulse)" opacity="{0.8 if theme == 'dark' else 0.6}"><animate attributeName="x" values="40;{W - 160}" dur="4s" repeatCount="indefinite"/></rect>''']
    for i, ((co, ro, dt, desc, a, now), x) in enumerate(zip(JOBS, xs)):
        a1, a2 = acc(a, theme)
        cw, ch, cy = 376, 244, 100
        cx = x - cw / 2
        parts.append(f'''<circle cx="{x}" cy="{LY}" r="16" fill="{a1}" opacity="0.25"><animate attributeName="r" values="12;22;12" dur="2.4s" begin="-{i * 0.8}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.35;0;0.35" dur="2.4s" begin="-{i * 0.8}s" repeatCount="indefinite"/></circle>
{bob(cube(x, LY - 12, 14, a1, a2, a2 + "bb"), 3, i, 4)}
<line x1="{x}" y1="{LY + 22}" x2="{x}" y2="{cy}" stroke="{a1}" stroke-dasharray="3 4" stroke-opacity="0.7"/>
<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="{t['card'][0]}" stroke="{a1 if now else t['edge']}" stroke-opacity="{0.8 if now else 1}" stroke-width="{2 if now else 1.5}"/>
<rect x="{cx}" y="{cy}" width="5" height="{ch}" rx="2.5" fill="{a1}"/>
<text x="{cx + 24}" y="{cy + 38}" class="co" fill="{a1}">{esc(co)}</text>
<text x="{cx + 24}" y="{cy + 66}" class="ro">{esc(ro)}</text>
<text x="{cx + 24}" y="{cy + 92}" class="dt">{esc(dt)}</text>
''' + "".join(f'<text x="{cx + 24}" y="{cy + 134 + j * 25}" class="d">{esc(l)}</text>' for j, l in enumerate(desc)))
        if now:
            parts.append(f'''<rect x="{cx + cw - 80}" y="{cy + 18}" width="62" height="26" rx="13" fill="{a1}" fill-opacity="0.15" stroke="{a1}"><animate attributeName="stroke-opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/></rect>
<text x="{cx + cw - 49}" y="{cy + 36}" text-anchor="middle" class="now" fill="{a1}">NOW</text>''')
    return svg(W, H, "Experience: Talakunchi Network, Softaculous, Akobot.ai", "".join(parts))


# ---------------- terminal ----------------
TERM = [("whoami", ["Ashutosh Tiwari · Full-Stack Developer, Mumbai"]),
        ("cat stack.txt", ["React · Next.js · TypeScript · Node.js", "PHP · Perl · MongoDB · PostgreSQL · MySQL"]),
        ("ls projects/", ["careerpilot/  focushub/  checkmate-arena/  railway/"]),
        ("cat now.txt", ["Building SecLayer @ Softaculous"])]


def terminal(t, theme):
    W, H, CYC = 600, 360, 16
    fs, cw, lh = 17, 10.2, 25
    c1, _ = acc("green", theme)
    parts = [f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['term'][0]}"/><stop offset="1" stop-color="{t['term'][1]}"/></linearGradient>
<style>.m {{ font: 500 {fs}px {MONO}; }} .tt {{ font: 600 12px {MONO}; fill: {t['sub']}; }}</style></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#bg)" stroke="{t['edge']}" stroke-width="2"/>
<path d="M1 15 a14 14 0 0 1 14 -14 h{W - 30} a14 14 0 0 1 14 14 v21 h-{W - 2} z" fill="{t['term_bar']}"/>
<circle cx="22" cy="19" r="6" fill="#ff5f57"/><circle cx="42" cy="19" r="6" fill="#febc2e"/><circle cx="62" cy="19" r="6" fill="#28c840"/>
<text x="{W / 2}" y="23" text-anchor="middle" class="tt">ashutosh@dev: ~</text>''']
    y, at = 70, 0.8
    end = CYC - 1.2

    def vis(start, idx):
        k = [0, start / CYC, end / CYC, 1]
        return (f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="{";".join(f"{v:.4f}" for v in k)}" '
                f'calcMode="discrete" dur="{CYC}s" repeatCount="indefinite"/>')
    for i, (cmd, outs) in enumerate(TERM):
        w = (len(cmd) + 0.5) * cw
        x0 = 24 + 2 * cw
        k = [0, at / CYC, (at + 0.9) / CYC, end / CYC, 1]
        parts.append(f'<g opacity="0">{vis(at, i)}<text x="24" y="{y}" class="m" fill="{t["prompt"]}">$</text></g>'
                     f'<clipPath id="k{i}"><rect x="{x0}" y="{y - 16}" height="22" width="0"><animate attributeName="width" values="0;0;{w:.0f};{w:.0f};0" '
                     f'keyTimes="{";".join(f"{v:.4f}" for v in k)}" dur="{CYC}s" repeatCount="indefinite"/></rect></clipPath>'
                     f'<text x="{x0}" y="{y}" class="m" fill="{t["cmd"]}" clip-path="url(#k{i})">{esc(cmd)}</text>')
        at += 1.2
        for o in outs:
            y += lh
            parts.append(f'<g opacity="0">{vis(at, i)}<text x="24" y="{y}" class="m" fill="{t["out"]}">{esc(o)}</text></g>')
        at += 1.6
        y += lh + 5
    parts.append(f'<g opacity="0">{vis(at, 9)}<text x="24" y="{y}" class="m" fill="{t["prompt"]}">$</text>'
                 f'<rect x="{24 + 2 * cw}" y="{y - 14}" width="9" height="18" fill="{c1}"><animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect></g>')
    return svg(W, H, "Terminal: whoami - Ashutosh Tiwari, Full-Stack Developer", "".join(parts))


def main():
    for theme, t in THEMES.items():
        out = os.path.join(ROOT, "assets", theme)
        os.makedirs(out, exist_ok=True)
        files = {"banner.svg": banner(t), "experience.svg": timeline(t, theme), "terminal.svg": terminal(t, theme)}
        for key, (title, a) in HEADERS.items():
            files[f"h-{key}.svg"] = header(t, theme, title, a)
        for i, c in enumerate(CARDS):
            files[f"card-{c[0]}.svg"] = project_card(t, theme, i, *c)
        for name, data in files.items():
            with open(os.path.join(out, name), "w") as f:
                f.write(data)
    print("built", len(files) * 2, "files")


if __name__ == "__main__":
    main()
