"""将人工或助手标注的图形清单打包为离线编辑页。仅依赖 Python 3.9+ 标准库。"""
import argparse
import sys
import base64
import json
import math
from pathlib import Path

if __package__:
    from . import precision
else:
    # 安装自检以 -I 隔离运行，显式定位同目录的精绘模块。
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.dont_write_bytecode = True
    import precision


def check(condition, message):
    if not condition:
        raise ValueError(message)


def page(spec, image=None, selected=None):
    d = json.loads(spec.read_text(encoding="utf-8-sig"))
    for key in ("width", "height"):
        check(type(d[key]) is int and 0 < d[key] <= 4096, key)
    mode = d.setdefault("mode",selected or ("faithful" if image else "hybrid"))
    if selected:
        check(mode==selected or (selected=="faithful" and mode=="hybrid"),"模式与清单不一致，请按所选模式准备图层")
    if mode=="code":
        check(image is None,"纯代码模式不允许 --image")
        precision.check_code(d)
    check(mode in ("hybrid","code","faithful"), "未知重建模式")
    ids = set()
    for n in d["nodes"]:
        key = n["id"]
        check(isinstance(key, str) and key and key not in ids, "对象 id 无效或重复")
        ids.add(key)
        check(n.get("shape", "box") in ("box", "ellipse", "text", "path", "crop", "bitmap","detail"), key)
        if n.get("shape")=="detail":
            check(mode=="code","精绘组仅用于纯代码模式")
            precision.validate(n["parts"])
        check(all(isinstance(n[k], (float, int)) and math.isfinite(n[k]) for k in ("x","y","w","h")), key)
        check(n["w"] > 0 and n["h"] > 0, key)
        if n.get("asset") or n.get("shape")=="bitmap":
            check(mode!="code" and str(n.get("asset","")).startswith("data:image/png;base64,"),"分层位图需嵌入 PNG")
            check(base64.b64decode(n["asset"].split(",",1)[1],validate=True).startswith(b"\x89PNG\r\n\x1a\n"),key)
        if n.get("shape") == "path":
            check(isinstance(n.get("path"), str) and n["path"], key)
        if n.get("shape") == "crop":
            check(image and len(n.get("crop", [])) == 4, "裁片需要 --image 和 crop")
        if n.get("shape")=="crop" or "reference" in n:
            ref=n.get("reference",n)
            check(isinstance(ref,dict) and image, "参考蒙版需要原图")
            if "reference" in n:
                check(n.get("shape","box") in ("box","ellipse","path"),key)
                ref.setdefault("baseline",[n.get("fill"),n.get("stroke")])
            else:
                check(mode!="code","纯代码模式不能使用裁片")
            rect=ref.get("rect",n.get("crop"))
            check(isinstance(rect,list) and len(rect)==4 and all(type(v) is int for v in rect),key)
            x,y,w,h=rect
            check(0<=x<x+w<=d["width"] and 0<=y<y+h<=d["height"],"参考范围越界 "+key)
            if "bg" in ref:
                import re
                check(re.fullmatch(r"#[0-9a-fA-F]{6}",ref["bg"]),key)
            check(0<=ref.get("tolerance",9)<255,key)
    check(ids, "缺少对象")
    for e in d.get("edges", []):
        if "points" in e:
            check(len(e["points"])>=2 and all(len(pt)==2 and all(math.isfinite(v) for v in pt) for pt in e["points"]), "坐标无效")
            check(all(e.get(k) is None or e[k] in ids for k in ("from","to")),"连接线指向未知对象")
            e.setdefault("origin",[[next((n[axis] for n in d["nodes"] if n["id"]==e.get(k)),0) for axis in ("x","y")] for k in ("from","to")])
        else:
            check(e["from"] in ids and e["to"] in ids, "连接线指向未知对象")
        if not e.get("id"):
            key="edge"+str(len(ids))
            while key in ids:key+="_"
            e["id"]=key
        check(e["id"] not in ids,"图层 ID 重复")
        ids.add(e["id"])
        check(e.get("end", "arrow") in ("arrow", "bar", "none"), "端点样式无效")
    # 位图复原必须列出每个对象的保真依据，不能把无参考的近似图当作保真结果。
    if image and mode != "code":
        missing = [n["id"] for n in d["nodes"] if n.get("shape","box") in ("box","path","ellipse")
                   and not (n.get("asset") or n.get("reference"))]
        d["unverified"] = missing
        check(not missing or str(d.get("approximationReason") or "").strip(),
              "缺少独立参考层 " + ", ".join(missing) + "。请补齐，确实无法分离时填写 approximationReason 并披露。")
        for obj in d["nodes"] + d.get("edges", []):
            for field in ("glyph", "trace"):
                if field not in obj: continue
                part = obj[field]
                check(all(isinstance(part.get(k),(float,int)) and math.isfinite(part[k]) for k in ("x","y","w","h")), field)
                check(str(part.get("src","")).startswith("data:image/png;base64,"), field)
                raw = base64.b64decode(part["src"].split(",",1)[1],validate=True)
                check(raw.startswith(bytes.fromhex("89504e470d0a1a0a")) and
                      [int.from_bytes(raw[i:i+4],"big") for i in (16,20)] == [part["w"],part["h"]], field)
    d.pop("source", None)
    if image:
        data = image.read_bytes()
        check(data.startswith(b"\x89PNG\r\n\x1a\n"), "请提供 PNG")
        check([int.from_bytes(data[i:i+4], "big") for i in (16,20)] == [d["width"],d["height"]], "PNG 尺寸与清单不符")
        d["source"] = "data:image/png;base64," + base64.b64encode(data).decode()
    return d


def pack(spec,out,image=None,extra=None,mode=None):
    mode=mode or precision.ask_mode()
    pages=[page(spec,image,mode)]
    for path,img in extra or []:
        pages.append(page(Path(path),None if img=="-" else Path(img),mode))
    payload = json.dumps({"pages":pages}, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    template = (Path(__file__).resolve().parents[1]/"assets"/"editor.html").read_text(encoding="utf-8")
    template = template.replace("__HYBRID__", (Path(__file__).resolve().parents[1]/"assets"/"hybrid.js").read_text(encoding="utf-8-sig"))
    template=template.replace("__PRECISION__",(Path(__file__).resolve().parents[1]/"assets"/"precision.js").read_text(encoding="utf-8-sig"))
    with out.open("x", encoding="utf-8") as f:
        f.write(template.replace("__FIGURE__", payload))
    print(out, [(len(d["nodes"]),len(d.get("edges",[]))) for d in pages])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--image", type=Path)
    parser.add_argument("--extra", nargs=2,action="append",metavar=("JSON","PNG_OR_DASH"))
    parser.add_argument("--mode",choices=["faithful","code"],help="对话已确认的模式，未指定时弹窗")
    pack(**vars(parser.parse_args()))
