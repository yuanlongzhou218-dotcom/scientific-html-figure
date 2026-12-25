"""将人工或助手标注的图形清单打包为离线编辑页。仅依赖 Python 3.9+ 标准库。"""
import argparse
import base64
import json
import math
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ValueError(message)


def pack(spec, out, image=None):
    d = json.loads(spec.read_text(encoding="utf-8-sig"))
    for key in ("width", "height"):
        check(type(d[key]) is int and 0 < d[key] <= 4096, key)
    ids = set()
    for n in d["nodes"]:
        key = n["id"]
        check(isinstance(key, str) and key and key not in ids, "对象 id 无效或重复")
        ids.add(key)
        check(n.get("shape", "box") in ("box", "ellipse", "text", "path", "crop"), key)
        check(all(isinstance(n[k], (float, int)) and math.isfinite(n[k]) for k in ("x","y","w","h")), key)
        check(n["w"] > 0 and n["h"] > 0, key)
        if n.get("shape") == "path":
            check(isinstance(n.get("path"), str) and n["path"], key)
        if n.get("shape") == "crop":
            check(image and len(n.get("crop", [])) == 4, "裁片需要 --image 和 crop")
    check(ids, "缺少对象")
    for e in d.get("edges", []):
        check(e["from"] in ids and e["to"] in ids, "连接线指向未知对象")
        check(e.get("end", "arrow") in ("arrow", "bar", "none"), "端点样式无效")
    d.pop("source", None)
    if image:
        data = image.read_bytes()
        check(data.startswith(b"\x89PNG\r\n\x1a\n"), "请提供 PNG")
        check([int.from_bytes(data[i:i+4], "big") for i in (16,20)] == [d["width"],d["height"]], "PNG 尺寸与清单不符")
        d["source"] = "data:image/png;base64," + base64.b64encode(data).decode()
    payload = json.dumps(d, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    template = (Path(__file__).resolve().parents[1]/"assets"/"editor.html").read_text(encoding="utf-8")
    with out.open("x", encoding="utf-8") as f:
        f.write(template.replace("__FIGURE__", payload))
    print(out, len(ids), "nodes", len(d.get("edges", [])), "edges")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--image", type=Path)
    pack(**vars(parser.parse_args()))
