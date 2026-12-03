"""sinh_font.py - dựng "Latruni Sans": chữ Latin x-height nâng lên gần cap-height để khớp rune.

Nguồn (cả hai OFL 1.1, tải từ google/fonts):
  - Noto Sans (variable wght 100-900, wdth 62.5-100) -> bảng chữ Latin
  - Noto Sans Runic (static) -> bảng chữ Runic (U+16A0-16FF)
Mục tiêu của khách:
  1. chữ thường Latin cao gần bằng chữ in hoa để khớp chiều cao rune
  2. chỉ phần thân dưới (x-band) được nâng; chữ có gạch móc và in hoa giữ nguyên đỉnh
  3. tương phản: Latin tròn mềm, rune sắc cạnh (Noto Sans Runic giữ nguyên, đã ở cap-height)
  4. dùng được như font đa dụng, kiểu Noto Sans

Cách nâng x-height (minh bạch, khốn phép che): mỗi điểm contour được cho qua một hàm
liên tục theo chiều dọc:
    y <= xh_cu  -> y * k
    y >  xh_cu  -> xh_cu * k + (y - xh_cu)
với k = xh_moi / xh_cu. Hàm liên tục nên contour không đứt; độ rộng (advance) giữ nguyên
nên chữ vẫn đặt thành dòng như bình thường. Glyph ghép (composite) chỉ xoay dịch chuy
component theo cùng hàm, điểm bên trong glyph con đã xử lý ở định nghĩa glyph đó.

Thoát chấp nhận OFL: tên mới (Latruni Sans), giữ dòng bản quyền gốc, bỏ Reserved Font
Name cua Noto.

Chay:  python -X utf8 scripts/sinh_font.py
"""

from __future__ import annotations

import pathlib
import sys

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.instancer import instantiateVariableFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
GOC = pathlib.Path(__file__).resolve().parents[2]
FONTS = GOC / ".tmp" / "fonts"
RA = GOC / "jobs" / "monero-latin-runic-font" / "xuat"
RA.mkdir(parents=True, exist_ok=True)

XH_CU = 536.0  # Noto Sans sxHeight
CAP = 714.0  # Noto Sans capHeight (Noto Sans Runic cung 714)
XH_MOI = 700.0  # "just ben duoi" cap-height

# Latin thuong can nang: ASCII + Latin-1 + Latin Ext-A (tru nhung ky tu khong phai chu)
LATIN_THUONG = (
    list(range(0x61, 0x7B))  # a-z
    + list(range(0xE0, 0xF7))  # a grave -> division/dotless (bo 0xF7 multiply)
    + list(range(0xF8, 0x100))  # oslash -> amacron...
    + list(range(0x100, 0x180))  # Latin Extended-A
    + list(range(0x180, 0x250))  # Latin Extended-B thuong (giam bot rui ro)
)
BO_QUA = {0xF7, 0xD7, 0xB5, 0xB7}  # multiply, division, micro, middot


def ham_y(y: float) -> float:
    if y <= XH_CU:
        return y * (XH_MOI / XH_CU)
    return XH_MOI + (y - XH_CU)


def bien_doi_glyph(glyf_table, glyph_name: str, cmap) -> None:
    g = glyf_table[glyph_name]
    if g.isComposite():
        # Glyph ghép: chỉ đẩy offset của component. Glyph gốc đã biến đổi ở định nghĩa
        # của nó, nên không kéo giãn hai lần.
        for comp in g.components:
            comp.y = int(round(ham_y(comp.y)))
    else:
        coords = g.getCoordinates(glyf_table)[0]
        moi = GlyphCoordinates([(x, ham_y(y)) for x, y in coords])
        g.coordinates = moi
    # Bỏ hinting gốc: toàn bộ đường viền đã dịch nên hint cũ sẽ vẽ sai.
    # FontTools không có cách hỏi "glyph này có hint không" nên gỡ rồi bỏ qua lỗi.
    try:
        g.removeHinting()
    except (AttributeError, NotImplementedError):
        # Glyph không có bảng hint / không phải glyph TrueType đơn giản.
        pass


