from screensaver.patterns.conway import ConwayPattern
from screensaver.patterns.rain import RainPattern
from screensaver.terminal import TerminalManager


class TestNewPatterns:
    def test_conway_initialization(self) -> None:
        terminal = TerminalManager()
        pattern = ConwayPattern(terminal)
        pattern.initialize()
        assert len(pattern.grid) > 0
        assert len(pattern.grid[0]) > 0

    def test_conway_update(self) -> None:
        terminal = TerminalManager()
        pattern = ConwayPattern(terminal)
        pattern.initialize()
        initial_grid = [row[:] for row in pattern.grid]
        pattern.update()
        # It might be same if everything died, but with 15% seeding it should change
        assert pattern.grid != initial_grid

    def test_rain_initialization(self) -> None:
        terminal = TerminalManager()
        pattern = RainPattern(terminal)
        pattern.initialize()
        assert len(pattern.drops) > 0

    def test_rain_update(self) -> None:
        terminal = TerminalManager()
        pattern = RainPattern(terminal)
        pattern.initialize()
        initial_y = [drop.y for drop in pattern.drops]
        pattern.update()
        new_y = [drop.y for drop in pattern.drops]
        assert initial_y != new_y
