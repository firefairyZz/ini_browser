import sys
import os
import configparser
import re
from PyQt5.QtWidgets import (
    QApplication, QWidget, QStyle, QStyleFactory, QMessageBox,
    QPushButton, QVBoxLayout, QHBoxLayout, QLabel,
    QDialog, QComboBox, QTreeWidget, QTreeWidgetItem,
    QHeaderView, QCheckBox, QStyledItemDelegate, QLineEdit,
    QFileDialog
)
from PyQt5.QtCore import QDir, QFileInfo, Qt, pyqtSignal, QFileSystemWatcher
from PyQt5.QtGui import QPixmap, QIcon
#import generate_default_libs

SETTINGS_FILE = os.path.join("ini", "app_settings.ini")

def load_dict_from_file(filepath):
    mapping = {}
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    mapping[k.strip()] = v.strip()
    return mapping

def split_key_into_words(key):
    s = re.sub(r'[_-]', ' ', key)
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', s)
    return s.split()

def rmm_tokenize(text, dictionary, max_word_len=15):
    words = []
    idx = len(text)
    while idx > 0:
        matched = False
        for size in range(min(max_word_len, idx), 0, -1):
            candidate = text[idx-size:idx]
            if candidate in dictionary:
                words.insert(0, candidate)
                idx -= size
                matched = True
                break
        if not matched:
            words.insert(0, text[idx-1])
            idx -= 1
    return words

def fine_grained_translate(key, dictionary, lang='zh_CN'):
    words = split_key_into_words(key)
    if len(words) == 1 and words[0] == key:
        if re.search(r'[A-Z_-]', key):
            known_words = set(dictionary.keys())
            tokens = rmm_tokenize(key.lower(), known_words)
            if len(tokens) > 1:
                words = tokens

    translated = []
    for w in words:
        if w in dictionary:
            translated.append(dictionary[w])
            continue
        if w.lower() in dictionary:
            translated.append(dictionary[w.lower()])
            continue

        stripped = w.rstrip("s")
        if stripped and stripped != w:
            if stripped in dictionary:
                if lang == 'zh_CN':
                    translated.append(dictionary[stripped])
                else:
                    s_trans = dictionary.get('s', '')
                    translated.append(f"{dictionary[stripped]}{s_trans}")
                continue
            if stripped.lower() in dictionary:
                if lang == 'zh_CN':
                    translated.append(dictionary[stripped.lower()])
                else:
                    s_trans = dictionary.get('s', '')
                    translated.append(f"{dictionary[stripped.lower()]}{s_trans}")
                continue

        translated.append(w)

    if any(tw != ow for tw, ow in zip(translated, words)):
        return ' '.join(translated)
    return None

def load_app_settings():
    settings = {}
    if os.path.exists(SETTINGS_FILE):
        cfg = configparser.ConfigParser()
        cfg.read(SETTINGS_FILE, encoding='utf-8')
        if 'UI' in cfg:
            settings['style'] = cfg['UI'].get('style', 'Fusion')
            settings['ui_lang'] = cfg['UI'].get('ui_lang', 'en')
            settings['use_default_lib'] = cfg['UI'].getboolean('use_default_lib', False)
            settings['fine_grained'] = cfg['UI'].getboolean('fine_grained', False)
    return settings

def save_app_settings(style_name, ui_lang, use_default, fine_grain):
    if SETTINGS_FILE in file_watcher.files():
        file_watcher.removePath(SETTINGS_FILE)
    cfg = configparser.ConfigParser()
    cfg['UI'] = {
        'style': style_name,
        'ui_lang': ui_lang,
        'use_default_lib': str(use_default),
        'fine_grained': str(fine_grain)
    }
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        cfg.write(f)
    file_watcher.addPath(SETTINGS_FILE)

