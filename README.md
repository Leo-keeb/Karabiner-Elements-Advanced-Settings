# Karabiner-Elements Advanced Settings

MacBook の内蔵キーボード（JIS配列）を、**34キーの左右分割キーボード**のように使うための Karabiner-Elements 設定です。

- 右手を2列右にずらして、両手の間隔を広げる
- 親指キーのタップ/長押しで Space・Backspace・Return・Tab と記号・数字・ファンクションのレイヤーを切り替える
- ホームポジションのキーを長押しすると修飾キーになる（Home Row Mods）
- 同時押しで英数/かなを切り替える（Combo）
- トラックパッドの右半分に指を置いている間は、キーでクリックやスクロールができる

設定はすべて Python の設定ファイル 1つにまとまっていて、タイミングやレイヤーの中身を書き換えてから再生成するだけで微調整できます。

## すぐ試す（インポート）

1. [`dist/macbook_jis_split34.json`](dist/macbook_jis_split34.json) を `~/.config/karabiner/assets/complex_modifications/` に置く
2. Karabiner-Elements の **Complex Modifications → Add predefined rule** から有効にする

記号は US 配列として出力するので、Karabiner-Elements の **Virtual Keyboard → Keyboard type を ANSI** にしてください（`--apply` で新しく作ったプロファイルは ANSI になります）。

Simple Modifications の事前設定は不要です（配列の入れ替えもこのルールに含まれています）。新しいプロファイルを作ってから試すと、元の設定に簡単に戻せます。

## 配列

![34キー配列](docs/layout.png)

- 左下の青：数字レイヤー（英数を長押し）
- 右下の赤：記号レイヤー（右⌘を長押し）
- 右上の緑：ファンクションレイヤー（英数と右⌘を両方長押し）
- 下の灰色：長押ししたときの修飾キー

数字は左手にテンキーの並び（W E R / S D F / X C V = 7 8 9 / 4 5 6 / 1 2 3）で、F1〜F9も同じ位置です。記号や計算記号は頭文字で覚えられるように置いています（@=A、?=Q、!=E、'=S、"=W、$=D、#=H、&=N、%=P、|=V、\=B、~=T、`=G、^=C、/=Q (Quotient)、*=T (Times)、+=A (Add)、0=Z (Zero)）。

