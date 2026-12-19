"""SQLite çevrimiçi yedeği ve yeni bir dosyaya geri yükleme."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import os


def copy_checked(source, target):
    src = Path(source).resolve(strict=True)
    dst = Path(target).absolute()
    if dst.exists() or dst.is_symlink():
        raise FileExistsError(f"Hedef mevcut, üzerine yazılmadı: {dst.name}")
    if src.stat().st_size == 0:
        raise ValueError("Boş kaynak")
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        temp = Path(tmp) / "verified.db"
        with (
            closing(sqlite3.connect(src.as_uri() + "?mode=ro", uri=True)) as inp,
            closing(sqlite3.connect(temp)) as out,
        ):
            if not inp.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' LIMIT 1"
            ).fetchone():
                raise ValueError("Kaynakta tablo yok")
            inp.backup(out)
            if out.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Bütünlük hatası")
            if out.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("İlişki hatası")
            out.execute("PRAGMA journal_mode=DELETE")
        # Doğrulanmış kopyayı tek adımda ve hedefin üzerine yazmadan yayımla.
        os.link(temp, dst)
    return dst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["backup", "restore"])
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    result = copy_checked(args.source, args.destination)
    print(args.command, result.name, "OK")


if __name__ == "__main__":
    main()
