"""Renders the still pictures with github.com/saifctl/ray-tracing-agent. Needs its release build, and ffmpeg.

python art/scenes.py <ray-tracing-agent folder> <work folder>
"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent


def matte(*c): return {"type": "diffuse", "color": list(c)}
def metal(*c, rough=0.15): return {"type": "metal", "color": list(c), "roughness": rough}
def light(*c): return {"type": "light", "color": list(c)}
def box(lo, hi, m): return {"shape": {"type": "box", "min": lo, "max": hi}, "material": m}
def ball(c, r, m): return {"shape": {"type": "sphere", "center": c, "radius": r}, "material": m}
def dome(c, r, h, m, d=(0, 1, 0)): return {"shape": {"type": "dome", "center": c, "direction": list(d), "radius": r, "height": h}, "material": m}


GLASS = {"type": "glass", "ior": 1.45}
AMBER, GREEN, CYAN, RED = light(1.3, 0.6, 0.08), light(0.1, 1.0, 0.36), light(0.1, 0.6, 1.2), light(1.25, 0.1, 0.17)
FLOOR = box([-200, -1, -200], [200, 0, 200], metal(0.05, 0.065, 0.1, rough=0.12))


def studio(position, look_at, fov, objects, backlight=False):
    """Dusk light from the front left. A backlight gives flat metal something to reflect; keep it out of shot."""
    lamps = [box([-13, 4.5, -16], [9, 13, -15.8], light(0.55, 0.42, 0.95))] if backlight else []
    return {"camera": {"position": position, "look_at": look_at, "fov": fov},
            "sky": {"horizon": [0.2, 0.12, 0.3], "zenith": [0.03, 0.045, 0.13]},
            "sun": {"direction": [-0.55, 0.75, 0.6], "color": [0.95, 0.85, 0.9]},
            "objects": [FLOOR, *lamps, *objects]}


def chip():
    """An accelerator: a mirrored die between memory stacks, with tokens running along the board."""
    o = [box([-7, 0, -3.6], [7, 0.25, 3.6], matte(0.02, 0.1, 0.09)),
         box([-3.6, 0.25, -2.3], [3.6, 0.5, 2.3], metal(0.5, 0.36, 0.14, rough=0.25)),
         box([-1.6, 0.5, -1.6], [1.6, 0.82, 1.6], metal(0.35, 0.38, 0.5, rough=0.1))]
    # Compute cores etched on the die, a few of them busy.
    for i in range(5):
        for j in range(5):
            x, z = -1.5 + i * 0.61, -1.5 + j * 0.61
            busy = {(1, 3): AMBER, (3, 1): GREEN, (4, 4): CYAN}.get((i, j))
            o.append(box([x, 0.82, z], [x + 0.55, 0.88, z + 0.55], busy or metal(0.6, 0.62, 0.72, rough=0.03 + 0.04 * ((i * 3 + j) % 4))))
    for x in (-2.65, 2.65):
        for z in (-1.35, 0, 1.35):
            for k in range(4):
                o.append(box([x - 0.6, 0.5 + k * 0.17, z - 0.55], [x + 0.6, 0.63 + k * 0.17, z + 0.55], matte(0.09, 0.1, 0.14)))
                if k < 3:
                    o.append(box([x - 0.57, 0.63 + k * 0.17, z - 0.52], [x + 0.57, 0.67 + k * 0.17, z + 0.52], CYAN if k == 1 else metal(0.7, 0.5, 0.2)))
    for i, z in enumerate((-2.9, -1.9, -0.95, 0, 0.95, 1.9, 2.9)):
        for side in (-1, 1):
            a, b = sorted((side * 3.8, side * 6.7))
            o.append(box([a, 0.25, z - 0.03], [b, 0.275, z + 0.03], AMBER if i % 2 else GREEN))
            o.append(ball([side * (4.3 + (i * 0.83) % 2.1), 0.42, z], 0.16, GLASS if i % 3 == 0 else (AMBER if i % 2 else GREEN)))
    for x in (-6.2, -5.2, -4.2, 4.2, 5.2, 6.2):
        o.append(box([x - 0.25, 0.25, 3.15], [x + 0.25, 0.6, 3.45], metal(0.6, 0.62, 0.68)))
    return studio([5.6, 6.6, 12.4], [0, 0.2, 0.1], 27, o, backlight=True)


def security():
    """Calls reach a gate: green ones are through, a red one is held."""
    o = [box([-2.6, 0, -0.35], [-1.0, 3, 0.35], matte(0.3, 0.33, 0.45)), box([1.0, 0, -0.35], [2.6, 3, 0.35], matte(0.3, 0.33, 0.45)),
         box([-2.6, 3, -0.35], [2.6, 3.6, 0.35], matte(0.3, 0.33, 0.45)), box([-1.0, 2.9, -0.1], [1.0, 3.0, 0.1], GREEN)]
    o += [box([x - 0.02, 0, -0.03], [x + 0.02, 2.9, 0.03], light(0.12, 0.8, 0.3)) for x in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75)]
    o += [box([-0.35 + dx, 0, z], [0.35 + dx, 0.7, z + 0.7], m) for dx, z, m in ((0.3, -3, GREEN), (-0.5, -4.8, GREEN), (0, 1.1, RED), (-0.6, 3.0, GREEN))]
    return studio([5.4, 3.3, 8.6], [0, 1.45, 0], 33, o)


def inference():
    """Panes of glass as layers, with a signal lit on its way through."""
    o = [box([-4.3, 0, -1.7], [4.3, 0.18, 1.7], metal(0.3, 0.34, 0.42))]
    for layer in range(5):
        x = -3.4 + 1.7 * layer
        o.append(box([x - 0.05, 0.18, -1.45], [x + 0.05, 3.4, 1.45], GLASS))
        for r in range(3):
            for c in range(3):
                on = (r + c * 2 + layer) % 4 == 0
                o.append(ball([x + 0.02 + (0.42 if layer < 4 else -0.42), 0.75 + r * 0.98, -0.95 + c * 0.95], 0.23,
                              (AMBER if layer % 2 else CYAN) if on else metal(0.35, 0.4, 0.5, rough=0.08)))
    return studio([5.6, 3.5, 8.8], [0, 1.6, 0], 33, o)


def motion():
    """A quad crossing a lit race gate."""
    o = [box([-2.7, 0, -1.2], [-2.45, 3.9, -0.95], AMBER), box([2.45, 0, -1.2], [2.7, 3.9, -0.95], AMBER), box([-2.7, 3.65, -1.2], [2.7, 3.9, -0.95], AMBER)]
    y, z, white, dark = 1.95, 0.9, metal(0.8, 0.82, 0.88), matte(0.12, 0.14, 0.2)
    o += [box([-0.5, y - 0.16, z - 0.42], [0.5, y + 0.14, z + 0.42], white), dome([0, y + 0.14, z], 0.34, 0.2, dark),
          box([-1.35, y - 0.05, z - 0.75], [1.35, y + 0.05, z - 0.6], dark), box([-1.35, y - 0.05, z + 0.6], [1.35, y + 0.05, z + 0.75], dark),
          box([-0.38, y - 0.06, z - 0.7], [0.38, y + 0.04, z + 0.7], dark), ball([0, y - 0.03, z + 0.44], 0.13, CYAN)]
    for x in (-1.25, 1.25):
        for dz, m in ((-0.67, GREEN), (0.67, RED)):
            o += [box([x - 0.08, y, z + dz - 0.08], [x + 0.08, y + 0.2, z + dz + 0.08], white), dome([x, y + 0.21, z + dz], 0.6, 0.025, metal(0.75, 0.8, 0.9, rough=0.3)),
                  ball([x, y - 0.12, z + dz], 0.07, m)]
    return studio([3.9, 3.4, 8.4], [0, 1.85, 0], 33, o)


def main():
    tracer, work = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    preview = ["--preview"] if "--preview" in sys.argv else []
    only = [a for a in sys.argv[3:] if a != "--preview"]
    exe = tracer / "target/release" / ("ray-tracing-agent.exe" if sys.platform == "win32" else "ray-tracing-agent")
    work.mkdir(parents=True, exist_ok=True)
    for scene, crop in ((chip, "crop=1920:760:0:190,"), (security, ""), (inference, ""), (motion, "")):
        if only and scene.__name__ not in only:
            continue
        src, png = work / f"{scene.__name__}.json", work / f"{scene.__name__}.png"
        src.write_text(json.dumps(scene()))
        subprocess.run([exe, src, png, *preview], check=True, capture_output=True)
        size = 1400 if scene is chip else 720
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf", f"scale=1920:-2,{crop}scale={size}:-2:flags=lanczos,nlmeans=s=5:p=5:r=9",
                        "-quality", "88", HERE / f"{scene.__name__}.webp"], check=True)


if __name__ == "__main__":
    main()
