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
