import re

_ILLEGAL = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL",
             *(f"COM{i}" for i in range(1, 10)),
             *(f"LPT{i}" for i in range(1, 10))}

def sanitize_filename(name: str, max_len: int = 180) -> str:
    name = _ILLEGAL.sub("_", name)
    name = name.strip(" .")
    if len(name) > max_len:
        name = name[:max_len].rstrip(" .")
    if not name:
        name = "untitled"
    if name.upper() in _RESERVED:
        name = f"_{name}"
    return name
