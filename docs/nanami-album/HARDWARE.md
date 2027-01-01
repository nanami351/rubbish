# 7B 硬件核对表

适用范围为 **Waveshare ESP32-P4-WIFI6-Touch-LCD-7B，SKU 32510**。32511 是带相机的 7B-C，其他尺寸、无 B 后缀的型号不能替代本表。此处是选型和上板检查依据，**没有经过实物验收**。先拍下 PCB 正反面、版本丝印、核心板与屏排线料号，再将每行与实物对应。

## 证据和版本

- [微雪中文资料](https://docs.waveshare.net/ESP32-P4-WIFI6-Touch-LCD-7B/)、[英文产品文档](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B)、[产品规格表](https://www.waveshare.com/esp32-p4-wifi6-touch-lcd-7b.htm)、[FAQ](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/FAQ) 对应订货型号。
- [原理图及布置图](https://files.waveshare.com/wiki/ESP32-P4-WIFI6-Touch-LCD-7B/ESP32-P4-WIFI6-Touch-LCD-7B.pdf) 第 1 页为电路，第 2 页为 PCB。本文使用创建日期 2025-09-25 的两页图，SHA-256 为 `d577a6a8d4caafceea1e6770c8877c32db88a8359c67e2285de2ed9dc156dc21`。请从[硬件资源页](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B/Resources-And-Documents)再核对图纸及机械文件。发布日期和 PCB 版本不可互相替代。
- [微雪 BSP 固定源码](https://github.com/waveshareteam/Waveshare-ESP32-components/tree/fb1948e5d82a6b979b2a410f8680f6600e9e8723/bsp/esp32_p4_wifi6_touch_lcd_7b) 与[组件注册表](https://components.espressif.com/components/waveshare/esp32_p4_wifi6_touch_lcd_7b)配合[本地锁文件](../../esp32p4-album-test/dependencies.lock)使用。核查了 3.0.2 包内的板头文件、`display.h`、板级 C 实现及下游组件。包内 README 仍有 HW V1.0 对应 ^1 和 EK79007 1.* 的旧表，不能由此认定 3.0.2 与全部批次兼容。

| 核对项 | 资料或源码证据 | 到货验收 |
|---|---|---|
| P4 | 商品页标 ESP32-P4NRW32X，老图 U13 标 ESP32-P4NRW32。[乐鑫数据手册](https://documentation.espressif.com/esp32-p4_datasheet_en.pdf)将 32X 列为 v3.x。HP 双核 RISC-V 加 LP 单核，应用双核指 HP。英文页标 360 MHz，中文页和新版芯片资料标 400 MHz | 先用 Flash Download Tool 的 Chip Info 或 esptool 读取实际 revision，记录启动日志。不要强刷或修改 eFuse |
| 批次 | [当前 IDF 的 CPU Kconfig](https://github.com/espressif/esp-idf/blob/a49e5531691ca5205c2bba87236967e0823f00cd/components/esp_system/port/soc/esp32p4/Kconfig.cpu)对早期芯片和新版有不同默认值。当前构建范围 v3.1–v3.99，模拟报告 v3.1。微雪 FAQ 还列 v3.0 和早期样片 | 若读到 v3.0 或 v1.x，暂停使用现有镜像，先核对该批次 SDK 支持、最低 revision、时钟和内存组合后重新构建 |
| 存储 | 规格为外置 32 MB NOR Flash 与封装内 32 MB PSRAM。32X 的 HPI 为 16 位数据。Hello、BSP、相册配置 DIO 80 MHz、HEX 200 MHz | 分别核对 Flash ID、容量和启动日志，PSRAM 做全范围与高温负载测试。其余示例的 2 MB Flash 配置不能推断板上容量 |

## 显示与触控

[屏幕规格](https://www.waveshare.com/esp32-p4-wifi6-touch-lcd-7b.htm)列出 7 英寸 IPS、1024×600、五点电容触控、350 cd/m²、600:1、160°、16.7M 色，显示区两个边长为 154.58 和 86.42 mm。规格值未经实测。FAQ 给出 EK79007 和 GT911。尚无与到货排线编号匹配的液晶模组数据手册，原生每色位数、是否 FRC、色域、白点、响应时间和最低稳定亮度均待核实。RGB888 仅确定软件像素和传输配置，无法证明原生 8 bit 或完整 sRGB。

| 通路 | 图纸和驱动交叉结果 |
|---|---|
| P2 和 D-PHY | D0/D1 两条数据 lane 加一条时钟 lane。BSP 每 lane 1000 Mbit/s，LDO 3 设 2.5 V，LCD RESET 为 GPIO33。仅为驱动请求值 |
| DPI | BSP 的 IDF 6 分支调用 [EK79007](https://components.espressif.com/components/espressif/esp_lcd_ek79007) 2.0.2~1 的 `EK79007_1024_600_PANEL_60HZ_CONFIG_CF`。请求 52 MHz，水平同步脉宽/后肩/前肩为 10/160/160，垂直为 1/23/12。理论 52,000,000 ÷ 1354 ÷ 636 ≈ 60.39 Hz。相册模拟日志实际调整为 48 MHz、HFP 56、行总长 1250，推算约 60.38 Hz。两者均非实测刷新率 |
| 位深 | `display.h` 有固定 16 位、1344/635 等宏，实际板级函数按配置选 RGB888、24 bpp 和 3 帧。用调用链和面板规格核对参数，不能直接拿两个大数作同步脉宽 |
| 背光 | GPIO32 经 R48、BL_CTRL、R87/C93、R85 接 U12 AP3032 的反馈网络。BSP 用 LEDC 低速、5 kHz、10 bit，通道 1，`output_invert=1`，逻辑 duty 为 `floor(1023 × 百分比 / 100)`。高亮命令对应引脚更多低电平。需测 0/1/10/50/80/100% 下波形、亮度、发热、闪烁和上电闪白，百分比与光通量未必线性 |
| J3 触摸 | [GT911 驱动](https://components.espressif.com/components/espressif/esp_lcd_touch_gt911) 的 7 位地址 0x5D、0x14，BSP 依次探测。图纸 GPIO23 经 R54 接 RESET_TP，INT_TP 到 TP1。BSP 的 touch RST/INT 都为 NC，注释称共用 LCD 复位，图中 RESET_LCD 和 RESET_TP 却分开。先实测冷启动地址、装配和时序，勿靠注释驱动 GPIO23 或假定中断可用 |

触摸验收要覆盖四角、横竖屏坐标映射、长按与滑动冲突、待机唤醒、反复断电和总线恢复。通用 dsi 示例与 7B BSP 用的 EK79007 驱动主版本不同。

## 存储和无线共存

按原理图第 1 页 SD1、U1 和[乐鑫硬件设计说明](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/schematic-checklist-esp32p4.html)核对。以下数字均为 **P4 侧** GPIO，槽名使用 IDF 枚举。

| 设备 | 槽和接线 | 约束 |
|---|---|---|
| MicroSD | `SDMMC_HOST_SLOT_0`，CLK 43，CMD 44，D0–D3 为 39/40/41/42 | BSP 4-bit、HIGHSPEED、LDO 4、无 CD/WP，最多打开 5 个文件。R5–R10 上拉到 VO4，Q1 控制卡供电，GPIO45 有下拉。BSP 挂载路径未显式切换 45。实测插卡、复位及供电极性，不能用挂载失败自动格式化用户卡 |
| ESP-Hosted | slot 1，CLK 18，CMD 19，D0–D3 为 14/15/16/17，GPIO54 经 R33 接 C6 CHIP_PU。GPIO6 经 R31 接 C6 IO2 | 图中 C6-MINI-1-N4 区域标可选，产品页列装 C6。实测固件的主机设置为 4-bit、40 MHz。C6 端 IO20–23 为数据线、IO18/19 为 CLK/CMD。检查板上模组和电阻实装 |

P4 没有原生 Wi-Fi。C6 需与主机协议、传输方式及版本匹配的协处理器固件。H4 提供 C6 IO9、GND、RXD、TXD。按微雪 FAQ 先读版本、备份可恢复的厂商固件，确认独立下载模式后才考虑刷写。P4 应用 OTA 不会自然升级 C6。

[官方双槽示例](https://github.com/espressif/esp-hosted-mcu/tree/fe99f6abaf8a7245d6fce09d7403f562dd13a94e/examples/mcu_hosted_sdio_sdmmc_combined)和其中的 `sd_card_functions.c` 特别处理共享控制器的初始化。统一管理控制器所有权，先建立 Hosted 再挂卡，卡卸载时不能反初始化仍被无线使用的总线。上板用扫描、读写、校验、再次扫描、拔卡重插及 Wi-Fi 重连验证，再加入连续刷屏。两个槽位独立布线并不保证 DMA、带宽和驱动生命周期互不影响。

## I²C、音频与扩展

- SDA 7、SCL 8，BSP 端口 1、400 kHz、启用内部上拉。图中 R90/R91 为 2.2 kΩ，外部 H10 的 D_SDA/D_SCL 经 M1 NDC7002N，R58/R59 为 4.7 kΩ 上拉到 VCC。H3 图注默认 3.3 V，可选 5 V。先断电检查焊桥，再实测 VCC 和空闲电平，确认模块自带上拉和并联等效阻值、总线电容与上升时间。传感器按 3.3 V 方案评估，禁止默认接受 5 V。
- 音频 ES8311、ES7210、双麦克风、功放占用 I²S MCLK 13、BCLK 12、LRCK 10、输出 9、输入 11、功放使能 53。`esp_codec_dev` 1.5.11 的默认地址字节 0x30/0x80 在驱动右移一位后为 **0x18/0x40**，需实测 ACK，即便未启用音频也要留意冲突。
- [VEML7700](https://www.vishay.com/docs/84286/veml7700.pdf) 常见版地址 0x10，供电 2.5–3.6 V，核对订货后缀。传感器开窗避开背光漏光和手部遮挡，先用不同亮度纯色图检查自反馈。
- [LIS2DW12](https://www.st.com/resource/en/datasheet/lis2dw12.pdf) 地址由 SA0/SDO 决定，**优先 0x19**，0x18 与 ES8311 默认地址重合。选有可核查 SA0 和 CS 接法的模块，先扫总线再接入，整机固定后标定轴向。两种传感器均未定型。
- P3 候选为 2、3、4、5、28、29、30、31、34、36，P1 为 46–52。17 路引出不等于全部空闲。确认绑带、下载调试、复用和外设电源域，避开 GPIO35 BOOT 及 0/1 的晶振。P1 另有 BAT、VO4 等电源网，不能当作通用供电入口。

## 电源安全与外壳

**首版只使用单个 USB-C 口供电，先留空两种电池座。** 以下是原理图网络追踪，不提供并联供电接法。

| 路径 | 能确认的部分 | 不能由图纸保证的部分 |
|---|---|---|
| USB-C | H1 UART 和 H2 USB1.1 FS 分别经 USB0_5V、USB1_5V 及 Q2/U4、Q5/U23 汇到 VCC_5V。SW2/Q8 控制 Core_5V，U3 生成 ESP_3V3。USB-A 经 U2 到 VBUS_OUT | 没有确认 PD 高压协商、双输入均流、反灌上限或连续额定输入。U3 旁 3A MAX 不能作为整板供电承诺。不要从 USB-A、排针或 BAT 反向供电，不混接多个电源 |
| 主电池 | J4 BAT 与 GND，微雪标 MX1.25 正向。U20 ETA6098 从 VCC_5V 经 L10 接 BAT，U21 SCT12A0DHKR 经 L9 升压至 Boost_5V，再经 Q3/U18 接回 VCC_5V。Q4 参与 EN 控制。R92/R93 为 200 kΩ/100 kΩ，理想分压 GPIO20 ≈ BAT/3 | 存在充电、升压和选择网络。尚未确认实装版本的充电终止、温度保护、反接保护、过流、边充边用行为、切换掉压和持续带载。SW2 断开也不能断言充电支路断电。分压不等于电量计 |
| RTC | BAT1 单独接 ESP_VBAT，图有 D1 和 C41，Y3 为 32.768 kHz。P4 内建 RTC。当前相册配置用内部 RC 且未启用 ESP_VBAT_INIT_AUTO | 图中座子文字含 CR1220，但微雪明确只接受 **1220 尺寸可充电 3.0–3.3 V**。不得装普通一次性 CR1220，不接主电池。先核实外部 D1 和芯片内部充电路径、实际电压电流及电池规格，再测断电保持和漂移 |

依据为上列原理图、[微雪接口说明](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-7B)、[乐鑫 VBAT 说明](https://docs.espressif.com/projects/esp-iot-solution/en/latest/low_power_solution/esp32p4_vbat.html)和[松下可充电纽扣电池安全说明](https://energy.panasonic.com/dam/master/pdf/en/safety/Safety_Precautions_and_Usage_Guidance_Coin-type-Rechargeable-Lithium_EN.pdf)。乐鑫文档提示其方案有测试性质，实际支持要查冻结 SDK。不能把芯片参考接法直接套到带额外支路的成板。

**电池与 UPS 的放行条件**

1. 向微雪取得对应 PCB 版的主电池推荐型号、接口极性、允许电压、保护要求和连续带载条件。未取得可核对的 U20/U21 具体批次原厂参数前，不给电池型号、充电电流或续航承诺。
2. 用合适的仪器和受保护的测试条件验证充放电、满充终止、动态负载、拔插输入时电压谷值、反向电流和热稳态。对照电芯及器件厂商限制，超限即停。先验证背光最高、SD 写入与无线同时工作的峰值，再判断能否长期插电。
3. 如板载路径不能证明可靠，先保留纯 USB 模式。后续比较有明确 PowerPath、输入限流、温度管理和负载优先规格的整机电源方案。[TI PowerPath 说明](https://www.ti.com/product/BQ24074)仅作功能对照，不代表该芯片适配此板或可直接并接。切换、低电提醒、停止写入、同步并卸卡和真正断电都需要独立验证。
4. 外壳按机械图与实物量孔。预留 USB 插头弯曲、TF 卡弹出、开关、BOOT/RESET、C6 天线净空、FPC 弯曲半径和维护拆装空间。为背光、降压、升压和充电区留散热通道，传感器避开热源。电池如获批准须避免挤压、穿刺和受热。装壳后重测温升、触控、无线和两种摆放方向。
