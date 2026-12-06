"""設定からレイヤー表 (Markdown) を作る。README や記事に貼る用。"""

ROWS = [
    ["q", "w", "e", "r", "t", "", "y", "u", "i", "o", "p"],
    ["a", "s", "d", "f", "g", "", "h", "j", "k", "l", "hyphen"],
    ["z", "x", "c", "v", "b", "", "n", "m", "comma", "period", "slash"],
]
_LABEL = {"hyphen": "-", "comma": ",", "period": ".", "slash": "/"}


def _show(value):
    if isinstance(value, dict):
        value = value.get("to", value)
    if isinstance(value, dict):
        return "`" + ",".join("%s" % v for v in value.values()) + "`"
    s = str(value).replace("media:", "").replace("|", "\\|")
    if s == "`":
        return "&#96;"
    return s if len(s) <= 2 else "`%s`" % s


def layers_markdown(cfg):
    hrm = getattr(cfg, "HOME_ROW_MODS", {})
    thumbs = getattr(cfg, "LAYER_KEYS", [])
    names = [(t["layer"], "%s 長押し" % t.get("label", t["key"])) for t in thumbs]
    if getattr(cfg, "TRI_LAYER", None):
        names.append((cfg.TRI_LAYER, " + ".join(t.get("label", t["key"]) for t in thumbs) + " 長押し"))
    out = []
    for name, how in names:
        layer = cfg.LAYERS[name]
        out.append("#### %s（%s）\n" % (name, how))
        header = [_LABEL.get(k, k) if k else "" for k in ROWS[0]]
        out.append("| " + " | ".join(" " for _ in header) + " |")
        out.append("|" + "---|" * len(header))
        for row in ROWS:
            cells = []
            for k in row:
                if not k:
                    cells.append("")
                elif k in layer:
                    c = _show(layer[k])
                    if k in hrm:
                        c += "<br><sub>%s</sub>" % hrm[k].replace("left_", "").replace("right_", "")
                    cells.append(c)
                else:
                    cells.append("·")
            out.append("| " + " | ".join(cells) + " |")
        out.append("")
    return "\n".join(out)


# ---- Keyboard Layout Editor (keyboard-layout-editor.com) 用の Raw data ----------------
# 凡例の位置: 中央=通常の文字, 左下(青)=数字レイヤー, 右下(赤)=記号レイヤー,
#             右上(緑)=両方長押しのレイヤー, 下中央(灰)=長押しの修飾キー
_C_BASE, _C_NUM, _C_SYM, _C_FN, _C_MOD = "#dedede", "#4579ff", "#ff4563", "#35c46a", "#808080"
_GLYPH = {
    "page_up": "⇞", "page_down": "⇟", "home": "Home", "end": "End",
    "up_arrow": "↑", "down_arrow": "↓", "left_arrow": "←", "right_arrow": "→",
    "escape": "⎋", "spacebar": "␣", "delete_or_backspace": "⌫", "return_or_enter": "⏎", "tab": "⇥",
    "left_command": "⌘", "right_command": "⌘", "left_shift": "⇧", "right_shift": "⇧",
    "left_option": "⌥", "right_option": "⌥", "left_control": "⌃", "right_control": "⌃",
    "media:rewind": "|◀◀", "media:play_or_pause": "▶||", "media:fast_forward": "▶▶|",
    "media:mute": "Mute", "media:volume_decrement": "Vol-", "media:volume_increment": "Vol+",
    "media:display_brightness_decrement": "Bri-", "media:display_brightness_increment": "Bri+",
}
_LETTER = {"hyphen": "-", "comma": ",", "period": ".", "slash": "/"}


def _glyph(value):
    if isinstance(value, dict):
        value = value.get("to", "")
    if not isinstance(value, str):
        return "?"
    if value in _GLYPH:
        return _GLYPH[value]
    if len(value) > 1 and value[0] == "f" and value[1:].isdigit():
        return value.upper()
    return value


def _q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def kle(cfg):
    """34キー配列を Keyboard Layout Editor の Raw data として返す。"""
    thumbs = getattr(cfg, "LAYER_KEYS", [])
    layer_of = {t["layer"]: i for i, t in enumerate(thumbs)}
    num = cfg.LAYERS.get(thumbs[1]["layer"], {}) if len(thumbs) > 1 else {}
    sym = cfg.LAYERS.get(thumbs[0]["layer"], {}) if thumbs else {}
    fn = cfg.LAYERS.get(getattr(cfg, "TRI_LAYER", ""), {})
    hrm = getattr(cfg, "HOME_ROW_MODS", {})
    colors = "\\n".join([_C_BASE, _C_NUM, _C_FN, _C_SYM, "", "", "", "", "", "", _C_MOD])

    def key(k):
        legends = [""] * 11
        legends[9] = _LETTER.get(k, k.upper())
        if k in num:
            legends[1] = _glyph(num[k])
        if k in fn:
            legends[2] = _glyph(fn[k])
        if k in sym:
            legends[3] = _glyph(sym[k])
        if k in hrm:
            legends[10] = _GLYPH.get(hrm[k], "")
        return _q("\n".join(legends).rstrip("\n"))

    rows = [
        (1.0, ["q", "w", "e", "r", "t"], ["y", "u", "i", "o", "p"]),
        (1.25, ["a", "s", "d", "f", "g"], ["h", "j", "k", "l", "hyphen"]),
        (1.75, ["z", "x", "c", "v", "b"], ["n", "m", "comma", "period", "slash"]),
    ]
    out = []
    for i, (x, left, right) in enumerate(rows):
        head = '{x:%g,c:"#191919",t:"%s",p:"FLAT",a:4}' % (x, colors) if i == 0 else "{x:%g}" % x
        items = [head] + [key(k) for k in left] + ["{x:2}"] + [key(k) for k in right]
        out.append("[" + ",".join(items) + "]")

    # 親指の段
    mod_taps = getattr(cfg, "MOD_TAP_KEYS", {})
    by_key = {t["key"]: t for t in thumbs}
    thumb_items = []
    for phys, width in getattr(cfg, "DIAGRAM_THUMBS", []):
        if phys in by_key:
            t = by_key[phys]
            color = _C_SYM if layer_of[t["layer"]] == 0 else _C_NUM
            thumb_items.append('{t:"%s\\n%s",w:%g}' % (_C_BASE, color, width))
            thumb_items.append(_q("\n●\n\n\n\n\n" + _glyph(t["tap"])))
        elif phys in mod_taps:
            v = mod_taps[phys]
            hold, tap = v if isinstance(v, (tuple, list)) else (v, phys)
            thumb_items.append('{t:"%s\\n%s",w:%g}' % (_C_BASE, _C_MOD, width))
            thumb_items.append(_q("\n%s\n\n\n\n\n%s" % (_glyph(hold), _glyph(tap))))
    if thumb_items:
        out.append('[{x:3.25,a:5},' + ",".join(thumb_items) + "]")
    return ",\n".join(out)
