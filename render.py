"""Render 'Astral Age' — an original 60s vertical 80s New Age space magic
fantasy pilot, procedurally drawn with numpy + PIL, no borrowed assets.
Deterministic: fixed seed, no timestamps in metadata (ffmpeg handles that)."""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
SW, SH = 540, 960  # background computed at half res, upscaled (soft airbrush look)
FPS, DUR = 24, 60
N = FPS * DUR
rng = np.random.default_rng(47291)

OUT = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(OUT, "video.mp4")
AUDIO = os.path.join(OUT, "audio.wav")

try:
    FONT_BIG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 92)
    FONT_MED = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
    FONT_SM = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
except Exception:
    FONT_BIG = FONT_MED = FONT_SM = ImageFont.load_default()

# --- star field (fixed) ---
NST = 420
stars = np.column_stack([
    rng.uniform(0, W, NST), rng.uniform(0, H, NST),
    rng.uniform(0.6, 2.6, NST), rng.uniform(0, 6.28, NST),
    rng.uniform(0.4, 1.6, NST)])  # x, y, r, phase, speed

# --- nebula blobs per shot: (cx, cy, radius, color) ---
BLOBS = {
    0: [(0.30, 0.25, 0.55, (90, 40, 160)), (0.75, 0.60, 0.60, (20, 90, 160)), (0.55, 0.85, 0.45, (160, 60, 140))],
    1: [(0.25, 0.30, 0.60, (200, 40, 120)), (0.80, 0.35, 0.55, (30, 140, 160)), (0.50, 0.80, 0.50, (120, 40, 180))],
    2: [(0.50, 0.30, 0.65, (60, 40, 170)), (0.20, 0.75, 0.50, (180, 80, 40)), (0.85, 0.70, 0.45, (40, 160, 140))],
    3: [(0.30, 0.20, 0.55, (40, 120, 180)), (0.75, 0.55, 0.60, (170, 60, 160)), (0.45, 0.90, 0.45, (60, 50, 170))],
    4: [(0.25, 0.35, 0.60, (30, 160, 120)), (0.80, 0.30, 0.55, (150, 50, 180)), (0.55, 0.85, 0.50, (200, 90, 60))],
    5: [(0.50, 0.25, 0.70, (100, 50, 180)), (0.20, 0.70, 0.50, (30, 110, 170)), (0.85, 0.75, 0.50, (190, 70, 130))],
}
GRADS = {  # top, bottom sky colors per shot
    0: ((8, 6, 40), (40, 16, 90)),
    1: ((16, 4, 44), (70, 12, 70)),
    2: ((6, 8, 46), (30, 20, 100)),
    3: ((4, 10, 40), (20, 40, 90)),
    4: ((8, 20, 36), (40, 60, 90)),
    5: ((14, 8, 48), (60, 24, 100)),
}

yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
yy /= SH; xx /= SW

def shot_bg(shot, t):
    top = np.array(GRADS[shot][0], float)
    bot = np.array(GRADS[shot][1], float)
    base = top[None, None, :] * (1 - yy[..., None]) + bot[None, None, :] * yy[..., None]
    img = base.copy()
    for k, (cx, cy, r, col) in enumerate(BLOBS[shot]):
        drift = 0.02 * math.sin(t * 0.11 + k * 2.1)
        d2 = ((xx - cx - drift) ** 2 + (yy - cy) ** 2) / (r * r)
        g = np.exp(-d2 * 2.2)[..., None]
        img += g * np.array(col, float)[None, None, :] * 0.55
    return np.clip(img, 0, 255).astype(np.uint8)

def glow_circle(draw, cx, cy, r, color, steps=12):
    for i in range(steps, 0, -1):
        a = int(90 * (1 - i / steps) ** 2) + 8
        rr = r * i / steps
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=color + (a,))

