"""Tests for terminal management functionality."""

import pytest

from screensaver.terminal import Color, FrameRateController, TerminalManager, TerminalSize


class TestTerminalSize:
    """Tests for TerminalSize dataclass."""

    def test_valid_size(self) -> None:
        """Test creating a valid terminal size."""
        size = TerminalSize(width=80, height=24)
        assert size.width == 80
        assert size.height == 24

    def test_invalid_width(self) -> None:
        """Test that invalid width raises ValueError."""
        with pytest.raises(ValueError, match="Terminal dimensions must be positive"):
            TerminalSize(width=0, height=24)

    def test_invalid_height(self) -> None:
        """Test that invalid height raises ValueError."""
        with pytest.raises(ValueError, match="Terminal dimensions must be positive"):
            TerminalSize(width=80, height=-1)

    def test_immutable(self) -> None:
        """Test that TerminalSize is immutable."""
        size = TerminalSize(width=80, height=24)
        from dataclasses import FrozenInstanceError
        with pytest.raises(FrozenInstanceError):
            size.width = 100  # type: ignore


class TestColor:
    """Tests for Color enum."""

    def test_color_values(self) -> None:
        """Test that color codes are correct."""
        assert Color.RED.value == 31
        assert Color.GREEN.value == 32
        assert Color.BLUE.value == 34
        assert Color.BRIGHT_RED.value == 91
        assert Color.RESET.value == 0

    def test_color_membership(self) -> None:
        """Test that colors can be checked for membership."""
        assert Color.RED in Color
        assert Color.BRIGHT_CYAN in Color


class TestTerminalManager:
    """Tests for TerminalManager."""

    def test_initialization(self) -> None:
        """Test terminal manager initialization."""
        terminal = TerminalManager()
        assert terminal._original_settings is None
        assert terminal._in_raw_mode is False

    def test_get_size(self) -> None:
        """Test getting terminal size."""
        terminal = TerminalManager()
        size = terminal.get_size()
        assert isinstance(size, TerminalSize)
        assert size.width > 0
        assert size.height > 0

    def test_move_cursor(self) -> None:
        """Test cursor movement (no assertions, just check it doesn't crash)."""
        terminal = TerminalManager()
        terminal.move_cursor(0, 0)
        terminal.move_cursor(10, 5)

    def test_color_operations(self) -> None:
        """Test color setting and resetting."""
        terminal = TerminalManager()
        terminal.set_color(Color.RED)
        terminal.reset_color()
        terminal.set_color(Color.BRIGHT_GREEN, bright=True)
        terminal.reset_color()


class TestFrameRateController:
    """Tests for FrameRateController."""

    def test_initialization(self) -> None:
        """Test frame rate controller initialization."""
        controller = FrameRateController(target_fps=30)
        assert controller.target_fps == 30
        assert controller.frame_time == pytest.approx(1.0 / 30)

    def test_invalid_fps(self) -> None:
        """Test that invalid FPS raises ValueError."""
        with pytest.raises(ValueError, match="FPS must be positive"):
            FrameRateController(target_fps=0)

        with pytest.raises(ValueError, match="FPS must be positive"):
            FrameRateController(target_fps=-10)

    def test_fps_property(self) -> None:
        """Test FPS getter and setter."""
        controller = FrameRateController(target_fps=30)
        assert controller.fps == 30

        controller.fps = 60
        assert controller.fps == 60
        assert controller.frame_time == pytest.approx(1.0 / 60)

    def test_invalid_fps_setter(self) -> None:
        """Test that setting invalid FPS raises ValueError."""
        controller = FrameRateController(target_fps=30)
        with pytest.raises(ValueError, match="FPS must be positive"):
            controller.fps = 0

    def test_wait_timing(self) -> None:
        """Test that wait maintains approximate timing."""
        import time

        controller = FrameRateController(target_fps=10)  # 100ms per frame
        start = time.time()
        controller.wait()
        elapsed = time.time() - start

        # Should wait approximately 100ms (allow some tolerance)
        assert elapsed >= 0.08  # At least 80ms
        assert elapsed <= 0.15  # At most 150ms
