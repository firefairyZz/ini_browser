# Programs/ini_selector.py
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QComboBox, QPushButton
from PyQt5.QtCore import QDir

class IniSelector(QDialog):
    def __init__(self, parent=None, tr_select=None, tr_ok=None):
        super().__init__(parent)
        self.setWindowTitle(tr_select if tr_select else "Select INI File")
        self.resize(300, 150)
        self.selected_file = None
        layout = QVBoxLayout()
        layout.addWidget(QLabel(tr_select if tr_select else "Select a configuration file:"))
        self.combo = QComboBox()
        layout.addWidget(self.combo)
        btn = QPushButton(tr_ok if tr_ok else "OK")
        btn.clicked.connect(self.select_file)
        layout.addWidget(btn)
        self.setLayout(layout)
        self.load_ini_files("ini")

    def load_ini_files(self, directory):
        dir_obj = QDir(directory)
        dir_obj.setNameFilters(["*.ini"])
        self.file_infos = dir_obj.entryInfoList()
        for info in self.file_infos:
            self.combo.addItem(info.fileName())

    def select_file(self):
        index = self.combo.currentIndex()
        if index >= 0:
            self.selected_file = self.file_infos[index].absoluteFilePath()
            self.accept()