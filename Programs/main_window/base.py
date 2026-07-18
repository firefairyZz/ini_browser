import os
from PyQt5.QtCore import QFileSystemWatcher
from Programs.FuncImpl.settings_manager import load_app_settings, save_app_settings
from Programs.FuncImpl.file_manager import FileManager
from Programs.FuncImpl.editor_actions import EditorActions

SETTINGS_FILE = os.path.join("Users", "ini", "app_settings.ini")

class BaseBrowser:
    def __init__(self):
        self.settings = load_app_settings()
        self.current_style = self.settings['style']
        self.current_ui_lang = self.settings['ui_lang']
        self.current_font = self.settings['font_family']
        self.current_font_size = self.settings['font_size']
        self.use_default_lib = self.settings['use_default_lib']
        self.fine_grained_replace = self.settings['fine_grained']
        self.show_nav = self.settings['show_nav']
        self.dark_mode = self.settings['dark_mode']
        self.clean_backup = self.settings['clean_backup']
        self.enable_plugins = self.settings.get('enable_plugins', False)
        self.recent_files = self.settings.get('recent_files', [])

        self.enable_dict = self.settings.get('enable_dict', False)
        self.enable_replace = self.enable_dict
        self.ui_trans = {}
        self.keyword_dict = {}
        self.plugins = []
        self.bookmarks = []

        self.file_watcher = QFileSystemWatcher()
        if os.path.exists(SETTINGS_FILE):
            self.file_watcher.addPath(SETTINGS_FILE)
        self.file_watcher.fileChanged.connect(self._on_file_watcher)

        self.file_mgr = FileManager(self)
        self.editor = EditorActions(self)

    def _on_file_watcher(self, path):
        if path == SETTINGS_FILE:
            self._reload_settings()
        else:
            self.file_mgr.on_file_changed_externally(path)

    def _reload_settings(self):
        new_settings = load_app_settings()
        self.current_style = new_settings['style']
        self.current_ui_lang = new_settings['ui_lang']
        self.current_font = new_settings['font_family']
        self.current_font_size = new_settings['font_size']
        self.use_default_lib = new_settings['use_default_lib']
        self.fine_grained_replace = new_settings['fine_grained']
        self.show_nav = new_settings['show_nav']
        self.dark_mode = new_settings['dark_mode']
        self.clean_backup = new_settings['clean_backup']
        self.enable_plugins = new_settings.get('enable_plugins', False)
        self.action_enable_plugins.setChecked(self.enable_plugins)
        self.recent_files = new_settings.get('recent_files', [])

    def _save_current_settings(self):
        settings = {
            'style': self.current_style,
            'ui_lang': self.current_ui_lang,
            'font_family': self.current_font,
            'font_size': self.current_font_size,
            'use_default_lib': self.use_default_lib,
            'fine_grained': self.fine_grained_replace,
            'show_nav': self.show_nav,
            'dark_mode': self.dark_mode,
            'clean_backup': self.clean_backup,
            'enable_plugins': self.enable_plugins,
            'recent_files': self.recent_files
        }
        save_app_settings(settings, self.file_watcher)

    def load_keyword_dict(self):
        from Programs.FuncImpl.utils import load_keyword_dict as load_kw
        return load_kw(self.current_ui_lang)