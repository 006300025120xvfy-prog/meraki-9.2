# DRAW LINE RUN - 素材マニフェスト生成
# 使い方: ゲームのフォルダ（index.html がある場所）でこのファイルを実行
#   python make_manifest.py
# → assets-manifest.js ができます。素材を追加・移動したらもう一度実行してください。
import os, json, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp3", ".ogg", ".wav", ".m4a", ".mp4", ".webm"}
# 同じファイル名が複数のフォルダにあるとき、先に書いたフォルダを優先（従来の探索順と同じ）
PRIORITY = ["", "map", "map/landmark", "skin", "UI", "ui", "sound"]
SKIP_DIRS = {".git", "node_modules"}

found = {}   # ファイル名 -> 相対パス
dups = []

def rank(rel_dir):
    return PRIORITY.index(rel_dir) if rel_dir in PRIORITY else len(PRIORITY)

for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
    rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
    if rel_dir == ".": rel_dir = ""
    for fn in filenames:
        if os.path.splitext(fn)[1].lower() not in EXTS: continue
        rel = (rel_dir + "/" + fn) if rel_dir else fn
        if fn in found:
            old_dir = os.path.dirname(found[fn])
            dups.append((fn, found[fn], rel))
            if rank(rel_dir) >= rank(old_dir): continue
        found[fn] = rel

out = "// 自動生成: make_manifest.py（手で編集しないでください）\nwindow.DRAW_RUN_ASSETS = " + \
      json.dumps(dict(sorted(found.items())), ensure_ascii=False, indent=1) + ";\n"
with open(os.path.join(ROOT, "assets-manifest.js"), "w", encoding="utf-8") as f:
    f.write(out)
print("素材 %d 個を assets-manifest.js に書き出しました" % len(found))
for fn, a, b in dups:
    print("  注意: 同名ファイル %s  (%s と %s) → 優先順で1つだけ採用" % (fn, a, b))
