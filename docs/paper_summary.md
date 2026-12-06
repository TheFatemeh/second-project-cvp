# Paper 2 in 5 minutes — "Connectome-constrained networks predict neural activity across the fly visual system"

Lappalainen et al., *Nature* 2024. Code: **flyvis** (github.com/TuragaLab/flyvis).

## The big question
Scientists can now map **every connection** between neurons (the *connectome*), but not how each neuron behaves over time.
**Can the wiring diagram alone (plus knowing what the circuit is for) predict how real neurons respond?** → Mostly yes.

## What they built
- A computer model of the **fruit fly's eye + first visual brain areas** (optic lobe), right eye only.
- **64 cell types**, **~45,000 neurons**, **721 columns** (one column ≈ one facet / "pixel" of the fly eye).
- Laid out on a **hexagonal grid** (the fly eye is hexagonal, not square). This is why all plots are hexagons.
- Every model neuron = a real neuron type. Connections are **copied from the real connectome** (who connects to whom, how many synapses, excitatory or inhibitory).
- Neurons are simple: voltage leaks back to rest, no spikes. It's a **continuous-time recurrent neural network** → activity **changes over time** and depends on what came before (it has "memory").
- Only **734 free numbers** to learn (per cell type: time constant + resting voltage; per connection type: synapse strength). Everything else is fixed by biology.

## How they trained it
- Task: **optic flow** = "which way is the image moving at each point?" (motion detection), using movie clips (Sintel).
- Trained like a deep network (PyTorch, backprop), but **never shown real neuron recordings**.
- Trained **50 models** (an *ensemble*); flyvis ships these pretrained. The best one is usually used.

## What they found
- Model predictions match real fly experiments from **26 studies**.
- It correctly finds **ON cells** (respond to light getting brighter) and **OFF cells** (respond to it getting darker).
- It correctly finds the motion detectors: **T4 = bright-edge motion**, **T5 = dark-edge motion**, each in 4 directions (a, b, c, d).
- Both the **connectome** and the **task** are needed; random parameters or rough wiring give bad predictions.

## Cell-type cheat sheet (the labels on the hexagon plots)
| Label | What it is |
|---|---|
| **R1–R8** | Photoreceptors = the input. Basically a copy of the image. |
| **L1–L5** | Lamina cells, first processing step (mostly OFF-like, L5 ON). |
| **Mi, Tm, TmY, C, CT1, Lawf, Am** | Medulla cells: intermediate processing, edges and contrast. |
| **T4a–d / T5a–d** | Motion detectors (ON / OFF, 4 directions). |

## What matters for OUR project
1. **The fly is a motion detector, not an object recogniser.** It has no "this is a horse" neuron. So we can only compare *activation patterns*, not "did it recognise the animal".
2. **Input is grayscale, 0–1, on 721 hexagons.** Each hexagon = average brightness of a small patch of the image (paper: 13×13 px patches, 31 columns across). Our 1024×1024 images get shrunk to a very coarse picture, and **colour is lost**: "RGB" in our project means the grayscale Original.
3. **Time matters.** Static image → photoreceptors respond, then many cells **adapt** (response fades) because the circuit cares about *change*. So *when* we measure changes the result.
4. **Start from rest.** The paper always shows **grey (0.5) for 0.5–2 s first** so the network settles, then the stimulus. We do the same.
5. **Time step:** the paper uses 5–20 ms steps (we use 10 ms).
6. **Order effects:** because the network is recurrent, showing Mooney → Original can give a different response to the Original than showing it alone. That's what MooneyFirst / RGBFirst test.
7. **Plots:** the "Main Results" figures show one small hexagon map per cell type; bright = depolarised (more active), dark = hyperpolarised. We make the same kind of figure for our 20 images.
