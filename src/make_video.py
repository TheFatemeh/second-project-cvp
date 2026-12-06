"""Step 8: ~1 minute summary video (H.264 + AAC mp4, plays in VLC).

Each slide = one picture + one narration text. Narration is synthesised with the macOS
`say` voice; each slide lasts exactly as long as its narration (+ a short pause).
ffmpeg comes from the imageio-ffmpeg package in the project venv.
Output: solution/CompVP_Part2_summary.mp4
"""

import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from stimuli import ROOT, SOLUTION

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VOICE, RATE = "Samantha", 195  # words per minute
R = SOLUTION / "Results"
OUT = SOLUTION / "CompVP_Part2_summary.mp4"
W, H = 1920, 1080

SLIDES = [
    dict(title="How does a model of the fly's visual system respond to Mooney images?",
         image=None,
         bullets=["CompVP Project Part 2", "Model: flyvis (Lappalainen et al., Nature 2024)",
                  "Stimuli: our 10 animal renders + their Mooney versions from Part 1"],
         say="Project part two. How does a model of the fruit fly's visual system respond "
             "to Mooney images?"),
    dict(title="Method",
         image=ROOT / "outputs" / "step4_inputs.png", crop=(0, 0, 1.0, 0.197),
         bullets=["Greyscale -> 721 hexagonal photoreceptors (fly eye)",
                  "1 s grey, then each image for 1 s",
                  "SteadyState: one image alone",
                  "MooneyFirst / RGBFirst: two images in a row",
                  "Measured 100 ms (early) and 1 s (settled) after an image appears"],
         say="We fed each image into flyvis, a network built from the fly's real wiring diagram, "
             "as greyscale input to its hexagonal eye. After one second of grey, images are "
             "shown for one second each: alone, Mooney first, or Original first."),
    dict(title="Whole-network response (65 cell types)",
         image=R / "SteadyState" / "027_Cow_Original_t1000ms.png",
         bullets=None,
         say="Each small hexagon map is one cell type, and each hexagon is one neuron. "
             "Bright means a high voltage."),
    dict(title="Finding 1: Mooney and Original look ~90 % alike - in every layer",
         image=R / "Summary" / "2_mooney_vs_original.png",
         bullets=None,
         say="Finding one. In every layer, Mooney and Original responses are about ninety percent "
             "similar, as similar as the inputs. The network does not fill in the Mooney."),
    dict(title="Finding 2: the first image is forgotten after ~0.5 s",
         image=R / "Summary" / "1b_timing_order_effect.png",
         bullets=None,
         say="Finding two. Order matters only briefly. Right after the switch, motion cells respond "
             "to the change itself. After half a second the first image is forgotten, unlike "
             "in humans, where seeing the original helps for a long time."),
    dict(title="Finding 3: the effect is stronger when the Mooney comes first",
         image=R / "Summary" / "3_order_effect.png",
         bullets=None,
         say="Finding three. This short effect is stronger when the Mooney comes first."),
    dict(title="Conclusion",
         image=None,
         bullets=["The fly model encodes brightness and change, not objects",
                  "Mooney vs Original: as similar as the input, no 'filling in'",
                  "Order effect: short transient (< 0.5 s), stronger for MooneyFirst",
                  "All figures: Results/  |  details: README"],
         say="In short: the fly model codes brightness and change, not objects. "
             "Mooney images are processed like any other picture."),
]


def slide_png(s, path):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.94, s["title"], ha="center", va="center", fontsize=30, weight="bold")
    if s["image"] is not None:
        img = Image.open(s["image"]).convert("RGB")
        if "crop" in s:
            x0, y0, x1, y1 = s["crop"]
            w, h = img.size
            img = img.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        top = 0.88 if not s["bullets"] else 0.88
        bottom = 0.03 if not s["bullets"] else 0.40
        ax = fig.add_axes([0.03, bottom, 0.94, top - bottom])
        ax.imshow(img)
        ax.axis("off")
    if s["bullets"]:
        y0 = 0.33 if s["image"] is not None else 0.72
        for i, b in enumerate(s["bullets"]):
            fig.text(0.08, y0 - i * 0.065, "•  " + b, fontsize=26, va="top")
    fig.savefig(path, dpi=100, bbox_inches=matplotlib.transforms.Bbox([[0, 0], [W / 100, H / 100]]))  # flyvis sets bbox "tight" globally
    plt.close(fig)


def run(*args):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", *map(str, args)], check=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []
        for i, s in enumerate(SLIDES):
            png, aiff, mp4 = tmp / f"{i}.png", tmp / f"{i}.aiff", tmp / f"{i}.mp4"
            slide_png(s, png)
            subprocess.run(["say", "-v", VOICE, "-r", str(RATE), "-o", str(aiff), s["say"]],
                           check=True)
            # still image + narration, 0.6 s pause at the end
            run("-loop", "1", "-framerate", 25, "-i", png, "-i", aiff,
                "-af", "apad=pad_dur=0.6", "-shortest", "-vf", f"scale={W}:{H},setsar=1",
                "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", 25,
                "-c:a", "aac", "-b:a", "128k", "-ar", 44100, "-ac", 2, mp4)
            parts.append(mp4)
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        run("-f", "concat", "-safe", 0, "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-r", 25, "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
