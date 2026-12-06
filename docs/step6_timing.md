# Step 6 – Timing decisions (for us; goes into the readme/video later)

Script: `src/timing_analysis.py` → figures in `outputs/step6_*.png`. All numbers = mean over our 10 images.

**Origin of the method:** grey pre-period, 10 ms step and 1 s stimulus length follow the paper.
The settling measure (distance to final state, normalised, 95/99 % thresholds), the order-effect
measure and the 100 ms / 1 s measurement points are **our own analysis**, not from the paper.

## What we measured
- **A. Settling** (`step6_A_settling.png`): after an image appears, the network jumps, then settles.
  **95 % settled after 450 ms, 99 % after 710 ms.** Nothing changes after ~1 s.
- **B. Order effect** (`step6_B_order_effect.png`): response to the 2nd image compared with the same image shown alone,
  at the same time after it appears. Scale: 1.0 = as different as "Mooney vs Original".

  | time after 2nd image appears | 10 ms | 50 ms | 100 ms | 200 ms | 300 ms | 500 ms | 1 s |
  |---|---|---|---|---|---|---|---|
  | MooneyFirst | 1.89 | 1.44 | 1.20 | 0.51 | 0.24 | 0.06 | 0.00 |
  | RGBFirst    | 1.51 | 1.17 | 0.92 | 0.39 | 0.20 | 0.05 | 0.00 |

  Whole network (45 669 cells) gives the same curve as the 65 central cells.
- **C. Example traces** (`step6_C_traces.png`): photoreceptors (R1) just follow the image; L1/L2 switch smoothly;
  Mi1, Tm3, Mi9, Tm1 and the motion detectors **T4/T5 give a short "kick" ~50–100 ms after the switch**
  (the image change looks like a moving edge to them), then fade back.

## Decisions
| | value | why |
|---|---|---|
| grey before stimulus | **1 s** | network at rest; same as the paper's flash experiments |
| time step | **10 ms** | paper uses 5–20 ms |
| each image shown | **1 s** | > 710 ms needed to settle → first image fully settled before the switch |
| measure "settled" | **1.0 s after onset** | network 99 % settled → the image's own steady response |
| measure "early" (sequences) | **100 ms after the switch** | order effect is largest here (~1×), transient cells (T4/T5, Mi1, Tm3) peak |

## What this already tells us (finding #1)
- The fly network **has a memory of only ~0.3–0.5 s**. After that, "Original after Mooney" = "Original alone".
- So, unlike humans (seeing the Original first makes the Mooney recognisable for a long time),
  the fly model shows **no lasting order effect**, only a short transient.
- MooneyFirst has a slightly bigger order effect than RGBFirst (1.20 vs 0.92 at 100 ms).
