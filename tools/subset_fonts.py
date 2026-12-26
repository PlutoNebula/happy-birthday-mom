"""Download open-source fonts, subset only the glyphs this site uses, and emit WOFF2.

Run: python tools/subset_fonts.py
The generated WOFF2 files and licences are committed, so this is only a
maintenance helper for when the copy changes significantly.
"""
from __future__ import annotations

import importlib
import subprocess
import sys
import sysconfig
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
CACHE = Path(tempfile.gettempdir()) / "birthday-font-cache"
SRC = CACHE / "src"
for folder in (OUT, SRC, OUT / "licenses"):
    folder.mkdir(parents=True, exist_ok=True)


def ensure_brotli() -> None:
    try:
        import brotli  # noqa: F401
        return
    except ImportError:
        pass

    abi = sysconfig.get_config_var("SOABI") or sys.implementation.cache_tag
    deps = CACHE / "pydeps" / f"{sysconfig.get_platform()}-{abi}"
    sys.path.insert(0, str(deps))
    try:
        import brotli  # noqa: F401
    except ImportError:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--only-binary=:all:",
             "--upgrade", "--target", str(deps), "brotli"],
            check=True,
        )
        importlib.invalidate_caches()


def download(url: str, target: Path) -> None:
    if target.exists() and target.stat().st_size > 1000:
        return
    print(f"Downloading {target.name}…")
    with urllib.request.urlopen(url, timeout=120) as response:
        target.write_bytes(response.read())


def collect_glyphs() -> str:
    texts = []
    for relative in ("index.html", "assets/js/config.js", "assets/js/main.js"):
        texts.append((ROOT / relative).read_text(encoding="utf-8"))
    joined = "\n".join(texts)
    chars = {character for character in joined if character.isprintable() and not character.isspace()}
    chars.update(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?-'\"()[]{}<>/&%#@*+=_|~")
    chars.update("，。！？：；、“”‘’（）【】《》「」『』·—…～￥")
    return "".join(sorted(chars))


def run_subset(source: Path, target: Path, text_file: Path, extra: list[str] | None = None) -> None:
    from fontTools import subset

    options = [
        str(source),
        f"--text-file={text_file}",
        f"--output-file={target}",
        "--flavor=woff2",
        "--no-hinting",
        "--desubroutinize",
        "--name-IDs=*",
        "--name-legacy",
        "--name-languages=*",
    ]
    if extra:
        options.extend(extra)
    subset.main(options)


def main() -> None:
    ensure_brotli()
    assets = {
        "NotoSerifSC[wght].ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
        "CormorantGaramond[wght].ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
        "CormorantGaramond-Italic[wght].ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf",
        "MaShanZheng-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/mashanzheng/MaShanZheng-Regular.ttf",
    }
    for filename, url in assets.items():
        download(url, SRC / filename)

    glyphs = collect_glyphs()
    glyph_file = CACHE / "glyphs.txt"
    glyph_file.write_text(glyphs, encoding="utf-8")
    ascii_file = CACHE / "latin.txt"
    ascii_file.write_text(
        " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?-'\"()[]{}<>/&%#@*+=_|~—–·…’“”"
        "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝàáâãäåæçèéêëìíîïñòóôõöøùúûüýÿ",
        encoding="utf-8",
    )
    hand_file = CACHE / "hand.txt"
    hand_file.write_text("亲爱的妈，：给的一封生日信快乐爱你的孩子收下啦——·。！", encoding="utf-8")

    run_subset(SRC / "NotoSerifSC[wght].ttf", OUT / "noto-serif-sc-subset.woff2", glyph_file)
    run_subset(SRC / "CormorantGaramond[wght].ttf", OUT / "cormorant-garamond-subset.woff2", ascii_file)
    run_subset(SRC / "CormorantGaramond-Italic[wght].ttf", OUT / "cormorant-garamond-italic-subset.woff2", ascii_file)
    run_subset(SRC / "MaShanZheng-Regular.ttf", OUT / "ma-shan-zheng-subset.woff2", hand_file)

    licences = {
        "NotoSerifSC-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/OFL.txt",
        "CormorantGaramond-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/OFL.txt",
        "MaShanZheng-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/mashanzheng/OFL.txt",
    }
    for filename, url in licences.items():
        download(url, OUT / "licenses" / filename)

    for path in sorted(OUT.glob("*.woff2")):
        print(f"{path.name:<42} {path.stat().st_size / 1024:7.1f} KB")
    print(f"Total glyphs in primary subset: {len(glyphs)}")


if __name__ == "__main__":
    main()
