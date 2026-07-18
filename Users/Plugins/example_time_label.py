# 插件：如果键名包含 time、date、timestamp，则在键名前添加 🕒
def translate(key, value, section):
    if any(word in key.lower() for word in ('time', 'date', 'timestamp')):
        return f"🕒 {key}"
    return key