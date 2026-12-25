#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Export curated CBDB dictionaries into multi-IME formats:

- Rime (.dict.yaml): Weasel (Windows), Squirrel (macOS), Trime (Android),
  Hamster (iOS), Fcitx5-Rime / IBus-Rime (Linux), compatible with rime-ice & luna_pinyin.
- Windows 10/11 Microsoft Pinyin (.dat, mschxudp binary, top 20,000 entries).
- Gboard Personal Dictionary (.zip containing dictionary.txt, top 30,000 entries).
- macOS / iOS Built-in Pinyin Text Replacement (.plist XML, top 5,000 entries).
- Sogou Pinyin (.txt, GBK), QQ Pinyin (.txt, UTF-16LE), Baidu Pinyin (.txt, UTF-16LE).
- Universal TSV (word, pinyin, integer_weight, category) for imewlconverter & custom pipelines.
"""

from __future__ import annotations

import argparse
import math
import plistlib
import struct
import time
import zipfile
from pathlib import Path


EPOCH_2000_UNIX = 946684800


def load_libime_txt(path: Path) -> list[tuple[str, str, float]]:
    entries: list[tuple[str, str, float]] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 3:
                entries.append((parts[0], parts[1], float(parts[2])))
    return entries


def weight_to_int(w: float, min_w: float = -0.80, max_w: float = 1.50, lo: int = 10, hi: int = 2000) -> int:
    """Map libime log10 weight [-0.80, 1.50] smoothly to integer weight [lo, hi]."""
    t = max(0.0, min(1.0, (w - min_w) / (max_w - min_w)))
    # Exponential curve so famous entries stand clearly above obscure ones while staying gentle vs core dicts
    val = lo * ((hi / lo) ** t)
    return max(lo, min(hi, int(round(val))))


def export_rime_dict(entries: list[tuple[str, str, float]], out_path: Path, name: str, version: str):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Sort descending by weight, then pinyin, then word
    ranked = sorted(entries, key=lambda x: (-x[2], x[1], x[0]))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "# Rime dictionary\n"
            "# encoding: utf-8\n"
            "# SPDX-License-Identifier: LicenseRef-MITNC-1.1\n"
            "# Source: China Biographical Database (CBDB) https://cbdb.hsites.harvard.edu/\n"
            "# Repo: https://github.com/crbanana1/cbdb-fcitx5-dict\n"
            "---\n"
            f"name: {name}\n"
            f'version: "{version}"\n'
            "sort: by_weight\n"
            "use_preset_vocabulary: false\n"
            "...\n"
        )
        for word, py, w in ranked:
            rime_py = py.replace("'", " ")
            iw = weight_to_int(w, lo=10, hi=2000)
            f.write(f"{word}\t{rime_py}\t{iw}\n")


def export_win10_mspinyin_dat(entries: list[tuple[str, str, float]], out_path: Path, max_entries: int = 20000) -> int:
    """Export native Windows 10/11 Microsoft Pinyin user-defined phrase binary (.dat, mschxudp)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries, key=lambda x: (-x[2], x[1], x[0]))

    seen: set[tuple[str, str]] = set()
    counters: dict[str, int] = {}
    accepted: list[tuple[str, str, int]] = []

    for word, py, _ in ranked:
        if len(accepted) >= max_entries:
            break
        code = py  # Windows MS Pinyin uses apostrophe-separated lowercase pinyin
        if not word or len(word) > 64 or not code or len(code) > 32:
            continue
        if not all(c == "'" or ("a" <= c <= "z") for c in code):
            continue
        key = (code, word)
        if key in seen:
            continue
        pos = counters.get(code, 0) + 1
        if pos > 255:
            continue
        seen.add(key)
        counters[code] = pos
        accepted.append((code, word, pos))

    now_unix = int(time.time())
    rec_ts = max(0, now_unix - EPOCH_2000_UNIX)
    record_header_size = 16

    offsets: list[int] = []
    cur_off = 0
    encoded_records: list[bytes] = []
    for code, word, pos in accepted:
        code_b = code.encode("utf-16-le") + b"\x00\x00"
        word_b = word.encode("utf-16-le") + b"\x00\x00"
        word_offset = record_header_size + len(code_b)
        rec = struct.pack(
            "<IHBBII",
            0x00100010,  # record magic
            word_offset,  # offset to word within record
            pos,          # candidate rank (1-based)
            0x06,         # constant flag
            0,            # reserved
            rec_ts,       # seconds since 2000-01-01 UTC
        ) + code_b + word_b
        offsets.append(cur_off)
        cur_off += len(rec)
        encoded_records.append(rec)

    header_size = 0x40
    offset_table_bytes = struct.pack(f"<{len(offsets)}I", *offsets) if offsets else b""
    records_start = header_size + len(offset_table_bytes)
    total_size = records_start + cur_off

    header = (
        b"mschxudp"
        + struct.pack(
            "<IIIIIII",
            0x00600002,       # magic/format
            1,                # version
            header_size,      # offset table start (0x40)
            records_start,    # record data start
            total_size,       # total file size
            len(accepted),    # phrase count
            now_unix,         # Unix timestamp
        )
        + b"\x00" * 28        # 0x24..0x3F reserved zeros
    )
    assert len(header) == 0x40

    with open(out_path, "wb") as f:
        f.write(header)
        f.write(offset_table_bytes)
        for rec in encoded_records:
            f.write(rec)

    return len(accepted)


