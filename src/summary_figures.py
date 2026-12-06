"""Step 7b: summary / comparison figures -> solution/Results/Summary/

1_timing.png             how fast the network settles + how long the 1st image affects the 2nd
2_mooney_vs_original.png per cell type: how similar is the activation pattern for Mooney vs Original?
3_order_effect.png       per cell type: how much does seeing the other image first change the response?
4_example_<image>.png    one image, selected cell types, all conditions side by side

Similarity = Pearson correlation between two activation maps of one cell type (all its neurons),
averaged over the 10 images. 1 = identical pattern, 0 = unrelated.
"""

import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from flyvis.analysis.visualization.plots import hex_scatter

from make_figures import CMAP, snap
from run_conditions import ACT_DIR, T_EARLY, T_IMG, T_LATE, load_network
from stimuli import ROOT, SOLUTION, image_names

OUT = SOLUTION / "Results" / "Summary"
STEMS = [n[:-4] for n in image_names()]
# order of cell types along the visual pathway (retina -> lamina -> medulla -> T4/T5 & Tm)
GROUPS = {"retina": "R", "lamina": ("L", "Lawf", "C", "Am", "CT1"), "medulla": ("Mi",),
          "T4/T5 motion": ("T4", "T5"), "T1-T3, Tm, TmY": ("T1", "T2", "T3", "Tm")}


def ld(run):
    return np.load(ACT_DIR / f"{run}.npz")


def corr_per_type(a, b, type_idx, n):
    out = np.full(n, np.nan)
    for k in range(n):
        x, y = a[type_idx == k], b[type_idx == k]
        if x.std() > 1e-6 and y.std() > 1e-6:
            out[k] = np.corrcoef(x, y)[0, 1]
    return out


def group_of(ct):
    if ct.startswith("R"):
        return 0
    if ct.startswith(("L", "C", "Am")):
        return 1
    if ct.startswith("Mi"):
        return 2
    if ct.startswith(("T4", "T5")):
        return 3
    return 4


def bar(ax, cell_types, values, label, color, offset=0.0, width=0.8):
    x = np.arange(len(cell_types)) + offset
    ax.bar(x, np.nanmean(values, 0), width, yerr=np.nanstd(values, 0), color=color,
           label=label, error_kw=dict(lw=0.5))


def style(ax, cell_types, ylabel, title):
    ax.set_xticks(np.arange(len(cell_types)))
    ax.set_xticklabels(cell_types, rotation=90, fontsize=7)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10, pad=22)
    ax.set_ylim(-0.2, 1.05)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlim(-1, len(cell_types))
    bounds = np.flatnonzero(np.diff([group_of(c) for c in cell_types])) + 0.5
    for b in bounds:
        ax.axvline(b, color="0.6", lw=0.6, ls="--")
    starts = np.r_[-0.5, bounds]
    ends = np.r_[bounds, len(cell_types) - 0.5]
    for s, e, name in zip(starts, ends, GROUPS):
        ax.text((s + e) / 2, 1.07, name, ha="center", fontsize=8, transform=ax.get_xaxis_transform())


