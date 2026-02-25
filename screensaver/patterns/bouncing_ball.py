"""Bouncing ball pattern with physics simulation."""

import random
import sys
from dataclasses import dataclass

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


@dataclass
class Ball:
    """Represents a bouncing ball with physics."""

    x: float
    y: float
    vx: float
    vy: float
    char: str
    color: Color
    trail: list[tuple[int, int]]

    def update(self, width: int, height: int, gravity: float = 0.1, damping: float = 0.99) -> None:
        """Update ball position and velocity.

        Args:
            width: Terminal width.
            height: Terminal height.
            gravity: Gravity acceleration.
            damping: Velocity damping factor.
        """
        # Apply gravity
        self.vy += gravity

        # Update position
        self.x += self.vx
        self.y += self.vy

        # Store trail position
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 10:
            self.trail.pop(0)

        # Bounce off walls
        if self.x <= 0:
            self.x = 0
            self.vx = abs(self.vx) * damping
        elif self.x >= width - 1:
            self.x = width - 1
            self.vx = -abs(self.vx) * damping

        # Bounce off floor and ceiling
        if self.y <= 0:
            self.y = 0
            self.vy = abs(self.vy) * damping
        elif self.y >= height - 1:
            self.y = height - 1
            self.vy = -abs(self.vy) * damping * 0.8  # More energy loss on floor bounce


class BouncingBallPattern(ScreensaverBase):
    """Bouncing balls with physics and trails.

    This pattern simulates multiple balls with simple Newtonian physics.
    Each ball has mass-less gravity applied to it and bounces off the
    terminal boundaries with energy loss (damping).
    """

    BALL_CHARS = ["●", "◉", "◯", "○", "◐", "◑", "◒", "◓"]
    COLORS = [
        Color.RED,
        Color.GREEN,
        Color.YELLOW,
        Color.BLUE,
        Color.MAGENTA,
        Color.CYAN,
        Color.BRIGHT_RED,
        Color.BRIGHT_GREEN,
        Color.BRIGHT_YELLOW,
        Color.BRIGHT_BLUE,
        Color.BRIGHT_MAGENTA,
        Color.BRIGHT_CYAN,
    ]

    def __init__(
        self,
        terminal: TerminalManager,
        fps: int = 30,
        color_enabled: bool = True,
        num_balls: int = 5,
    ) -> None:
        """Initialize Bouncing Ball pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
            num_balls: Number of balls to display.
        """
        super().__init__(terminal, fps, color_enabled)
        self.num_balls = num_balls
        self.balls: list[Ball] = []

    def initialize(self) -> None:
        """Initialize balls."""
        size = self.size
        self.balls = []

        for _ in range(self.num_balls):
            x = random.uniform(2, size.width - 2)
            y = random.uniform(2, size.height - 2)
            vx = random.uniform(-1, 1)
            vy = random.uniform(-2, 0)
            char = random.choice(self.BALL_CHARS)
            color = random.choice(self.COLORS) if self.color_enabled else Color.WHITE

            self.balls.append(Ball(x=x, y=y, vx=vx, vy=vy, char=char, color=color, trail=[]))

    def update(self) -> None:
        """Update all balls."""
        size = self.size
        for ball in self.balls:
            ball.update(size.width, size.height)

    def render(self) -> None:
        """Render balls and trails."""
        size = self.size

        # Clear screen by drawing spaces
        for y in range(size.height):
            self.terminal.move_cursor(0, y)
            sys.stdout.write(" " * size.width)

        # Draw trails
        for ball in self.balls:
            for i, (tx, ty) in enumerate(ball.trail[:-1]):
                if 0 <= tx < size.width and 0 <= ty < size.height:
                    # Fade trail
                    trail_char = "·" if i < len(ball.trail) // 2 else "∙"
                    self.terminal.write_at(tx, ty, trail_char)

        # Draw balls
        for ball in self.balls:
            x, y = int(ball.x), int(ball.y)
            if 0 <= x < size.width and 0 <= y < size.height:
                color = ball.color if self.color_enabled else None
                self.terminal.write_at(x, y, ball.char, color)

    def on_resize(self) -> None:
        """Handle terminal resize."""
        super().on_resize()
        # Reinitialize balls with new boundaries
        self.initialize()
