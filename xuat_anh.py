"""xuat_anh.py - render mẫu chữ Latruni Sans bằng PIL, để mắt nhìn trước khi giao."""

from __future__ import annotations

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RA = pathlib.Path(__file__).resolve().parent / "xuat"
MOI = RA / "LatruniSans-Regular.ttf"
CU = pathlib.Path(__file__).resolve().parents[2] / ".tmp" / "fonts" / "NotoSans.ttf"

NEN = (255, 255, 255, 255)
MU = (20, 20, 20, 255)
DO = (200, 40, 40, 255)
XANH = (30, 90, 200, 255)


def ve(ten: str, dong: list[tuple[str, str, int]]) -> pathlib.Path:
    """dong: (chuỗi, màu, cỡ px) — mỗi dòng một hàng."""
    px = 60
    cao = px * len(dong) + 60
    rong = 2400
    anh = Image.new("RGBA", (rong, cao), NEN)
    but = ImageDraw.Draw(anh)
    y = 30
    for s, m, sz in dong:
        mau = MU if m == "den" else (DO if m == "do" else XANH)
        f = ImageFont.truetype(str(MOI if m != "cu" else CU), sz)
        but.text((40, y), s, font=f, fill=mau)
        y += px + sz // 6
    p = RA / ten
    anh.save(p)
    print("da ghi", p.name, anh.size)
    return p


def main() -> int:
    # 1. so sánh trực tiếp: cùng cỡ, cũ (đỏ) và mới (đen)
    ve(
        "01-so-sanh-x-height.png",
        [
            ("old Noto Sans  abcdefghijklmnopqrstuvwxyz  x-height 536", "cu", 90),
            ("old Noto Sans  abcdefghijklmnopqrstuvwxyz  x-height 536", "do", 90),
            ("Latruni Sans   abcdefghijklmnopqrstuvwxyz  x-height 700", "den", 90),
            ("Latruni Sans   ABCDEFGHIJKLMNOPQRSTUVWXYZ  cap-height 714", "den", 90),
            (
                "mau doan van: the quick brown fox jumps over the lazy dog 0123456789",
                "den",
                60,
            ),
            ("Hòa trộn: runic ᚠᚢᚦᚨᚱᚲ với latin h x-height 700", "den", 90),
            ("hòa trộn: ᚠᚢᚦᚨᚱᚲ abcdef x", "den", 90),
        ],
    )
    # 2. bảng chữ cái hoa + thường + rune, có vạch chuẩn cap-height và x-height
    anh = Image.new("RGBA", (2400, 1200), NEN)
    but = ImageDraw.Draw(anh)
    f = ImageFont.truetype(str(MOI), 130)
    f2 = ImageFont.truetype(str(MOI), 54)
    but.line([(40, 300), (2360, 300)], fill=(0, 0, 0, 60), width=1)  # baseline
    but.line(
        [(40, 300 - 714 * 0.13), (2360, 300 - 714 * 0.13)],
        fill=(200, 40, 40, 160),
        width=1,
    )
    but.text((40, 170), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", font=f, fill=MU)
    but.text((40, 310), "abcdefghijklmnopqrstuvwxyz", font=f, fill=MU)
    but.text((40, 470), "àáâãäåæçèéêëìíîïñòóôõöøùúûüýþß", font=f2, fill=MU)
    but.text((40, 550), "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ", font=f2, fill=XANH)
    but.text(
        (40, 620),
        "runes are at cap-height 714 by Noto Sans Runic, unchanged",
        font=f2,
        fill=MU,
    )
    but.line([(40, 650), (2360, 650)], fill=(0, 0, 0, 0), width=1)
    anh.save(RA / "02-bang-chu-cai.png")
    print("da ghi 02-bang-chu-cai.png", anh.size)
    # 3. cỡ nhỏ để kiểm độ đọc
    ve(
        "03-co-nho.png",
        [
            ("36px: the quick brown fox jumps over the lazy dog", "den", 36),
            ("36px: ᚠᚢᚦᚨᚱᚲ runic at 36px", "den", 36),
            ("24px: the quick brown fox jumps over the lazy dog", "den", 24),
            ("24px: ᚠᚢᚦᚨᚱᚲ runic at 24px", "den", 24),
            ("16px: handedghijkl sentence test", "den", 16),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
