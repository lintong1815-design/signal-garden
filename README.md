# Signal Garden

The project uses a real-time simulated sensor signal, not microphone audio. The animation is generated in the program while it runs.

## Introduction

Signal Garden is a small generative system in which a two-dimensional cellular automaton responds to a continuously generated sensor-like signal. A smooth, normalized signal is sampled while the animation runs. The signal processor averages recent samples and maps the resulting level to the probability of creating new cells. The local automaton rules then turn that global control value into evolving patterns.

The project asks how a changing input can shape the balance between stability and growth. At low signal levels, few eligible cells are born; at high levels, births become more likely. The system is intended as a visual metaphor for an environment that becomes more generative when its sensed activity increases.

## Background

The automaton is inspired by Conway's Game of Life, a well-known cellular automaton in which each cell's next state depends on the count of its immediate neighbours. Repeated local updates can produce larger patterns that are not prescribed cell by cell. This project keeps the familiar survival rule but modulates the birth rule with an external signal, making the system interactive rather than fully autonomous.

The procedural input is a lightweight simulated signal built from slowly changing sine waves plus small seeded random variation. It is not a Perlin-noise implementation; the simpler generator keeps the signal-to-behaviour mapping easy to inspect. The broader idea of generating coherent procedural variation is related to Ken Perlin's work on noise for computer graphics.

### References

- Gardner, M. (1970). “Mathematical Games: The fantastic combinations of John Conway's new solitaire game 'life'.” *Scientific American*, 223(4), 120–123. [Article record and text](https://www.ibiblio.org/lifepatterns/october1970.html).
- Perlin, K. (1985). “An Image Synthesizer.” *Computer Graphics (SIGGRAPH '85)*, 19(3). [Paper](https://s.dou.ua/storage-files/Perlin_noise_original_article.pdf).
- Wolfram, S. (1984). “Cellular automata as models of complexity.” *Nature*, 311, 419–424. [Paper](https://www.nature.com/articles/311419a0).

## Implementation

### System architecture

```text
SimulatedSignal.read()
        ↓ normalized sample
SignalProcessor.process()
        ↓ recent signal level + birth probability
SignalCellularAutomaton.step()
        ↓ updated age grid
Matplotlib animation
```

The implementation is organized as three classes in `src/main.py`:

- `SimulatedSignal` generates a new real-time sample on every animation frame.
- `SignalProcessor` smooths recent samples and maps the level to a birth probability from 5% to 95%.
- `SignalCellularAutomaton` stores the grid and advances it by one generation.

The `run()` function connects the modules and displays the changing grid.

### Signal processing

The generated sample is normalized to the range 0–1. A moving average over the latest 12 samples reduces sudden jumps. This level is then mapped linearly to the birth probability:

```python
recent_level = sum(self.samples) / len(self.samples)
birth_probability = 0.05 + 0.90 * recent_level
```

The interface displays both values so the mapping is visible during the demo. A real microphone could replace `SimulatedSignal` in a future version while keeping the processor and automaton modules.

### Cellular automaton

The world is a 70 × 70 grid. Each cell is either alive or dead; an age grid stores how many generations a living cell has survived for visualisation. Edges wrap around, so the grid behaves like a torus. Each generation follows these rules:

1. A living cell survives when it has two or three living neighbours.
2. A dead cell with exactly three living neighbours is eligible for birth.
3. The signal-controlled probability determines whether each eligible birth occurs.
4. A small signal-dependent seeding rate can introduce occasional cells in otherwise sparse areas, keeping the visual system active as the signal changes.

This preserves local neighbour interactions while letting the live signal control the system's overall tendency to grow. The automaton uses a seeded random generator for its stochastic updates.

### Interface design

The input is not mapped directly to individual cell coordinates. Instead, the smoothed signal controls the likelihood of locally eligible births and a low rate of exploratory seeding in sparse areas. This keeps the relationship legible and creates a balance between structure (neighbour rules) and variation (signal modulation and stochastic births).

## Results

The program opens an animated grid. The title reports the current signal level and birth chance; the colour map shows cell age. Close the plot window to stop the program.

A screen recording of the running application is included alongside the animated preview. The input signal is simulated in real time; it is not microphone audio.

**Live application recording:** [demo.mov](demo.mov)

![Signal Garden animated preview](demo.gif)

**Animated preview file:** [`demo.gif`](demo.gif)

**Observed behaviour:** In the rendered demonstration, a higher smoothed signal value raises the probability of birth for cells with exactly three neighbours. The familiar local survival rules still constrain where growth can occur. In longer runs, stochastic births and changing signal levels can also make the population thin out, so the signal does not directly dictate a fixed shape.

## Reflection

The interface makes the signal-to-behaviour relationship legible by showing the current signal level and birth probability beside the evolving grid. The neighbour rules preserve local structure, while the signal and probabilistic birth introduce variation. This creates an interaction between predictable rules and less predictable global outcomes. A limitation is that one global signal value affects the whole grid uniformly; it does not create spatially local influence. The simulated input also demonstrates the mapping without testing how it feels with a real microphone. A next iteration could replace the signal generator with live audio amplitude, compare different mappings, and study how smoothing affects responsiveness.

### Limitations and future work

- The signal is simulated rather than captured from a physical microphone.
- A single global birth probability does not represent spatially localized input.
- The 5–95% mapping and 12-sample smoothing window are design choices that could be tuned through observation.
- Future work could use live microphone amplitude, compare different mappings, or let signal features affect multiple automaton parameters.

The reflection above describes the current implementation and rendered demonstration. Add any personal observations from your own live run before final submission.

## Run the project

Use Python 3.10 or later. From the project root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python src/main.py
```

Press `Ctrl+C` in the terminal if needed, or close the animation window to stop.
