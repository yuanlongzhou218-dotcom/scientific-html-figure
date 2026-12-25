"""Install from an extracted archive without Git, npm or pip."""
from pathlib import Path
from datetime import datetime
from tempfile import TemporaryDirectory
import json
import os
import shutil
import subprocess
import sys
import uuid

NAME = "scientific-html-figure"
FILES = ("SKILL.md", "README.md", "agents/openai.yaml", "assets/editor.html",
         "assets/hybrid.js", "assets/example.json", "scripts/build.py",
         "assets/precision.js", "scripts/precision.py", "references/precision.md")
ROOT = Path(__file__).resolve().parents[1]


def linked(path):
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 1024)


def install():
    if sys.version_info < (3, 9):
        raise SystemExit("Python 3.9+ required")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        raise SystemExit("Run as the current user, not root.")
    parent = Path.home() / ".agents" / "skills"
    target = parent / NAME
    if not all((ROOT/f).is_file() and not linked(ROOT/f) for f in FILES):
        raise SystemExit("Incomplete archive. Extract the entire repository ZIP.")
    if "name: " + NAME not in (ROOT/"SKILL.md").read_text(encoding="utf-8").splitlines():
        raise SystemExit("Unexpected SKILL.md")
    parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink() or (target.exists() and (linked(target) or not target.is_dir())):
        raise SystemExit("Existing link or non-directory found. Left unchanged.")
    if target.exists() and not (target/"SKILL.md").is_file():
        raise SystemExit("Unknown existing directory. Left unchanged.")
    with TemporaryDirectory(prefix=".figure-stage-", dir=parent) as tmp:
        stage = Path(tmp)/NAME
        for f in FILES:
            (stage/f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/f, stage/f)
        example = Path(tmp)/"example.html"
        subprocess.run([sys.executable, "-I", "-X", "utf8", str(stage/"scripts/build.py"),
                        str(stage/"assets/example.json"), str(example), "--mode", "code"], check=True)
        html = example.read_text(encoding="utf-8")
        if any(k in html for k in ("__FIGURE__", "__HYBRID__", "__PRECISION__")) or 'id="svgOut"' not in html:
            raise SystemExit("Editor self-test failed")
        payload = html.split('<script id="spec" type="application/json">', 1)[1].split("</script>", 1)[0]
        if not json.loads(payload)["pages"][0]["nodes"]:
            raise SystemExit("Example contains no nodes")
        print("Python:", sys.executable, sys.version.split()[0])
        if target.exists() and all((target/f).is_file() and not linked(target/f)
                                   and (target/f).read_bytes() == (stage/f).read_bytes() for f in FILES):
            print("Already current. Example passed:", target)
            return
        backup = None
        if target.exists():
            folder = parent.parent / "skill-backups"
            folder.mkdir(exist_ok=True)
            backup = folder / (NAME + datetime.now().strftime("-%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8])
            target.rename(backup)
            print("Previous version:", backup)
        try:
            stage.rename(target)
        except BaseException:
            if backup and not target.exists():
                backup.rename(target)
            raise
    print("Installed. Example passed:", target)


if __name__ == "__main__":
    install()
