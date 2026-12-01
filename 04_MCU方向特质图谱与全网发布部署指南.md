# MCU 八大方向特质图谱、实测低功耗阶梯与静态部署指南

> 配套文件：
> - 在线交互式选型目录（GitHub Pages）：`https://chuckyan.github.io/mcu-ladder-2026/`
> - AI 助手直读入口：`https://chuckyan.github.io/mcu-ladder-2026/llms-full.txt` · `llms.txt` · `mcu_catalog.json` · `mcu_index.json`
> - 交互式参数查询目录（本地双击可用，也可直接托管为静态站点）：[`web/index.html`](./web/index.html)
> - 236 款芯片（36 品牌）× 47 字段参数总表（UTF-8 BOM，Excel 直接打开）：[`03_MCU选型采购总表.csv`](./03_MCU选型采购总表.csv)

---

## 一、 按方向特质选型（8 类硬件倾向）

同价位 MCU 的主要差异在于硅片面积向哪一类外设倾斜。立项时先确定核心约束方向，再对照具体料号：

| 方向分类 | 关键硬件特征 | 代表型号（低价 → 高阶） | 常见误选风险 |
| :--- | :--- | :--- | :--- |
| **1. 控制与电源** | 互补死区 PWM、150–184ps HRTIM、CORDIC/FMAC、高压摆率 OPA + 高速比较器、同步多 ADC、零等待 TCM、编码器解码 | `CH32V007` / `LKS32MC038/081` → `MM32SPIN0280` / `PY32MD320` → `PY32F403` / `CH32M030` → `MSPM0G3507` / `AT32M416` → `STM32F334/G431` / `GD32G553` → `HPM5361` → `STM32G474` → `TI C2000` / `HPM6E80` | 用通用 Wi-Fi MCU 跑高频开关电源或高动态伺服，中断抖动导致控制环失稳 |
| **2. 超低功耗** | nA 至亚微安掉电/待机、保持 RAM 唤醒、LPTIM/LPUART、低功耗比较器、片内电荷泵段码 LCD | `STC8G1K08A`(0.4µA) → `PY32L020`(0.7µA) → `HC32L110/L130` / `CW32L010/L083` / `GD32L235` → `CH592`(0.3µA) → `MSPM0L1306` / `RA2L1` → `STM32U073/U385` / `STM32L431` / `STM32U575` → `nRF54L15` | 用 ESP32-C3 做纽扣电池温湿度/门磁，Wi-Fi 瞬态峰值电流（~335mA）很快拉垮 CR2032 |
| **3. 高速与互联** | 240–800MHz+ 主频、零等待 TCM/SRAM、内置 480M USB HS / 5G USB 3.0 PHY、以太网、高速并口与 16位 ADC | `CH32V203` → `HPM5301` → `CH32V307/V317` / `AT32F405` / `N32H474` → `AT32F435/437/F457` → `RA6M5` / `XMC4700` → `CH569`(USB3) / `CH32H417` → `GD32F527` / `STM32H750/743/723` → `i.MX RT1062/1176` → `HPM6750` / `GD32H759` | 用全速 USB（12Mbps，实际吞吐 < 800KB/s）做高速采集卡或图传，带宽受限 |
| **4. 显示与音视频** | 段码/RGB/LTDC/MIPI-DSI、DVP/MIPI-CSI、ISP、H.264/H.265 编码、2D/2.5D 图形加速、大 PSRAM/DDR、音频 Codec | `STC8H4K64LCD`(段码) → `ESP32-S3`(≤480×480) → `BK7258` → `ESP32-P4`(1080P MIPI+H.264) → `STM32U5G9`(DSI) / `STM32H750/H743` / `HPM6750` / `i.MX RT1176` → `STM32N6` → 轻 Linux `STM32MP135` / `T113-S3` / `RV1106` / `SG2002` | 用无大 RAM/图形加速的通用 M4 推 ≥800×480 彩屏动画，帧率过低 |
| **5. 无线与物联网** | BLE 5.4/6.0、8KHz 2.4G、星闪 SLE、Wi-Fi 4/6、5GHz 双频、Thread/Zigbee/Matter、LoRa Sub-GHz、4G Cat.1 | BLE/Matter: `PHY6222` / `CH572` / `CH592` / `CH585` / `CH32V208` / `CC2340R5` / `STM32WB09/WB55/WBA55` / `EFR32MG24` / `nRF52840` / `nRF54L15`<br/>星闪: `BS21` / `WS63`<br/>Wi-Fi: `ESP32-C2/C3/C61/C6/C5` / `GD32VW553` / `BK7231N/7258` / `BL616`<br/>LoRa/蜂窝: `ASR6601` / `STM32WL55/WLE5` / `Air780E` | 车间/展会等 2.4G 拥堵区用单频 Wi-Fi 频繁丢包（应选 5GHz `ESP32-C5`）；小批量硬画裸片 RF 增加认证与良率成本 |
| **6. 专用接口** | 原生 Type-C USB-PD PHY、双 USB、可编程状态机 PIO/PIOC、多路 CAN-FD / 8路 UART、NFC、EtherCAT、触摸 | `CH32X035`(PD+PIOC) → `CH32V203`(双USB) → `PY32F072` / `CH32L103` → `CH585`(HS USB+NFC) → `RP2350`(12×PIO) → `STM32G071`(双UCPD) / `STM32G0B1` → `HPM6E80`(TSN/ECAT) | 做 PD 快充配件时用普通 3.3V MCU 外挂 LDO + PD 协议芯片，增加面积与 BOM |
| **7. 5V 宽压与安规** | 1.65–5.5V 宽压免 LDO、高 ESD/EFT 抗干扰、AEC-Q100 车规、TrustZone/PSA L3/国密硬件安全 | 5V 工控/家电: `PY32F002B/030`、`STC8G1K08A/H8K64U`、`MS51`、`STM8S003`、`ATtiny1616`、`PIC18F27Q43`、`CW32F030`、`HC32F460`<br/>安全与车规: `WS63`(国密)、`N32G455`(国密)、`GD32A503`/`AT32A403A`(车规)、`STM32H562/U575`(PSA L3)、`S32K144`(车规) | 强继电器/感性负载现场用抗干扰弱的 3.3V 芯片，容易出现复位或跑飞；车载/出口项目未预留车规或安全合规型号 |
| **8. 边缘 AI 与 DSP** | 片上 NPU (600 GOPS – 0.5 TOPS)、向量指令 (PIE/Helium)、双精度 FPU/DSP/TFPU | `AI8051U`(TFPU) → `ESP32-S3`(语音) → `HPM5361`(双精度DSP) → `RV1106`(0.5T NPU) / `SG2002`(1T TPU) → `STM32N6`(600 GOPS) | 在普通 M4 上软跑 CNN 目标检测，推理延时无法满足实时要求 |

