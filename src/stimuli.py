"""Step 4: turn our 1024x1024 PNG images into flyvis input (721 hexagonal photoreceptor columns).

Pipeline (same as the paper's "fly-eye rendering"):
  RGB  ->  greyscale in [0, 1]  ->  resize so the whole image fits the eye  ->  BoxEye
BoxEye averages a 13x13 px patch around each of the 721 receptor centres.
"""

from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

from flyvis.datasets.rendering.eye import BoxEye

ROOT = Path(__file__).resolve().parents[1]
SOLUTION = ROOT / "solution"
ORIGINAL_DIR = SOLUTION / "Original"
MOONEY_DIR = SOLUTION / "Mooney"

EYE = BoxEye(extent=15, kernel_size=13)  # paper settings: 31 columns across, 721 total


def image_names() -> list[str]:
    """The 10 shared filenames (same names in Original/ and Mooney/)."""
    return sorted(p.name for p in ORIGINAL_DIR.glob("*.png"))


def load_grey(path: Path) -> np.ndarray:
    """PNG -> greyscale float array in [0, 1] (luminance, colour is discarded)."""
    return np.asarray(Image.open(path).convert("L"), dtype=np.float32) / 255.0


def to_eye_frame(grey: np.ndarray) -> torch.Tensor:
    """Resize the image so the whole picture lands on the eye.

    BoxEye only samples the central min_frame_size pixels of a bigger image, so a raw
    1024 px image would be cropped to its centre. We shrink it (area averaging) to
    exactly that size instead.
    """
    h, w = EYE.min_frame_size.tolist()
    x = torch.tensor(grey, dtype=torch.float32)[None, None]
    return F.interpolate(x, size=(h, w), mode="area")[0, 0]


def render(path: Path) -> torch.Tensor:
    """PNG -> photoreceptor input of shape (721,) in [0, 1]."""
    frame = to_eye_frame(load_grey(path))
    return EYE(frame[None, None], ftype="mean", hex_sample=True).reshape(-1).clamp(0, 1)


def render_pair(name: str) -> tuple[torch.Tensor, torch.Tensor]:
    """(Original, Mooney) hex inputs for one image name."""
    return render(ORIGINAL_DIR / name), render(MOONEY_DIR / name)