def export_gboard_zip(entries: list[tuple[str, str, float]], out_path: Path, lang_tag: str = "zh-CN", max_entries: int | None = 30000) -> int:
    """Export Gboard Personal Dictionary ZIP containing dictionary.txt."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries, key=lambda x: (-x[2], x[1], x[0]))
    if max_entries is not None:
        ranked = ranked[:max_entries]

    lines = ["# Gboard Dictionary version:1"]
    seen: set[tuple[str, str]] = set()
    count = 0
    for word, py, _ in ranked:
        flat_py = py.replace("'", "")
        if not flat_py or (flat_py, word) in seen:
            continue
        seen.add((flat_py, word))
        lines.append(f"{flat_py}\t{word}\t{lang_tag}")
        count += 1

    content = ("\n".join(lines) + "\n").encode("utf-8")
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("dictionary.txt", content)
    return count


def export_macos_plist(entries: list[tuple[str, str, float]], out_path: Path, max_entries: int = 5000) -> int:
    """Export macOS / iOS Built-in Pinyin Text Replacement (.plist)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries, key=lambda x: (-x[2], x[1], x[0]))
    items: list[dict[str, str]] = []
    seen_shortcuts: set[str] = set()
    for word, py, _ in ranked:
        if len(items) >= max_entries:
            break
        shortcut = py.replace("'", "")
        # Avoid duplicate identical shortcuts in macOS Text Replacement (keep highest-weighted)
        if not shortcut or shortcut in seen_shortcuts:
            continue
        seen_shortcuts.add(shortcut)
        items.append({"phrase": word, "shortcut": shortcut})

    with open(out_path, "wb") as f:
        plistlib.dump(items, f, fmt=plistlib.FMT_XML, sort_keys=False)
    return len(items)