---

## 二、 深度休眠功耗阶梯参考（Datasheet 25℃ 典型值）

| 档位 | 代表型号 | 掉电 / 深度休眠电流 | 备注 | 适用供电 |
| :--- | :--- | :--- | :--- | :--- |
| **< 200 nA** | `STM32U073` | Shutdown **16 nA** / Standby+RTC **160 nA** | 带段码 LCD、Stop2 全 RAM 820nA | 锂亚电池 / 能量收集 |
| | `STM32G071` | Shutdown **30–40 nA** / Standby 320–500 nA | 带双路 USB-C PD | 便携快充 / 欧美长待机 |
| | `STM32WL55` | Shutdown **31 nA** / Standby+RTC 1.1 µA | 双核片内 LoRa | 户外长寿命 LoRa 节点 |
| | `STM32H562` | Shutdown **60–100 nA** / Standby+RTC 3.5 µA | 250MHz M33 + 内置 SMPS | 便携加密/医疗终端 |
| | `MSPM0G3507` | Shutdown **80 nA** / Standby 1.5 µA | 双 4MSPS ADC + 零漂 OPA | 电池精密模拟表头 |
| | `STM32G431 / G474` | Shutdown **130 nA** / Standby 130–885 nA | 电机与数字电源兼顾低关断 | 便携电动工具 / 储能 |
| **0.2 – 1.0 µA** | `CH592` / `CH585` / `nRF52840` | Shutdown **0.3 µA** / BLE 休眠 1.5–3.2 µA | BLE 0dBm 发射仅 ~4.8–5.5 mA | CR2032 纽扣电池无线 |
| | `CW32L010 / L083` | DeepSleep **0.35–1.0 µA** (L083 开 LCD ~2–4 µA) | 1.65–5.5V 宽压 + 段码 LCD | 干电池 / 水气表 |
| | `STC8G1K08A` *(自用)* | Power-Down **0.4 µA @3.3V / 0.6 µA @5V (RAM 保持)**；开 WKT ~2.2 µA | 极限约 0.2 µA，外部中断唤醒 | 遥控器 / 电池按键开关 |
| | `CH32V203` *(自用)* | Standby **0.5 µA**；运行 ~45–52 µA/MHz | 144MHz 满频仅约 7.5 mA | 便携 USB/传感模块 |
| | `nRF54L15` | System OFF **0.6–0.8 µA** / System ON Sleep 1.8 µA | 22nm + BLE 6.0 测距 | 穿戴 / 数字车钥匙 |
| | `PY32L020` | Deep Stop **0.7 µA** (1.7–5.5V 宽压) | 低成本 32 位 ULP | 长待机传感节点 |
| | `PY32F002B` | Stop (LPR, RAM 保持) **~1.0–1.5 µA** | 1.7–5.5V 宽压 32 位 | 电子烟 / 小便携设备 |
| **1.5 – 10 µA** | `GD32F303/407`、`AT32F403A/435`、`STM32H750/723` | Standby **1.5–4.5 µA** | 高主频 M4/M7，唤醒算力强 | 锂电池便携仪表 |
| | `ESP32-C3 / C6 / S3` | Deep-Sleep **5–7 µA** (关 RTC 1 µA)，**Wi-Fi TX 峰值 335–450 mA** | 适合锂电池低占空比上报，不适合纽扣电池 | 聚合物锂电 / 18650 |

