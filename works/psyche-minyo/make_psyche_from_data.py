#!/usr/bin/env python3
"""
サイケ民謡 ― 民謡データからサイケを作る（グラフィックのみ）

素材データ:
  - bonsai/zenkoku-seiha bone/kainan-kouta/poses.json（海南小唄・17ステップ）
  - bonsai/zenkoku-seiha bone/kainan-ondo/poses.json （海南音頭・20ステップ）
  - 同 score/dance-score.json（テンポ情報の参照）

視覚処理:
  - ステップ間のポーズを滑らかに補間し、1曲分を1フェーズで一周させる
  - 中間で小唄→音頭へモーフィング
  - 残像（フレームバッファの減衰加算）
  - 万華鏡（中心の踊り手＋60度回転×6＋鏡像のリング配置）
  - 色相回転（時間で連続回転＋コピーごとの位相ずらし）
写真・人物画像は一切使わない。音声なし。
"""
import json, math, os, subprocess, sys, colorsys
import numpy as np
from PIL import Image, ImageDraw

BASE = os.path.expanduser("~/workspace/projects/zenkoku-seiha/bone")
OUT = os.path.expanduser("~/workspace/your_files/psyche-minyo-data")
os.makedirs(OUT, exist_ok=True)

W, H, FPS, DUR = 720, 1280, 30, 30
NFRAMES = FPS * DUR
CENTER = np.array([W / 2.0, H / 2.0])


def load_dance(path):
    d = json.load(open(path))
    joints = d["joints"]
    bones = [(joints.index(a), joints.index(b)) for a, b in d["bones"]]
    steps = []
    for s in d["steps"]:
        steps.append(np.array([s["joints"][j] for j in joints], dtype=np.float64))
    return d["title"], steps, bones


def smooth(u):
    return u * u * (3 - 2 * u)


def pose_at(steps, phase):
    """phase: 0..1 over the whole dance; interpolate between steps, wrap around."""
    n = len(steps)
    x = phase * n
    i = int(math.floor(x)) % n
    j = (i + 1) % n
    u = smooth(x - math.floor(x))
    return steps[i] * (1 - u) + steps[j] * u


def xform(pts, center, height, rot_deg, mirror=False):
    """normalized pose (0..1, y down) -> screen coords, rotated around its own center."""
    p = pts.copy()
    # figure local coords: center pose on its centroid-ish anchor (hip area y~0.45)
    p[:, 0] = (p[:, 0] - 0.5) * height * (720.0 / 1280.0) * 1.55  # keep proportions
    p[:, 1] = (p[:, 1] - 0.5) * height
    if mirror:
        p[:, 0] *= -1
    th = math.radians(rot_deg)
    R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    p = p @ R.T
    return p + center


def draw_skeleton(draw, pts, bones, color, width=7, jr=8):
    for a, b in bones:
        draw.line([tuple(pts[a]), tuple(pts[b])], fill=color, width=width)
    for p in pts:
        draw.ellipse([p[0] - jr, p[1] - jr, p[0] + jr, p[1] + jr], fill=color)


def hsv(h, s=1.0, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def main():
    title_k, steps_k, bones = load_dance(os.path.join(BASE, "kainan-kouta/poses.json"))
    title_o, steps_o, _ = load_dance(os.path.join(BASE, "kainan-ondo/poses.json"))
    score = json.load(open(os.path.join(BASE, "kainan-kouta/score/dance-score.json")))
    print("dances:", title_k, len(steps_k), "/", title_o, len(steps_o), "| tempo:", score.get("tempo"))

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         os.path.join(OUT, "psyche-from-data.mp4")],
        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    canvas = np.zeros((H, W, 3), dtype=np.float32)
    thumb_at = int(FPS * 7.5)

    for f in range(NFRAMES):
        t = f / FPS
        # --- pose timeline: 0-14s kouta, 14-16s morph, 16-30s ondo ---
        if t < 14:
            pose = pose_at(steps_k, (t / 14.0) % 1.0)
        elif t < 16:
            u = smooth((t - 14) / 2.0)
            pk = pose_at(steps_k, (t / 14.0) % 1.0)
            po = pose_at(steps_o, ((t - 16) / 14.0) % 1.0)
            pose = pk * (1 - u) + po * u
        else:
            pose = pose_at(steps_o, ((t - 16) / 14.0) % 1.0)

        layer = Image.new("RGB", (W, H), (0, 0, 0))
        dr = ImageDraw.Draw(layer)
        hue_base = (t * 0.045) % 1.0  # continuous hue rotation

        # faint pulsing rings (background)
        for ri, rr in enumerate((180, 300, 430, 560)):
            rr2 = rr + 14 * math.sin(t * 1.7 + ri)
            c = hsv(hue_base + ri * 0.07, 0.9, 0.10)
            dr.ellipse([CENTER[0] - rr2, CENTER[1] - rr2, CENTER[0] + rr2, CENTER[1] + rr2],
                       outline=c, width=3)

        # kaleidoscope ring: 6 rotated copies, alternating mirror
        ring_r = 335
        for k in range(6):
            ang = math.radians(k * 60 + t * 9)  # slow rotation of the whole ring
            cpos = CENTER + np.array([math.cos(ang), math.sin(ang)]) * ring_r
            col = hsv(hue_base + k / 6.0, 1.0, 0.85)
            pts = xform(pose, cpos, 330, rot_deg=k * 60 - t * 9, mirror=(k % 2 == 1))
            draw_skeleton(dr, pts, bones, col, width=5, jr=6)

        # central figure (largest, brightest)
        col = hsv(hue_base + 0.5, 0.95, 1.0)
        pts = xform(pose, CENTER, 640, rot_deg=6 * math.sin(t * 0.6))
        draw_skeleton(dr, pts, bones, col, width=8, jr=9)

        layer_np = np.asarray(layer, dtype=np.float32) / 255.0
        canvas *= 0.90                      # afterimage decay
        canvas += layer_np * 0.55           # accumulate -> trails / glow
        frame = np.clip(canvas + layer_np * 0.45, 0, 1)
        img = Image.fromarray((frame * 255).astype(np.uint8))
        if f == thumb_at:
            img.save(os.path.join(OUT, "thumbnail.png"))
        ff.stdin.write(img.tobytes())

    ff.stdin.close()
    ff.wait()
    print("done:", os.path.join(OUT, "psyche-from-data.mp4"))


if __name__ == "__main__":
    main()
