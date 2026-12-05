#!/usr/bin/env python3
"""設定ファイルから Karabiner-Elements の設定を生成する。

使い方:
  # インポート用JSON (complex_modifications) を書き出す
  python3 build.py configs/macbook_split34.py --export dist/macbook_split34.json

  # karabiner.json の指定プロファイルに直接反映する (反映前にバックアップを作成)
  python3 build.py my_config.py --apply ~/.config/karabiner/karabiner.json --profile Split3x6

  # レイヤー表 (Markdown) を表示する
  python3 build.py configs/macbook_split34.py --layers-md
"""
import argparse
import datetime
import importlib.util
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karabiner_gen.build import Builder  # noqa: E402
from karabiner_gen.docs import layers_markdown  # noqa: E402


def load_config(path):
    path = os.path.abspath(os.path.expanduser(path))
    # 設定ファイルから configs/ の共通設定を import できるようにする
    sys.path.insert(0, os.path.dirname(path))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "configs"))
    spec = importlib.util.spec_from_file_location("karabiner_user_config", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def export(cfg, out):
    b = Builder(cfg)
    data = {"title": getattr(cfg, "TITLE", "Karabiner settings"), "rules": b.rules()}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote", out)


def apply(cfg, target, profile_name):
    target = os.path.expanduser(target)
    with open(target, encoding="utf-8") as f:
        data = json.load(f)
    profiles = [p for p in data["profiles"] if p["name"] == profile_name]
    if not profiles:
        sys.exit("profile not found: %s (%s)" % (profile_name, ", ".join(p["name"] for p in data["profiles"])))
    profile = profiles[0]

    b = Builder(cfg)
    cm = profile.setdefault("complex_modifications", {})
    cm["rules"] = b.rules()
    cm.setdefault("parameters", {}).update(b.profile_parameters())

    # DEVICES が設定されていればデバイスごとの Simple Modifications も反映する
    for dev in getattr(cfg, "DEVICES", []):
        ident = dev["identifiers"]
        existing = [d for d in profile.setdefault("devices", []) if d.get("identifiers") == ident]
        entry = existing[0] if existing else {"identifiers": ident}
        if not existing:
            profile["devices"].append(entry)
        entry["simple_modifications"] = [
            {"from": {"key_code": k} if isinstance(k, str) else k,
             "to": [v] if isinstance(v, dict) else [{"key_code": v}]}
            for k, v in dev["simple_modifications"].items()
        ]

    backup_dir = os.path.join(os.path.dirname(target), "automatic_backups")
    os.makedirs(backup_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(backup_dir, "karabiner_before_build_%s.json" % stamp)
    shutil.copy2(target, backup)

    tmp = target + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        f.write("\n")
    os.replace(tmp, target)
    n = sum(len(r["manipulators"]) for r in cm["rules"])
    print("applied %d rules / %d manipulators to profile '%s'" % (len(cm["rules"]), n, profile_name))
    print("backup:", backup)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--export", metavar="OUT.json")
    ap.add_argument("--apply", metavar="KARABINER_JSON")
    ap.add_argument("--profile", default=None)
    ap.add_argument("--layers-md", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    if a.export:
        export(cfg, a.export)
    if a.apply:
        apply(cfg, a.apply, a.profile or getattr(cfg, "PROFILE", "Default profile"))
    if a.layers_md:
        print(layers_markdown(cfg))
    if not (a.export or a.apply or a.layers_md):
        ap.print_help()


if __name__ == "__main__":
    main()
