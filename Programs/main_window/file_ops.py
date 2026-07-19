import os
import json
import configparser
from PyQt5.QtWidgets import (
    QTreeWidget, QTreeWidgetItem, QHeaderView, QMessageBox, QFileDialog
)
from Programs.FuncImpl.readonly_delegate import ReadOnlyColumnDelegate

class FileOps:
    def refresh_file_list(self):
        self.file_list.clear()
        self.update_drive_list()
        if not os.path.exists(self.current_dir):
            return
        folder_type = self.ui_trans.get('folder_type', 'Folder')
        ini_type = self.ui_trans.get('ini_file_type', 'Config File')

        # 上级目录条目
        item_ = QTreeWidgetItem()
        item_.setText(0, "..")
        item_.setText(1, folder_type)
        item_.setToolTip(0, os.path.dirname(self.current_dir) or self.current_dir)
        self.file_list.addTopLevelItem(item_)

        # 文件夹
        for f in sorted(os.listdir(self.current_dir)):
            full = os.path.join(self.current_dir, f)
            if os.path.isdir(full):
                item = QTreeWidgetItem()
                item.setText(0, f)
                item.setText(1, folder_type)
                item.setToolTip(0, full)
                self.file_list.addTopLevelItem(item)

        # 配置文件
        for f in sorted(os.listdir(self.current_dir)):
            full = os.path.join(self.current_dir, f)
            if os.path.isfile(full) and f.lower().endswith('.ini'):
                item = QTreeWidgetItem()
                item.setText(0, f)
                item.setText(1, ini_type)
                item.setToolTip(0, full)
                self.file_list.addTopLevelItem(item)

    def on_file_list_double_clicked(self, item):
        text = item.text(0)
        item_type = item.text(1)
        if text == "..":
            parent_dir = os.path.dirname(self.current_dir)
            if parent_dir and parent_dir != self.current_dir:
                self.current_dir = parent_dir
                self.path_label.setText(self.current_dir)
                self.refresh_file_list()
        elif item_type == self.ui_trans.get('folder_type', 'Folder'):
            new_dir = os.path.join(self.current_dir, text)
            if os.path.isdir(new_dir):
                self.current_dir = new_dir
                self.path_label.setText(self.current_dir)
                self.refresh_file_list()
        else:
            full_path = os.path.join(self.current_dir, text)
            self.file_mgr.open_file(full_path)

    def export_to_json(self):
        tree = self.tab_widget.currentWidget()
        if not tree or tree.property("is_raw"):
            QMessageBox.warning(self, "Warning", "No valid INI data to export.")
            return
        config = tree.property("config")
        data = {}
        for section in config.sections():
            data[section] = dict(config.items(section))
        file_path, _ = QFileDialog.getSaveFileName(self, "Export JSON", "", "JSON Files (*.json)")
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                QMessageBox.information(self, "Success", "Exported successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {e}")

    def import_from_json(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import JSON", "", "JSON Files (*.json)")
        if not file_path:
            return
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to read JSON: {e}")
            return

        config = configparser.ConfigParser(interpolation=None)
        for section, items in data.items():
            config.add_section(section)
            for key, value in items.items():
                config.set(section, key, str(value))

        tree = QTreeWidget()
        tree.setColumnCount(2)
        tree.setHeaderLabels([self.ui_trans.get('key_header', 'Key'), self.ui_trans.get('value_header', 'Value')])
        tree.setRootIsDecorated(True)
        tree.setAlternatingRowColors(True)
        tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        tree.setItemDelegateForColumn(0, ReadOnlyColumnDelegate(tree))
        tree.itemChanged.connect(lambda item, col, t=tree: self.editor.on_item_changed(item, col, t))

        tree.setProperty("config", config)
        tree.setProperty("parsed", True)
        tree.setProperty("raw_text", "")
        tree.setProperty("file_path", None)
        tree.setProperty("unsaved", False)

        self.populate_tree(tree, config, True)

        idx = self.tab_widget.add_file_tab(tree, None, config)
        self.tab_widget.setTabText(idx, os.path.basename(file_path))
        self.tab_widget.setCurrentIndex(idx)

    def on_up_directory(self):
        parent_dir = os.path.dirname(self.current_dir)
        if parent_dir and parent_dir != self.current_dir:
           self.current_dir = parent_dir
           self.path_label.setText(self.current_dir)
           self.refresh_file_list()