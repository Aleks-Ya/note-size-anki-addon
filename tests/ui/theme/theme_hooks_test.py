from aqt import gui_hooks
from mock.mock import MagicMock

from note_size.ui.deck_browser.deck_browser_updater import DeckBrowserUpdater
from note_size.ui.details_dialog.details_dialog_factory import DetailsDialogFactory
from note_size.ui.theme.theme_hooks import ThemeHooks
from tests.conftest import assert_no_hooks


def test_setup_hooks_enabled(theme_hooks: ThemeHooks):
    assert_no_hooks()
    original_count: int = gui_hooks.theme_did_change.count()  # Fixtures "editor_add_mode" and "editor_edit_mode" add their own hooks
    theme_hooks.setup_hooks()
    assert gui_hooks.theme_did_change.count() == original_count + 1
    theme_hooks.remove_hooks()
    assert_no_hooks()
    assert gui_hooks.theme_did_change.count() == original_count


def test_theme_did_change():
    updater: MagicMock = MagicMock(spec=DeckBrowserUpdater)
    factory: MagicMock = MagicMock(spec=DetailsDialogFactory)
    theme_hooks: ThemeHooks = ThemeHooks(updater, factory)
    theme_hooks.setup_hooks()
    try:
        gui_hooks.theme_did_change()
    finally:
        theme_hooks.remove_hooks()
    updater.on_theme_changed.assert_called_once_with()
    factory.on_theme_changed.assert_called_once_with()
