"""Draws every picture on the profile as an animated SVG. Needs the GitHub CLI, signed in.

python art/build.py
"""
import datetime, html, json, math, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
USER = "saifctl"
UPSTREAM = {"vllm-project/vllm": 76679, "ggml-org/llama.cpp": 35106, "EricLBuehler/mistral.rs": 2597,
            "pytorch/executorch": 27191, "onnx/onnx": 9068, "cilium/tetragon": 6304, "shirudo-dev/shirudo": 596}

INK, PANEL, LINE = "#070b14", "#0c1322", "#1f3a44"
GREEN, AMBER, RED, CYAN, TEXT, DIM = "#4ade80", "#fbbf24", "#fb7185", "#38bdf8", "#e5edf5", "#7f93a8"
LEVELS = {"NONE": "#111a2b", "FIRST_QUARTILE": "#14532d", "SECOND_QUARTILE": "#15803d",
          "THIRD_QUARTILE": "#22c55e", "FOURTH_QUARTILE": "#86efac"}


def github():
    prs = " ".join(f'p{i}: repository(owner:"{r.split("/")[0]}", name:"{r.split("/")[1]}")'
                   f'{{pullRequest(number:{n}){{state}}}}' for i, (r, n) in enumerate(UPSTREAM.items()))
    query = f"""{{ user(login:"{USER}") {{
        contributionsCollection {{ contributionCalendar {{ totalContributions
            weeks {{ contributionDays {{ date contributionCount contributionLevel }} }} }} }}
        }} {prs} }}"""
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], check=True, capture_output=True)
    return json.loads(out.stdout)["data"]


