"""MacBook (JIS配列) を 34キーの左右分割キーボードとして使う設定。

    左手 15キー           (使わない列)     右手 15キー
    Q W E R T              Y U           I O P @ [      ->  Y U I O P
    A S D F G              H J           K L ; : ]      ->  H J K L -
    Z X C V B              N M           , . / ろ 右Shift ->  N M , . /
    親指: 英数        スペース        かな      右⌘
          BS/数字    Return/⌘長押し   Tab/⌘長押し  Space/記号

右手を2列右にずらすことで、両手の間隔が広がり、分割キーボードに近い姿勢で打てます。
数値はすべてこのファイルで調整できます。変更したら build.py で再生成してください。
"""

TITLE = "MacBook JIS 34-key split (by Leo_keeb)"
TAG = " (MacBook JIS 34-key split)"
PROFILE = "Split34"

# ---- タイミング ---------------------------------------------------------------
# 長押し判定の時間 (ms)。短いほど修飾キー/レイヤーが出やすく、長いほど誤爆しにくい
TAPPING_TERM_MS = 150
# 親指キーを「タップ → すぐ長押し」したときにタップ出力をリピートさせる猶予 (ms)
DOUBLE_TAP_MS = 200

# ---- 配列: 物理キー -> 論理キー ------------------------------------------------
# 以降の設定は、ここで入れ替えた後の「論理キー」で書く
PHYSICAL_KEYS = {
    "i": "y", "o": "u", "p": "i", "open_bracket": "o", "close_bracket": "p",
    "k": "h", "l": "j", "semicolon": "k", "quote": "l", "backslash": "hyphen",
    "comma": "n", "period": "m", "slash": "comma", "international1": "period", "right_shift": "slash",
}

# ---- 同時押し (Combo) ----------------------------------------------------------
COMBOS = [
    (["s", "d"], "japanese_eisuu"),   # S+D で英数
    (["k", "l"], "japanese_kana"),    # K+L でかな
]
# 同時押しとみなす間隔 (ms)。書かなければ Karabiner の既定 50ms。
# 組ごとに変える場合は (["s", "d"], "japanese_eisuu", 40) のように3つ目に書く
# COMBO_TERM_MS = 50

# ---- トラックパッドの右半分に指を置いている間だけ有効なマウス操作 ------------------
TRACKPAD_KEYS = {
    "j": "button1", "i": "button2", "u": "button3",   # 左クリック / 右クリック / 中クリック
    "h": "wheel:-32", "n": "wheel:32",                # スクロール
    "o": "ctrl+up_arrow",                             # Mission Control
    "v": "cmd+[", "b": "cmd+]",                       # 戻る / 進む
}

# ---- 親指キー: タップで tap、長押しで layer ---------------------------------------
LAYER_KEYS = [
    {"key": "right_command", "label": "右⌘", "tap": "spacebar", "layer": "symbol"},
    {"key": "japanese_eisuu", "label": "英数", "tap": "delete_or_backspace", "layer": "number"},
]
# 両方の親指キーを長押ししたときのレイヤー
TRI_LAYER = "function"

# ---- レイヤー ------------------------------------------------------------------
# 値は "?" のような文字 (US配列として出力)、"page_up" などのキー名、
# "cmd+[" のような修飾キー付き、"media:volume_increment" などで書ける (karabiner_gen/keys.py)
LAYERS = {
    "symbol": {
        "q": "?", "w": '"', "e": "!", "r": "page_up", "t": "~",
        "u": "home", "i": "up_arrow", "o": "end", "p": "%",
        "a": "@", "s": "'", "d": "$", "f": "page_down", "g": "`",
        "h": "#", "j": "left_arrow", "k": "down_arrow", "l": "right_arrow", "hyphen": "_",
        "z": "escape", "c": "^", "v": "|", "b": "\\",
        "n": "&", "m": "media:rewind", "comma": "media:play_or_pause", "period": "media:fast_forward",
    },
    "number": {
        "q": "6", "w": "7", "e": "8", "r": "9", "t": "0",
        "y": "/", "u": "-", "i": "(", "o": ")", "p": ";",
        "a": "1", "s": "2", "d": "3", "f": "4", "g": "5",
        "h": "*", "j": "+", "k": "[", "l": "]", "hyphen": ":",
        "b": "=",
        "n": ",", "m": ".", "comma": "{", "period": "}",
    },
    "function": {
        "q": "f6", "w": "f7", "e": "f8", "r": "f9", "t": "f10",
        "y": "media:display_brightness_decrement", "u": "media:display_brightness_increment",
        "i": "media:mute", "o": "media:volume_decrement", "p": "media:volume_increment",
        "a": "f1", "s": "f2", "d": "f3", "f": "f4", "g": "f5",
    },
}

# ---- Home Row Mods: 長押しで修飾キー ---------------------------------------------
# レイヤー中でも同じキーの長押しは修飾キーになる
HOME_ROW_MODS = {
    "s": "left_option", "d": "left_control", "f": "left_shift",
    "j": "right_shift", "k": "right_control", "l": "right_option",
}
# キーごとに判定時間を変えたい場合 (通常レイヤーのみ)。例: {"f": 100, "j": 100}
HOME_ROW_MODS_TERM_MS = {}

# ---- タップで元のキー、押しっぱなしで修飾キー ---------------------------------------
# (長押し, タップ) の組。値を "left_command" だけにするとタップで元のキー
MOD_TAP_KEYS = {
    "spacebar": ("left_command", "return_or_enter"),   # スペースキー: タップで Return
    "japanese_kana": ("left_command", "tab"),          # かな: タップで Tab
}
