import pytest

from note_size.core.common.types import FileSize, MediaFile, SizeBytes, SizeStr
from note_size.ui.details_dialog.size_table_widget_item import SizeTableWidgetItem


def __item(name: str, size: int, exists: bool = True) -> SizeTableWidgetItem:
    return SizeTableWidgetItem(MediaFile(name), FileSize(SizeBytes(size), exists), SizeStr(f"{size} B"))


def test_text():
    assert __item("a.png", 5).text() == "5 B"
    assert __item("a.png", 0, exists=False).text() == "❌"


def test_compare_existing_files_by_size():
    assert __item("a.png", 5) == __item("b.png", 5)
    assert __item("a.png", 5) != __item("a.png", 7)
    assert __item("b.png", 5) < __item("a.png", 7)
    assert __item("a.png", 7) > __item("b.png", 5)


def test_compare_missing_files_by_name():
    missing_a: SizeTableWidgetItem = __item("a.png", 0, exists=False)
    another_missing_a: SizeTableWidgetItem = __item("a.png", 0, exists=False)
    missing_b: SizeTableWidgetItem = __item("b.png", 0, exists=False)
    assert missing_a == another_missing_a
    assert missing_a != missing_b
    assert missing_b < missing_a


def test_missing_file_is_less_than_existing():
    missing: SizeTableWidgetItem = __item("a.png", 0, exists=False)
    existing: SizeTableWidgetItem = __item("a.png", 0)
    assert missing != existing
    assert missing < existing
    assert existing > missing


def test_compare_with_another_type():
    item: SizeTableWidgetItem = __item("a.png", 5)
    other: object = object()
    assert item != other
    with pytest.raises(TypeError):
        _ = item < other
