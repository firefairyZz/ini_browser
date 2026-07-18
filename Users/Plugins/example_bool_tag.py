# 插件：如果键名以 is_、has_、can_ 开头，或值为 true/false，则在键名后添加 (bool)
def translate(key, value, section):
    if key.startswith(('is_', 'has_', 'can_')) or value.lower() in ('true', 'false', 'yes', 'no'):
        return f"{key} (bool)"
    return key