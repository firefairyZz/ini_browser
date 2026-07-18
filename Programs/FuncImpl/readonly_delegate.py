from PyQt5.QtWidgets import QStyledItemDelegate, QLineEdit

class ReadOnlyColumnDelegate(QStyledItemDelegate):
    def createEditor(self, parent, option, index):
        if index.column() == 0:
            return None
        return QLineEdit(parent)