図の元データ [`docs/layout.kle.txt`](docs/layout.kle.txt) は `python3 build.py configs/macbook_jis_split34.py --kle` で設定から作れます。[Keyboard Layout Editor](http://www.keyboard-layout-editor.com/) の Raw data に貼り付けると表示・編集できます。

MacBook の物理キーとの対応は次のとおりです。

```
物理      Q W E R T   (Y U)   I O P @ [
          A S D F G   (H J)   K L ; : ]
          Z X C V B   (N M)   , . / ろ 右Shift
↓
論理      Q W E R T           Y U I O P
          A S D F G           H J K L -
          Z X C V B           N M , . /
```

| 物理キー | タップ | 長押し |
|---|---|---|
| 英数 | Backspace | 数字レイヤー |
| スペース | Return | ⌘ |
| かな | Tab | ⌘ |
| 右⌘ | Space | 記号レイヤー |

- 英数と右⌘を両方長押しすると、ファンクション・メディアキーのレイヤーになります。
- 英数・右⌘は「タップしてすぐ長押し」で、Backspace / Space を連続入力できます。
- 同時押し: `S + D` で英数、`K + L` でかな。
- ( ) の列（Y U / H J / N M）は使いません。

## レイヤー

表は論理キーの位置です。下段の小さい文字は、長押ししたときの修飾キーです（レイヤー中も有効）。

#### symbol（右⌘ 長押し）

|   |   |   |   |   |   |   |   |   |   |   |
|---|---|---|---|---|---|---|---|---|---|---|
| ? | " | ! | `page_up` | ~ |  | · | `home` | `up_arrow` | `end` | % |
| @ | '<br><sub>option</sub> | $<br><sub>control</sub> | `page_down`<br><sub>shift</sub> | &#96; |  | # | `left_arrow`<br><sub>shift</sub> | `down_arrow`<br><sub>control</sub> | `right_arrow`<br><sub>option</sub> | _ |
| `escape` | · | ^ | \| | \ |  | & | `rewind` | `play_or_pause` | `fast_forward` | · |

#### number（英数 長押し）

|   |   |   |   |   |   |   |   |   |   |   |
|---|---|---|---|---|---|---|---|---|---|---|
| / | 7 | 8 | 9 | * |  | · | · | ( | ) | ; |
| + | 4<br><sub>option</sub> | 5<br><sub>control</sub> | 6<br><sub>shift</sub> | - |  | · | · | [<br><sub>control</sub> | ]<br><sub>option</sub> | : |
| 0 | 1 | 2 | 3 | = |  | , | . | { | } | · |

#### function（右⌘ + 英数 長押し）

|   |   |   |   |   |   |   |   |   |   |   |
|---|---|---|---|---|---|---|---|---|---|---|
| · | f7 | f8 | f9 | · |  | `display_brightness_decrement` | `display_brightness_increment` | `mute` | `volume_decrement` | `volume_increment` |
| · | f4<br><sub>option</sub> | f5<br><sub>control</sub> | f6<br><sub>shift</sub> | `f11` |  | · | · | · | · | · |
| `f10` | f1 | f2 | f3 | `f12` |  | · | · | · | · | · |


## 微調整する

必要なのは macOS 標準の `python3` だけです。

```sh
git clone https://github.com/Leo-keeb/Karabiner-Elements-Advanced-Settings.git
cd Karabiner-Elements-Advanced-Settings

# 1. configs/macbook_jis_split34.py を編集する

# 2a. インポート用のJSONを作り直す
python3 build.py configs/macbook_jis_split34.py --export dist/macbook_jis_split34.json

# 2b. または karabiner.json のプロファイルに直接反映する（反映前に automatic_backups/ にバックアップを作成）
python3 build.py configs/macbook_jis_split34.py --apply ~/.config/karabiner/karabiner.json --profile Split34

# レイヤー表（Markdown）を表示する
python3 build.py configs/macbook_jis_split34.py --layers-md
```

`--apply` は指定したプロファイルの Complex Modifications を生成結果で**置き換えます**。他のプロファイルはそのままです。

### よく調整する項目

| 設定 | 意味 | 初期値 |
|---|---|---|
| `TAPPING_TERM_MS` | 長押しと判定するまでの時間（ms）。短いと修飾キー・レイヤーが出やすく、長いと誤爆しにくい | 150 |
| `HOME_ROW_MODS_TERM_MS` | Home Row Mods のキーごとの判定時間。例: `{"f": 100, "j": 100}` | なし |
| `DOUBLE_TAP_MS` | 親指キーをタップしてから、長押しでリピートさせられる猶予（ms） | 200 |
| `PHYSICAL_KEYS` | 物理キー → 論理キーの入れ替え（配列） | 右手を2列右へ |
| `LAYERS` | 各レイヤーで出すキー | |
| `HOME_ROW_MODS` | 長押しで修飾キーになるキー | S D F / J K L |
| `COMBOS` | 同時押し | S+D, K+L |

レイヤーの値は `"?"` のような文字（US配列として出力）、`"page_up"` のようなキー名、`"cmd+["` のような修飾キー付き、`"media:volume_increment"` のような音量・再生キーで書けます。詳しくは [`karabiner_gen/keys.py`](karabiner_gen/keys.py) を見てください。

### 自分用の設定を分ける

公開版を読み込んで、違うところだけ上書きする設定ファイルを別の場所に置けます。`my_config.py` は `.gitignore` に入っています。

```python
# ~/.config/karabiner/my_config.py
from macbook_jis_split34 import *

PROFILE = "Default profile"
HOME_ROW_MODS_TERM_MS = {"f": 100, "j": 100}
PHYSICAL_KEYS = dict(PHYSICAL_KEYS, backslash="return_or_enter", return_or_enter="hyphen")
```

```sh
python3 build.py ~/.config/karabiner/my_config.py --apply ~/.config/karabiner/karabiner.json
```

## ファイル構成

| パス | 内容 |
|---|---|
| `configs/macbook_jis_split34.py` | 設定ファイル（ここを編集する） |
| `dist/macbook_jis_split34.json` | インポート用に生成したJSON |
| `build.py` | 生成スクリプト |
| `karabiner_gen/` | 生成処理の本体 |
| `templates/` | Home Row Mods / TapHold / Combo の単体テンプレート（[説明](templates/README.md)） |
