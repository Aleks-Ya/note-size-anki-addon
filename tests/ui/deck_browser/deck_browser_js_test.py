from typing import Any

import pytest
from mock.mock import MagicMock, patch

from note_size.core.config.config import Config
from note_size.ui.config.config_ui import ConfigUi
from note_size.ui.deck_browser.deck_browser_js import DeckBrowserJs

CHECK_MEDIA: str = "note_size.ui.deck_browser.deck_browser_js.check_media_db"
NOT_HANDLED: tuple[bool, Any] = (False, None)


@pytest.fixture
def config_ui_mock() -> MagicMock:
    return MagicMock(spec=ConfigUi)


@pytest.fixture
def js(config: Config, config_ui_mock: MagicMock) -> DeckBrowserJs:
    return DeckBrowserJs(config, config_ui_mock)


def test_open_config(js: DeckBrowserJs, config_ui_mock: MagicMock):
    with patch(CHECK_MEDIA) as check_media:
        assert js.on_js_message(NOT_HANDLED, DeckBrowserJs.open_config_action, None) == (True, None)
    config_ui_mock.show_configuration_dialog.assert_called_once_with()
    check_media.assert_not_called()


def test_open_check_media(js: DeckBrowserJs, config_ui_mock: MagicMock):
    with patch(CHECK_MEDIA) as check_media:
        assert js.on_js_message(NOT_HANDLED, DeckBrowserJs.open_check_media_action, None) == (True, None)
    check_media.assert_called_once()
    config_ui_mock.show_configuration_dialog.assert_not_called()


@pytest.mark.parametrize("handled", [NOT_HANDLED, (True, "result of another add-on")])
def test_unknown_message(js: DeckBrowserJs, config_ui_mock: MagicMock, handled: tuple[bool, Any]):
    with patch(CHECK_MEDIA) as check_media:
        assert js.on_js_message(handled, "unknown-action", None) is handled
    check_media.assert_not_called()
    config_ui_mock.show_configuration_dialog.assert_not_called()
