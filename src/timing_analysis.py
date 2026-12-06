"""Step 6: pick presentation length and measurement time from the step-5 recordings.

Three questions, each answered with one figure in outputs/:
  A. How long until the network settles after an image appears?   (step6_A_settling.png)
  B. How long does the FIRST image still affect the response to the SECOND?
                                                                    (step6_B_order_effect.png)
  C. What do single cell types look like over time? (example traces) (step6_C_traces.png)
All numbers are averaged over the 10 images. Uses the central cell of each of the 65
cell types (10 ms resolution) and full-network snapshots (50 ms) for a cross-check.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from stimuli import ROOT, image_names

ACT = ROOT / "outputs" / "activity"
OUT = ROOT / "outputs"
STEMS = [n[:-4] for n in image_names()]


def load(cond, stem):
    return np.load(ACT / cond / f"{stem}.npz")


# ---------------- A. settling time (SteadyState, image shown alone) ----------------
def settling():
    curves = []  # distance of current state to the final (2 s) state, per image & kind
    for stem in STEMS:
        for kind in ["Original", "Mooney"]:
            d = load("SteadyState", f"{stem}_{kind}")
            c = d["central"]
            dist = np.linalg.norm(c - c[-1], axis=1)
            curves.append(dist / dist[0])
    t = d["t"]
    curves = np.array(curves)
    mean = curves.mean(0)
    t95 = t[np.argmax(mean < 0.05)]  # 95 % of the way to the final state
    t99 = t[np.argmax(mean < 0.01)]
    return t, curves, mean, t95, t99


# ---------------- B. order effect (second image vs same image alone) ----------------
def order_effect():
    """Distance between 'image X after image Y' and 'image X alone', at equal time after X onset.

    Normalised by how different the two images' settled responses are, so 1.0 means
    'as different as Mooney vs Original'; 0 means the first image is forgotten.
    """
    res = {}
    for cond, second in [("MooneyFirst", "Original"), ("RGBFirst", "Mooney")]:
        curves, curves_full = [], []
        for stem in STEMS:
            seq = load(cond, stem)
            alone = load("SteadyState", f"{stem}_{second}")
            other = load("SteadyState", f"{stem}_{'Mooney' if second == 'Original' else 'Original'}")
            n = round(float(seq["t_img"]) / float(seq["dt"]))  # frames per image
            a = seq["central"][n:]  # second image, from its onset
            b = alone["central"][: len(a)]
            scale = np.linalg.norm(alone["central"][-1] - other["central"][-1])
            curves.append(np.linalg.norm(a - b, axis=1) / scale)
            # cross-check with ALL 45 669 cells (50 ms snapshots)
            k = len(seq["snaps"]) // 2
            A = seq["snaps"][k:].astype(np.float32)
            B = alone["snaps"][: len(A)].astype(np.float32)
            S = np.linalg.norm(alone["snaps"][-1].astype(np.float32) - other["snaps"][-1].astype(np.float32))
            curves_full.append(np.linalg.norm(A - B, axis=1) / S)
        t = seq["t"][: len(a)]
        ts = seq["snap_t"][: len(A)]
        res[cond] = (t, np.array(curves), ts, np.array(curves_full))
    return res


def main():
    # A
    t, curves, mean, t95, t99 = settling()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(t, curves.T, color="0.8", lw=0.6)
    ax.plot(t, mean, color="k", lw=2, label="mean of 20 images")
    for tt, lab, col in [(t95, "95 % settled", "tab:orange"), (t99, "99 % settled", "tab:red")]:
        ax.axvline(tt, color=col, ls="--", label=f"{lab}: {tt * 1000:.0f} ms")
    ax.set(xlabel="time after image onset (s)", ylabel="distance to final state\n(1 = at onset)",
           title="A. How fast does the fly network settle on a static image?")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "step6_A_settling.png", dpi=130)

    # B
    res = order_effect()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    summary = {}
    for cond, col in [("MooneyFirst", "tab:blue"), ("RGBFirst", "tab:green")]:
        t, c, ts, cf = res[cond]
        m = c.mean(0)
        ax.fill_between(t, c.min(0), c.max(0), color=col, alpha=0.15)
        ax.plot(t, m, color=col, lw=2, label=f"{cond} (65 central cells)")
        ax.plot(ts, cf.mean(0), "o", color=col, ms=3, label=f"{cond} (all 45 669 cells)")
        summary[cond] = {ms: float(np.interp(ms / 1000, t, m)) for ms in [10, 50, 100, 200, 300, 500, 1000]}
    ax.axhline(0.1, color="0.5", ls=":", lw=1)
    ax.set(xlabel="time after the SECOND image appears (s)",
           ylabel="difference to 'second image alone'\n(1 = Mooney-vs-Original difference)",
           title="B. How long does the first image influence the second?")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "step6_B_order_effect.png", dpi=130)

    # C: example traces for one image
    stem = STEMS[3]
    types = ["R1", "L1", "L2", "Mi1", "Tm3", "Mi9", "Tm1", "T4c", "T5c"]
    fig, axes = plt.subplots(3, 3, figsize=(10, 7), sharex=True)
    for ax, ct in zip(axes.flat, types):
        for cond, ls, col in [("SteadyState/" + stem + "_Original", "-", "0.6"),
                              ("SteadyState/" + stem + "_Mooney", ":", "0.6"),
                              ("MooneyFirst/" + stem, "-", "tab:blue"),
                              ("RGBFirst/" + stem, "-", "tab:green")]:
            d = np.load(ACT / f"{cond}.npz")
            i = list(d["cell_types"]).index(ct)
            ax.plot(d["t"], d["central"][:, i], ls=ls, color=col, lw=1.2,
                    label=cond.split("/")[0] + (" (Mooney)" if "Mooney" in cond and "Steady" in cond else
                                                 " (Original)" if "Steady" in cond else ""))
        ax.axvline(1.0, color="k", lw=0.5)
        ax.set_title(ct, fontsize=9)
    axes[0, 0].legend(fontsize=6)
    for ax in axes[-1]:
        ax.set_xlabel("time after grey (s)")
    for ax in axes[:, 0]:
        ax.set_ylabel("voltage (a.u.)")
    fig.suptitle(f"C. Central-cell voltage over time ({stem}); vertical line = image switch")
    fig.tight_layout()
    fig.savefig(OUT / "step6_C_traces.png", dpi=130)

    print(f"settling: 95% at {t95 * 1000:.0f} ms, 99% at {t99 * 1000:.0f} ms")
    for cond, s in summary.items():
        print(cond, " ".join(f"{k}ms:{v:.2f}" for k, v in s.items()))


if __name__ == "__main__":
    main()
