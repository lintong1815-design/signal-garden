"""A live, signal-modulated cellular automaton.

The input is a smoothly varying simulated sensor signal. Its recent level
controls the probability that a new cell is born in the automaton.
"""

from collections import deque
import random
import time

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np


class SimulatedSignal:
    """Generate a smooth, real-time signal to stand in for a sensor."""

    def __init__(self, seed=7):
        self.start_time = time.monotonic()
        self.rng = random.Random(seed)

    def read(self):
        """Return one normalized sample between 0.0 and 1.0."""
        elapsed = time.monotonic() - self.start_time
        slow_wave = 0.5 + 0.28 * np.sin(elapsed * 0.55)
        faster_wave = 0.15 * np.sin(elapsed * 1.7 + 0.8)
        small_variation = self.rng.uniform(-0.04, 0.04)
        return float(np.clip(slow_wave + faster_wave + small_variation, 0.0, 1.0))


class SignalProcessor:
    """Smooth incoming samples and map them to a cell-birth probability."""

    def __init__(self, window_size=12):
        self.samples = deque(maxlen=window_size)

    def process(self, sample):
        self.samples.append(sample)
        recent_level = sum(self.samples) / len(self.samples)
        # Keep some activity at low signal levels while making loud levels
        # visibly more generative.
        return 0.05 + 0.90 * recent_level, recent_level


class SignalCellularAutomaton:
    """Conway-style 2D automaton with signal-controlled births."""

    def __init__(self, rows=70, columns=70, seed=11):
        self.rng = np.random.default_rng(seed)
        self.alive = self.rng.random((rows, columns)) < 0.22
        self.age = self.alive.astype(float)

    def step(self, birth_probability):
        """Advance one generation using wrapped (toroidal) boundaries."""
        alive_counts = self.alive.astype(np.uint8)
        neighbours = sum(
            np.roll(np.roll(alive_counts, row_shift, axis=0), col_shift, axis=1)
            for row_shift in (-1, 0, 1)
            for col_shift in (-1, 0, 1)
            if (row_shift, col_shift) != (0, 0)
        )

        survives = self.alive & ((neighbours == 2) | (neighbours == 3))
        eligible_births = (~self.alive) & (neighbours == 3)
        births = eligible_births & (self.rng.random(self.alive.shape) < birth_probability)

        # A very small signal-driven seeding rate keeps the system visibly
        # active even after ordinary Life patterns become sparse. Stronger
        # input produces more exploratory births in empty/low-neighbour areas.
        signal_seed_rate = 0.00015 + 0.0015 * birth_probability
        signal_seeds = (
            (~self.alive)
            & (neighbours <= 2)
            & (self.rng.random(self.alive.shape) < signal_seed_rate)
        )

        self.alive = survives | births | signal_seeds
        self.age = np.where(self.alive, np.minimum(self.age + 1, 20), 0)
        return self.age


def run():
    """Connect signal acquisition, processing, automaton, and visualisation."""
    signal = SimulatedSignal()
    processor = SignalProcessor()
    automaton = SignalCellularAutomaton()

    figure, axis = plt.subplots(figsize=(8, 8))
    figure.canvas.manager.set_window_title("Signal Garden — live cellular automaton")
    image = axis.imshow(automaton.age, cmap="viridis", vmin=0, vmax=20,
                        interpolation="nearest")
    axis.set_xticks([])
    axis.set_yticks([])
    title = axis.set_title("Starting simulated sensor…")
    colour_bar = figure.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    colour_bar.set_label("Cell age (generations)")
    figure.text(
        0.5, 0.02,
        "A smoother/brighter pattern means the simulated sensor signal is stronger. "
        "Close this window to stop.",
        ha="center", fontsize=9,
    )

    def update(_frame):
        sample = signal.read()
        birth_probability, signal_level = processor.process(sample)
        cells = automaton.step(birth_probability)
        image.set_data(cells)
        title.set_text(
            f"Signal Garden | signal level: {signal_level:.2f} | "
            f"birth chance: {birth_probability:.0%}"
        )
        return image, title

    animation = FuncAnimation(figure, update, interval=80, blit=False, cache_frame_data=False)
    # Keep a reference alive for the duration of the interactive window.
    _ = animation
    plt.tight_layout(rect=(0, 0.05, 1, 1))
    plt.show()


if __name__ == "__main__":
    run()
