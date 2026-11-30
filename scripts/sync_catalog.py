#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sync web/mcu-data.js and 03_MCU选型采购总表.csv from web/mcu_catalog.json."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "web" / "mcu_catalog.json"
JS_PATH = ROOT / "web" / "mcu-data.js"
CSV_PATH = ROOT / "03_MCU选型采购总表.csv"

CSV_HEADERS = [
    "天梯层级", "池分类", "品牌", "芯片系列", "推荐料号(MPN)",
    "主方向", "适用方向", "定位与特点", "关键标签",
    "控制分", "低功耗分", "高速分", "视显分", "无线分", "性价比分",
    "内核架构", "主频", "Flash", "SRAM", "供电电压", "5V直供", "常用封装",
    "掉电/深度休眠功耗", "最低休眠(uA)", "运行/峰值功耗",
    "模拟与控制外设", "高速通信与专用接口", "显示与音视频能力", "无线协议",
    "散片参考价(RMB)", "1K+参考价(RMB)", "参考渠道", "开发工具",
    "典型场景", "优势", "注意事项/限制", "替代与升级",
]


def main() -> None:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    meta = payload["meta"]
    mcus = payload["mcus"]
    meta["totalCount"] = len(mcus)

    # 1. Regenerate web/mcu-data.js
    js_out = (
        "// MCU Catalog Data (Single Source of Truth)\n"
        f"window.MCU_META = {json.dumps(meta, ensure_ascii=False)};\n"
        f"window.MCU_CATALOG = {json.dumps(mcus, ensure_ascii=False)};\n"
    )
    JS_PATH.write_text(js_out, encoding="utf-8")

    # 2. Regenerate CSV (UTF-8 with BOM for Windows Excel)
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        for m in mcus:
            s = m["scores"]
            writer.writerow([
                m["tier"], m["pool"], m["brand"], m["series"], m["mpn"],
                m["primaryDomain"], " / ".join(m["domains"]), m["traitSummary"], " / ".join(m["traitTags"]),
                s["control"], s["lowPower"], s["highSpeed"], s["videoHmi"], s["wireless"], s["value"],
                m["core"], m["freqText"], m["flash"], m["sram"], m["voltage"], "是" if m["is5V"] else "否", m["package"],
                m["sleepPowerDeep"], m["sleepPowerMinUa"], m["activePower"],
                m["controlAnalog"], m["highSpeedConn"], m["videoAudioHmi"], m["wireless"],
                m["priceSampleText"], m["priceBulkText"], m["channels"], m["toolchain"],
                m["useCases"], m["strengths"], m["caveats"], m["alternatives"],
            ])

    print(f"Synced {len(mcus)} MCUs -> {JS_PATH.name}, {CSV_PATH.name}")


if __name__ == "__main__":
    main()
