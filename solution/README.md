# CompVP Project Part 2 – Mooney images in a model of the fly visual system

## Team members
- TODO: add all team member names

## Contents of this submission
| Path | Content |
|---|---|
| `Original/` | our 10 selected original images (low-poly 3D animal renders from Part 1, 1024×1024 px) |
| `Mooney/` | the 10 matching Mooney images (same file names) |
| `Results/SteadyState/` | whole-network responses, each image shown alone (20 images × 2 time points) |
| `Results/MooneyFirst/` | Mooney shown first, then the Original (10 pairs × 2 images × 2 time points) |
| `Results/RGBFirst/` | Original shown first, then the Mooney (10 pairs × 2 images × 2 time points) |
| `Results/Summary/` | comparison plots across all images (timing, Mooney vs Original, order effect, example) |
| `CompVP_Part2_summary.mp4` | ~1 min video summarising the findings (H.264/AAC, plays in VLC) |

## Method
**Model.** flyvis (Lappalainen et al., *Nature* 2024): a recurrent network built from the fruit fly's
connectome (64 cell types + CT1 compartments = 65 maps, 45 669 neurons, 721 hexagonal columns),
trained on motion detection. We use the best-performing pretrained model (`flow/0000/000`).

**Images → fly input.** Each image is converted to greyscale (0–1), shrunk to 391×391 px so the whole
animal falls on the eye, and sampled by flyvis' `BoxEye` (13×13 px mean per photoreceptor, 721
columns), as in the paper. "RGB" therefore means the greyscale Original: the model has no colour.

**Timing.** 10 ms integration step. Every run starts with 1 s of grey (0.5) so the network is at rest
(as in the paper). Then:
- **SteadyState:** one image alone for 2 s (we use the first 1 s).
- **MooneyFirst:** Mooney for 1 s, then Original for 1 s.
- **RGBFirst:** Original for 1 s, then Mooney for 1 s.

**Measurement times** (chosen by us from the data, see `Results/Summary/1a`, `1b`):
the network is 95 % settled 450 ms and 99 % settled 710 ms after an image appears, so 1 s per image is
enough. Every image is measured twice:
- **100 ms after it appears** (early, transient response; here the influence of the previous image is largest),
- **1000 ms after it appears** (late, settled response).

The grey period, time step and 1 s stimulus length follow the paper; the settling and order-effect
measures and the two measurement times are our own analysis.

## How to read the figures
File names: `<image>_<kind>_t<ms>ms.png` (SteadyState) and `<image>_<1|2>-<kind>_t<ms>ms.png`
(sequences; 1 = first, 2 = second image; `t` = time after *that* image appeared).

Each figure shows, left to right: the image, its fly-eye rendering, and 65 small hexagon maps
(one per cell type, grouped as retina → lamina/medulla → T-shaped & transmedullary cells, as in the
paper's figures). Each hexagon is one neuron; brightness = voltage (black low, white high). The colour
scale of each cell type is **fixed across all 120 figures**, so they can be compared directly.

Summary plots: similarity = Pearson correlation between two activation maps of the same cell type,
averaged over the 10 images (1 = identical pattern).

## Findings
1. **Mooney and Original responses are ~90 % similar in every layer** (mean correlation 0.90, retina
   0.91, motion cells T4/T5 0.91). This is about the same as the similarity of the inputs themselves,
   image by image (e.g. Fox 018: input 0.76 → network 0.79; Fox 090: 0.96 → 0.97). The fly network does
   not "fill in" the missing parts of a Mooney; it passes on its brightness pattern.
2. **The first image is forgotten after ~0.5 s.** Right after the switch, the response to the second
   image differs strongly from seeing it alone (difference ≈ 1.2× (MooneyFirst) / 0.9× (RGBFirst) the
   Mooney-vs-Original difference at 100 ms), but this drops to 0.06 / 0.05 at 500 ms and 0 at 1 s.
   Transient and motion cells (Mi1, Tm3, Mi9, Tm1, T4, T5) respond to the **change** between the two
   images, not to the image itself. Unlike in humans, where seeing the Original makes a Mooney
   recognisable for a long time, the fly model shows no lasting order effect.
3. **The order effect is stronger for MooneyFirst** (100 ms after the switch, mean similarity to
   "image alone": medulla 0.56 vs 0.93, T4/T5 0.58 vs 0.92). Photoreceptors are unaffected (1.00) in
   both orders. Most affected cell types: TmY18, C2, Tm3, Mi1 (MooneyFirst); TmY4, Tm20, Mi14 (RGBFirst).

**Conclusion:** the fly visual system model encodes brightness and its changes, not objects. Mooney
images are processed like any other picture; there is no sign of perceptual completion or long-term
priming.

## Limitations
- One model (the best of the 50-model ensemble); other models may differ in detail.
- Correlations over a whole map are partly driven by the animal-vs-black-background silhouette.
- Colour is discarded by design; the model's input is greyscale luminance only.

## Code
Python 3.11, `flyvis==1.2.0`. Scripts: https://github.com/TheFatemeh/second-project-cvp (`src/`):
`stimuli.py` (rendering), `run_conditions.py` (simulation), `timing_analysis.py` (timing choice),
`make_figures.py` / `summary_figures.py` (figures), `make_video.py` (video).
