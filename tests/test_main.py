"""Tests for main application entry point."""

import pytest

from screensaver.base import ScreensaverConfig
from screensaver.main import PATTERNS, create_screensaver, validate_config
from screensaver.terminal import TerminalManager


class TestValidateConfig:
    """Tests for configuration validation."""

    def test_valid_config(self) -> None:
        """Test that valid configuration passes validation."""
        config = ScreensaverConfig(fps=30, pattern="matrix")
        validate_config(config)  # Should not raise

    def test_invalid_fps_low(self) -> None:
        """Test that low FPS raises ValueError."""
        config = ScreensaverConfig.__new__(ScreensaverConfig)
        config.fps = 0
        config.pattern = None
        config.color_enabled = True
        config.random_pattern = False

        with pytest.raises(ValueError, match="FPS must be between 1 and 120"):
            validate_config(config)

    def test_invalid_fps_high(self) -> None:
        """Test that high FPS raises ValueError."""
        config = ScreensaverConfig.__new__(ScreensaverConfig)
        config.fps = 121
        config.pattern = None
        config.color_enabled = True
        config.random_pattern = False

        with pytest.raises(ValueError, match="FPS must be between 1 and 120"):
            validate_config(config)

    def test_invalid_pattern(self) -> None:
        """Test that unknown pattern raises ValueError."""
        config = ScreensaverConfig.__new__(ScreensaverConfig)
        config.fps = 30
        config.pattern = "nonexistent"
        config.color_enabled = True
        config.random_pattern = False

        with pytest.raises(ValueError, match="Unknown pattern"):
            validate_config(config)

    def test_valid_patterns(self) -> None:
        """Test that all registered patterns are valid."""
        for pattern_name in PATTERNS.keys():
            config = ScreensaverConfig(fps=30, pattern=pattern_name)
            validate_config(config)  # Should not raise


class TestCreateScreensaver:
    """Tests for screensaver creation."""

    def test_create_with_specific_pattern(self) -> None:
        """Test creating screensaver with specific pattern."""
        terminal = TerminalManager()

        for pattern_name in PATTERNS.keys():
            config = ScreensaverConfig(fps=30, pattern=pattern_name, random_pattern=False)
            screensaver = create_screensaver(terminal, config)

            assert isinstance(screensaver, PATTERNS[pattern_name])
            assert screensaver.terminal is terminal

    def test_create_with_random_pattern(self) -> None:
        """Test creating screensaver with random pattern selection."""
        terminal = TerminalManager()
        config = ScreensaverConfig(fps=30, pattern=None, random_pattern=True)

        screensaver = create_screensaver(terminal, config)

        # Should be one of the registered patterns
        pattern_classes = tuple(PATTERNS.values())
        assert isinstance(screensaver, pattern_classes)

    def test_create_with_custom_fps(self) -> None:
        """Test creating screensaver with custom FPS."""
        terminal = TerminalManager()
        config = ScreensaverConfig(fps=60, pattern="matrix")

        screensaver = create_screensaver(terminal, config)

        assert screensaver.frame_controller.target_fps == 60

    def test_create_with_color_disabled(self) -> None:
        """Test creating screensaver with colors disabled."""
        terminal = TerminalManager()
        config = ScreensaverConfig(fps=30, pattern="matrix", color_enabled=False)

        screensaver = create_screensaver(terminal, config)

        assert hasattr(screensaver, "color_enabled")
        assert screensaver.color_enabled is False

    def test_create_with_invalid_pattern(self) -> None:
        """Test that creating screensaver with invalid pattern raises error."""
        terminal = TerminalManager()
        config = ScreensaverConfig.__new__(ScreensaverConfig)
        config.fps = 30
        config.pattern = "invalid_pattern"
        config.color_enabled = True
        config.random_pattern = False

        with pytest.raises(ValueError, match="Unknown pattern"):
            create_screensaver(terminal, config)


class TestPatternsRegistry:
    """Tests for pattern registry."""

    def test_all_patterns_registered(self) -> None:
        """Test that all expected patterns are registered."""
        expected_patterns = {"matrix", "starfield", "bouncing", "plasma", "conway", "rain"}
        assert set(PATTERNS.keys()) == expected_patterns

    def test_pattern_classes_are_valid(self) -> None:
        """Test that all pattern classes can be instantiated."""
        terminal = TerminalManager()

        for _pattern_name, pattern_class in PATTERNS.items():
            # Should be able to instantiate each pattern
            screensaver = pattern_class(terminal, fps=30, color_enabled=True)
            assert screensaver is not None
            assert hasattr(screensaver, "initialize")
            assert hasattr(screensaver, "update")
            assert hasattr(screensaver, "render")