def main():
    net, cell_types, _ = load_network()
    nodes = net.connectome.nodes
    types = nodes.type[:].astype(str)
    order = sorted(range(len(cell_types)), key=lambda k: (group_of(cell_types[k]), k))
    type_idx = np.array([cell_types.index(t) for t in types])
    n = len(cell_types)
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. timing figures from step 6
    for src, dst in [("step6_A_settling.png", "1a_timing_settling.png"),
                     ("step6_B_order_effect.png", "1b_timing_order_effect.png")]:
        shutil.copy(ROOT / "outputs" / src, OUT / dst)

    # 2. Mooney vs Original (shown alone), early and settled
    sim = {}
    for t in (T_EARLY, T_LATE):
        sim[t] = np.array([corr_per_type(snap(ld(f"SteadyState/{s}_Original"), t),
                                         snap(ld(f"SteadyState/{s}_Mooney"), t), type_idx, n)
                           for s in STEMS])[:, order]
    ct_sorted = [cell_types[k] for k in order]
    fig, ax = plt.subplots(figsize=(14, 4))
    bar(ax, ct_sorted, sim[T_EARLY], f"{round(T_EARLY * 1000)} ms (early)", "tab:orange", -0.2, 0.4)
    bar(ax, ct_sorted, sim[T_LATE], f"{round(T_LATE * 1000)} ms (settled)", "tab:purple", 0.2, 0.4)
    style(ax, ct_sorted, "similarity Mooney vs Original\n(correlation, mean ± sd of 10 images)",
          "How similar is the fly network's response to the Mooney and to the Original? "
          "(each image shown alone after grey)")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT / "2_mooney_vs_original.png", dpi=130)
    plt.close(fig)

    # 3. order effect: 2nd image in a sequence vs the same image alone, 100 ms after onset
    oe = {}
    for cond, second in [("MooneyFirst", "Original"), ("RGBFirst", "Mooney")]:
        oe[cond] = np.array([corr_per_type(snap(ld(f"{cond}/{s}"), T_IMG + T_EARLY),
                                           snap(ld(f"SteadyState/{s}_{second}"), T_EARLY),
                                           type_idx, n) for s in STEMS])[:, order]
    fig, ax = plt.subplots(figsize=(14, 4))
    bar(ax, ct_sorted, oe["MooneyFirst"], "MooneyFirst: Original after Mooney vs Original alone",
        "tab:blue", -0.2, 0.4)
    bar(ax, ct_sorted, oe["RGBFirst"], "RGBFirst: Mooney after Original vs Mooney alone",
        "tab:green", 0.2, 0.4)
    style(ax, ct_sorted, "similarity to 'image alone'\n(correlation, mean ± sd of 10 images)",
          f"Does seeing the other image first change the response? "
          f"(measured {round(T_EARLY * 1000)} ms after the 2nd image appears; "
          f"at {round(T_LATE * 1000)} ms all bars are ~1, i.e. no lasting effect)")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT / "3_order_effect.png", dpi=130)
    plt.close(fig)

    # 4. example image: selected cell types x conditions
    show = ["R1", "L1", "L2", "Mi1", "Tm3", "Mi9", "Tm1", "T4c", "T5c"]
    for stem in [STEMS[3]]:
        cols = [
            ("Original alone\n1000 ms", f"SteadyState/{stem}_Original", T_LATE),
            ("Mooney alone\n1000 ms", f"SteadyState/{stem}_Mooney", T_LATE),
            ("Original alone\n100 ms", f"SteadyState/{stem}_Original", T_EARLY),
            ("MooneyFirst: Original\n100 ms after switch", f"MooneyFirst/{stem}", T_IMG + T_EARLY),
            ("Mooney alone\n100 ms", f"SteadyState/{stem}_Mooney", T_EARLY),
            ("RGBFirst: Mooney\n100 ms after switch", f"RGBFirst/{stem}", T_IMG + T_EARLY),
        ]
        acts = [snap(ld(run), t) for _, run, t in cols]
        fig, axes = plt.subplots(len(show), len(cols), figsize=(len(cols) * 1.9, len(show) * 1.7))
        for r, ct in enumerate(show):
            m = types == ct
            allv = np.concatenate([a[m] for a in acts])
            lo, hi = np.percentile(allv, [1, 99])
            for c, a in enumerate(acts):
                ax = axes[r, c]
                hex_scatter(nodes.u[:][m], nodes.v[:][m], a[m], fig=fig, ax=ax, cmap=CMAP,
                            vmin=lo, vmax=hi, cbar=False, edgecolor=None, label="")
                if r == 0:
                    ax.set_title(cols[c][0], fontsize=8)
                if c == 0:
                    ax.text(-0.15, 0.5, ct, transform=ax.transAxes, ha="right", va="center",
                            fontsize=10, weight="bold")
        fig.suptitle(f"{stem}: selected cell types in all conditions (same colour scale per row; "
                     "black = low, white = high voltage)", fontsize=10)
        fig.tight_layout(rect=(0.03, 0, 1, 0.97))
        fig.savefig(OUT / f"4_example_{stem}.png", dpi=110)
        plt.close(fig)

    # numbers for the readme / video
    def avg(a):
        return float(np.nanmean(a))
    print("Mooney vs Original similarity (all types)  early %.2f  settled %.2f"
          % (avg(sim[T_EARLY]), avg(sim[T_LATE])))
    for g, name in enumerate(GROUPS):
        m = np.array([group_of(c) == g for c in ct_sorted])
        print(f"  {name:16s} early {avg(sim[T_EARLY][:, m]):.2f}  settled {avg(sim[T_LATE][:, m]):.2f}"
              f" | order effect MF {avg(oe['MooneyFirst'][:, m]):.2f}  RF {avg(oe['RGBFirst'][:, m]):.2f}")
    tm = np.nanmean(sim[T_LATE], 0)
    print("least similar types (settled):", [(ct_sorted[i], round(tm[i], 2)) for i in np.argsort(tm)[:6]])
    for cond in oe:
        m = np.nanmean(oe[cond], 0)
        print(cond, "most order-affected:", [(ct_sorted[i], round(m[i], 2)) for i in np.argsort(m)[:6]])


if __name__ == "__main__":
    main()
