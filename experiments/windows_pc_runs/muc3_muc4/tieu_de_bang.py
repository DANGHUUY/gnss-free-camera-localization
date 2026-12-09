"""Markdown rendering for Mục 4 solver-flag ablations."""
from collections.abc import Mapping
import math


COHORTS = ("bang2", "A", "B")
SOURCES = ("p24_late", "day_du", "p6_early", "hang")
FLAGS = ("11", "01", "10", "00")

COHORT_LABELS = {
    "bang2": "Bảng 2",
    "A": "A",
    "B": "B",
}
SOURCE_LABELS = {
    "p24_late": "24 khối, nén muộn",
    "day_du": "Depth Pro đầy đủ",
    "p6_early": "6 khối, nén sớm",
    "hang": "Độ sâu hằng số",
}
FLAG_LABELS = {
    "11": "11 (bật/bật)",
    "01": "01 (tắt/bật)",
    "10": "10 (bật/tắt)",
    "00": "00 (tắt/tắt)",
}


def _mapping(value):
    return value if isinstance(value, Mapping) else {}


def _present(mapping, key):
    value = _mapping(mapping).get(key)
    return value is not None


def _count(value):
    if value is None:
        return "—"
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(number):
        return "—"
    return str(int(number)) if number.is_integer() else str(value)


def _decimal(value, digits=2, signed=False):
    if value is None:
        return "—"
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "—"
    if not math.isfinite(number):
        return "—"
    rendered = f"{abs(number):.{digits}f}".replace(".", ",")
    if round(number,digits) == 0:
        return rendered
    if number < 0:
        return "−" + rendered
    if signed and number > 0:
        return "+" + rendered
    return rendered


def _sequence(value):
    if isinstance(value, (list, tuple)):
        return value
    return ()


def _cohort_name(key):
    return COHORT_LABELS.get(str(key), str(key))


def _source_name(key):
    return SOURCE_LABELS.get(str(key), str(key).replace("_", " "))


def _flag_name(key):
    return FLAG_LABELS.get(str(key), str(key))


def _row(cohort, source, flag, entry):
    entry = _mapping(entry)
    stats = _mapping(entry.get("stats"))
    delta = _mapping(entry.get("delta"))

    requested = _count(stats.get("n"))
    ok = _count(stats.get("ok"))
    missing = _count(stats.get("missing"))
    failed = _count(stats.get("failed"))
    counts = (
        "—" if all(value == "—" for value in (requested, ok, missing, failed))
        else f"{requested} ({ok}/{missing}/{failed})"
    )

    metrics = " / ".join(
        _decimal(stats.get(field))
        for field in ("mean", "median", "p90", "max")
    )
    over20 = _count(stats.get("over20"))

    delta_n = _count(delta.get("n"))
    ci = _sequence(delta.get("ci"))
    if len(ci) >= 2:
        interval = f"[{_decimal(ci[0], signed=True)}; {_decimal(ci[1], signed=True)}]"
    else:
        interval = "—"
    delta_mean = _decimal(delta.get("mean"), signed=True)
    delta_cell = (
        "—" if delta_n == "—" and delta_mean == "—" and interval == "—"
        else f"{delta_n}; {delta_mean} {interval}"
    )

    shifted = entry.get("shifted")
    shifted_count = _count(len(shifted)) if isinstance(shifted, (list, tuple)) else "—"
    same = _count(entry.get("same"))
    return (
        f"| {_cohort_name(cohort)} | {_source_name(source)} | {_flag_name(flag)} "
        f"| {counts} | {metrics} | {over20} | {shifted_count} | {delta_cell} | {same} |"
    )


def _shift_rows(muc4):
    rows = []
    for cohort in COHORTS + tuple(k for k in _mapping(muc4) if k not in COHORTS):
        sources = _mapping(_mapping(muc4).get(cohort))
        for source in SOURCES + tuple(k for k in sources if k not in SOURCES):
            flags = _mapping(sources.get(source))
            for flag in FLAGS + tuple(k for k in flags if k not in FLAGS):
                entry = _mapping(flags.get(flag))
                shifted = _sequence(entry.get("shifted"))
                for item in shifted:
                    item = _mapping(item)
                    image = str(item.get("image", "—")).replace("|", r"\|")
                    rows.append(
                        f"| {_cohort_name(cohort)} | {_source_name(source)} | "
                        f"{_flag_name(flag)} | {image} | "
                        f"{_decimal(item.get('shift'))} | "
                        f"{_decimal(item.get('baseline_error'))} | "
                        f"{_decimal(item.get('error'))} |"
                    )
    return rows


def sections(out) -> str:
    """Render the Mục 4 comparison and per-image shifted-solution details."""
    muc4 = _mapping(_mapping(out).get("muc4"))
    lines = [
        "## Mục 4 – Bật/tắt thành phần",
        "",
        "Các tổ hợp cờ được ghi theo thứ tự nửa mặt phẳng/vòng khởi tạo bổ sung. "
        "Cột số liệu ghi n yêu cầu (đạt/thiếu dữ liệu/không nghiệm); sai số theo "
        "thứ tự trung bình, trung vị, P90 và cực đại (m). ΔTB là chênh lệch "
        "tổ hợp đang xét − cả hai bật (11), kèm khoảng tin cậy 95%; “trùng” là "
        "số nghiệm không dịch quá 10⁻⁶ m.",
        "",
        "| Tập | Nguồn độ sâu | HP/vòng | n (đạt/thiếu/lỗi) | TB / TV / P90 / Max (m) "
        "| >20 m | Dịch >1 m | Δn; ΔTB [KTC 95%] | Trùng |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    found = False
    for cohort in COHORTS + tuple(k for k in muc4 if k not in COHORTS):
        sources = _mapping(muc4.get(cohort))
        for source in SOURCES + tuple(k for k in sources if k not in SOURCES):
            flags = _mapping(sources.get(source))
            for flag in FLAGS + tuple(k for k in flags if k not in FLAGS):
                if flag not in flags:
                    continue
                found = True
                lines.append(_row(cohort, source, flag, flags[flag]))

    if not found:
        lines.append("| — | — | — | — | — | — | — | — |")

    lines.extend([
        "",
        "### Ảnh có nghiệm dịch ngang trên 1 m",
        "",
        "| Tập | Nguồn độ sâu | HP/vòng | Ảnh | Độ dịch (m) | Sai số bật (m) "
        "| Sai số tắt (m) |",
        "|---|---|---:|---|---:|---:|---:|",
    ])
    shifted_rows = _shift_rows(muc4)
    if shifted_rows:
        lines.extend(shifted_rows)
    else:
        lines.append("| — | — | — | — | — | — | — |")

    return "\n".join(lines) + "\n"