def export_sogou_qq_baidu(entries: list[tuple[str, str, float]], out_dir: Path) -> dict[str, int]:
    """Export Sogou (.txt GBK), QQ (.txt UTF-16LE), and Baidu (.txt UTF-16LE) text dictionaries."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ranked = sorted(entries, key=lambda x: (-x[2], x[1], x[0]))
    counts = {"sogou": 0, "qq": 0, "baidu": 0}

    # Sogou Pinyin PC txt (GBK): 'su'shi 苏轼
    sogou_lines: list[str] = []
    for word, py, _ in ranked:
        try:
            word.encode("gbk")
        except UnicodeEncodeError:
            continue
        sogou_lines.append(f"'{py} {word}")
    with open(out_dir / "cbdb_sogou_chs.txt", "wb") as f:
        f.write(("\r\n".join(sogou_lines) + "\r\n").encode("gbk"))
    counts["sogou"] = len(sogou_lines)

    # QQ Pinyin txt (UTF-16LE with BOM): su'shi 苏轼 2000
    qq_lines = [f"{py} {word} {weight_to_int(w, lo=10, hi=2000)}" for word, py, w in ranked]
    with open(out_dir / "cbdb_qq_chs.txt", "wb") as f:
        f.write(("\r\n".join(qq_lines) + "\r\n").encode("utf-16"))
    counts["qq"] = len(qq_lines)

    # Baidu Pinyin txt (UTF-16LE with BOM): 苏轼\tsu'shi'\t2000
    baidu_lines = [f"{word}\t{py}'\t{weight_to_int(w, lo=10, hi=2000)}" for word, py, w in ranked]
    with open(out_dir / "cbdb_baidu_chs.txt", "wb") as f:
        f.write(("\r\n".join(baidu_lines) + "\r\n").encode("utf-16"))
    counts["baidu"] = len(baidu_lines)

    return counts


def export_universal_tsv(cat_files: dict[str, Path], out_path: Path) -> int:
    """Export UTF-8 TSV (word, pinyin, weight_int, category) for imewlconverter and custom tools."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    best: dict[tuple[str, str], tuple[float, set[str]]] = {}
    for cat_label, path in cat_files.items():
        for word, py, w in load_libime_txt(path):
            key = (word, py)
            if key not in best:
                best[key] = (w, {cat_label})
            else:
                prev_w, cats = best[key]
                cats.add(cat_label)
                best[key] = (max(prev_w, w), cats)

    ranked = sorted(best.items(), key=lambda kv: (-kv[1][0], kv[0][1], kv[0][0]))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("word\tpinyin\tweight\tcategory\n")
        for (word, py), (w, cats) in ranked:
            f.write(f"{word}\t{py}\t{weight_to_int(w, lo=10, hi=2000)}\t{','.join(sorted(cats))}\n")
    return len(ranked)