### 实测低功耗核查项（避免板级漏电掩盖芯片指标）
1. **替换高静态电流 LDO**：开发板常用 `AMS1117` 自身静态电流约 5 mA，实测低功耗需换 `HT7333` / `ME6206` / `TPS7A02` 等微安/纳安静态 LDO，并断开电源 LED 与 USB 转串口芯片供电。
2. **处理所有未用 IO**：休眠前避免引脚悬空，按手册设为模拟输入或固定电平；`STC8G` 务必清零 `ADC_POWER` 及模拟通道数字输入允许位 `PxIE`。
3. **物理断开调试器**：测电流前拔掉 SWD / WCH-Link / J-Link 连线。
4. **外部分压与洗板**：电池电压采样分压电阻若直连电池，100kΩ 在 3.3V 下即消耗 33 µA，需加 MOS 开关控制；测 nA 级静态电流须清洗 PCB 助焊剂残留。

---

## 三、 静态目录公网部署与 AI 直读方案

[`web/`](./web/) 为纯静态零后端目录（无任何外部 CDN 依赖），同时提供面向人机交互与面向大模型直接抓取的静态文件：

1. **GitHub Pages（已启用自动构建与发布）**
   - 交互主页：`https://chuckyan.github.io/mcu-ladder-2026/`（页面自身内置无 JS 静态 236 款参数全表与 `<link rel="alternate">` 发现标签，支持 URL 参数筛选，例如 `?brand=普冉%20Puya&pin=20&flashMin=64`）。
   - **AI 助手直读入口**（把网址直接发给 AI 时可优先使用以下端点）：
     - `https://chuckyan.github.io/mcu-ladder-2026/llms-full.txt`（236 款全量完整字段 Markdown，最适合 AI 单次读取全部型号与避坑/替代记录）
     - `https://chuckyan.github.io/mcu-ladder-2026/llms.txt`（AI 索引及分品牌入口）
     - `https://chuckyan.github.io/mcu-ladder-2026/mcu_catalog.json` / `mcu_index.json` / `brands/*.json`
     - `https://chuckyan.github.io/mcu-ladder-2026/mcu_catalog.csv`（47 列全表 CSV）
   - 推送更新至 `main` 分支后，由 [`.github/workflows/deploy-pages.yml`](./.github/workflows/deploy-pages.yml) 自动发布 `web/` 目录。
2. **Cloudflare Pages / 腾讯云 EdgeOne Pages / 阿里云 ESA Pages**
   - 直接关联本仓库（构建命令留空，输出目录填 `web`）或直接拖拽上传 [`web/`](./web/)，静态端与 AI 端点同样生效。
3. **飞书多维表格 / 腾讯文档智能表格（免部署、群内协作）**
   - 直接导入 [`03_MCU选型采购总表.csv`](./03_MCU选型采购总表.csv)（236 款 × 47 字段），开启“互联网获得链接的人可阅读”或附加勘误表单。