def text(x, y, value, color=TEXT, size=15, extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{html.escape(value)}</text>'


def svg(name, w, h, label, body, css="", frame=True):
    """Everything is drawn in its resting state, so it still reads with motion turned off."""
    border = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{INK}" stroke="{LINE}" stroke-width="2"/>'
    (HERE / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">'
        f"<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}}{css}"
        f"@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'{border if frame else ""}{body}</svg>\n', encoding="utf-8", newline="\n")


def pixels(cells, size):
    return '<g shape-rendering="crispEdges">' + "".join(f'<rect x="{x * size:g}" y="{y * size:g}" width="{size}" height="{size}" fill="{c}"/>'
                   for (x, y), c in cells.items()) + "</g>"


def bee(size):
    """A pixel bee facing right. Two wing positions swap to make it fly."""
    body, up, down = {}, {}, {}
    for x in range(30):
        for y in range(26):
            belly = ((x - 12) / 8.6) ** 2 + ((y - 16) / 5.6) ** 2
            head = ((x - 22) / 4.4) ** 2 + ((y - 15) / 4.4) ** 2
            if head <= 1:
                body[x, y] = "#6b4423" if head > .72 else AMBER
            elif belly <= 1:
                body[x, y] = "#6b4423" if belly > .8 or x % 6 in (0, 1) else (AMBER if y < 18 else "#d97706")
            for cells, cx, cy, rx, ry in ((up, 10, 6, 3.6, 6), (up, 16, 6, 3.2, 5.4), (down, 7, 10, 6, 3), (down, 15, 9, 4, 3)):
                wing = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if wing <= 1:
                    cells[x, y] = "#7dd3fc" if wing > .62 else "#e0f2fe"
    for spot in ((23, 13), (24, 13), (23, 14), (24, 14)):
        body[spot] = "#0b0f19"
    body[24, 13] = "#ffffff"
    for spot in ((23, 10), (24, 9), (25, 8), (26, 8), (2, 16), (1, 16)):
        body[spot] = "#8b98a9"
    return (f'<g class="a">{pixels(up, size)}</g><g class="b">{pixels(down, size)}</g>{pixels(body, size)}')


BEE_CSS = (".a{animation:f .22s steps(1) infinite}.b{opacity:0;animation:g .22s steps(1) infinite}"
           "@keyframes f{50%{opacity:0}}@keyframes g{50%{opacity:1}}"
           ".hover{animation:h 3s ease-in-out infinite}@keyframes h{50%{transform:translateY(-10px)}}")


def banner(states):
    merged = sum(s == "MERGED" for s in states)
    review = sum(s == "OPEN" for s in states)
    rows = [("name", "Saif Gaida"), ("based in", "Tunis, Tunisia"),
            ("focus", "LLM inference, AI infrastructure, eBPF"),
            ("work", "Cloud infrastructure, production support"), None,
            ("code", "Python, TypeScript, C, C++, Rust, Go"),
            ("cloud", "AWS, Azure, Terraform, containers"),
            ("pipelines", "GitHub Actions, Jenkins"),
            ("speaks", "English, French, Arabic"), None,
            ("upstream", f"{merged} merged, {review} in review"),
            ("projects", "vLLM, llama.cpp, PyTorch, ONNX, Tetragon")]
    b = "".join(f'<circle cx="{24 + 20 * i}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate((RED, AMBER, GREEN)))
    b += text(500, 27, "saif@tunis: ~", DIM, 14, 'text-anchor="middle"')
    b += f'<path d="M1 44H999" stroke="{LINE}" stroke-width="2"/>'
    b += f'<rect x="24" y="68" width="330" height="348" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
    # A hive wall behind the bee, with cells that glow in turn.
    n = 0
    for row in range(7):
        for col in range(6):
            x, y = 56 + col * 56 + (row % 2) * 28, 92 + row * 50
            if x < 330 and y < 400:
                pts = " ".join(f"{x + 27 * math.sin(math.radians(60 * k)):.1f},{y + 27 * math.cos(math.radians(60 * k)):.1f}" for k in range(6))
                b += f'<polygon class="c" style="animation-delay:{(n * 7) % 11 * .7:.1f}s" points="{pts}" fill="{AMBER}" fill-opacity=".05" stroke="{AMBER}" stroke-opacity=".16"/>'
                n += 1
    b += f'<g transform="translate(62 132)"><g class="hover">{bee(8)}</g></g>'
    b += text(390, 88, "$", GREEN, 17) + text(408, 88, "whoami --verbose", TEXT, 17)
    y = 120
    for i, row in enumerate(rows):
        if row:
            b += (f'<g class="l" style="animation-delay:{.25 + i * .13:.2f}s">' + text(390, y, row[0], GREEN, 16.5)
                  + text(510, y, row[1], TEXT, 16.5) + "</g>")
        y += 25 if row else 13
    b += text(390, y + 8, "$", GREEN, 17) + f'<rect class="k" x="410" y="{y - 6}" width="10" height="18" fill="{GREEN}"/>'
    svg("banner.svg", 1000, 440, "Terminal: Saif Gaida, Tunis. " + ". ".join(f"{r[0]}: {r[1]}" for r in rows if r), b,
        BEE_CSS + ".l{animation:t .4s both}@keyframes t{from{opacity:0;transform:translateX(-8px)}}"
        ".k{animation:f 1.1s steps(1) infinite}.c{animation:c 7.7s infinite}@keyframes c{12%{fill-opacity:.4}30%{fill-opacity:.05}}")


SHIP = ["....y....", "....y....", "...yky...", "...ycy...", "..yycyy..", "k.ykkky.k", "ykyyyyyky", "yykkkkkyy", "y..r.r..y"]


def shooter(calendar):
    weeks = calendar["weeks"]
    pitch, left, top, deck = 16.4, 84, 84, 252
    shot, travel, gone, back = .2, .07, 5, 2.5
    clock, at, cells, beams, path = 0, 0, "", "", [(0, 0)]
    months, days = "", [d for w in weeks for d in w["contributionDays"]]
    seen = weeks[0]["contributionDays"][0]["date"][:7]
    for col, week in enumerate(weeks):
        x = left + col * pitch
        first = week["contributionDays"][0]["date"]
        if first[:7] != seen:
            seen = first[:7]
            months += text(x, top - 12, datetime.date.fromisoformat(first).strftime("%b"), DIM, 12)
        hits = []
        for day in week["contributionDays"]:
            row = datetime.date.fromisoformat(day["date"]).isoweekday() % 7
            y, color = top + row * pitch, LEVELS[day["contributionLevel"]]
            if day["contributionCount"]:
                hits.append((y, color))
                cells += f'<rect x="{x:.1f}" y="{y:.1f}" width="13" height="13" rx="3" fill="{LEVELS["NONE"]}"/>'
            else:
                cells += f'<rect x="{x:.1f}" y="{y:.1f}" width="13" height="13" rx="3" fill="{color}"/>'
        if hits:
            clock += (col - at) * travel
            at = col
            path.append((clock, col * pitch))
            for y, color in reversed(hits):  # nearest the ship first
                cells += f'<rect class="d" style="--c:{color};animation-delay:{clock:.2f}s" x="{x:.1f}" y="{y:.1f}" width="13" height="13" rx="3" fill="{color}"/>'
                beams += f'<rect class="s" style="animation-delay:{clock:.2f}s" x="{x + 5.5:.1f}" y="{y + 13:.1f}" width="2" height="{deck - y - 13:.1f}" fill="{AMBER}"/>'
                clock += shot
            path.append((clock, col * pitch))
    total = clock + back
    path.append((total, 0))
    active = [d for d in days if d["contributionCount"]]
    best = max(days, key=lambda d: d["contributionCount"])
    best_day = datetime.date.fromisoformat(best["date"])
    b = "".join(f'<circle cx="{(i * 277) % 980 + 10}" cy="{(i * 131) % 270 + 48}" r="{.7 + i % 3 * .4:.1f}" fill="{DIM}" opacity=".5"/>' for i in range(36))
    b += text(24, 32, f"{calendar['totalContributions']} contributions in the last year", AMBER, 16)
    b += text(500, 32, f"{len(active)} active days", GREEN, 16, 'text-anchor="middle"')
    b += text(976, 32, f"best day: {best['contributionCount']} on {best_day.day} {best_day:%b}", CYAN, 16, 'text-anchor="end"')
    b += f'<path d="M24 46H976" stroke="{LINE}"/>' + months
    b += "".join(text(40, top + r * pitch + 11, d, DIM, 12) for r, d in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    ship = pixels({(c, r): {"y": AMBER, "k": "#3b2f1e", "c": CYAN, "r": RED}[ch] for r, line in enumerate(SHIP)
                   for c, ch in enumerate(line) if ch != "."}, 4)
    b += cells + beams + f'<g class="ship"><g transform="translate({left + 6.5 - 18} {deck})">{ship}</g></g>'
    moves = "".join(f"{t / total * 100:.3f}%{{transform:translateX({x:.1f}px)}}" for t, x in path)
    svg("shooter.svg", 1000, 306, f"A small ship shooting down my {len(active)} active days on the GitHub contribution graph", b,
        f".ship{{animation:m {total:.2f}s linear infinite}}@keyframes m{{{moves}}}"
        f".s{{opacity:0;animation:s {total:.2f}s infinite}}@keyframes s{{0%{{opacity:1}}{.16 / total * 100:.3f}%,100%{{opacity:0}}}}"
        f".d{{transform-box:fill-box;transform-origin:center;animation:d {total:.2f}s infinite}}"
        f"@keyframes d{{0%{{transform:scale(1);fill:#fff}}{.12 / total * 100:.3f}%{{transform:scale(1.5);fill:#fff;opacity:1}}"
        f"{.3 / total * 100:.3f}%,{gone / total * 100:.2f}%{{transform:scale(0);opacity:0;fill:var(--c)}}{(gone + .5) / total * 100:.2f}%{{transform:scale(1);opacity:1;fill:var(--c)}}}}")


def iam():
    """Each grant handed down is smaller than the one above."""
    b = ""
    for i, (who, grants) in enumerate((("person", 4), ("agent", 3), ("sub-agent", 1))):
        x = 26 + i * 216
        b += f'<rect x="{x}" y="62" width="156" height="126" rx="10" fill="{PANEL}" stroke="{GREEN}" stroke-width="2"/>' + text(x + 78, 98, who, TEXT, 25, 'text-anchor="middle"')
        b += "".join(f'<rect x="{x + 18 + k * 32}" y="120" width="24" height="24" rx="5" fill="{AMBER if k < grants else INK}" stroke="{AMBER}" stroke-opacity="{1 if k < grants else .3}"/>' for k in range(4))
        b += text(x + 78, 176, f"{grants} of 4", DIM, 21, 'text-anchor="middle"')
        if i < 2:
            b += f'<path d="M{x + 158} 125h56" stroke="{LINE}" stroke-width="3"/><circle class="t" style="animation-delay:{i * .9:.1f}s" cx="{x + 186}" cy="125" r="6" fill="{GREEN}"/>'
    svg("iam.svg", 640, 250, "A person passes three of four rights to an agent, which passes one to a sub-agent", b,
        ".t{animation:t 2.7s infinite}@keyframes t{0%{transform:translateX(-26px);opacity:0}8%{opacity:1}33%{transform:translateX(26px);opacity:1}38%,to{transform:translateX(26px);opacity:0}}")


def hexagon(x, y, r):
    return " ".join(f"{x + r * math.sin(math.radians(60 * k)):.1f},{y + r * math.cos(math.radians(60 * k)):.1f}" for k in range(6))


SKILLS = [[("vLLM", "vllm"), ("llama.cpp", "gg"), ("PyTorch", "pytorch"), ("ONNX", "onnx"), ("Python", "python"), ("C++", "cplusplus"), ("Rust", "rust")],
          [("eBPF", "bee"), ("Linux", "linux"), ("C", "c"), ("Go", "go"), ("Docker", "docker"), ("Prometheus", "prometheus")],
          [("Terraform", "terraform"), ("AWS", "aws"), ("Azure", "microsoftazure"), ("Actions", "githubactions"), ("Jenkins", "jenkins"), ("TypeScript", "typescript"), ("React", "react")]]


def hive():
    """Skills as honeycomb. The bee visits each cell in turn, and the cell lights up."""
    icons = json.loads((HERE / "icons.json").read_text())  # paths from Simple Icons, CC0
    stop, b, path = .8, "", []
    order = [(r, c) for r, row in enumerate(SKILLS) for c in (range(len(row)) if r % 2 == 0 else reversed(range(len(row))))]
    total = len(order) * stop
    for n, (r, c) in enumerate(order):
        name, icon = SKILLS[r][c]
        x, y = 500 + (c - (len(SKILLS[r]) - 1) / 2) * 128, 92 + r * 112
        delay = f'style="animation-delay:{n * stop:.1f}s"'
        path.append(((n + .3) * stop, x - 28, y - 82))
        b += f'<polygon points="{hexagon(x, y, 68)}" fill="{PANEL}" stroke="#33425a" stroke-width="2.5" stroke-linejoin="round"/>'
        b += f'<polygon class="lit" {delay} points="{hexagon(x, y, 68)}" fill="{AMBER}" stroke="#fde68a" stroke-width="2.5" stroke-linejoin="round" opacity="0"/>'
        if icon == "bee":
            b += f'<g transform="translate({x - 30} {y - 42})">{bee(2)}</g>'
        elif icon in icons:
            b += f'<path class="ink" {delay} transform="translate({x - 19} {y - 33}) scale(1.6)" d="{icons[icon]}" fill="{TEXT}"/>'
        else:
            b += f'<text class="ink" {delay} x="{x}" y="{y + 1}" fill="{TEXT}" font-size="36" font-weight="700" text-anchor="middle">{icon}</text>'
        b += f'<text class="ink" {delay} x="{x}" y="{y + 32}" fill="{TEXT}" font-size="15.5" text-anchor="middle">{html.escape(name)}</text>'
    b += f'<g class="trip"><g class="hover">{bee(2)}</g></g>'
    path = [(0, *path[-1][1:]), *path]
    moves = "".join(f"{t / total * 100:.2f}%,{min(100, (t + stop * .55) / total * 100) if t else 0:.2f}%{{transform:translate({x:.0f}px,{y:.0f}px)}}" for t, x, y in path)
    glow = f"0%{{opacity:0}}{.25 / total * 100:.2f}%,{.9 / total * 100:.2f}%{{opacity:1}}{2.6 / total * 100:.2f}%,100%{{opacity:0}}"
    ink = f"0%{{fill:{TEXT}}}{.25 / total * 100:.2f}%,{.9 / total * 100:.2f}%{{fill:#2b1a12}}{2.6 / total * 100:.2f}%,100%{{fill:{TEXT}}}"
    svg("hive.svg", 1000, 408, "Skills: " + ", ".join(n for row in SKILLS for n, _ in row), b,
        BEE_CSS + f".trip{{transform:translate(60px,40px);animation:trip {total}s ease-in-out infinite}}@keyframes trip{{{moves}}}"
        f".lit{{animation:lit {total}s infinite}}@keyframes lit{{{glow}}}.ink{{animation:ink {total}s infinite}}@keyframes ink{{{ink}}}")


STACK = [("Agents and tools", "vLLM", "Streams tool calls without rereading the buffer"),
         ("Batching", "mistral.rs", "Keeps each request's state separate in a batch"),
         ("Attention and cache", "llama.cpp", "Splits attention over compressed caches"),
         ("Model format", "ONNX", "Breaks one operator into basic ones"),
         ("On-device kernels", "ExecuTorch", "Adds 3D adaptive average pooling"),
         ("Linux kernel", "Tetragon, shirudo", "Watches and confines what runs")]


def stack():
    """Where each patch sits between a prompt and the machine. Tokens go down one rail and come back up the other."""
    colors = [AMBER, "#fb923c", RED, "#a78bfa", CYAN, GREEN]
    b = text(92, 34, "prompt", DIM, 15, 'text-anchor="middle"') + text(40, 34, "answer", DIM, 15, 'text-anchor="middle"').replace('x="40"', 'x="908"')
    height = 46 + len(STACK) * 66
    for x in (92, 908):
        b += f'<path d="M{x} 46V{height}" stroke="{LINE}" stroke-width="3" stroke-dasharray="3 7"/>'
    for i, ((layer, project, does), c) in enumerate(zip(STACK, colors)):
        y = 50 + i * 66
        b += f'<rect class="layer" style="animation-delay:{i * .4:.1f}s" x="150" y="{y}" width="700" height="56" rx="8" fill="{PANEL}" stroke="{c}" stroke-width="2" stroke-opacity=".45"/>'
        b += f'<rect x="150" y="{y}" width="8" height="56" rx="4" fill="{c}"/>'
        b += text(178, y + 34, layer, TEXT, 18) + text(420, y + 24, project, c, 17, 'font-weight="700"') + text(420, y + 45, does, "#b6c4d4", 14.5)
    for i in range(6):
        b += f'<rect class="down" style="animation-delay:{-i * .9:.1f}s" x="85" y="46" width="14" height="14" rx="3" fill="{AMBER}"/>'
        b += f'<rect class="up" style="animation-delay:{-i * .9:.1f}s" x="901" y="46" width="14" height="14" rx="3" fill="{GREEN}"/>'
    far = height - 60
    svg("stack.svg", 1000, height + 18, "Where my patches sit in the inference stack. " + ". ".join(f"{a}: {p}, {d.lower()}" for a, p, d in STACK), b,
        f".down{{animation:down 5.4s linear infinite}}@keyframes down{{from{{opacity:0}}12%,88%{{opacity:1}}to{{transform:translateY({far}px);opacity:0}}}}"
        f".up{{animation:up 5.4s linear infinite}}@keyframes up{{from{{transform:translateY({far}px);opacity:0}}12%,88%{{opacity:1}}to{{opacity:0}}}}"
        ".layer{animation:layer 2.7s infinite}@keyframes layer{0%,40%,100%{stroke-opacity:.35}15%{stroke-opacity:1}}")


def main():
    data = github()
    banner([data[f"p{i}"]["pullRequest"]["state"] for i in range(len(UPSTREAM))])
    shooter(data["user"]["contributionsCollection"]["contributionCalendar"])
    iam()
    hive()
    stack()


if __name__ == "__main__":
    main()