def traveller(draw, x, y, s, cloak=(16, 10, 34), trim=(255, 200, 90), orb=True):
    """Hooded traveller silhouette, height ~ s px, feet at (x, y)."""
    # cloak
    draw.polygon([(x - 0.34 * s, y), (x + 0.34 * s, y),
                  (x + 0.16 * s, y - 0.82 * s), (x - 0.16 * s, y - 0.82 * s)],
                 fill=cloak)
    # hood
    draw.ellipse([x - 0.20 * s, y - 1.06 * s, x + 0.20 * s, y - 0.66 * s], fill=cloak)
    draw.polygon([(x - 0.20 * s, y - 0.78 * s), (x + 0.20 * s, y - 0.78 * s),
                  (x, y - 1.12 * s)], fill=cloak)
    # face shadow with two glowing eyes
    draw.ellipse([x - 0.11 * s, y - 0.98 * s, x + 0.11 * s, y - 0.80 * s], fill=(4, 2, 12))
    for ex in (-0.045, 0.045):
        draw.ellipse([x + ex * s - 3, y - 0.90 * s - 3, x + ex * s + 3, y - 0.90 * s + 3],
                     fill=(255, 220, 130))
    # trim
    draw.line([(x - 0.34 * s, y - 2), (x + 0.34 * s, y - 2)], fill=trim, width=4)
    # staff
    draw.line([(x + 0.42 * s, y - 0.05 * s), (x + 0.42 * s, y - 1.25 * s)],
              fill=(120, 80, 40), width=7)
    if orb:
        glow_circle(draw, x + 0.42 * s, y - 1.32 * s, 46, (140, 220, 255))
        draw.ellipse([x + 0.42 * s - 16, y - 1.32 * s - 16,
                      x + 0.42 * s + 16, y - 1.32 * s + 16], fill=(220, 245, 255))

def text_glow(draw, pos, txt, font, color, glow=(150, 120, 255)):
    x, y = pos
    for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2)]:
        draw.text((x + dx, y + dy), txt, font=font, fill=glow)
    draw.text((x, y), txt, font=font, fill=color)

def draw_frame(f):
    t = f / FPS
    shot = min(5, int(t // 10))
    st = t % 10
    bg = Image.fromarray(shot_bg(shot, t)).resize((W, H), Image.LANCZOS).convert("RGB")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # stars
    tw = 0.55 + 0.45 * np.sin(stars[:, 3] + t * stars[:, 4] * 2.0)
    for (sx, sy, sr, _ph, _sp), a in zip(stars, tw):
        v = int(255 * float(a))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 240, v))
    cx = W / 2
    if shot == 0:
        # ringed planet low in the sky
        py = 560 + 12 * math.sin(t * 0.3)
        glow_circle(d, cx, py, 330, (120, 90, 220))
        d.ellipse([cx - 300, py - 300, cx + 300, py + 300], fill=(150, 90, 190, 255))
        d.ellipse([cx - 300, py - 300, cx + 300, py + 300], outline=(230, 180, 255, 255), width=4)
        d.ellipse([cx - 430, py - 60, cx + 430, py + 60], outline=(255, 210, 120, 220), width=10)
        d.ellipse([cx - 470, py - 90, cx + 470, py + 90], outline=(255, 210, 120, 130), width=5)
        traveller(d, cx, 1560, 420)
        text_glow(d, (cx - 330, 150), "ASTRAL AGE", FONT_BIG, (255, 240, 200))
        d.text((cx - 250, 300), "a pilot in star magic", font=FONT_MED, fill=(210, 200, 255, 230))
    elif shot == 1:
        # crystal cluster
        base_y = 1500
        for i, (ox, hgt, col) in enumerate([(-260, 420, (120, 220, 255)), (-90, 560, (200, 140, 255)),
                                            (90, 480, (140, 255, 220)), (260, 360, (255, 180, 220))]):
            x0 = cx + ox
            d.polygon([(x0 - 70, base_y), (x0 + 70, base_y), (x0, base_y - hgt)], fill=col + (210,))
            d.line([(x0 - 70, base_y), (x0, base_y - hgt), (x0 + 70, base_y)], fill=(255, 255, 255, 255), width=4)
        glow_circle(d, cx, 700, 260, (90, 200, 255))
        tx = 180 + st * 70
        traveller(d, tx, 1560, 300)
    elif shot == 2:
        # glowing sigil circle
        cy2 = 820
        for r, a in [(380, 200), (300, 160), (220, 120)]:
            d.ellipse([cx - r, cy2 - r, cx + r, cy2 + r], outline=(255, 210, 110, a), width=6)
        for k in range(12):
            ang = k * math.pi / 6 + t * 0.08
            x1, y1 = cx + 380 * math.cos(ang), cy2 + 380 * math.sin(ang)
            x2, y2 = cx + 300 * math.cos(ang), cy2 + 300 * math.sin(ang)
            d.line([(x1, y1), (x2, y2)], fill=(255, 210, 110, 170), width=4)
            d.ellipse([x1 - 10, y1 - 10, x1 + 10, y1 + 10], fill=(255, 230, 150, 220))
        glow_circle(d, cx, cy2, 200, (255, 200, 90))
        traveller(d, cx, 1560, 380)
    elif shot == 3:
        # chrome pyramid monolith
        d.polygon([(cx - 380, 1500), (cx + 380, 1500), (cx, 480)], fill=(90, 110, 160, 255))
        d.polygon([(cx, 480), (cx + 380, 1500), (cx + 130, 1500)], fill=(170, 190, 230, 255))
        d.line([(cx - 380, 1500), (cx, 480), (cx + 380, 1500)], fill=(255, 220, 140, 255), width=6)
        d.line([(cx, 480), (cx, 1500)], fill=(255, 220, 140, 200), width=4)
        glow_circle(d, cx, 480, 120, (255, 220, 140))
        d.ellipse([cx - 26, 454, cx + 26, 506], fill=(255, 245, 200, 255))
        tx = 900 - st * 55
        traveller(d, tx, 1560, 320)
    elif shot == 4:
        # aurora bands + comets
        for b in range(3):
            pts = []
            for px in range(0, W + 40, 40):
                py = 420 + b * 190 + 90 * math.sin(px / 260 + t * 0.5 + b * 1.7)
                pts.append((px, py))
            d.line(pts, fill=[(80, 255, 190, 110), (140, 120, 255, 100), (255, 120, 200, 90)][b], width=46)
        for k in range(3):
            mx = (W * ((t * 0.35 + k * 0.33) % 1.0))
            my = 300 + k * 260 + 60 * math.sin(t + k)
            d.line([(mx, my), (mx - 180, my - 70)], fill=(255, 255, 255, 200), width=5)
        traveller(d, cx - 60 + 40 * math.sin(t * 0.4), 1560, 400)
    else:
        # finale: orb raised, light burst, rings
        py = 520
        glow_circle(d, cx, py, 380, (150, 130, 255))
        d.ellipse([cx - 260, py - 260, cx + 260, py + 260], fill=(170, 120, 210, 255))
        d.ellipse([cx - 380, py - 50, cx + 380, py + 50], outline=(255, 210, 120, 220), width=9)
        traveller(d, cx, 1560, 430)
        glow_circle(d, cx + 0.42 * 430, 1560 - 1.32 * 430, 130, (180, 230, 255))
        text_glow(d, (cx - 340, 1700), "TO BE CONTINUED", FONT_MED, (255, 240, 200))
    out = Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB")
    # subtle vignette
    return out

