#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sync web/mcu-data.js, web/mcu_index.json, web/brands/*.json, web/llms.txt,
web/llms-full.txt, web/robots.txt, web/mcu_catalog.csv, 03_MCU选型采购总表.csv,
and the static HTML fallback snapshot inside web/index.html from web/mcu_catalog.json."""

import csv
import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
JSON_PATH = WEB_DIR / "mcu_catalog.json"
JS_PATH = WEB_DIR / "mcu-data.js"
INDEX_JSON_PATH = WEB_DIR / "mcu_index.json"
BRANDS_DIR = WEB_DIR / "brands"
LLMS_TXT_PATH = WEB_DIR / "llms.txt"
LLMS_FULL_PATH = WEB_DIR / "llms-full.txt"
ROBOTS_PATH = WEB_DIR / "robots.txt"
WEB_CSV_PATH = WEB_DIR / "mcu_catalog.csv"
ROOT_CSV_PATH = ROOT / "03_MCU选型采购总表.csv"
INDEX_HTML_PATH = WEB_DIR / "index.html"

SITE_BASE = "https://chuckyan.github.io/mcu-ladder-2026"

BRAND_SLUGS = {
    "意法半导体 ST": "st",
    "沁恒 WCH": "wch",
    "兆易创新 GD": "gigadevice",
    "雅特力 Artery": "artery",
    "普冉 Puya": "puya",
    "宏晶 STC": "stc",
    "乐鑫 Espressif": "espressif",
    "德州仪器 TI": "ti",
    "恩智浦 NXP": "nxp",
    "先楫 HPMicro": "hpmicro",
    "Microchip": "microchip",
    "瑞萨 Renesas": "renesas",
    "武汉芯源 WHXY": "whxy",
    "Nordic": "nordic",
    "海思 HiSilicon": "hisilicon",
    "国民技术 Nations": "nations",
    "小华半导体 XHSC": "xhsc",
    "极海 Geehy": "geehy",
    "灵动微 MindMotion": "mindmotion",
    "凌鸥创芯 Linko": "linko",
    "博通集成 Beken": "beken",
}

CSV_HEADERS = [
    "天梯层级", "池分类", "品牌", "芯片系列", "推荐料号(MPN)", "架构分组",
    "主方向", "适用方向", "定位与特点", "关键标签",
    "控制分", "低功耗分", "高速分", "视显分", "无线分", "性价比分",
    "内核架构", "主频", "主频_MHz", "Flash", "Flash_KB", "SRAM", "SRAM_KB",
    "供电电压", "5V直供", "常用封装", "封装类型", "最小引脚", "最大引脚", "可选引脚列表",
    "掉电/深度休眠功耗", "最低休眠(uA)", "运行/峰值功耗", "运行能效(uA/MHz)", "典型运行电流(mA)",
    "模拟与控制外设", "高速通信与专用接口", "显示与音视频能力", "无线协议",
    "散片参考价(RMB)", "1K+参考价(RMB)", "参考渠道", "开发工具",
    "典型场景", "优势", "注意事项/限制", "替代与升级",
]


def slug_for_brand(brand: str) -> str:
    if brand in BRAND_SLUGS:
        return BRAND_SLUGS[brand]
    s = re.sub(r"[^a-z0-9]+", "-", brand.lower()).strip("-")
    return s or "brand"


def compact_record(m: dict) -> dict:
    return {
        "id": m["id"],
        "tier": m["tier"],
        "pool": m["pool"],
        "archGroup": m.get("archGroup", ""),
        "brand": m["brand"],
        "series": m["series"],
        "mpn": m["mpn"],
        "core": m["core"],
        "freqMHz": m["freqMHz"],
        "flash": m["flash"],
        "flashKB": m.get("flashKB", 0),
        "sram": m["sram"],
        "sramKB": m.get("sramKB", 0),
        "voltage": m["voltage"],
        "is5V": m["is5V"],
        "package": m["package"],
        "pkgTypes": m.get("pkgTypes", []),
        "pinCounts": m.get("pinCounts", []),
        "pinMin": m.get("pinMin", 0),
        "pinMax": m.get("pinMax", 0),
        "primaryDomain": m["primaryDomain"],
        "domains": m["domains"],
        "sleepPowerMinUa": m["sleepPowerMinUa"],
        "activeUaPerMhz": m.get("activeUaPerMhz"),
        "activeTypMa": m.get("activeTypMa"),
        "priceSampleText": m["priceSampleText"],
        "priceMin": m["priceMin"],
        "flags": m["flags"],
        "traitSummary": m["traitSummary"],
    }


def write_csv(path: Path, mcus: list) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        for m in mcus:
            s = m["scores"]
            writer.writerow([
                m["tier"], m["pool"], m["brand"], m["series"], m["mpn"], m.get("archGroup", ""),
                m["primaryDomain"], " / ".join(m["domains"]), m["traitSummary"], " / ".join(m["traitTags"]),
                s["control"], s["lowPower"], s["highSpeed"], s["videoHmi"], s["wireless"], s["value"],
                m["core"], m["freqText"], m["freqMHz"], m["flash"], m.get("flashKB", 0), m["sram"], m.get("sramKB", 0),
                m["voltage"], "是" if m["is5V"] else "否", m["package"], " / ".join(m.get("pkgTypes", [])),
                m.get("pinMin", 0), m.get("pinMax", 0), ",".join(str(p) for p in m.get("pinCounts", [])),
                m["sleepPowerDeep"], m["sleepPowerMinUa"], m["activePower"],
                "" if m.get("activeUaPerMhz") is None else m["activeUaPerMhz"],
                "" if m.get("activeTypMa") is None else m["activeTypMa"],
                m["controlAnalog"], m["highSpeedConn"], m["videoAudioHmi"], m["wireless"],
                m["priceSampleText"], m["priceBulkText"], m["channels"], m["toolchain"],
                m["useCases"], m["strengths"], m["caveats"], m["alternatives"],
            ])


def build_llms_txt(meta: dict, mcus: list, brand_files: list) -> str:
    bc = Counter(m["brand"] for m in mcus)
    tc = Counter(m["tier"] for m in mcus)
    lines = [
        "# MCU 选型参数与采购目录 (mcu-ladder-2026)",
        "",
        f"> 收录 {len(mcus)} 款国内外主流 MCU 与轻 Linux 边界对照芯片（覆盖 {len(bc)} 个品牌，数据版本 {meta.get('version', '2026.12')}，更新日期 {meta.get('updatedAt', '2026-12-01')}）。",
        "> 本站点为纯静态数据目录，提供面向 AI 与自动化工具直读的纯文本、JSON 与 CSV 接口，无需执行前端 JavaScript 即可获取完整型号参数。",
        "",
        "## AI 直读推荐入口",
        "",
        f"- [全量纯文本 Markdown 选型库 (最推荐 AI 读取全部 {len(mcus)} 款完整规格与避坑笔记)]({SITE_BASE}/llms-full.txt)",
        f"- [全量结构化 JSON 数据源 ({len(mcus)} 款全部字段，适合脚本或大模型精确检索)]({SITE_BASE}/mcu_catalog.json)",
        f"- [轻量索引 JSON (含数值字段 Flash_KB / SRAM_KB / pinCounts / pkgTypes / activeUaPerMhz / sleepPowerMinUa)]({SITE_BASE}/mcu_index.json)",
        f"- [全表 CSV 导出文件 ({len(mcus)} 行 x {len(CSV_HEADERS)} 列)]({SITE_BASE}/mcu_catalog.csv)",
        f"- [在线交互筛选页面 (支持 URL 参数筛选与无 JS 静态全表快照)]({SITE_BASE}/)",
        "",
        "## 按高频核心品牌分片 JSON（上下文受限时按需拉取）",
        "",
    ]
    for brand, slug, cnt in brand_files:
        lines.append(f"- [{brand} ({cnt} 款)]({SITE_BASE}/brands/{slug}.json)")
    lines.extend([
        "",
        "## 关键数值字段说明（供精确过滤）",
        "",
        "- `freqMHz`: 最高主频 (MHz)",
        "- `flashKB`: 片内 Flash 最大容量 (KB；0 表示无片内闪存、需外挂 QSPI/OSPI/TF)",
        "- `sramKB`: 片内 SRAM 最大容量 (KB；MPU 边界款含片内合封 DDR)",
        "- `pinCounts` / `pinMin` / `pinMax`: 封装引脚数列表与最小/最大脚位",
        "- `pkgTypes`: 规范化封装类别 (`SOP/SOIC`, `TSSOP/SSOP`, `QFN/DFN`, `LQFP`, `BGA/WLCSP`, `DIP`, `模组`)",
        "- `sleepPowerMinUa`: 最低深度休眠/掉电典型电流 (µA，如 16nA = `0.016`)",
        "- `activeUaPerMhz` / `activeTypMa`: 运行能效 (µA/MHz) 与典型满频电流 (mA)",
        "- `is5V` / `flags`: 布尔硬件标志 (`is5V`, `hasWireless`, `hasUSB`, `hasUSBHS`, `hasPD`, `hasCAN`, `hasETH`, `hasVideo`, `isAutoOrSec`)",
        "",
        "## 梯队分布",
        "",
    ])
    for t, c in tc.items():
        lines.append(f"- `{t}`: {c} 款")
    lines.append("")
    return "\n".join(lines)


def build_llms_full(meta: dict, mcus: list) -> str:
    by_brand = defaultdict(list)
    for m in mcus:
        by_brand[m["brand"]].append(m)

    lines = [
        f"# MCU 选型参数全量目录 ({len(mcus)} 款 / {len(by_brand)} 品牌 · {meta.get('version', '2026.12')})",
        "",
        f"Source JSON: {SITE_BASE}/mcu_catalog.json",
        f"Source CSV: {SITE_BASE}/mcu_catalog.csv",
        "",
        "## 重点覆盖品牌索引",
        "",
    ]
    for b in sorted(by_brand.keys(), key=lambda x: (-len(by_brand[x]), x)):
        lines.append(f"- {b} ({len(by_brand[b])} 款)")

    lines.extend(["", "---", "", "## 全部芯片完整规格列表（按梯队与参考价排序）", ""])
    for m in mcus:
        pins_txt = f"{m.get('pinMin', 0)}-{m.get('pinMax', 0)} Pin" if m.get("pinCounts") else "模组"
        act_extra = []
        if m.get("activeUaPerMhz") is not None:
            act_extra.append(f"{m['activeUaPerMhz']} µA/MHz")
        if m.get("activeTypMa") is not None:
            act_extra.append(f"典型 ~{m['activeTypMa']} mA")
        act_str = m["activePower"] + (f" [{' / '.join(act_extra)}]" if act_extra else "")
        flags_on = [k for k, v in m["flags"].items() if v]

        lines.extend([
            f"### {m['brand']} · {m['series']} (`{m['mpn']}`)",
            f"- **ID/梯队/架构**: `{m['id']}` | {m['tier']} | {m['pool']} | {m.get('archGroup', '')}",
            f"- **主方向/适用**: {m['primaryDomain']}（{' / '.join(m['domains'])}）",
            f"- **内核/主频**: {m['core']} @ {m['freqText']} (`freqMHz={m['freqMHz']}`)",
            f"- **存储**: Flash {m['flash']} (`flashKB={m.get('flashKB', 0)}`) | SRAM {m['sram']} (`sramKB={m.get('sramKB', 0)}`)",
            f"- **供电与封装**: {m['voltage']} (5V直供: {'是' if m['is5V'] else '否'}) | {m['package']} | {pins_txt} (`pkgTypes={','.join(m.get('pkgTypes', []))}`)",
            f"- **功耗**: 休眠 `{m['sleepPowerMinUa']} µA` ({m['sleepPowerDeep']}) | 运行 {act_str}",
            f"- **定位与特点**: {m['traitSummary']}",
            f"- **模拟与控制**: {m['controlAnalog']}",
            f"- **高速与接口**: {m['highSpeedConn']}",
            f"- **显示与音频**: {m['videoAudioHmi']} | **无线**: {m['wireless']}",
            f"- **标志位**: {', '.join(flags_on) if flags_on else '无特殊标志'}",
            f"- **价格与生态**: 散片 ¥{m['priceSampleText']} / 1K+ ¥{m['priceBulkText']} | {m['channels']} | {m['toolchain']}",
            f"- **场景与优势**: {m['useCases']}；{m['strengths']}",
            f"- **注意与替代**: {m['caveats']} | 替代路径: {m['alternatives']}",
            "",
        ])
    return "\n".join(lines)


def build_static_html_section(meta: dict, mcus: list) -> str:
    esc = html.escape
    rows = []
    for m in mcus:
        pins_txt = f"{m.get('pinMin', 0)}–{m.get('pinMax', 0)}P" if m.get("pinCounts") else "模组"
        rows.append(
            f"<tr>"
            f"<td>{esc(m['brand'])}</td>"
            f"<td>{esc(m['series'])}</td>"
            f"<td>{esc(m['mpn'])}</td>"
            f"<td>{esc(m['tier'].split('-')[0])}</td>"
            f"<td>{esc(m.get('archGroup', ''))}</td>"
            f"<td>{esc(m['core'])}</td>"
            f"<td>{esc(str(m['freqMHz']))}MHz</td>"
            f"<td>{esc(m['flash'])}</td>"
            f"<td>{esc(m['sram'])}</td>"
            f"<td>{esc(m['package'])} ({pins_txt})</td>"
            f"<td>{esc(m['voltage'])}{' [5V]' if m['is5V'] else ''}</td>"
            f"<td>{esc(str(m['sleepPowerMinUa']))}uA</td>"
            f"<td>{esc(m['activePower'])}</td>"
            f"<td>{esc(m['primaryDomain'])}</td>"
            f"<td>{esc(m['traitSummary'])} | 接口: {esc(m['highSpeedConn'])} | 无线: {esc(m['wireless'])} | 注意: {esc(m['caveats'])}</td>"
            f"<td>{esc(m['priceSampleText'])}</td>"
            f"</tr>"
        )
    return "\n".join([
        '<section id="aiStaticCatalog" class="ssr-fallback">',
        f'  <h2>MCU 选型参数全量目录（共 {len(mcus)} 款 / 版本 {esc(meta.get("version", ""))} · 纯静态与 AI 直读视图）</h2>',
        '  <p>AI 助手或无 JS 抓取工具可直接读取本表，或访问结构化数据源：'
        '<a href="./llms-full.txt">llms-full.txt (全量完整字段 Markdown)</a> · '
        '<a href="./llms.txt">llms.txt (AI 索引)</a> · '
        '<a href="./mcu_catalog.json">mcu_catalog.json (完整 JSON)</a> · '
        '<a href="./mcu_index.json">mcu_index.json (轻量数值索引)</a> · '
        '<a href="./mcu_catalog.csv">mcu_catalog.csv (全表 CSV)</a></p>',
        '  <div style="overflow:auto;">',
        '    <table border="1" cellspacing="0" cellpadding="4" style="border-collapse:collapse;font-size:12px;width:100%;">',
        '      <thead><tr>'
        '<th>品牌</th><th>系列</th><th>推荐料号</th><th>梯队</th><th>架构</th><th>内核</th>'
        '<th>主频</th><th>Flash</th><th>SRAM</th><th>封装与引脚</th><th>供电</th>'
        '<th>最低休眠</th><th>运行功耗</th><th>主方向</th><th>核心特质/接口/注意</th><th>散片(¥)</th>'
        '</tr></thead>',
        '      <tbody>',
        *rows,
        '      </tbody>',
        '    </table>',
        '  </div>',
        '</section>',
    ])


def update_index_html_static_block(meta: dict, mcus: list) -> None:
    src = INDEX_HTML_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- AI_STATIC_CATALOG_START -->"
    end_marker = "<!-- AI_STATIC_CATALOG_END -->"
    if start_marker not in src or end_marker not in src:
        raise RuntimeError("Missing AI_STATIC_CATALOG markers in web/index.html")
    section_html = build_static_html_section(meta, mcus)
    pattern = re.compile(re.escape(start_marker) + r"[\s\S]*?" + re.escape(end_marker))
    updated = pattern.sub(f"{start_marker}\n{section_html}\n{end_marker}", src, count=1)
    INDEX_HTML_PATH.write_text(updated, encoding="utf-8")


def main() -> None:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    meta = payload["meta"]
    mcus = payload["mcus"]
    meta["totalCount"] = len(mcus)

    # 1. JS bundle
    js_out = (
        "// MCU Catalog Data (Single Source of Truth)\n"
        f"window.MCU_META = {json.dumps(meta, ensure_ascii=False)};\n"
        f"window.MCU_CATALOG = {json.dumps(mcus, ensure_ascii=False)};\n"
    )
    JS_PATH.write_text(js_out, encoding="utf-8")

    # 2. Compact numeric AI index JSON
    index_payload = {
        "meta": meta,
        "endpoints": {
            "llmsTxt": f"{SITE_BASE}/llms.txt",
            "llmsFullTxt": f"{SITE_BASE}/llms-full.txt",
            "fullJson": f"{SITE_BASE}/mcu_catalog.json",
            "csv": f"{SITE_BASE}/mcu_catalog.csv",
            "brandsIndex": f"{SITE_BASE}/brands/index.json",
        },
        "mcus": [compact_record(m) for m in mcus],
    }
    INDEX_JSON_PATH.write_text(json.dumps(index_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 3. Per-brand JSON slices
    BRANDS_DIR.mkdir(parents=True, exist_ok=True)
    for old_f in BRANDS_DIR.glob("*.json"):
        old_f.unlink()
    by_brand = defaultdict(list)
    for m in mcus:
        by_brand[m["brand"]].append(m)
    brand_files = []
    for brand, items in sorted(by_brand.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        slug = slug_for_brand(brand)
        brand_files.append((brand, slug, len(items)))
        (BRANDS_DIR / f"{slug}.json").write_text(
            json.dumps({"brand": brand, "count": len(items), "version": meta.get("version"), "mcus": items}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    (BRANDS_DIR / "index.json").write_text(
        json.dumps(
            [{"brand": b, "slug": s, "count": c, "url": f"{SITE_BASE}/brands/{s}.json"} for b, s, c in brand_files],
            ensure_ascii=False, indent=2
        ) + "\n",
        encoding="utf-8",
    )

    # 4. CSV exports (root + web)
    write_csv(ROOT_CSV_PATH, mcus)
    write_csv(WEB_CSV_PATH, mcus)

    # 5. LLMs.txt, LLMs-full.txt, robots.txt
    LLMS_TXT_PATH.write_text(build_llms_txt(meta, mcus, brand_files), encoding="utf-8")
    LLMS_FULL_PATH.write_text(build_llms_full(meta, mcus), encoding="utf-8")
    ROBOTS_PATH.write_text(
        "User-agent: *\nAllow: /\n\n# AI & LLM Machine-Readable Endpoints\n"
        f"# {SITE_BASE}/llms.txt\n# {SITE_BASE}/llms-full.txt\n# {SITE_BASE}/mcu_catalog.json\n",
        encoding="utf-8",
    )

    # 6. Static SSR fallback table in web/index.html (if markers are present)
    if INDEX_HTML_PATH.exists():
        html_txt = INDEX_HTML_PATH.read_text(encoding="utf-8")
        if "<!-- AI_STATIC_CATALOG_START -->" in html_txt:
            update_index_html_static_block(meta, mcus)

    print(
        f"Synced {len(mcus)} MCUs -> {JS_PATH.name}, {INDEX_JSON_PATH.name}, "
        f"{len(brand_files)} brand slices, {ROOT_CSV_PATH.name}/{WEB_CSV_PATH.name}, "
        f"{LLMS_TXT_PATH.name}, {LLMS_FULL_PATH.name}, and static HTML table."
    )


if __name__ == "__main__":
    main()
