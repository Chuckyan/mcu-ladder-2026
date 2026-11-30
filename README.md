# mcu-ladder-2026

面向多品类硬件开发的 MCU 选型天梯池、参数对照库与交互式检索目录（收录 119 款常用国内外 MCU 及轻 Linux 边界对照芯片，覆盖 36 个品牌）。

- **在线交互目录（GitHub Pages）**：`https://chuckyan.github.io/mcu-ladder-2026/`（推送 `main` 后通过 GitHub Actions 自动构建发布）
- **Cloudflare Pages / EdgeOne Pages 接入**：直接关联本仓库，构建命令留空，输出目录填写 `web` 即可自动同步更新
- **本地离线使用**：直接双击打开 [`web/index.html`](./web/index.html)

---

## 目录结构

| 文件 / 目录 | 说明 |
| :--- | :--- |
| [`web/index.html`](./web/index.html) | 零外部 CDN 依赖的交互式参数检索页面（支持 8 方向分类、架构分组、外设与车规/安全复选、休眠电流/价格过滤、右侧规格抽屉、最多 4 款并排参数对比、导出 CSV） |
| [`web/mcu_catalog.json`](./web/mcu_catalog.json) | 单一数据源（119 款芯片的结构化规格、Datasheet 典型休眠/运行功耗、外设标志位、参考价与注意事项） |
| [`web/mcu-data.js`](./web/mcu-data.js) | 由 `mcu_catalog.json` 生成的离线/静态站点数据包 |
| [`03_MCU选型采购总表.csv`](./03_MCU选型采购总表.csv) | 119 款 × 38 字段选型采购总表（UTF-8 BOM 编码，Windows Excel / WPS 直接双击无乱码） |
| [`01_MCU选型天梯池与市场全景指南.md`](./01_MCU选型天梯池与市场全景指南.md) | 双层选型池架构（自用主力 + 常备标准库 + 专项备选）、产品场景矩阵、工具链收敛与工程避坑清单 |
| [`02_MCU选型与采购执行目录.md`](./02_MCU选型与采购执行目录.md) | T0–T6 分档代表料号（MPN）、模组与裸片成本边界、渠道策略与实验室首期备料清单（完整 119 款见总表及在线目录） |
| [`04_MCU方向特质图谱与全网发布部署指南.md`](./04_MCU方向特质图谱与全网发布部署指南.md) | 8 大硬件方向分类对照、nA–µA 深度休眠功耗阶梯榜与低功耗实测核查项 |
| [`scripts/sync_catalog.py`](./scripts/sync_catalog.py) | 维护脚本：修改 `web/mcu_catalog.json` 后运行即可同步更新 `web/mcu-data.js` 与 `03_MCU选型采购总表.csv` |

---

## 八大选型方向

1. **控制与电源**：互补死区 PWM、150–184ps HRTIM、CORDIC/FMAC、高速同步 ADC/OPA/CMP、编码器解码
2. **超低功耗**：nA–亚微安掉电/待机、保持 RAM 唤醒、LPTIM 与段码 LCD 电池表计
3. **高速与互联**：240–800MHz+ 主频、零等待 TCM、USB 2.0 HS / USB 3.0 PHY、以太网与多路 CAN-FD
4. **显示与音视频**：段码/RGB/LTDC/MIPI-DSI 屏显、DVP/MIPI-CSI、ISP、H.264/H.265 编码与音频 Codec
5. **无线与物联网**：BLE 5.4/6.0、8KHz 2.4G、星闪 SLE、Wi-Fi 4/6、5GHz 双频、Thread/Zigbee/Matter、LoRa
6. **专用接口**：Type-C USB-PD PHY、双 USB、可编程状态机 PIO/PIOC、NFC 与电容触摸
7. **5V 宽压与安规**：1.65–5.5V 宽压直供免 LDO、高 ESD/EFT 抗干扰、TrustZone/PSA L3/国密算法
8. **边缘 AI 与 DSP**：片上 NPU（600 GOPS – 0.5 TOPS）、向量扩展（PIE/Helium）与双精度 FPU/DSP

---

## 数据维护与更新

如需新增芯片、修正实测功耗或更新价格区间，只需编辑 [`web/mcu_catalog.json`](./web/mcu_catalog.json)，然后执行：

```bash
python scripts/sync_catalog.py
```

脚本会自动重新生成 `web/mcu-data.js` 和带 UTF-8 BOM 的 `03_MCU选型采购总表.csv`。推送到 `main` 分支后，GitHub Pages 与关联的 Cloudflare Pages 会自动完成更新。
