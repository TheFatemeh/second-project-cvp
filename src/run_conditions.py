"""Step 5: simulate the fly visual system (flyvis) for all 10 images in 3 conditions.

Protocol (every run):
  1. grey screen (0.5) for T_GREY s  -> network settles to rest (as in the paper)
  2. condition-specific images:
       SteadyState : image alone for T_STEADY s          (run for Original and for Mooney)
       MooneyFirst : Mooney T_IMG s, then Original T_IMG s
       RGBFirst    : Original T_IMG s, then Mooney T_IMG s

Saved per run in outputs/activity/<Condition>/<name>[_<kind>].npz:
  central : (frames, 65)   voltage of the central cell of every cell type, every time step
  snaps   : (n_snaps, 45669) voltage of ALL cells every SNAP_EVERY s (float16, for figures)
  t, snap_t, cell_types, plus the timing constants.
Timings are first guesses; step 6 checks them with the saved traces.
"""

import numpy as np
import torch

import flyvis

from stimuli import ROOT, image_names, render_pair

MODEL = "flow/0000/000"  # best task-performing model of the pretrained ensemble
DT = 0.01  # 10 ms integration step (paper: 5-20 ms)
T_GREY = 1.0  # grey pre-stimulus (s)
T_IMG = 1.0  # each image in the sequence conditions (s)
T_STEADY = 2.0  # single image in SteadyState (s)
SNAP_EVERY = 0.05  # store full-network snapshots every 50 ms

# Measurement times chosen in step 6 (src/timing_analysis.py), relative to an image's onset:
T_EARLY = 0.10  # transient: order effect is largest (~ as big as Mooney-vs-Original)
T_LATE = 1.00  # settled: network 99 % settled after ~0.7 s, order effect gone

ACT_DIR = OUT = ROOT / "outputs" / "activity"


def load_network():
    net = flyvis.NetworkView(MODEL).init_network()
    nodes = net.connectome.nodes
    types = nodes.type[:].astype(str)
    u, v = nodes.u[:], nodes.v[:]
    cell_types = list(net.connectome.unique_cell_types[:].astype(str))
    central_idx = np.array([np.flatnonzero((types == ct) & (u == 0) & (v == 0))[0]
                            for ct in cell_types])
    return net, cell_types, central_idx


def movie(*segments):
    """segments: (hex_frame (721,), seconds) -> tensor (1, frames, 1, 721)."""
    frames = [frame[None].repeat(round(sec / DT), 1) for frame, sec in segments]
    return torch.cat(frames)[None, :, None]


def run(net, grey_state, x):
    with torch.no_grad():
        return net.simulate(x, DT, initial_state=grey_state)[0].cpu().numpy()


def save(path, act, cell_types, central_idx):
    path.parent.mkdir(parents=True, exist_ok=True)
    step = round(SNAP_EVERY / DT)
    snap_idx = np.arange(step - 1, len(act), step)  # end of every 50 ms window
    np.savez_compressed(
        path,
        central=act[:, central_idx].astype(np.float32),
        snaps=act[snap_idx].astype(np.float16),
        t=(np.arange(len(act)) + 1) * DT,
        snap_t=(snap_idx + 1) * DT,
        cell_types=np.array(cell_types),
        dt=DT, t_grey=T_GREY, t_img=T_IMG, t_steady=T_STEADY,
    )


def main():
    net, cell_types, central_idx = load_network()
    with torch.no_grad():
        grey_state = net.steady_state(T_GREY, DT, batch_size=1, value=0.5)

    for name in image_names():
        stem = name[:-4]
        orig, mooney = render_pair(name)
        runs = {
            OUT / "SteadyState" / f"{stem}_Original.npz": movie((orig, T_STEADY)),
            OUT / "SteadyState" / f"{stem}_Mooney.npz": movie((mooney, T_STEADY)),
            OUT / "MooneyFirst" / f"{stem}.npz": movie((mooney, T_IMG), (orig, T_IMG)),
            OUT / "RGBFirst" / f"{stem}.npz": movie((orig, T_IMG), (mooney, T_IMG)),
        }
        for path, x in runs.items():
            save(path, run(net, grey_state, x), cell_types, central_idx)
        print("done", stem, flush=True)


if __name__ == "__main__":
    main()
