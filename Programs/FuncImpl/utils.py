import os
import re
import configparser
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QBrush

# ────────────── 字典加载与翻译核心 ──────────────

def load_dict_from_file(filepath):
    """从文件加载键值对字典（用于词库）"""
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
    """驼峰/下划线/连字符拆分"""
    s = re.sub(r'[_-]', ' ', key)
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', s)
    return s.split()

def rmm_tokenize(text, dictionary, max_word_len=15):
    """逆向最大匹配分词，将连体词切分为已知单词"""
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
    """智能翻译：匹配→驼峰→连体分词→逐个翻译"""
    words = split_key_into_words(key)
    if len(words) == 1 and words[0] == key:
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

def get_display_text(key, enable_replace, use_default_lib, fine_grained, lang, keyword_dict):
    """根据当前设置返回键的显示文本（供 populate_tree 使用）"""
    if not enable_replace:
        return key
    merged_dict = {}
    if use_default_lib:
        def_path = os.path.join("Users", "Def_lib", f"def_{lang}.lib")
        default_dict = load_dict_from_file(def_path)
        merged_dict.update({k.lower(): v for k, v in default_dict.items()})
    user_dict_lower = {k.lower(): v for k, v in keyword_dict.items()}
    merged_dict.update(user_dict_lower)

    if key.lower() in merged_dict:
        return merged_dict[key.lower()]

    if fine_grained:
        result = fine_grained_translate(key, merged_dict, lang=lang)
        if result is not None:
            return result
    return key

# ────────────── 界面语言加载 ──────────────

def load_ui_translations(lang):
    """加载 lib/{lang}.lib 中的 ui. 条目"""
    trans = {}
    path = os.path.join("Users", "lib", f"{lang}.lib")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and line.startswith('ui.'):
                    if '=' in line:
                        key, val = line.split('=', 1)
                        key = key.strip()[3:]   # 去掉 "ui." 前缀
                        trans[key] = val.strip()
    return trans

def load_keyword_dict(lang):
    """加载 lib/{lang}.lib 中非 ui. 的关键词（用于配置键翻译）"""
    mapping = {}
    path = os.path.join("Users", "lib", f"{lang}.lib")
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
    """扫描 Users/lib 文件夹，返回可用的语言列表（不含 .lib 扩展名）"""
    languages = []
    lib_dir = os.path.join("Users", "lib")
    if os.path.exists(lib_dir):
        for f in os.listdir(lib_dir):
            if f.endswith(".lib"):
                languages.append(f[:-4])
    return languages

# ────────────── 搜索与高亮 ──────────────

def search_and_highlight(tree, query, case_sensitive=False, use_regex=False):
    """在树中搜索匹配的节点并高亮。返回匹配数量。"""
    def clear_highlight(item):
        for col in range(item.columnCount()):
            item.setBackground(col, QColor(Qt.transparent))
            item.setForeground(col, QColor(Qt.black))
        for i in range(item.childCount()):
            clear_highlight(item.child(i))

    clear_highlight(tree.invisibleRootItem())
    if not query:
        tree.viewport().update()
        return 0

    count = 0
    flags = 0 if case_sensitive else re.IGNORECASE
    try:
        if use_regex:
            pattern = re.compile(query, flags)
        else:
            pattern = re.compile(re.escape(query), flags)
    except re.error:
        return 0

    def traverse(item):
        nonlocal count
        for col in range(item.columnCount()):
            text = item.text(col)
            if pattern.search(text):
                item.setBackground(col, QBrush(QColor("yellow")))
                count += 1
        for i in range(item.childCount()):
            traverse(item.child(i))

    traverse(tree.invisibleRootItem())
    tree.viewport().update()
    return count