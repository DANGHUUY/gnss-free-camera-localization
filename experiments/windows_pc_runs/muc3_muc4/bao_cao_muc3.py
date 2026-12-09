"""Định dạng kết quả Mục 3 thành Markdown; không tính lại số liệu."""
from __future__ import annotations

from typing import Any


SOURCES = {
    "p24_late": "24 khối nén muộn",
    "p6_early": "6 khối nén sớm",
    "hang": "Độ sâu hằng",
    "ideal": "Độ sâu lý tưởng",
    "pnp": "PnP-H0",
}
MODES = {
    "full": "Đủ 4–5 mốc",
    "max_area": "Ba mốc, diện tích pixel lớn nhất",
    "all": "Mọi bộ ba",
}
EXPLORE = {
    "min_angle": "Góc trong nhỏ nhất lớn nhất",
    "min_ground_edge": "Cạnh ENU ngang ngắn nhất lớn nhất",
    "ground_area": "Diện tích ENU ngang lớn nhất",
}


def _f(value: Any, digits: int = 2) -> str:
    if value is None:
        return "—"
    try:
        return f"{float(value):.{digits}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def _count(stats: dict[str, Any], key: str) -> str:
    value = stats.get(key)
    return "—" if value is None else str(value)


def _label(key: str, labels: dict[str, str]) -> str:
    return labels.get(key, key.replace("_", " "))


def _ci(stats: dict[str, Any]) -> str:
    interval = stats.get("ci")
    if isinstance(interval, (list, tuple)) and len(interval) >= 2:
        return f"[{_f(interval[0])}; {_f(interval[1])}]"
    return "—"


def _metric_cells(stats: dict[str, Any]) -> list[str]:
    return [
        _count(stats, "n"), _count(stats, "ok"),
        _f(stats.get("mean")), _f(stats.get("median")),
        _f(stats.get("p90")), _f(stats.get("max")),
        _count(stats, "within5"), _count(stats, "over20"),
        _count(stats, "failed"), _count(stats, "missing"),
    ]


