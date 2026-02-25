"""Matrix-style falling characters pattern."""

import random
from dataclasses import dataclass

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


@dataclass
class MatrixColumn:
    """Represents a single column of falling characters."""

    x: int
    y: float
    speed: float
    length: int
    chars: list[str]

    def update(self, height: int) -> None:
        """Update column position."""
        self.y += self.speed
        if self.y > height + self.length:
            self.y = -self.length


class MatrixPattern(ScreensaverBase):
    """Matrix-style falling green characters screensaver.

    This pattern emulates the "digital rain" effect from The Matrix films.
    It uses a combination of Katakana characters and numbers to create
    the iconic look, with columns falling at different speeds.
    """

    # Characters used in the matrix effect (Katakana and digits)
    MATRIX_CHARS = list("ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789")

    def __init__(
        self, terminal: TerminalManager, fps: int = 30, color_enabled: bool = True
    ) -> None:
        """Initialize Matrix pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
        """
        super().__init__(terminal, fps, color_enabled)
        self.columns: list[MatrixColumn] = []

    def initialize(self) -> None:
        """Initialize matrix columns."""
        size = self.size
        self.columns = []

        # Create columns for each position
        for x in range(size.width):
            y = random.randint(-size.height, 0)
            speed = random.uniform(0.2, 1.0)
            length = random.randint(5, 20)
            chars = [random.choice(self.MATRIX_CHARS) for _ in range(length)]

            self.columns.append(
                MatrixColumn(x=x, y=y, speed=speed, length=length, chars=chars)
            )

    def update(self) -> None:
        """Update all columns."""
        size = self.size
        for column in self.columns:
            column.update(size.height)

            # Randomly change characters
            if random.random() < 0.05:
                idx = random.randint(0, len(column.chars) - 1)
                column.chars[idx] = random.choice(self.MATRIX_CHARS)

    def render(self) -> None:
        """Render the matrix effect."""
        size = self.size

        for column in self.columns:
            for i, char in enumerate(column.chars):
                y_pos = int(column.y) - i
                if 0 <= y_pos < size.height:
                    # Head of the column is brighter
                    if i == 0:
                        color = Color.BRIGHT_GREEN if self.color_enabled else None
                    else:
                        color = Color.GREEN if self.color_enabled else None

                    self.terminal.write_at(column.x, y_pos, char, color)

    def on_resize(self) -> None:
        """Handle terminal resize."""
        super().on_resize()
        # Reinitialize with new size
        self.initialize()
