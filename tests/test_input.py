from unittest.mock import MagicMock, patch

from screensaver.base import ScreensaverBase, ScreensaverConfig
from screensaver.main import run_screensaver
from screensaver.terminal import TerminalManager


class MockPattern(ScreensaverBase):
    def initialize(self) -> None:
        pass

    def update(self) -> None:
        self.stop()

    def render(self) -> None:
        pass


def test_read_key_unix() -> None:
    with patch("os.name", "posix"):
        with patch("screensaver.terminal.select.select") as mock_select:
            with patch("sys.stdin.read") as mock_read:
                terminal = TerminalManager()

                # Test no key pressed
                mock_select.return_value = ([], [], [])
                assert terminal.read_key() is None

                # Test key pressed
                mock_select.return_value = ([True], [], [])
                mock_read.return_value = "n"
                assert terminal.read_key() == "n"


@patch("screensaver.main.create_screensaver")
@patch("screensaver.main.TerminalManager")
def test_run_screensaver_next_pattern(mock_terminal_cls: MagicMock, mock_create: MagicMock) -> None:
    config = ScreensaverConfig(pattern="matrix")

    # Mock first pattern to return 'next'
    mock_pattern1 = MagicMock()
    mock_pattern1.run.return_value = "next"

    # Mock second pattern to return 'quit'
    mock_pattern2 = MagicMock()
    mock_pattern2.run.return_value = "quit"

    mock_create.side_effect = [mock_pattern1, mock_pattern2]

    with patch("screensaver.main.PATTERNS", {"matrix": MagicMock(), "starfield": MagicMock()}):
        run_screensaver(config)

    assert mock_create.call_count == 2
    # Verify config was updated to starfield
    assert config.pattern == "starfield"
