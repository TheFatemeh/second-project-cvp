# How to read the Results folders (quick notes)

## The model in short
- **flyvis** (Lappalainen et al., *Nature* 2024) is a model of the fly's early visual system, from the eye to the motion detectors. It has no part that recognises objects.
- The wiring is copied from the real fly connectome: who connects to whom, how many synapses, and whether each connection excites or inhibits.
- It has **721 hexagonal columns**, one per facet of the eye. Each column holds the same small circuit.
- In total it has **45,669 neurons** of **65 cell types**.
- The layers, in the left-to-right order of our figures:
  1. retina (R1–R8): the image comes in here
  2. lamina (L, C, Am, Lawf, CT1): splits the signal into ON (brighter) and OFF (darker)
  3. medulla (Mi, Tm, TmY, T1–T3): local processing
  4. T4/T5: motion detectors
- Training: the authors trained it to estimate motion in natural videos; it was not trained on recordings from real neurons. We use the best of the 50 trained models (`flow/0000/000`).

## The recurrent (RNN) part
- Each neuron is just one number, its **voltage**. At every step the voltage is updated:
  `new V = V + dt/τ · (−V + V_rest + Σ w·ReLU(V_other) + input)`
  - It is pulled back towards its resting value (the **leak**).
  - It adds input from connected neurons. A neuron only passes a signal on when its voltage is above 0 (the ReLU).
  - Only the photoreceptors receive the image.
- This is like a normal RNN with a hidden state, but the weight matrix comes from the connectome.
  Only a few hundred parameters are learned: a time constant τ, a resting voltage and a weight scale for each type of connection.
- **Why it matters for us:**
  - The voltages are the network's memory, so the previous image still affects the first moments of the next one. That is the order effect.
  - The leak erases this memory. After about 0.5 s the previous image is forgotten.

## Time steps
- **dt = 10 ms**, so 1 s of an image is **100 input frames**, all identical (the image is static).
- MooneyFirst = 100 Mooney frames + 100 Original frames = 200 steps.
- The 1 s of grey is run **before** these frames to bring the network to rest. Each run starts from that resting state.
- We save the whole network every **50 ms** (every 5th frame). The figures are made from these snapshots.

## One run = one sequence
Every run starts with **1 s of grey** (network at rest). Then:
- **SteadyState:** one image alone for 2 s.
- **MooneyFirst:** Mooney for 1 s, then Original for 1 s (no gap).
- **RGBFirst:** Original for 1 s, then Mooney for 1 s.

Each figure is a **snapshot** of a run: the voltage of all neurons at one moment.

## File names
`005_Donkey_2-Original_t100ms.png`
- `005_Donkey`: the image
- `2-Original`: the 2nd image in the sequence, which is the Original (`1-` means the 1st image)
- `t100ms`: 100 ms after **this** image appeared

SteadyState has no `1-`/`2-` (e.g. `005_Donkey_Original_t100ms.png`).

## The two time points
- **100 ms (early):** transient response. The network is still reacting to the change, so the previous image matters most here.
- **1000 ms (late):** settled response. The previous image has no effect any more.

## Example: MooneyFirst, Donkey
| File | On screen | Time in run |
|---|---|---|
| `1-Mooney_t100ms` | Mooney | 0.1 s |
| `1-Mooney_t1000ms` | Mooney | 1.0 s |
| `2-Original_t100ms` | Original (Mooney just before) | 1.1 s |
| `2-Original_t1000ms` | Original | 2.0 s |

## What the model actually gets as input
- One static **greyscale** frame repeated every 10 ms. There is no colour; "RGB" just means the Original.
- The image is shrunk to 391×391 px and sampled by the fly eye into **721 hexagonal photoreceptors**.
  Each photoreceptor gets the mean brightness of a 13×13 px patch.
- **Mooney:** almost all values are 0 or 1, with grey only at edges.
- **Original:** smooth shading between 0 and 1.
- In every figure the two left panels show this input: "what the fly sees" and "fly-eye input".

## Reading a figure
- Each small hexagon map is one **cell type** (65 in total). Each hexagon is **one neuron**.
- Brightness is voltage: black is low, white is high.
- Each cell type uses the same colour scale in every figure, so you can compare figures directly.

## Comparisons that matter
- **Mooney vs Original:** `SteadyState/X_Mooney_t1000ms` vs `SteadyState/X_Original_t1000ms`.
- **Order effect (visible):** `MooneyFirst/X_2-Original_t100ms` vs `SteadyState/X_Original_t100ms`.
- **Order effect gone:** `MooneyFirst/X_2-Original_t1000ms` vs `SteadyState/X_Original_t1000ms`. These look practically the same.