def main():
    parser = argparse.ArgumentParser(description="Export CBDB dictionaries to multi-IME formats")
    parser.add_argument("--src-dir", required=True, help="Directory containing build_cbdb_dict.py output")
    parser.add_argument("--dst-dir", required=True, help="Target dicts/ directory in git repo")
    parser.add_argument("--version", default="2026.12.19", help="Version string for Rime headers")
    args = parser.parse_args()

    src = Path(args.src_dir)
    dst = Path(args.dst_dir)

    chs_entries = load_libime_txt(src / "cbdb_chs.txt")
    cht_entries = load_libime_txt(src / "cbdb_cht.txt")
    print(f"Loaded chs={len(chs_entries)}, cht={len(cht_entries)} entries.")

    # 1. Rime (.dict.yaml)
    rime_dir = dst / "rime"
    export_rime_dict(chs_entries, rime_dir / "cbdb_chs.dict.yaml", "cbdb_chs", args.version)
    export_rime_dict(cht_entries, rime_dir / "cbdb_cht.dict.yaml", "cbdb_cht", args.version)

    # Per-category Rime zip
    by_cat = src / "by_category"
    with zipfile.ZipFile(rime_dir / "cbdb_rime_by_category.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for cat in ("persons", "offices", "places", "books"):
            for variant in ("chs", "cht"):
                stem = f"cbdb_{cat}_{variant}"
                tmp_yaml = src / f"_{stem}.dict.yaml"
                export_rime_dict(load_libime_txt(by_cat / f"{stem}.txt"), tmp_yaml, stem, args.version)
                zf.write(tmp_yaml, arcname=f"{stem}.dict.yaml")
                tmp_yaml.unlink()
    print(f"[Rime] Exported cbdb_chs.dict.yaml, cbdb_cht.dict.yaml, cbdb_rime_by_category.zip")

    # 2. Windows 10/11 Microsoft Pinyin (.dat)
    ms_dir = dst / "mspinyin"
    n_ms = export_win10_mspinyin_dat(chs_entries, ms_dir / "cbdb_mspinyin_top20k_chs.dat", max_entries=20000)
    print(f"[MS Pinyin] Exported cbdb_mspinyin_top20k_chs.dat ({n_ms} entries)")

    # 3. Gboard (.zip)
    gb_dir = dst / "gboard"
    n_gb30 = export_gboard_zip(chs_entries, gb_dir / "cbdb_gboard_top30k_chs.zip", "zh-CN", max_entries=30000)
    n_gb_full = export_gboard_zip(chs_entries, gb_dir / "cbdb_gboard_full_chs.zip", "zh-CN", max_entries=None)
    print(f"[Gboard] Exported top30k ({n_gb30}) & full ({n_gb_full}) zips")

    # 4. macOS / iOS Text Replacement (.plist) + Sogou/QQ/Baidu + Universal TSV
    oth_dir = dst / "others"
    n_mac = export_macos_plist(chs_entries, oth_dir / "cbdb_macos_top5k_chs.plist", max_entries=5000)
    print(f"[macOS/iOS] Exported cbdb_macos_top5k_chs.plist ({n_mac} entries)")

    tmp_txt_dir = src / "_ime_txts"
    sqb_counts = export_sogou_qq_baidu(chs_entries, tmp_txt_dir)
    # Keep Sogou directly downloadable AND bundle Sogou+QQ+Baidu in a compact zip
    (oth_dir / "cbdb_sogou_chs.txt").write_bytes((tmp_txt_dir / "cbdb_sogou_chs.txt").read_bytes())
    with zipfile.ZipFile(oth_dir / "cbdb_sogou_qq_baidu_chs.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fn in ("cbdb_sogou_chs.txt", "cbdb_qq_chs.txt", "cbdb_baidu_chs.txt"):
            zf.write(tmp_txt_dir / fn, arcname=fn)
    print(f"[Sogou/QQ/Baidu] Exported counts={sqb_counts}")

    # Universal TSV (zipped for small repo footprint, contains both chs & cht)
    n_tsvs = export_universal_tsv(
        {
            "person": by_cat / "cbdb_persons_chs.txt",
            "office": by_cat / "cbdb_offices_chs.txt",
            "place": by_cat / "cbdb_places_chs.txt",
            "book": by_cat / "cbdb_books_chs.txt",
        },
        tmp_txt_dir / "cbdb_universal_chs.tsv",
    )
    n_tsvt = export_universal_tsv(
        {
            "person": by_cat / "cbdb_persons_cht.txt",
            "office": by_cat / "cbdb_offices_cht.txt",
            "place": by_cat / "cbdb_places_cht.txt",
            "book": by_cat / "cbdb_books_cht.txt",
        },
        tmp_txt_dir / "cbdb_universal_cht.tsv",
    )
    with zipfile.ZipFile(oth_dir / "cbdb_universal_tsv.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(tmp_txt_dir / "cbdb_universal_chs.tsv", arcname="cbdb_universal_chs.tsv")
        zf.write(tmp_txt_dir / "cbdb_universal_cht.tsv", arcname="cbdb_universal_cht.tsv")
    print(f"[Universal TSV] Exported chs={n_tsvs}, cht={n_tsvt} -> cbdb_universal_tsv.zip")

    # Clean temp staging dir
    for p in tmp_txt_dir.iterdir():
        p.unlink()
    tmp_txt_dir.rmdir()
    print("All multi-IME exports completed!")


if __name__ == "__main__":
    main()
