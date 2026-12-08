"""設定 (configs/*.py) から Karabiner-Elements の complex_modifications を組み立てる。"""

from .keys import event


def _var(name, value, kind="variable_if"):
    return {"type": kind, "name": name, "value": value}


def _set(name, value):
    return {"set_variable": {"name": name, "value": value}}


def _from(key, optional=("any",)):
    f = {"pointing_button": key} if key.startswith("button") and key[6:].isdigit() else {"key_code": key}
    if optional:
        f["modifiers"] = {"optional": list(optional)}
    return f


def _split_value(value):
    """レイヤーの値を (出力イベント, optional修飾キー) に分ける。

    値は "?" のような表記、to イベントの dict、または
    {"to": 表記, "optional": [...]} の形で書ける。
    """
    if isinstance(value, dict) and "to" in value:
        return event(value["to"]), value.get("optional", ["any"])
    return event(value), ["any"]


class Builder:
    def __init__(self, cfg):
        self.cfg = cfg
        self.term = getattr(cfg, "TAPPING_TERM_MS", 150)
        self.thumbs = list(getattr(cfg, "LAYER_KEYS", []))
        self.hrm = dict(getattr(cfg, "HOME_ROW_MODS", {}))
        # 物理キー -> 論理キー。Simple Modifications を使わずに配列を変える場合に使う
        self.physical = dict(getattr(cfg, "PHYSICAL_KEYS", {}))
        self._inverse = {}
        for phys, logical in self.physical.items():
            self._inverse.setdefault(logical, phys)

    def phys(self, key):
        """設定に書いた論理キーを、実際に押される物理キーに変換する。"""
        if key in self._inverse:
            return self._inverse[key]
        if key in self.physical:
            raise ValueError("論理キー %r を出す物理キーがありません (PHYSICAL_KEYS を確認)" % key)
        return key

    def _f(self, key, optional=("any",)):
        return _from(self.phys(key), optional)

    # ---- 部品 -------------------------------------------------------------
    def _params(self, ms):
        return {
            "basic.to_if_alone_timeout_milliseconds": ms,
            "basic.to_if_held_down_threshold_milliseconds": ms,
        }

    def hold_var(self, thumb):
        return thumb["key"] + "_hold_down"

    def delayed_var(self, thumb):
        return thumb["key"] + "_delayed"

    def layer_conditions(self, active):
        """active: 押されている親指キーのインデックス集合。"""
        return [_var(self.hold_var(t), 1 if i in active else 0) for i, t in enumerate(self.thumbs)]

    def tap_hold(self, key, tap, hold, ms, conditions=None, optional=("any",)):
        """タップで tap、長押しで hold (Home Row Mods の基本形)。"""
        m = {"type": "basic", "from": self._f(key, optional)}
        if conditions:
            m["conditions"] = conditions
        m["parameters"] = self._params(ms)
        m["to_if_alone"] = [dict(tap, halt=True)]
        m["to_if_held_down"] = [dict(event(hold), halt=True)]
        m["to_delayed_action"] = {"to_if_canceled": [tap]}
        return m

    def simple(self, key, to, conditions=None, optional=("any",)):
        m = {"type": "basic", "from": self._f(key, optional), "to": [to]}
        if conditions:
            m["conditions"] = conditions
        return m

    # ---- ルール -----------------------------------------------------------
    def combos(self):
        """COMBOS = [(["s", "d"], "japanese_eisuu"), ...]

        COMBO_TERM_MS を書くと、同時押しとみなす間隔 (ms) を変えられる (Karabiner の既定は 50)。
        組ごとに変えたい場合は (keys, to, ms) の3要素で書く。
        """
        default_ms = getattr(self.cfg, "COMBO_TERM_MS", None)
        out = []
        for combo in getattr(self.cfg, "COMBOS", []):
            keys, to = combo[0], combo[1]
            ms = combo[2] if len(combo) > 2 else default_ms
            m = {
                "type": "basic",
                "from": {"simultaneous": [{"key_code": self.phys(k)} for k in keys],
                         "modifiers": {"optional": ["any"]}},
                "to": [event(to)],
            }
            if ms is not None:
                m["parameters"] = {"basic.simultaneous_threshold_milliseconds": ms}
            out.append(m)
        return out

    def trackpad(self):
        cond = [_var("multitouch_extension_finger_count_right_half_area", 0, "variable_unless")]
        return [self.simple(k, event(v), cond) for k, v in getattr(self.cfg, "TRACKPAD_KEYS", {}).items()]

    def thumb_block(self, i):
        """親指キー i のタップ/ホールド/ダブルタップ長押しリピート。"""
        t = self.thumbs[i]
        tap = event(t["tap"])
        others = [j for j in range(len(self.thumbs)) if j != i]
        out = []
        # 1) タップ直後にもう一度押した → タップ出力 (長押しでリピート)
        out.append({
            "type": "basic",
            "from": self._f(t["key"], optional=None),
            "conditions": [_var(self.delayed_var(t), 1)],
            "to": [_set(self.delayed_var(t), 0), tap],
        })
        # 2) 通常の押下 → ホールド中はレイヤー、単独ならタップ出力
        out.append({
            "type": "basic",
            "from": self._f(t["key"]),
            "conditions": [_var(self.delayed_var(t), 0)] + [_var(self.hold_var(self.thumbs[j]), 0) for j in others],
            "to": [_set(self.delayed_var(t), 1), _set(self.hold_var(t), 1)],
            "to_if_alone": [tap],
            "to_after_key_up": [_set(self.hold_var(t), 0)],
            "to_delayed_action": {
                "to_if_invoked": [_set(self.delayed_var(t), 0)],
                "to_if_canceled": [_set(self.delayed_var(t), 0)],
            },
        })
        # 3) このキーを押している間に他の親指キー → 両方ホールド (TRI_LAYER)
        for j in others:
            o = self.thumbs[j]
            out.append({
                "type": "basic",
                "from": self._f(o["key"]),
                "conditions": self.layer_conditions({i}),
                "to": [_set(self.hold_var(o), 1)],
                "to_if_alone": [event(o["tap"])],
                "to_after_key_up": [_set(self.hold_var(o), 0)],
            })
        return out

    def layer_keys(self, layer_name, active):
        cond = self.layer_conditions(active)
        out = []
        for key, value in self.cfg.LAYERS[layer_name].items():
            to, optional = _split_value(value)
            if key in self.hrm:
                out.append(self.tap_hold(key, to, self.hrm[key], self.term, cond, optional))
            else:
                out.append(self.simple(key, to, cond, optional))
        return out

    def home_row_mods(self):
        overrides = getattr(self.cfg, "HOME_ROW_MODS_TERM_MS", {})
        return [self.tap_hold(k, {"key_code": k}, mod, overrides.get(k, self.term))
                for k, mod in self.hrm.items()]

    def mod_taps(self):
        """タップで元のキー (または指定したキー)、押しっぱなしで修飾キー (タイマーなし)。

        MOD_TAP_KEYS = {"tab": "left_command"}                         # タップで tab
        MOD_TAP_KEYS = {"spacebar": ("left_command", "return_or_enter")}  # タップで Return
        """
        out = []
        for key, value in getattr(self.cfg, "MOD_TAP_KEYS", {}).items():
            hold, tap = value if isinstance(value, (tuple, list)) else (value, key)
            out.append({"type": "basic", "from": self._f(key), "to": [event(hold)],
                        "to_if_alone": [event(tap)]})
        return out

    def rules(self):
        """Karabiner は上から順に最初に一致した設定を使うので、順番に意味がある。"""
        tag = getattr(self.cfg, "TAG", "")
        rules = []

        def add(desc, manips):
            if manips:
                rules.append({"description": desc + tag, "manipulators": manips})

        add("Combo: 同時押し", self.combos())
        add("Trackpad: 右半分に触れている間のマウス操作", self.trackpad())
        layers = []
        for i, t in enumerate(self.thumbs):
            layers += self.thumb_block(i)
            layers += self.layer_keys(t["layer"], {i})
        tri = getattr(self.cfg, "TRI_LAYER", None)
        if tri:
            layers += self.layer_keys(tri, set(range(len(self.thumbs))))
        add("Layers: 親指キーのタップ/ホールドとレイヤー", layers)
        add("Home Row Mods", self.home_row_mods())
        add("Mod-Tap: タップで元のキー、ホールドで修飾キー", self.mod_taps())
        add("Remap: 物理キーの入れ替え", [
            {"type": "basic", "from": _from(phys), "to": [event(logical)]}
            for phys, logical in self.physical.items()
        ])
        return rules

    def profile_parameters(self):
        return {"basic.to_delayed_action_delay_milliseconds": getattr(self.cfg, "DOUBLE_TAP_MS", 200)}