class SettingsDialog(QDialog):
    applied = pyqtSignal(str, str, bool, bool)

    def __init__(self, current_style, current_ui_lang, available_langs,
                 use_default, fine_grain, tr=None):
        super().__init__()
        if tr is None:
            tr = {}
        self.tr = tr
        self.setWindowTitle(tr.get('settings_title', 'Program Settings'))
        self.resize(380, 280)
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        self.style_label = QLabel(tr.get('settings_style_label', 'Interface Style:'))
        layout.addWidget(self.style_label)
        self.style_combo = QComboBox()
        styles = QStyleFactory.keys()
        self.style_combo.addItems(styles)
        if current_style in styles:
            self.style_combo.setCurrentText(current_style)
        layout.addWidget(self.style_combo)

        self.lang_label = QLabel(tr.get('settings_lang_label', 'Interface Language:'))
        layout.addWidget(self.lang_label)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(available_langs)
        if current_ui_lang in available_langs:
            self.lang_combo.setCurrentText(current_ui_lang)
        layout.addWidget(self.lang_combo)

        self.default_check = QCheckBox(tr.get('settings_use_default_lib', 'Use default library'))
        self.default_check.setChecked(use_default)
        layout.addWidget(self.default_check)

        self.fine_check = QCheckBox(tr.get('settings_fine_grained', 'Fine-grained replace'))
        self.fine_check.setChecked(fine_grain)
        layout.addWidget(self.fine_check)

        btn_layout = QHBoxLayout()
        self.apply_btn = QPushButton(tr.get('settings_apply_btn', 'Apply'))
        self.close_btn = QPushButton(tr.get('settings_close_btn', 'Close'))
        btn_layout.addStretch()
        btn_layout.addWidget(self.apply_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.apply_btn.clicked.connect(self.on_apply)
        self.close_btn.clicked.connect(self.reject)

    def retranslate(self, tr):
        self.tr = tr
        self.setWindowTitle(tr.get('settings_title', 'Program Settings'))
        self.style_label.setText(tr.get('settings_style_label', 'Interface Style:'))
        self.lang_label.setText(tr.get('settings_lang_label', 'Interface Language:'))
        self.default_check.setText(tr.get('settings_use_default_lib', 'Use default library'))
        self.fine_check.setText(tr.get('settings_fine_grained', 'Fine-grained replace'))
        self.apply_btn.setText(tr.get('settings_apply_btn', 'Apply'))
        self.close_btn.setText(tr.get('settings_close_btn', 'Close'))

    def on_apply(self):
        self.applied.emit(self.style_combo.currentText(),
                          self.lang_combo.currentText(),
                          self.default_check.isChecked(),
                          self.fine_check.isChecked())

class ReadOnlyColumnDelegate(QStyledItemDelegate):
    def createEditor(self, parent, option, index):
        if index.column() == 0:
            return None
        return QLineEdit(parent)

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

def ensure_directories_and_defaults():
    os.makedirs("ini", exist_ok=True)
    os.makedirs("lib", exist_ok=True)

    default_ini = os.path.join("ini", "~.ini")
    if not os.path.exists(default_ini):
        config = configparser.ConfigParser()
        config['Settings'] = {'language': 'zh_CN', 'auto_save': 'true', 'max_retries': '3'}
        config['Paths'] = {'data_dir': './data', 'output_dir': './output'}
        with open(default_ini, 'w', encoding='utf-8') as f:
            config.write(f)

    en_lib = os.path.join("lib", "en.lib")
    if not os.path.exists(en_lib):
        with open(en_lib, 'w', encoding='utf-8') as f:
            pass

    zh_lib = os.path.join("lib", "zh_CN.lib")
    if not os.path.exists(zh_lib):
        zh_content = (
            "# 界面翻译\n"
            "ui.select_ini = 选择.ini\n"
            "ui.browse = 浏览\n"
            "ui.enable_dict = 启用字典替换\n"
            "ui.save = 保存\n"
            "ui.settings = 设置\n"
            "ui.status_not_selected = -未选择-\n"
            "ui.current_selection = 当前选择\n"
            "ui.key_header = 键\n"
            "ui.value_header = 值\n"
            "ui.dialog_select = 请选择一个配置文件：\n"
            "ui.dialog_ok = 确定\n"
            "ui.settings_title = 程序设置\n"
            "ui.settings_style_label = 界面样式：\n"
            "ui.settings_lang_label = 界面语言：\n"
            "ui.settings_apply_btn = 应用\n"
            "ui.settings_close_btn = 关闭\n"
            "ui.settings_use_default_lib = 使用默认语言库\n"
            "ui.settings_fine_grained = 细粒度替换\n"
            "ui.confirm_save_title = 确认保存\n"
            "ui.confirm_save_message = 是否将修改保存到文件？\n"
            "ui.save_success_title = 保存成功\n"
            "ui.save_success_message = 配置已保存。\n"
            "ui.file_modified_title = 文件已被修改\n"
            "ui.file_modified_message = 文件 {name} 已在外部被修改。\\n您有未保存的修改，是否放弃这些修改并重新加载文件？\n"
            "ui.non_standard_title = 提示\n"
            "ui.non_standard_message = 该文件不是标准 INI 格式，将以纯文本方式显示，不可编辑。\n"
            "\n"
            "# 关键词翻译\n"
            "Settings = 设置\n"
            "Paths = 路径\n"
            "language = 语言\n"
            "auto_save = 自动保存\n"
            "max_retries = 最大重试次数\n"
            "data_dir = 数据目录\n"
            "output_dir = 输出目录\n"
        )
        with open(zh_lib, 'w', encoding='utf-8') as f:
            f.write(zh_content)

#    generate_default_libs.generate_default_lib("zh_CN")

def load_ui_translations(lang):
    trans = {}
    path = os.path.join("lib", f"{lang}.lib")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and line.startswith('ui.'):
                    if '=' in line:
                        key, val = line.split('=', 1)
                        key = key.strip()[3:]
                        trans[key] = val.strip()
    return trans

def load_keyword_dict(lang):
    mapping = {}
    path = os.path.join("lib", f"{lang}.lib")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and not line.startswith('ui.'):
                    if '=' in line:
                        k, v = line.split('=', 1)
                        mapping[k.strip()] = v.strip()
    return mapping

def get_available_languages():
    if os.path.exists("lib"):
        return [f[:-4] for f in os.listdir("lib") if f.endswith(".lib")]
    return []

app = QApplication(sys.argv)

settings = load_app_settings()
current_style = settings.get('style', 'Fusion')
current_ui_lang = settings.get('ui_lang', 'en')
use_default_lib = settings.get('use_default_lib', False)
fine_grained_replace = settings.get('fine_grained', False)

if current_style in QStyleFactory.keys():
    app.setStyle(current_style)

ensure_directories_and_defaults()

ui_trans = {}
keyword_dict = {}
enable_replace = False
is_raw_mode = False

def apply_ui_language(lang):
    global ui_trans
    ui_trans = load_ui_translations(lang)
    reload_btn.setText(ui_trans.get('select_ini', 'Select .ini'))
    browse_btn.setText(ui_trans.get('browse', 'Browse'))
    dict_checkbox.setText(ui_trans.get('enable_dict', 'Enable Dictionary'))
    save_btn.setText(ui_trans.get('save', 'Save'))
    settings_btn.setText(ui_trans.get('settings', 'Settings'))
    if not selected_path:
        status_label.setText(ui_trans.get('status_not_selected', '- Not selected -'))
    else:
        status_label.setText(f"{ui_trans.get('current_selection', 'Current selection')}: {selected_path}")
    tree.setHeaderLabels([
        ui_trans.get('key_header', 'Key'),
        ui_trans.get('value_header', 'Value')
    ])

def get_display_text(key):
    if not enable_replace:
        return key
    merged_dict = {}
    if use_default_lib:
        def_path = os.path.join("Def_lib", f"def_{current_ui_lang}.lib")
        default_dict = load_dict_from_file(def_path)
        merged_dict.update({k.lower(): v for k, v in default_dict.items()})
    user_dict_lower = {k.lower(): v for k, v in keyword_dict.items()}
    merged_dict.update(user_dict_lower)

    if key.lower() in merged_dict:
        return merged_dict[key.lower()]

    if fine_grained_replace:
        result = fine_grained_translate(key, merged_dict, lang=current_ui_lang)
        if result is not None:
            return result
    return key

selected_path = None
config = configparser.ConfigParser()
unsaved_changes = False

window = QWidget()
window.setWindowTitle("ini_info")
window.resize(550, 420)

transparent_pixmap = QPixmap(1, 1)
transparent_pixmap.fill(Qt.transparent)
window.setWindowIcon(QIcon(transparent_pixmap))

main_layout = QVBoxLayout()
main_layout.setContentsMargins(12, 12, 12, 12)
main_layout.setSpacing(8)

tree = QTreeWidget()
tree.setColumnCount(2)
tree.setHeaderLabels(["Key", "Value"])
tree.setRootIsDecorated(True)
tree.setAlternatingRowColors(True)
tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
tree.setItemDelegateForColumn(0, ReadOnlyColumnDelegate(tree))

reload_btn = QPushButton("Select .ini")
browse_btn = QPushButton("Browse")
dict_checkbox = QCheckBox("Enable Dictionary")
save_btn = QPushButton("Save")
settings_btn = QPushButton("Settings")

bottom_layout = QHBoxLayout()
bottom_layout.setSpacing(8)
bottom_layout.addWidget(reload_btn)
bottom_layout.addWidget(browse_btn)
bottom_layout.addWidget(dict_checkbox)
bottom_layout.addWidget(save_btn)
bottom_layout.addWidget(settings_btn)
bottom_layout.addStretch()

status_label = QLabel("- Not selected -")

main_layout.addWidget(tree, 1)
main_layout.addLayout(bottom_layout)
main_layout.addWidget(status_label)
window.setLayout(main_layout)

apply_ui_language(current_ui_lang)
keyword_dict = load_keyword_dict(current_ui_lang)

# 文件监视器
file_watcher = QFileSystemWatcher()
if os.path.exists(SETTINGS_FILE):
    file_watcher.addPath(SETTINGS_FILE)

def show_raw_text(text):
    tree.blockSignals(True)
    tree.clear()
    tree.setColumnCount(1)
    tree.setHeaderLabels(["文件原始内容"])
    for line in text.splitlines():
        item = QTreeWidgetItem(tree)
        item.setText(0, line)
        item.setFlags(Qt.NoItemFlags)
    tree.blockSignals(False)

def populate_tree():
    tree.blockSignals(True)
    tree.clear()
    if not config.sections():
        ph = QTreeWidgetItem(tree)
        ph.setText(0, "-空-")
        ph.setFlags(Qt.NoItemFlags)
        ph.setForeground(0, Qt.gray)
    else:
        tree.setColumnCount(2)
        tree.setHeaderLabels([
            ui_trans.get('key_header', 'Key'),
            ui_trans.get('value_header', 'Value')
        ])
        for sec in config.sections():
            sec_item = QTreeWidgetItem(tree)
            sec_item.setData(0, Qt.UserRole, sec)
            display_sec = get_display_text(sec)
            sec_item.setText(0, f"[{display_sec}]")
            sec_item.setFlags(sec_item.flags() & ~Qt.ItemIsEditable)
            fnt = sec_item.font(0)
            fnt.setBold(True)
            sec_item.setFont(0, fnt)
            for k, v in config.items(sec):
                child = QTreeWidgetItem(sec_item)
                child.setData(0, Qt.UserRole, k)
                child.setText(0, get_display_text(k))
                child.setText(1, v)
                child.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
    tree.blockSignals(False)
    tree.expandAll()

def on_item_changed(item, column):
    global unsaved_changes
    if not selected_path or is_raw_mode:
        return
    par = item.parent()
    if par is None:
        return
    sec = par.data(0, Qt.UserRole) or par.text(0).strip('[]')
    key = item.data(0, Qt.UserRole) or item.text(0)
    val = item.text(1)
    if config.has_section(sec):
        config.set(sec, key, val)
        unsaved_changes = True

def save_changes():
    global unsaved_changes
    if not unsaved_changes or not selected_path:
        return
    title = ui_trans.get('confirm_save_title', 'Confirm Save')
    msg = ui_trans.get('confirm_save_message', 'Save changes to file?')
    if QMessageBox.question(window, title, msg,
                            QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
        if selected_path in file_watcher.files():
            file_watcher.removePath(selected_path)
        with open(selected_path, 'w', encoding='utf-8') as f:
            config.write(f)
        unsaved_changes = False
        title_ok = ui_trans.get('save_success_title', 'Save Successful')
        msg_ok = ui_trans.get('save_success_message', 'Configuration saved.')
        QMessageBox.information(window, title_ok, msg_ok)
        file_watcher.addPath(selected_path)

def on_dict_toggle(state):
    global enable_replace
    if is_raw_mode:
        return
    enable_replace = (state == Qt.Checked)
    populate_tree()

def load_ini_file(file_path):
    global selected_path, config, unsaved_changes, is_raw_mode
    if not file_path:
        return

    if selected_path and selected_path in file_watcher.files():
        file_watcher.removePath(selected_path)

    raw_text = ""
    try:
        with open(file_path, 'rb') as f_raw:
            raw_bytes = f_raw.read()
            if raw_bytes.startswith(b'\xff\xfe'):
                raw_text = raw_bytes.decode('utf-16-le', errors='replace')
            elif raw_bytes.startswith(b'\xfe\xff'):
                raw_text = raw_bytes.decode('utf-16-be', errors='replace')
            else:
                raw_text = raw_bytes.decode('utf-8', errors='replace')
    except Exception:
        raw_text = "[无法读取文件原始内容]"

    encodings = ['utf-8', 'utf-16', 'gbk', 'latin-1']
    parsed = False
    for enc in encodings:
        try:
            new_cfg = configparser.ConfigParser()
            new_cfg.read(file_path, encoding=enc)
            if new_cfg.sections():
                config = new_cfg
                selected_path = file_path
                parsed = True
                break
        except (UnicodeDecodeError, configparser.Error):
            continue

    if parsed:
        is_raw_mode = False
        dict_checkbox.setEnabled(True)
        unsaved_changes = False
        status_label.setText(f"{ui_trans.get('current_selection', 'Current selection')}: {selected_path}")
        populate_tree()
        file_watcher.addPath(file_path)
    else:
        is_raw_mode = True
        config = configparser.ConfigParser()
        dict_checkbox.setChecked(False)
        dict_checkbox.setEnabled(False)
        title = ui_trans.get('non_standard_title', 'Notice')
        msg = ui_trans.get('non_standard_message',
                           'Not a standard INI file. Displaying as plain text (read-only).')
        QMessageBox.information(window, title, msg)
        selected_path = file_path
        unsaved_changes = False
        status_label.setText(f"{ui_trans.get('current_selection', 'Current selection')}: {selected_path}")
        show_raw_text(raw_text)
        file_watcher.addPath(file_path)

def on_file_changed_externally(path):
    global unsaved_changes, current_ui_lang, keyword_dict, ui_trans, use_default_lib, fine_grained_replace
    if path == SETTINGS_FILE:
        new_settings = load_app_settings()
        new_style = new_settings.get('style', 'Fusion')
        if new_style in QStyleFactory.keys() and new_style != app.style().objectName():
            app.setStyle(new_style)
        new_lang = new_settings.get('ui_lang', 'en')
        if new_lang != current_ui_lang:
            current_ui_lang = new_lang
            apply_ui_language(current_ui_lang)
            keyword_dict = load_keyword_dict(current_ui_lang)
        use_default_lib = new_settings.get('use_default_lib', False)
        fine_grained_replace = new_settings.get('fine_grained', False)
        if selected_path and not is_raw_mode and enable_replace:
            populate_tree()
        return

    if path != selected_path:
        return
    if unsaved_changes:
        title = ui_trans.get('file_modified_title', 'File Modified')
        msg = ui_trans.get('file_modified_message',
                           'File {name} was modified externally.\nYou have unsaved changes. Discard and reload?')
        msg = msg.replace('{name}', os.path.basename(path))
        reply = QMessageBox.question(window, title, msg, QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        unsaved_changes = False
    try:
        file_watcher.blockSignals(True)
        load_ini_file(path)
    finally:
        file_watcher.blockSignals(False)

file_watcher.fileChanged.connect(on_file_changed_externally)

def reload_ini():
    dlg = IniSelector(
        parent=window,
        tr_select=ui_trans.get('dialog_select', 'Select a configuration file:'),
        tr_ok=ui_trans.get('dialog_ok', 'OK')
    )
    if dlg.exec_() == QDialog.Accepted:
        load_ini_file(dlg.selected_file)

def browse_ini():
    file_path, _ = QFileDialog.getOpenFileName(
        window,
        ui_trans.get('dialog_select', 'Select INI File'),
        "",
        "INI 文件 (*.ini)"
    )
    if file_path:
        load_ini_file(file_path)

def open_settings():
    global current_ui_lang, keyword_dict, ui_trans, use_default_lib, fine_grained_replace
    current_style_name = app.style().objectName()
    available_langs = get_available_languages()
    dlg = SettingsDialog(current_style_name, current_ui_lang, available_langs,
                         use_default_lib, fine_grained_replace, tr=ui_trans)

    def on_apply(new_style, new_lang, use_def, fine):
        if new_style in QStyleFactory.keys():
            app.setStyle(new_style)
        global current_ui_lang, keyword_dict, use_default_lib, fine_grained_replace
        need_refresh = False
        lang_changed = new_lang != current_ui_lang
        if lang_changed:
            current_ui_lang = new_lang
            apply_ui_language(current_ui_lang)
            keyword_dict = load_keyword_dict(current_ui_lang)
            need_refresh = True
        if use_default_lib != use_def or fine_grained_replace != fine:
            use_default_lib = use_def
            fine_grained_replace = fine
            need_refresh = True
        if need_refresh and enable_replace and not is_raw_mode:
            populate_tree()
        save_app_settings(new_style, current_ui_lang, use_default_lib, fine_grained_replace)
        if lang_changed:
            dlg.retranslate(ui_trans)

    dlg.applied.connect(on_apply)
    dlg.exec_()

tree.itemChanged.connect(on_item_changed)
reload_btn.clicked.connect(reload_ini)
browse_btn.clicked.connect(browse_ini)
dict_checkbox.stateChanged.connect(on_dict_toggle)
save_btn.clicked.connect(save_changes)
settings_btn.clicked.connect(open_settings)

window.show()
sys.exit(app.exec_())