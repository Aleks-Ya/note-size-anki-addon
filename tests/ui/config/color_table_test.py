import pytest
from aqt.qt import QColor
from aqt.theme import ThemeManager
from mock.mock import patch
from pytestqt.qtbot import QtBot

from note_size.core.config.level_parser import LevelDict, LevelParser
from note_size.ui.config.color_table import ColorTable
from note_size.ui.config.ui_model import UiModel

MIN_SIZE_COLUMN: int = 0
MAX_SIZE_COLUMN: int = 1
LIGHT_COLOR_COLUMN: int = 2
DARK_COLOR_COLUMN: int = 3
GET_COLOR: str = "note_size.ui.config.color_table.QColorDialog.getColor"


def __level(light_color: str, dark_color: str, max_size: str | None) -> LevelDict:
    return LevelDict({LevelParser.light_theme_color_key: light_color,
                      LevelParser.dark_theme_color_key: dark_color,
                      LevelParser.max_size_key: max_size})


@pytest.fixture
def color_model(ui_model: UiModel) -> UiModel:
    ui_model.size_button_enabled = True
    ui_model.size_button_color_enabled = True
    ui_model.size_button_color_levels = [
        __level("#ff0000", "#110000", "100 KB"),
        __level("#00ff00", "#001100", "1 MB"),
        __level("#0000ff", "#000011", None)]
    return ui_model


@pytest.fixture
def color_table(qtbot: QtBot, color_model: UiModel, level_parser: LevelParser,
                theme_manager: ThemeManager) -> ColorTable:
    table: ColorTable = ColorTable(color_model, level_parser, theme_manager)
    qtbot.addWidget(table)
    table.refresh_from_model()
    return table


def __column_texts(table: ColorTable, column: int) -> list[str]:
    return [table.item(row, column).text() for row in range(table.rowCount())]


def __color(table: ColorTable, row: int, column: int) -> str:
    return table.item(row, column).background().color().name()


def test_show_levels(color_table: ColorTable):
    assert __column_texts(color_table, MIN_SIZE_COLUMN) == ["0 B", "100 KB", "1 MB"]
    assert __column_texts(color_table, MAX_SIZE_COLUMN) == ["100 KB", "1 MB", "∞"]
    assert __color(color_table, 1, LIGHT_COLOR_COLUMN) == "#00ff00"
    assert __color(color_table, 1, DARK_COLOR_COLUMN) == "#001100"


def test_add_row(color_table: ColorTable, color_model: UiModel):
    color_table.add_row()
    assert len(color_model.size_button_color_levels) == 4
    assert __column_texts(color_table, MIN_SIZE_COLUMN) == ["0 B", "100 KB", "1 MB", "2 MB"]
    assert __column_texts(color_table, MAX_SIZE_COLUMN) == ["100 KB", "1 MB", "2 MB", "∞"]


def test_remove_current_row(color_table: ColorTable, color_model: UiModel):
    color_table.setCurrentCell(1, MAX_SIZE_COLUMN)
    color_table.remove_current_row()
    assert len(color_model.size_button_color_levels) == 2
    assert __column_texts(color_table, MIN_SIZE_COLUMN) == ["0 B", "100 KB"]
    assert __column_texts(color_table, MAX_SIZE_COLUMN) == ["100 KB", "∞"]
    assert __color(color_table, 1, LIGHT_COLOR_COLUMN) == "#0000ff"


def test_edit_max_size(color_table: ColorTable, color_model: UiModel):
    color_table.item(0, MAX_SIZE_COLUMN).setText("200 KB")
    levels: list[LevelDict] = color_model.size_button_color_levels
    assert [level[LevelParser.max_size_key] for level in levels] == ["200 KB", "1 MB", None]
    assert [level[LevelParser.light_theme_color_key] for level in levels] == ["#ff0000", "#00ff00", "#0000ff"]
    assert [level[LevelParser.dark_theme_color_key] for level in levels] == ["#110000", "#001100", "#000011"]
    assert __column_texts(color_table, MIN_SIZE_COLUMN) == ["0 B", "200 KB", "1 MB"]


@pytest.mark.parametrize("column, key", [(LIGHT_COLOR_COLUMN, LevelParser.light_theme_color_key),
                                         (DARK_COLOR_COLUMN, LevelParser.dark_theme_color_key)])
def test_choose_color(color_table: ColorTable, color_model: UiModel, column: int, key: str):
    initial_color: str = __color(color_table, 1, column)
    with patch(GET_COLOR, return_value=QColor("#abcdef")) as get_color:
        color_table.cellClicked.emit(1, column)
    assert get_color.call_args.args[0].name() == initial_color
    assert color_model.size_button_color_levels[1][key] == "#abcdef"
    assert __color(color_table, 1, column) == "#abcdef"


def test_cancel_choosing_color(color_table: ColorTable, color_model: UiModel):
    with patch(GET_COLOR, return_value=QColor()) as get_color:  # An invalid color means "Cancel" was pressed
        color_table.cellClicked.emit(1, LIGHT_COLOR_COLUMN)
    get_color.assert_called_once()
    assert color_model.size_button_color_levels[1][LevelParser.light_theme_color_key] == "#00ff00"
    assert __color(color_table, 1, LIGHT_COLOR_COLUMN) == "#00ff00"


def test_click_size_column(color_table: ColorTable):
    with patch(GET_COLOR) as get_color:
        color_table.cellClicked.emit(1, MAX_SIZE_COLUMN)
    get_color.assert_not_called()
