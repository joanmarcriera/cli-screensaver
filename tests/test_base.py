"""Tests for base screensaver classes."""

import pytest

from screensaver.base import ScreensaverBase, ScreensaverConfig
from screensaver.terminal import TerminalManager, TerminalSize


class MockScreensaver(ScreensaverBase):
    """Mock screensaver for testing."""

    def __init__(self, terminal: TerminalManager, fps: int = 30) -> None:
        super().__init__(terminal, fps)
        self.initialized = False
        self.update_count = 0
        self.render_count = 0
        self.cleaned_up = False

    def initialize(self) -> None:
        """Initialize mock screensaver."""
        self.initialized = True

    def update(self) -> None:
        """Update mock screensaver."""
        self.update_count += 1

    def render(self) -> None:
        """Render mock screensaver."""
        self.render_count += 1

    def cleanup(self) -> None:
        """Clean up mock screensaver."""
        self.cleaned_up = True


class TestScreensaverBase:
    """Tests for ScreensaverBase."""

    def test_initialization(self) -> None:
        """Test screensaver initialization."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal, fps=30)

        assert screensaver.terminal is terminal
        assert screensaver.frame_controller.target_fps == 30
        assert screensaver._running is False
        assert screensaver._frame_count == 0

    def test_size_property(self) -> None:
        """Test size property caching."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal)

        # First call should fetch size
        size1 = screensaver.size
        assert isinstance(size1, TerminalSize)

        # Second call should return cached size
        size2 = screensaver.size
        assert size1 is size2

    def test_refresh_size(self) -> None:
        """Test size refresh."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal)

        size1 = screensaver.size
        screensaver.refresh_size()
        size2 = screensaver.size

        # After refresh, should be different object (even if same values)
        assert size1 is not size2

    def test_stop(self) -> None:
        """Test stopping screensaver."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal)

        screensaver._running = True
        screensaver.stop()

        assert screensaver._running is False

    def test_frame_count(self) -> None:
        """Test frame count property."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal)

        assert screensaver.frame_count == 0

        screensaver._frame_count = 100
        assert screensaver.frame_count == 100

    def test_running_property(self) -> None:
        """Test running property."""
        terminal = TerminalManager()
        screensaver = MockScreensaver(terminal)

        assert screensaver.running is False

        screensaver._running = True
        assert screensaver.running is True


class TestScreensaverConfig:
    """Tests for ScreensaverConfig."""

    def test_default_initialization(self) -> None:
        """Test default configuration initialization."""
        config = ScreensaverConfig()

        assert config.fps == 30
        assert config.pattern is None
        assert config.color_enabled is True
        assert config.random_pattern is False

    def test_custom_initialization(self) -> None:
        """Test custom configuration initialization."""
        config = ScreensaverConfig(
            fps=60, pattern="matrix", color_enabled=False, random_pattern=True
        )

        assert config.fps == 60
        assert config.pattern == "matrix"
        assert config.color_enabled is False
        assert config.random_pattern is True

    def test_invalid_fps_low(self) -> None:
        """Test that FPS below 1 raises ValueError."""
        with pytest.raises(ValueError, match="FPS must be between 1 and 120"):
            ScreensaverConfig(fps=0)

    def test_invalid_fps_high(self) -> None:
        """Test that FPS above 120 raises ValueError."""
        with pytest.raises(ValueError, match="FPS must be between 1 and 120"):
            ScreensaverConfig(fps=121)

    def test_valid_fps_boundaries(self) -> None:
        """Test valid FPS at boundaries."""
        config1 = ScreensaverConfig(fps=1)
        assert config1.fps == 1

        config2 = ScreensaverConfig(fps=120)
        assert config2.fps == 120

    def test_repr(self) -> None:
        """Test string representation."""
        config = ScreensaverConfig(fps=30, pattern="matrix")
        repr_str = repr(config)

        assert "ScreensaverConfig" in repr_str
        assert "fps=30" in repr_str
        assert "pattern='matrix'" in repr_str
