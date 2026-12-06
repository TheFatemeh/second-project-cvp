"""Step 4 sanity check: show what the fly eye actually 'sees' for each image.

Saves outputs/step4_inputs.png: for each of the 10 images,
Original | Original on the fly eye | Mooney | Mooney on the fly eye.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from flyvis.analysis.visualization.plots import quick_hex_scatter

from stimuli import MOONEY_DIR, ORIGINAL_DIR, ROOT, image_names, load_grey, render

OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

names = image_names()
fig, axes = plt.subplots(len(names), 4, figsize=(8, 2 * len(names)))
for row, name in zip(axes, names):
    for col, (folder, kind) in enumerate([(ORIGINAL_DIR, "Original"), (MOONEY_DIR, "Mooney")]):
        ax_img, ax_hex = row[2 * col], row[2 * col + 1]
        ax_img.imshow(load_grey(folder / name), cmap="gray", vmin=0, vmax=1)
        ax_img.set_title(f"{name[:-4]}\n{kind} (greyscale)", fontsize=7)
        ax_img.axis("off")
        quick_hex_scatter(render(folder / name).cpu(), fig=fig, ax=ax_hex,
                          vmin=0, vmax=1, cbar=False)
        ax_hex.set_title(f"{kind} on fly eye\n(721 columns)", fontsize=7)
fig.tight_layout()
fig.savefig(OUT / "step4_inputs.png", dpi=120)
print("saved", OUT / "step4_inputs.png")
