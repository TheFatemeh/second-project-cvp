"""Step 7a: whole-network activation figures (same style as the paper's Fig. 1g / Main Results).

For every image, condition and measurement time we draw one figure:
  left  : the image the fly currently sees (greyscale) and its 721-column fly-eye rendering
  right : 65 small hexagon maps, one per cell type; each hexagon = one neuron,
          brightness = its voltage (black = low, white = high).
The colour scale of each cell type is FIXED across all 120 figures, so figures can be
compared directly (brighter = really more depolarised, not just re-scaled).

Output: solution/Results/<Condition>/<image>_..._t<ms>ms.png
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from flyvis.analysis.visualization.network_fig import WholeNetworkFigure
from flyvis.analysis.visualization.plots import hex_scatter, quick_hex_scatter

from run_conditions import ACT_DIR, T_EARLY, T_IMG, T_LATE, load_network
from stimuli import MOONEY_DIR, ORIGINAL_DIR, SOLUTION, image_names, load_grey, render

RESULTS = SOLUTION / "Results"
CMAP = plt.get_cmap("binary_r")
DPI = 110


def snap(d, t):
    i = int(np.argmin(np.abs(d["snap_t"] - t)))
    assert abs(d["snap_t"][i] - t) < 1e-6, (t, d["snap_t"][i])
    return d["snaps"][i].astype(np.float32)


def plan():
    """List of (condition, stem, kind, order, run-file, time-in-run, time-after-onset)."""
    jobs = []
    for name in image_names():
        s = name[:-4]
        for kind in ["Original", "Mooney"]:
            for t in (T_EARLY, T_LATE):
                jobs.append(("SteadyState", s, kind, "", f"SteadyState/{s}_{kind}", t, t))
        for cond, first, second in [("MooneyFirst", "Mooney", "Original"),
                                    ("RGBFirst", "Original", "Mooney")]:
            for order, kind, onset in [(1, first, 0.0), (2, second, T_IMG)]:
                for t in (T_EARLY, T_LATE):
                    jobs.append((cond, s, kind, order, f"{cond}/{s}", onset + t, t))
    return jobs


def colour_limits(jobs, types, n_types):
    """Per cell type: 1st and 99th percentile over every value shown in any figure."""
    vals = [[] for _ in range(n_types)]
    for *_, run, t_run, _ in jobs:
        a = snap(np.load(ACT_DIR / f"{run}.npz"), t_run)
        for k in range(n_types):
            vals[k].append(a[types == k])
    lims = []
    for v in vals:
        v = np.concatenate(v)
        lo, hi = np.percentile(v, [1, 99])
        lims.append((lo, hi if hi > lo else lo + 1e-3))
    return lims


def draw(net, nodes, cell_types, type_idx, lims, job):
    cond, stem, kind, order, run, t_run, t_on = job
    act = snap(np.load(ACT_DIR / f"{run}.npz"), t_run)
    folder = ORIGINAL_DIR if kind == "Original" else MOONEY_DIR

    wnf = WholeNetworkFigure(net.connectome, video=True, rendering=True)
    wnf.init_figure(figsize=[15, 6], fontsize=7)
    fig, ax = wnf.fig, wnf.ax_dict

    ax["video"].imshow(load_grey(folder / f"{stem}.png"), cmap="gray", vmin=0, vmax=1)
    ax["video"].set_title("what the fly sees", fontsize=7)
    ax["video"].axis("off")
    quick_hex_scatter(render(folder / f"{stem}.png").cpu(), fig=fig, ax=ax["rendering"],
                      vmin=0, vmax=1, cbar=False, edgecolor=None)
    ax["rendering"].set_title("fly-eye input", fontsize=7)

    for k, ct in enumerate(cell_types):
        m = type_idx == k
        lo, hi = lims[k]
        hex_scatter(nodes["u"][m], nodes["v"][m], act[m], fig=fig, ax=ax[ct], cmap=CMAP,
                    vmin=lo, vmax=hi, cbar=False, edgecolor=None, label="")

    if cond == "SteadyState":
        what = f"{kind} shown alone (after 1 s grey)"
        fname = f"{stem}_{kind}_t{round(t_on * 1000)}ms.png"
    else:
        what = (f"{kind} = {'1st' if order == 1 else '2nd'} image "
                f"({cond}: {'Mooney then Original' if cond == 'MooneyFirst' else 'Original then Mooney'})")
        fname = f"{stem}_{order}-{kind}_t{round(t_on * 1000)}ms.png"
    when = ("early: transient response" if t_on == T_EARLY else "late: settled response")
    fig.suptitle(f"{cond}  |  {stem}  |  {what}  |  measured {round(t_on * 1000)} ms after "
                 f"this image appeared ({when})", fontsize=10, y=1.06)
    fig.text(0.5, -0.07, "Each small hexagon map = one of 65 cell types of the fly visual system "
             "model (flyvis, best pretrained model); each hexagon = one neuron at that position "
             "of the eye.\nBrightness = membrane voltage (black = low, white = high). The colour "
             "scale of each cell type is fixed across all figures, so figures are directly comparable.",
             ha="center", va="top", fontsize=7)

    out = RESULTS / cond / fname
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return out


def main(part=0, of=1):
    net, cell_types, _ = load_network()
    n = net.connectome.nodes
    types = n.type[:].astype(str)
    type_idx = np.array([cell_types.index(t) for t in types])
    nodes = {"u": n.u[:], "v": n.v[:]}
    jobs = plan()
    lims = colour_limits(jobs, type_idx, len(cell_types))
    for job in jobs[part::of]:  # run several processes in parallel: make_figures.py k n
        print("saved", draw(net, nodes, cell_types, type_idx, lims, job).relative_to(SOLUTION),
              flush=True)


if __name__ == "__main__":
    main(*map(int, sys.argv[1:3]))
