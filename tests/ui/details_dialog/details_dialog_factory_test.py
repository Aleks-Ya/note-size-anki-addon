from typing import Callable

import pytest
from mock.mock import patch
from pytestqt.qtbot import QtBot

from note_size.ui.details_dialog.details_dialog import DetailsDialog
from note_size.ui.details_dialog.details_dialog_factory import DetailsDialogFactory

GetDialog = Callable[[DetailsDialogFactory, None], DetailsDialog]

all_dialogs = pytest.mark.parametrize("get_dialog", [
    DetailsDialogFactory.get_add_cards_editor_button_details_dialog,
    DetailsDialogFactory.get_browser_editor_button_details_dialog,
    DetailsDialogFactory.get_browser_button_details_dialog])


def __show_dialog(factory: DetailsDialogFactory, get_dialog: GetDialog, qtbot: QtBot) -> DetailsDialog:
    dialog: DetailsDialog = get_dialog(factory, None)
    qtbot.addWidget(dialog)
    dialog.show()
    return dialog


def __dialogs_notified_about_theme(factory: DetailsDialogFactory) -> list[DetailsDialog]:
    with patch.object(DetailsDialog, "on_theme_changed", autospec=True) as on_theme_changed:
        factory.on_theme_changed()
    return [call.args[0] for call in on_theme_changed.call_args_list]


@all_dialogs
def test_new_dialog_replaces_previous(details_dialog_factory: DetailsDialogFactory, qtbot: QtBot,
                                      get_dialog: GetDialog):
    dialog1: DetailsDialog = __show_dialog(details_dialog_factory, get_dialog, qtbot)
    assert dialog1.isVisible()
    dialog2: DetailsDialog = __show_dialog(details_dialog_factory, get_dialog, qtbot)
    assert dialog2 is not dialog1
    assert not dialog1.isVisible()
    assert dialog2.isVisible()
    assert __dialogs_notified_about_theme(details_dialog_factory) == [dialog2]


@all_dialogs
def test_forget_closed_dialog(details_dialog_factory: DetailsDialogFactory, qtbot: QtBot, get_dialog: GetDialog):
    dialog: DetailsDialog = __show_dialog(details_dialog_factory, get_dialog, qtbot)
    assert __dialogs_notified_about_theme(details_dialog_factory) == [dialog]
    dialog.close()
    assert __dialogs_notified_about_theme(details_dialog_factory) == []


def test_different_dialogs_are_independent(details_dialog_factory: DetailsDialogFactory, qtbot: QtBot):
    add_cards_dialog: DetailsDialog = __show_dialog(
        details_dialog_factory, DetailsDialogFactory.get_add_cards_editor_button_details_dialog, qtbot)
    browser_editor_dialog: DetailsDialog = __show_dialog(
        details_dialog_factory, DetailsDialogFactory.get_browser_editor_button_details_dialog, qtbot)
    browser_dialog: DetailsDialog = __show_dialog(
        details_dialog_factory, DetailsDialogFactory.get_browser_button_details_dialog, qtbot)
    assert __dialogs_notified_about_theme(details_dialog_factory) == [
        add_cards_dialog, browser_editor_dialog, browser_dialog]
    browser_editor_dialog.close()
    assert add_cards_dialog.isVisible()
    assert browser_dialog.isVisible()
    assert __dialogs_notified_about_theme(details_dialog_factory) == [add_cards_dialog, browser_dialog]
