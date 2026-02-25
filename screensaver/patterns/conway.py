"""Conway's Game of Life screensaver pattern."""

import random

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


class ConwayPattern(ScreensaverBase):
    """Conway's Game of Life simulation.

    This pattern implements the classic cellular automaton. Cells live or die
    based on the number of neighbors, creating complex evolving structures.
    """

    def __init__(
        self, terminal: TerminalManager, fps: int = 10, color_enabled: bool = True
    ) -> None:
        """Initialize Conway pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
        """
        super().__init__(terminal, fps, color_enabled)
        self.grid: list[list[bool]] = []

    def initialize(self) -> None:
        """Initialize with a random grid."""
        size = self.size
        self.grid = [
            [random.random() < 0.15 for _ in range(size.width)] for _ in range(size.height)
        ]

    def _count_neighbors(self, x: int, y: int) -> int:
        """Count living neighbors with wrap-around."""
        size = self.size
        count = 0
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = (x + dx) % size.width, (y + dy) % size.height
                if self.grid[ny][nx]:
                    count += 1
        return count

    def update(self) -> None:
        """Update grid based on Conway's rules."""
        size = self.size
        new_grid = [[False for _ in range(size.width)] for _ in range(size.height)]

        total_alive = 0
        for y in range(size.height):
            for x in range(size.width):
                neighbors = self._count_neighbors(x, y)
                if self.grid[y][x]:
                    new_grid[y][x] = neighbors in (2, 3)
                else:
                    new_grid[y][x] = neighbors == 3
                if new_grid[y][x]:
                    total_alive += 1

        self.grid = new_grid

        # Randomly reseed if it gets too sparse or static
        if total_alive < (size.width * size.height * 0.02):
            if random.random() < 0.1:
                self.initialize()

    def render(self) -> None:
        """Render the grid."""
        size = self.size
        color = Color.BRIGHT_GREEN if self.color_enabled else None
        for y in range(size.height):
            for x in range(size.width):
                char = "█" if self.grid[y][x] else " "
                # We only write if there's a cell or if we're clearing.
                # Optimization: only write if needed? No, base doesn't clear.
                # Actually, BouncingBall clears. Matrix doesn't (it overwrites).
                # Plasma overwrites. Starfield clears previous.
                self.terminal.write_at(x, y, char, color)

    def on_resize(self) -> None:
        """Handle resize by reinitializing."""
        super().on_resize()
        self.initialize()
