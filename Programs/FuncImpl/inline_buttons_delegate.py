from PyQt5.QtWidgets import QStyledItemDelegate, QLineEdit, QTreeWidget, QStyle
from PyQt5.QtCore import Qt, QRect, pyqtSignal
from PyQt5.QtGui import QFont, QFontMetrics

class InlineButtonsDelegate(QStyledItemDelegate):
    add_key_clicked = pyqtSignal(str)               # 节名
    add_section_clicked = pyqtSignal()
    delete_item_clicked = pyqtSignal(object)        # QModelIndex
    move_up_clicked = pyqtSignal(object)
    move_down_clicked = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)

    def createEditor(self, parent, option, index):
        if index.column() == 0:
            return None
        return QLineEdit(parent)

    def paint(self, painter, option, index):
        super().paint(painter, option, index)

        # 仅在值列且鼠标悬停时绘制按钮
        if index.column() != 1 or not (option.state & QStyle.State_MouseOver):
            return

        # 根据项字体动态计算按钮尺寸
        font = option.font
        metrics = QFontMetrics(font)
        btn_size = max(12, metrics.height() - 4)   # 高度略小于行高
        spacing = 2
        right_margin = 4
        top = option.rect.top() + (option.rect.height() - btn_size) // 2
        plus_rect = QRect(option.rect.right() - right_margin - btn_size, top, btn_size, btn_size)
        minus_rect = QRect(plus_rect.left() - spacing - btn_size, top, btn_size, btn_size)
        up_rect = QRect(minus_rect.left() - spacing - btn_size, top, btn_size, btn_size)
        down_rect = QRect(up_rect.left() - spacing - btn_size, top, btn_size, btn_size)

        painter.save()
        painter.setRenderHint(painter.Antialiasing)

        # 使用文字颜色确保可见
        color = option.palette.text().color()
        painter.setPen(color)

        # 符号字体略小于项字体，以免过大
        symbol_font = QFont(font)
        symbol_font.setPointSizeF(font.pointSizeF() * 0.9)
        painter.setFont(symbol_font)

        painter.drawText(down_rect, Qt.AlignCenter, "↓")
        painter.drawText(up_rect, Qt.AlignCenter, "↑")
        painter.drawText(minus_rect, Qt.AlignCenter, "−")
        painter.drawText(plus_rect, Qt.AlignCenter, "+")

        painter.restore()

    def editorEvent(self, event, model, option, index):
        # 仅处理值列的鼠标按下事件
        if index.column() != 1 or event.type() != event.MouseButtonPress:
            return False

        # 使用相同的动态尺寸计算
        font = option.font
        metrics = QFontMetrics(font)
        btn_size = max(12, metrics.height() - 4)
        spacing = 2
        right_margin = 4
        top = option.rect.top() + (option.rect.height() - btn_size) // 2
        plus_rect = QRect(option.rect.right() - right_margin - btn_size, top, btn_size, btn_size)
        minus_rect = QRect(plus_rect.left() - spacing - btn_size, top, btn_size, btn_size)
        up_rect = QRect(minus_rect.left() - spacing - btn_size, top, btn_size, btn_size)
        down_rect = QRect(up_rect.left() - spacing - btn_size, top, btn_size, btn_size)

        if plus_rect.contains(event.pos()):
            tree = self.parent()
            if isinstance(tree, QTreeWidget):
                item = tree.itemFromIndex(index)
                if item:
                    parent = item.parent()
                    if parent is None:  # 节行
                        section = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
                        self.add_key_clicked.emit(section)
                    else:  # 键行
                        section = parent.data(0, Qt.UserRole) or parent.text(0).strip('[]')
                        self.add_key_clicked.emit(section)
                else:
                    self.add_section_clicked.emit()
            return True
        elif minus_rect.contains(event.pos()):
            self.delete_item_clicked.emit(index)
            return True
        elif up_rect.contains(event.pos()):
            self.move_up_clicked.emit(index)
            return True
        elif down_rect.contains(event.pos()):
            self.move_down_clicked.emit(index)
            return True

        return False