def tao_cmap(bang: dict):
    """Dựng lại bảng cmap: format 4 (<= U+FFFF) + format 12 (toàn bộ), đủ cho Windows/macOS."""
    cmap = newTable("cmap")
    cmap.tableVersion = 0
    nho = {c: n for c, n in bang.items() if c <= 0xFFFF}
    cac_ban = []
    sub4 = CmapSubtable.getSubtableClass(4)(4)
    sub4.platformID, sub4.platEncID, sub4.language = 3, 1, 0
    sub4.cmap = nho
    cac_ban.append(sub4)
    sub0 = CmapSubtable.getSubtableClass(4)(4)
    sub0.platformID, sub0.platEncID, sub0.language = 0, 3, 0
    sub0.cmap = nho
    cac_ban.append(sub0)
    sub12 = CmapSubtable.getSubtableClass(12)(12)
    sub12.platformID, sub12.platEncID, sub12.language = 3, 10, 0
    sub12.format = 12
    sub12.nGroups = len(bang)
    sub12.cmap = bang
    cac_ban.append(sub12)
    cmap.tables = cac_ban
    return cmap


def xay(trong_so: float, ten: str) -> pathlib.Path:
    latin = TTFont(FONTS / "NotoSans.ttf")
    instantiateVariableFont(
        latin, {"wght": trong_so, "wdth": 100.0}, updateFontNames=False, inplace=True
    )
    runic = TTFont(FONTS / "NotoSansRunic.ttf")
    # gộp runic vào latin bằng cách chép cmap + glyph còn thiếu (Merger API khác bản)
    cmap_latin = latin.getBestCmap()
    cmap_runic = {c: n for c, n in runic.getBestCmap().items() if c >= 0x16A0}
    glyf_runic = runic["glyf"]
    glyf_latin = latin["glyf"]
    ten_da_co = set(latin.getGlyphOrder())
    dem = 0
    for cp, gn in sorted(cmap_runic.items()):
        if gn in glyf_runic and gn not in ten_da_co:
            glyf_latin.glyphs[gn] = glyf_runic[gn]
            glyf_latin.glyphOrder.append(gn)
            dem += 1
    # chép cả advance width cho glyph runic (thiếu thì maxp/hmtx sẽ lỗi khi compile)
    hmtx_runic = runic["hmtx"]
    hmtx_latin = latin["hmtx"]
    for cp, gn in sorted(cmap_runic.items()):
        if gn in hmtx_runic.metrics and gn not in hmtx_latin.metrics:
            hmtx_latin.metrics[gn] = hmtx_runic.metrics[gn]
    # post/glyph order cần nhất quát
    latin.setGlyphOrder(latin.getGlyphOrder())
    # nối cmap: dựng bảng cmap mới cho cả hai tập
    bang_moi = {}
    for cp, gn in cmap_latin.items():
        bang_moi[cp] = gn
    bang_moi.update(cmap_runic)
    latin["cmap"] = tao_cmap(bang_moi)
    merged = latin
    glyf = merged["glyf"]
    cmap = merged.getBestCmap()
    dem = 0
    for cp in LATIN_THUONG:
        if cp in BO_QUA:
            continue
        gn = cmap.get(cp)
        if gn and gn in glyf:
            bien_doi_glyph(glyf, gn, cmap)
            dem += 1
    # cập nhật metrics tên
    merged["OS/2"].sxHeight = int(XH_MOI)
    for tbl in (merged.get("name"),):
        ten_day_du = "Latruni Sans %s" % ten
        tbl.setName(ten_day_du, 1, 3, 1, 0x409)
        tbl.setName(
            "%s (Latin x-height raised to mesh with Runic)" % ten, 2, 3, 1, 0x409
        )
        tbl.setName("LatruniSans" + ten, 3, 3, 1, 0x409)
        tbl.setName(ten_day_du, 4, 3, 1, 0x409)
        tbl.setName("LatruniSans-%s" % ten, 6, 3, 1, 0x409)
        tbl.setName("Latruni Sans", 16, 3, 1, 0x409)
        tbl.setName("Regular", 17, 3, 1, 0x409)
    # thông báo OFL: giữ bản quyền gốc, thêm dẫn xuất
    for tbl in (merged.get("name"),):
        ghi_chu = (
            "Modified version of Noto Sans and Noto Sans Runic, both "
            "SIL Open Font License 1.1. Latin x-height raised from 536 to "
            "700 units; advances unchanged."
        )
        tbl.setName(ghi_chu, 13, 3, 1, 0x409)
    out = RA / ("LatruniSans-%s.ttf" % ten)
    merged.save(out)
    print(
        "da ghi",
        out.name,
        "| glyph Latin da nang:",
        dem,
        "| tong glyph:",
        len(merged.getGlyphOrder()),
        "| runic cmap:",
        hex(min(c for c in merged.getBestCmap() if c >= 0x16A0)),
        "-",
        hex(max(c for c in merged.getBestCmap() if c >= 0x16A0)),
    )
    return out


def main() -> int:
    for trong, ten in ((400.0, "Regular"), (700.0, "Bold")):
        xay(trong, ten)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
