"""Tests for screensaver patterns."""

import pytest

from screensaver.patterns import (
    BouncingBallPattern,
    MatrixPattern,
    PlasmaPattern,
    StarfieldPattern,
)
from screensaver.terminal import TerminalManager


class TestMatrixPattern:
    """Tests for Matrix pattern."""

    def test_initialization(self) -> None:
        """Test Matrix pattern initialization."""
        terminal = TerminalManager()
        pattern = MatrixPattern(terminal, fps=30, color_enabled=True)

        assert pattern.terminal is terminal
        assert pattern.color_enabled is True
        assert pattern.columns == []

    def test_initialize_creates_columns(self) -> None:
        """Test that initialize creates columns for each screen position."""
        terminal = TerminalManager()
        pattern = MatrixPattern(terminal)

        pattern.initialize()

        size = pattern.size
        assert len(pattern.columns) == size.width

        # Check that columns have valid properties
        for column in pattern.columns:
            assert 0 <= column.x < size.width
            assert column.speed > 0
            assert column.length > 0
            assert len(column.chars) == column.length

    def test_update_moves_columns(self) -> None:
        """Test that update moves columns."""
        terminal = TerminalManager()
        pattern = MatrixPattern(terminal)
        pattern.initialize()

        initial_y = [col.y for col in pattern.columns]
        pattern.update()
        updated_y = [col.y for col in pattern.columns]

        # At least some columns should have moved
        assert initial_y != updated_y

    def test_render_does_not_crash(self) -> None:
        """Test that render doesn't crash."""
        terminal = TerminalManager()
        pattern = MatrixPattern(terminal)
        pattern.initialize()
        pattern.render()  # Should not raise


class TestStarfieldPattern:
    """Tests for Starfield pattern."""

    def test_initialization(self) -> None:
        """Test Starfield pattern initialization."""
        terminal = TerminalManager()
        pattern = StarfieldPattern(terminal, fps=30, color_enabled=True, num_stars=50)

        assert pattern.terminal is terminal
        assert pattern.color_enabled is True
        assert pattern.num_stars == 50
        assert pattern.stars == []

    def test_initialize_creates_stars(self) -> None:
        """Test that initialize creates correct number of stars."""
        terminal = TerminalManager()
        pattern = StarfieldPattern(terminal, num_stars=100)

        pattern.initialize()

        assert len(pattern.stars) == 100

        # Check that stars have valid properties
        for star in pattern.stars:
            assert -1 <= star.x <= 1
            assert -1 <= star.y <= 1
            assert 0 < star.z <= 1

    def test_update_moves_stars(self) -> None:
        """Test that update moves stars closer."""
        terminal = TerminalManager()
        pattern = StarfieldPattern(terminal, num_stars=10)
        pattern.initialize()

        initial_z = [star.z for star in pattern.stars]
        pattern.update()
        updated_z = [star.z for star in pattern.stars]

        # Some stars should have moved (z decreased or reset)
        assert initial_z != updated_z

    def test_render_does_not_crash(self) -> None:
        """Test that render doesn't crash."""
        terminal = TerminalManager()
        pattern = StarfieldPattern(terminal, num_stars=50)
        pattern.initialize()
        pattern.render()  # Should not raise


