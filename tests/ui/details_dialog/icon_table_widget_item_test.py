import pytest
from aqt.qt import QApplication, QIcon

from note_size.core.common.types import FileType
from note_size.ui.details_dialog.icon_table_widget_item import IconTableWidgetItem


def test_compare_by_file_type(qapp: QApplication):
    image: IconTableWidgetItem = IconTableWidgetItem(QIcon(), FileType.IMAGE)
    another_image: IconTableWidgetItem = IconTableWidgetItem(QIcon(), FileType.IMAGE)
    video: IconTableWidgetItem = IconTableWidgetItem(QIcon(), FileType.VIDEO)
    assert image == another_image
    assert image != video
    assert image < video
    assert video > image


def test_compare_with_another_type(qapp: QApplication):
    item: IconTableWidgetItem = IconTableWidgetItem(QIcon(), FileType.IMAGE)
    other: object = object()
    assert item != other
    with pytest.raises(TypeError):
        _ = item < other