def make_audio():
    sr = 44100
    n = sr * DUR
    tt = np.arange(n) / sr
    # original synth pad: Am - F - C - G, 15s each, sine partials + slow swell
    chords = [(110.0, 130.81, 164.81, 220.0), (87.31, 130.81, 174.61, 220.0),
              (130.81, 164.81, 196.00, 261.63), (98.0, 146.83, 196.00, 246.94)]
    y = np.zeros(n)
    for i, ch in enumerate(chords):
        s0, s1 = i * 15 * sr, (i + 1) * 15 * sr
        seg = tt[s0:s1]
        env = np.minimum(1.0, (seg - seg[0]) / 3.0) * np.minimum(1.0, (seg[-1] - seg) / 3.0 + 0.15)
        for f in ch:
            y[s0:s1] += 0.10 * np.sin(2 * np.pi * f * seg) * env
            y[s0:s1] += 0.04 * np.sin(2 * np.pi * f * 2 * seg) * env
        # slow shimmer arpeggio
        arp = np.sin(2 * np.pi * ch[3] * 2 * seg + 0.5 * np.sin(2 * np.pi * 0.25 * seg))
        y[s0:s1] += 0.03 * arp * env * (0.5 + 0.5 * np.sin(2 * np.pi * 0.5 * seg))
    y = np.clip(y * 0.9, -1, 1)
    pcm = (y * 32767).astype(np.int16)
    with wave.open(AUDIO, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())

def main():
    make_audio()
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", AUDIO,
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           "-threads", "1", "-c:a", "aac", "-b:a", "96k",
           "-metadata", "creation_time=", "-metadata", "encoder=",
           "-movflags", "+faststart", "-shortest", VIDEO]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(N):
        frame = draw_frame(f)
        proc.stdin.write(frame.tobytes())
        if f % 240 == 0:
            print(f"frame {f}/{N}", flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed rc={proc.returncode}")
    print(VIDEO)

if __name__ == "__main__":
    main()