class TestBouncingBallPattern:
    """Tests for Bouncing Ball pattern."""

    def test_initialization(self) -> None:
        """Test Bouncing Ball pattern initialization."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, fps=30, color_enabled=True, num_balls=5)

        assert pattern.terminal is terminal
        assert pattern.color_enabled is True
        assert pattern.num_balls == 5
        assert pattern.balls == []

    def test_initialize_creates_balls(self) -> None:
        """Test that initialize creates correct number of balls."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, num_balls=10)

        pattern.initialize()

        assert len(pattern.balls) == 10

        # Check that balls have valid properties
        for ball in pattern.balls:
            assert ball.x >= 0
            assert ball.y >= 0
            assert ball.char in pattern.BALL_CHARS
            assert len(ball.trail) == 0

    def test_update_applies_physics(self) -> None:
        """Test that update applies physics to balls."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, num_balls=5)
        pattern.initialize()

        initial_positions = [(ball.x, ball.y) for ball in pattern.balls]
        pattern.update()
        updated_positions = [(ball.x, ball.y) for ball in pattern.balls]

        # Balls should have moved
        assert initial_positions != updated_positions

    def test_balls_stay_in_bounds(self) -> None:
        """Test that balls stay within terminal bounds after multiple updates."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, num_balls=3)
        pattern.initialize()

        size = pattern.size

        # Update many times
        for _ in range(100):
            pattern.update()

            # Check all balls are within bounds
            for ball in pattern.balls:
                assert 0 <= ball.x < size.width
                assert 0 <= ball.y < size.height

    def test_render_does_not_crash(self) -> None:
        """Test that render doesn't crash."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, num_balls=5)
        pattern.initialize()
        pattern.render()  # Should not raise


class TestPlasmaPattern:
    """Tests for Plasma pattern."""

    def test_initialization(self) -> None:
        """Test Plasma pattern initialization."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal, fps=30, color_enabled=True)

        assert pattern.terminal is terminal
        assert pattern.color_enabled is True

    def test_initialize_sets_time(self) -> None:
        """Test that initialize sets time to zero."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)

        pattern.time = 10.0
        pattern.initialize()

        assert pattern.time == 0.0

    def test_update_advances_time(self) -> None:
        """Test that update advances time."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)
        pattern.initialize()

        initial_time = pattern.time
        pattern.update()

        assert pattern.time > initial_time

    def test_calculate_plasma_value(self) -> None:
        """Test plasma value calculation."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)
        pattern.initialize()

        # Calculate plasma value at various points
        value1 = pattern._calculate_plasma_value(0.5, 0.5)
        value2 = pattern._calculate_plasma_value(0.0, 0.0)
        value3 = pattern._calculate_plasma_value(1.0, 1.0)

        # Values should be in range [0, 1]
        assert 0 <= value1 <= 1
        assert 0 <= value2 <= 1
        assert 0 <= value3 <= 1

    def test_plasma_values_change_over_time(self) -> None:
        """Test that plasma values change as time advances."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)
        pattern.initialize()

        value1 = pattern._calculate_plasma_value(0.5, 0.5)
        pattern.update()
        value2 = pattern._calculate_plasma_value(0.5, 0.5)

        # Value at same position should change after time update
        assert value1 != value2

    def test_render_does_not_crash(self) -> None:
        """Test that render doesn't crash."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)
        pattern.initialize()
        pattern.render()  # Should not raise


class TestPatternResizing:
    """Tests for pattern behavior on terminal resize."""

    def test_matrix_on_resize(self) -> None:
        """Test Matrix pattern handles resize."""
        terminal = TerminalManager()
        pattern = MatrixPattern(terminal)
        pattern.initialize()

        initial_column_count = len(pattern.columns)
        pattern.on_resize()
        resized_column_count = len(pattern.columns)

        # Should reinitialize columns
        assert resized_column_count == pattern.size.width

    def test_starfield_on_resize(self) -> None:
        """Test Starfield pattern handles resize."""
        terminal = TerminalManager()
        pattern = StarfieldPattern(terminal, num_stars=50)
        pattern.initialize()

        star_count = len(pattern.stars)
        pattern.on_resize()

        # Stars should remain but adjust to new center
        assert len(pattern.stars) == star_count

    def test_bouncing_on_resize(self) -> None:
        """Test Bouncing Ball pattern handles resize."""
        terminal = TerminalManager()
        pattern = BouncingBallPattern(terminal, num_balls=5)
        pattern.initialize()

        pattern.on_resize()

        # Should reinitialize balls
        assert len(pattern.balls) == 5

    def test_plasma_on_resize(self) -> None:
        """Test Plasma pattern handles resize."""
        terminal = TerminalManager()
        pattern = PlasmaPattern(terminal)
        pattern.initialize()

        initial_time = pattern.time
        pattern.on_resize()

        # Time should be preserved (plasma adapts automatically)
        assert pattern.time == initial_time
