from collections.abc import Generator
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture(autouse=True)
def mock_terminal_size() -> Generator[MagicMock, None, None]:
    """Globally mock terminal size for all tests."""
    with patch("os.get_terminal_size") as mocked:
        mock_size = MagicMock()
        mock_size.columns = 80
        mock_size.lines = 24
        mocked.return_value = mock_size
        yield mocked
