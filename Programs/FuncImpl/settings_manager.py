import os
import configparser

SETTINGS_FILE = os.path.join("Users", "ini", "app_settings.ini")
MAX_RECENT = 5

def load_app_settings():
    if not os.path.exists(SETTINGS_FILE):
        return default_settings()
    cfg = configparser.ConfigParser()
    cfg.read(SETTINGS_FILE, encoding='utf-8')
    if 'UI' not in cfg:
        return default_settings()
    ui = cfg['UI']
    settings = {
        'style': ui.get('style', 'Fusion'),
        'ui_lang': ui.get('ui_lang', 'en'),
        'font_family': ui.get('font_family', 'Microsoft YaHei'),
        'font_size': int(ui.get('font_size', '9')),
        'use_default_lib': ui.getboolean('use_default_lib', True),
        'fine_grained': ui.getboolean('fine_grained', True),
        'show_nav': ui.getboolean('show_nav', True),
        'enable_dict': ui.getboolean('enable_dict', False),
        'dark_mode': ui.getboolean('dark_mode', False),
        'clean_backup': ui.getboolean('clean_backup', False),
        'enable_plugins': ui.getboolean('enable_plugins', False),
        'recent_files': []
    }
    if 'Recent' in cfg:
        settings['recent_files'] = [cfg['Recent'].get(f'file{i}') for i in range(1, MAX_RECENT+1) if cfg['Recent'].get(f'file{i}')]
    return settings

def default_settings():
    return {
        'style': 'Fusion',
        'ui_lang': 'en',
        'font_family': 'Segoe UI',
        'font_size': 9,
        'use_default_lib': True,
        'fine_grained': True,
        'show_nav': True,
        'dark_mode': False,
        'clean_backup': False,
        'enable_plugins': False,
        'recent_files': []
    }

def save_app_settings(settings, file_watcher=None):
    if file_watcher and SETTINGS_FILE in file_watcher.files():
        file_watcher.removePath(SETTINGS_FILE)
    cfg = configparser.ConfigParser()
    cfg['UI'] = {
        'style': settings['style'],
        'ui_lang': settings['ui_lang'],
        'font_family': settings['font_family'],
        'font_size': str(settings['font_size']),
        'use_default_lib': str(settings['use_default_lib']),
        'fine_grained': str(settings['fine_grained']),
        'show_nav': str(settings['show_nav']),
        'dark_mode': str(settings['dark_mode']),
        'clean_backup': str(settings['clean_backup']),
        'enable_plugins': str(settings.get('enable_plugins', False)),
    }
    cfg.add_section('Recent')
    for i, f in enumerate(settings.get('recent_files', [])[:MAX_RECENT]):
        cfg['Recent'][f'file{i+1}'] = f
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        cfg.write(f)
    if file_watcher:
        file_watcher.addPath(SETTINGS_FILE)

def load_bookmarks():
    """从 app_settings.ini 读取书签列表"""
    bookmarks = []
    if os.path.exists(SETTINGS_FILE):
        cfg = configparser.ConfigParser()
        cfg.read(SETTINGS_FILE, encoding='utf-8')
        if 'Bookmarks' in cfg:
            for key in cfg['Bookmarks']:
                path = cfg['Bookmarks'][key]
                if os.path.isdir(path):
                    bookmarks.append(path)
    return bookmarks

def save_bookmarks(bookmarks, file_watcher=None):
    """保存书签列表到 app_settings.ini，并自动管理文件监视器"""
    if file_watcher and SETTINGS_FILE in file_watcher.files():
        file_watcher.removePath(SETTINGS_FILE)
    cfg = configparser.ConfigParser()
    if os.path.exists(SETTINGS_FILE):
        cfg.read(SETTINGS_FILE, encoding='utf-8')
    if 'Bookmarks' in cfg:
        cfg.remove_section('Bookmarks')
    cfg.add_section('Bookmarks')
    for i, path in enumerate(bookmarks):
        cfg['Bookmarks'][f'bookmark{i+1}'] = path
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        cfg.write(f)
    if file_watcher:
        file_watcher.addPath(SETTINGS_FILE)

def load_plugins_state():
    """返回 {plugin_name: True/False}"""
    state = {}
    if os.path.exists(SETTINGS_FILE):
        cfg = configparser.ConfigParser()
        cfg.read(SETTINGS_FILE, encoding='utf-8')
        if 'Plugins' in cfg:
            for name, value in cfg['Plugins'].items():
                state[name] = value.lower() == 'true'
    return state

def save_plugins_state(state, file_watcher=None):
    if file_watcher and SETTINGS_FILE in file_watcher.files():
        file_watcher.removePath(SETTINGS_FILE)
    cfg = configparser.ConfigParser()
    if os.path.exists(SETTINGS_FILE):
        cfg.read(SETTINGS_FILE, encoding='utf-8')
    if 'Plugins' in cfg:
        cfg.remove_section('Plugins')
    cfg.add_section('Plugins')
    for name, enabled in state.items():
        cfg['Plugins'][name] = str(enabled)
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        cfg.write(f)
    if file_watcher:
        file_watcher.addPath(SETTINGS_FILE)