def _main_table(modes: dict[str, Any]) -> list[str]:
    out = [
        "| Cấu hình | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode_key in ("full", "max_area", "all"):
        mode = modes.get(mode_key) or {}
        for source, pair in (mode.get("metrics") or {}).items():
            image = (pair or {}).get("image") or {}
            values = [_label(mode_key, MODES), _label(source, SOURCES), *_metric_cells(image)]
            out.append("| " + " | ".join(values) + " |")
    if len(out) == 2:
        out.append("| Chưa có dữ liệu | — | — | — | — | — | — | — | — | — | — | — |")
    return out


def _paired_table(
    modes: dict[str, Any],
    mode_keys: tuple[str, ...],
    labels: dict[str, str] = MODES,
) -> list[str]:
    out = [
        "| Chế độ | Hiệu theo cặp | n ảnh chung | Trung bình (m) | KTC 95% bootstrap theo ảnh |",
        "|---|---|---:|---:|---:|",
    ]
    titles = {"hang": "24 muộn − độ sâu hằng", "pnp": "24 muộn − PnP-H0"}
    for mode_key in mode_keys:
        paired = (modes.get(mode_key) or {}).get("paired") or {}
        for key in ("hang", "pnp"):
            stats = paired.get(key) or {}
            out.append(
                f"| {_label(mode_key, labels)} | {titles[key]} | {_count(stats, 'n')} | "
                f"{_f(stats.get('mean'))} | {_ci(stats)} |"
            )
    return out


def _raw_table(mode: dict[str, Any]) -> list[str]:
    out = [
        "| Nguồn | Bộ ba n | Có nghiệm | TB ca (m) | TV ca (m) | P90 ca (m) | Max ca (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for source, pair in (mode.get("metrics") or {}).items():
        case = (pair or {}).get("case") or {}
        out.append("| " + " | ".join([_label(source, SOURCES), *_metric_cells(case)]) + " |")
    if len(out) == 2:
        out.append("| Chưa có dữ liệu | — | — | — | — | — | — | — | — | — | — |")
    return out


def _explore_table(explore: dict[str, Any]) -> list[str]:
    out = [
        "| Quy tắc khám phá | Nguồn | Ảnh n | Có nghiệm | TB (m) | TV (m) | P90 (m) | Max (m) | ≤5 m | >20 m | Không nghiệm | Thiếu |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for rule in ("min_angle", "min_ground_edge", "ground_area"):
        data = explore.get(rule) or {}
        for source, pair in (data.get("metrics") or {}).items():
            stats = (pair or {}).get("image") or {}
            out.append("| " + " | ".join([EXPLORE[rule], _label(source, SOURCES), *_metric_cells(stats)]) + " |")
    if len(out) == 2:
        out.append("| Chưa có dữ liệu | — | — | — | — | — | — | — | — | — | — | — |")
    return out


def _site_table(sites: dict[str, Any]) -> list[str]:
    out = [
        "| Vị trí | Ảnh n | Đủ mốc: 24 muộn−hằng | Đủ mốc: 24 muộn−PnP | Diện tích pixel: 24 muộn−hằng | Diện tích pixel: 24 muộn−PnP | Mọi bộ ba: 24 muộn−hằng | Mọi bộ ba: 24 muộn−PnP | Đổi gap hằng: diện tích / mọi bộ ba (m) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, site in sites.items():
        site = site or {}
        cells = [str(name), _count(site, "n")]
        for mode in ("full", "max_area", "all"):
            values = site.get(mode) or {}
            cells.extend([_f(values.get("hang")), _f(values.get("pnp"))])
        changes = site.get("changes") or {}
        cells.append(f"{_f(changes.get('max_area'))} / {_f(changes.get('all'))}")
        out.append("| " + " | ".join(cells) + " |")
    if len(out) == 2:
        out.append("| Chưa có dữ liệu | — | — | — | — | — | — | — | — |")
    return out


def _change_table(changes: dict[str, Any]) -> list[str]:
    out = [
        "| Chuyển từ đủ mốc sang | n ảnh chung | Thay đổi của (24 muộn − hằng), m | KTC 95% bootstrap theo ảnh |",
        "|---|---:|---:|---:|",
    ]
    for key, title in (("max_area", "Ba mốc diện tích pixel lớn nhất"),
                       ("all", "Mọi bộ ba, trung bình từng ảnh")):
        stats = changes.get(key) or {}
        out.append(f"| {title} | {_count(stats, 'n')} | {_f(stats.get('mean'))} | {_ci(stats)} |")
    return out


def sections(out: dict[str, Any]) -> str:
    """Định dạng out['muc3'] thành các bảng Markdown gọn, có thể ghép vào báo cáo."""
    cohorts = out.get("muc3") or {}
    headings = {
        "bang2": "Mục 3 — tập Bảng 2",
        "lap_A": "Mục 3 — lặp lại trên tập ba mốc A",
    }
    parts: list[str] = []
    for cohort in ("bang2", "lap_A"):
        data = cohorts.get(cohort)
        if not data:
            continue
        modes = data.get("modes") or {}
        parts += [f"### {headings[cohort]}", ""]
        if cohort == "lap_A":
            parts += [
                "Phân tích lặp lại chỉ gồm ảnh đủ điều kiện và có độ sâu khớp đúng điểm mốc. "
                "Ảnh trùng với Bảng 2 là phơi cảnh dùng chung, không phải kiểm chứng độc lập.",
                "",
            ]
        parts += ["#### Kết quả chính", "", *_main_table(modes), ""]
        if modes.get("all"):
            parts += ["#### Số liệu thô trên mọi bộ ba", "",
                      *_raw_table(modes["all"]),
                      "",
                      "Số liệu chính của chế độ mọi bộ ba lấy trung bình sai số trong từng ảnh trước, "
                      "sau đó cho mỗi ảnh một trọng số bằng nhau.", ""]
        if modes:
            parts += ["#### Hiệu theo cặp", "",
                      *_paired_table(modes, ("full", "max_area", "all")), ""]
        explore = data.get("explore") or {}
        if explore:
            parts += ["#### Ba quy tắc chọn mốc khám phá", "",
                      *_explore_table(explore), "",
                      "Các quy tắc khám phá chỉ được xác nhận trên ảnh mới.", "",
                      "Hiệu theo cặp cho từng quy tắc:", "",
                      *_paired_table(explore, ("min_angle", "min_ground_edge", "ground_area"), EXPLORE), ""]
        if data.get("changes"):
            parts += ["#### Thay đổi lợi ích khi giảm số mốc", "",
                      *_change_table(data["changes"]), "",
                      "Thay đổi được tính bằng hiệu (24 muộn − hằng) ở chế độ ba mốc trừ hiệu cùng cặp ở chế độ đủ mốc. "
                      "Khoảng tin cậy bootstrap theo ảnh chỉ mô tả tập hiện có; ảnh từ cùng vị trí không độc lập.", ""]
        if data.get("sites"):
            parts += ["#### Chênh lệch theo vị trí đặt máy", "",
                      *_site_table(data["sites"]), "",
                      "Bootstrap theo ảnh không làm tăng số vị trí độc lập.", ""]
    return "\n".join(parts).strip() + ("\n" if parts else "")
