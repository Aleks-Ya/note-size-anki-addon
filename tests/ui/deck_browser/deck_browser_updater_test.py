import pytest
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from mock.mock import MagicMock

from note_size.core.config.config import Config
from note_size.ui.deck_browser.deck_browser_formatter import DeckBrowserFormatter
from note_size.ui.deck_browser.deck_browser_updater import DeckBrowserUpdater


@pytest.fixture
def deck_browser_mock() -> MagicMock:
    return MagicMock(spec=DeckBrowser)


@pytest.fixture
def updater(deck_browser_mock: MagicMock, config: Config) -> DeckBrowserUpdater:
    formatter: MagicMock = MagicMock(spec=DeckBrowserFormatter)
    formatter.format_collection_size_html.return_value = "<p>size</p>"
    return DeckBrowserUpdater(deck_browser_mock, formatter, config)


@pytest.mark.parametrize("enabled, expected_stats", [(True, "<p>stats</p><p>size</p>"), (False, "<p>stats</p>")])
def test_show_collection_size(updater: DeckBrowserUpdater, deck_browser_mock: MagicMock, config: Config,
                              enabled: bool, expected_stats: str):
    config.set_deck_browser_show_collection_size(enabled)
    content: DeckBrowserContent = DeckBrowserContent(tree="<p>tree</p>", stats="<p>stats</p>")
    updater.on_browser_will_render_content(deck_browser_mock, content)
    assert content.stats == expected_stats
    assert content.tree == "<p>tree</p>"


def test_refresh_on_theme_changed(updater: DeckBrowserUpdater, deck_browser_mock: MagicMock):
    updater.on_theme_changed()
    deck_browser_mock.refresh.assert_called_once_with()
