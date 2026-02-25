"""Realistic rain pattern with splashes."""

import random
import sys
from dataclasses import dataclass

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


@dataclass
class RainDrop:
    """Represents a single falling rain drop."""

    x: int
    y: float
    speed: float
    char: str


class RainPattern(ScreensaverBase):
    """Realistic falling rain screensaver.

    This pattern simulates rain drops falling at various speeds. When a drop
    hits the bottom of the terminal, it creates a brief splash effect.
    """

    def __init__(
        self, terminal: TerminalManager, fps: int = 30, color_enabled: bool = True
    ) -> None:
        """Initialize Rain pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
        """
        super().__init__(terminal, fps, color_enabled)
        self.drops: list[RainDrop] = []
        self.splashes: list[list[int]] = []  # x, y, life

    def initialize(self) -> None:
        """Initialize drops."""
        size = self.size
        self.drops = [self._create_drop(random_y=True) for _ in range(size.width // 3)]
        self.splashes = []

    def _create_drop(self, random_y: bool = False) -> RainDrop:
        """Create a new drop at the top or at a random Y position."""
        size = self.size
        return RainDrop(
            x=random.randint(0, size.width - 1),
            y=random.uniform(-size.height, 0) if random_y else -1,
            speed=random.uniform(0.5, 1.5),
            char=random.choice(["|", "!", ".", ":"]),
        )

    def update(self) -> None:
        """Update drops and splashes."""
        size = self.size
        new_drops = []
        for drop in self.drops:
            drop.y += drop.speed
            if drop.y >= size.height - 1:
                # Add splash
                if random.random() < 0.3:
                    self.splashes.append([int(drop.x), size.height - 1, 3])
                new_drops.append(self._create_drop())
            else:
                new_drops.append(drop)
        self.drops = new_drops

        # Update splashes
        new_splashes = []
        for splash in self.splashes:
            splash[2] -= 1
            if splash[2] > 0:
                new_splashes.append(splash)
        self.splashes = new_splashes

    def render(self) -> None:
        """Render the rain and splashes."""
        size = self.size

        # Clear screen (efficiently)
        for y in range(size.height):
            self.terminal.move_cursor(0, y)
            sys.stdout.write(" " * size.width)

        color = Color.BLUE if self.color_enabled else None
        bright_color = Color.BRIGHT_BLUE if self.color_enabled else None

        # Draw drops
        for drop in self.drops:
            x, y = int(drop.x), int(drop.y)
            if 0 <= x < size.width and 0 <= y < size.height:
                self.terminal.write_at(x, y, drop.char, color)

        # Draw splashes
        for x, y, life in self.splashes:
            char = "v" if life == 3 else "w" if life == 2 else "."
            if 0 <= x < size.width and 0 <= y < size.height:
                self.terminal.write_at(x, y, char, bright_color)

    def on_resize(self) -> None:
        """Handle terminal resize."""
        super().on_resize()
        self.initialize()
