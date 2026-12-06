"""キー表記の解釈。

設定ファイルでは出力キーを短い文字列で書けるようにしている。

    "a" / "1" / "f5" / "page_up"   … key_code
    "?" "(" "{" など1文字の記号        … US配列(ANSI)での文字。Shiftが必要なら自動で付く
    "cmd+[" "ctrl+up_arrow"         … 修飾キー付き (cmd / ctrl / opt / shift, 左側のキー)
    "button1"                       … マウスボタン (pointing_button)
    "wheel:-32"                     … マウスホイール (vertical_wheel)
    "media:play_or_pause"           … consumer_key_code (音量・再生・輝度など)

文字列で書けないものは、Karabinerの to イベント(dict)をそのまま書いてもよい。
"""

# US(ANSI)配列: 文字 -> (key_code, shiftが必要か)
_ANSI = {}
for _k, _plain, _shifted in [
    ("grave_accent_and_tilde", "`", "~"),
    ("1", "1", "!"), ("2", "2", "@"), ("3", "3", "#"), ("4", "4", "$"),
    ("5", "5", "%"), ("6", "6", "^"), ("7", "7", "&"), ("8", "8", "*"),
    ("9", "9", "("), ("0", "0", ")"),
    ("hyphen", "-", "_"), ("equal_sign", "=", "+"),
    ("open_bracket", "[", "{"), ("close_bracket", "]", "}"),
    ("backslash", "\\", "|"), ("semicolon", ";", ":"), ("quote", "'", '"'),
    ("comma", ",", "<"), ("period", ".", ">"), ("slash", "/", "?"),
]:
    _ANSI[_plain] = (_k, False)
    _ANSI[_shifted] = (_k, True)

MODIFIER_ALIASES = {
    "cmd": "left_command", "command": "left_command",
    "ctrl": "left_control", "control": "left_control",
    "opt": "left_option", "option": "left_option", "alt": "left_option",
    "shift": "left_shift",
    "rcmd": "right_command", "rctrl": "right_control",
    "ropt": "right_option", "rshift": "right_shift",
}


def _base_event(token):
    """修飾キーを除いた1トークンを to イベントに変換する。"""
    if len(token) == 1 and token in _ANSI:
        code, shift = _ANSI[token]
        ev = {"key_code": code}
        return ev, (["left_shift"] if shift else [])
    if token.startswith("wheel:"):
        return {"mouse_key": {"vertical_wheel": int(token[6:])}}, []
    if token.startswith("hwheel:"):
        return {"mouse_key": {"horizontal_wheel": int(token[7:])}}, []
    if token.startswith("media:"):
        return {"consumer_key_code": token[6:]}, []
    if token.startswith("button") and token[6:].isdigit():
        return {"pointing_button": token}, []
    return {"key_code": token}, []


def event(spec):
    """出力キーの表記 (str か dict) を Karabiner の to イベント(dict)にする。"""
    if isinstance(spec, dict):
        return dict(spec)
    # "+" そのものや "cmd++" のように + を出したい場合に対応
    if spec == "+":
        parts = ["+"]
    elif spec.endswith("++"):
        parts = spec[:-2].split("+") + ["+"]
    else:
        parts = spec.split("+")
    *mods, last = parts
    ev, extra = _base_event(last)
    modifiers = [MODIFIER_ALIASES.get(m, m) for m in mods] + extra
    if modifiers:
        ev["modifiers"] = modifiers
    return ev
