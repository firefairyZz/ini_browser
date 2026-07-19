import os
import sys
import importlib
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton,
    QTreeWidgetItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor   # QColor 应从 QtGui 导入
from Programs.FuncImpl.settings_manager import load_plugins_state, save_plugins_state
from Programs.FuncImpl.utils import get_display_text as core_get_display_text

PLUGINS_DIR = os.path.join("Users", "Plugins")

class PluginsManager:
    def load_plugins(self):
        self.plugins = []
        if not os.path.isdir(PLUGINS_DIR):
            return
        if PLUGINS_DIR not in sys.path:
            sys.path.insert(0, PLUGINS_DIR)
        state = load_plugins_state()
        for filename in sorted(os.listdir(PLUGINS_DIR)):
            if filename.endswith('.py') and filename != '__init__.py':
                module_name = filename[:-3]
                enabled = state.get(module_name, True)
                try:
                    module = importlib.import_module(module_name)
                    if hasattr(module, 'translate'):
                        self.plugins.append({
                            'name': module_name,
                            'func': module.translate,
                            'enabled': enabled
                        })
                except Exception as e:
                    print(f"Failed to load plugin {filename}: {e}")

    def _apply_plugins_on_key(self, key, section, value):
        base = core_get_display_text(key, self.enable_replace, self.use_default_lib,
                                     self.fine_grained_replace, self.current_ui_lang,
                                     self.keyword_dict)
        if not self.enable_plugins:
            return base
        for p in self.plugins:
            if p['enabled']:
                try:
                    new_key = p['func'](key, value, section)
                    if new_key and isinstance(new_key, str):
                        return new_key
                except Exception:
                    pass
        return base

    def populate_tree(self, tree, config, parsed):
        tree.blockSignals(True)
        tree.clear()
        if not parsed or not config.sections():
            ph = QTreeWidgetItem(tree)
            ph.setText(0, "- 空 -")
            ph.setFlags(Qt.NoItemFlags)
            ph.setForeground(0, QColor("gray"))
            tree.setProperty("is_raw", True)
            raw_text = tree.property("raw_text")
            if raw_text:
                tree.clear()
                for line in raw_text.splitlines():
                    item = QTreeWidgetItem(tree)
                    item.setText(0, line)
                    item.setFlags(Qt.NoItemFlags)
        else:
            tree.setProperty("is_raw", False)
            tree.setColumnCount(2)
            tree.setHeaderLabels([self.ui_trans.get('key_header', 'Key'),
                                  self.ui_trans.get('value_header', 'Value')])

            # 获取 ToolTip 模板（自动中英文）
            section_tip_tmpl = self.ui_trans.get('section_tooltip', 'Section: {0}')
            key_tip_tmpl = self.ui_trans.get('key_tooltip', 'Key: {0}')

            for sec in config.sections():
                sec_item = QTreeWidgetItem(tree)
                sec_item.setData(0, Qt.UserRole, sec)
                display_sec = self._apply_plugins_on_key(sec, sec, "")
                sec_item.setText(0, f"[{display_sec}]")
                sec_item.setFlags(sec_item.flags() & ~Qt.ItemIsEditable)
                font = sec_item.font(0)
                font.setBold(True)
                sec_item.setFont(0, font)
                sec_item.setToolTip(0, section_tip_tmpl.format(sec))

                for k, v in config.items(sec):
                    child = QTreeWidgetItem(sec_item)
                    child.setData(0, Qt.UserRole, k)
                    display_key = self._apply_plugins_on_key(k, sec, v)
                    child.setText(0, display_key)
                    child.setText(1, v)
                    child.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
                    child.setToolTip(0, key_tip_tmpl.format(k))

        tree.blockSignals(False)
        tree.expandAll()

    def manage_plugins(self):
        tr = self.ui_trans
        dlg = QDialog(self)
        dlg.setWindowTitle(tr.get('manage_plugins_title', 'Manage Plugins'))
        dlg.setWindowIcon(self.style().standardIcon(self.style().SP_FileDialogDetailedView))
        if self.dark_mode:
            from .theme import set_dark_title_bar
            set_dark_title_bar(dlg, True)
        layout = QVBoxLayout(dlg)
        list_widget = QListWidget()
        for p in self.plugins:
            item = QListWidgetItem(p['name'])
            item.setCheckState(Qt.Checked if p['enabled'] else Qt.Unchecked)
            list_widget.addItem(item)
        layout.addWidget(list_widget)
        btn_apply = QPushButton(tr.get('apply', 'Apply'))
        layout.addWidget(btn_apply)
        def apply():
            for i in range(list_widget.count()):
                item = list_widget.item(i)
                self.plugins[i]['enabled'] = (item.checkState() == Qt.Checked)
            state = {}
            for p in self.plugins:
                state[p['name']] = p['enabled']
            save_plugins_state(state, self.file_watcher)
            tree = self.tab_widget.currentWidget()
            if tree and not tree.property("is_raw"):
                self.populate_tree(tree, tree.property("config"), True)
            dlg.accept()
        btn_apply.clicked.connect(apply)
        dlg.exec_()