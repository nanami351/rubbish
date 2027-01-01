# 验证记录与复现边界 · 0.2.6.16

[开发命令](../../DEVELOPMENT.md) · [结论和预算](FEASIBILITY.md) · [上板清单](HARDWARE.md)

## 如何读这些结果

**本轮复测**指本次在 Windows 11 + WSL Ubuntu 26.10 实际运行。**历史**指用户记录或 0.2.6.15 的结果。**源码**指读到的配置和控制流。**估算**见可行性报告。所有涉及板卡电气、功耗、画质及可靠性的结论均**待实物验证**。表内“启动”指 esp-emu 1.5.0 的模拟执行。

仅将八个工程的待归档输入、公共配置和脚本复制到临时路径，起始无 `sdkconfig`、`build/`、`managed_components/`、SD 镜像或虚拟环境。使用本机已安装的 EIM 0.23.4、SDK `a49e5531691ca5205c2bba87236967e0823f00cd` 和可用的组件源/缓存。所有工程均完成 `build merge-bin`。逐项排序比较生成的 `CONFIG_` 赋值，八组与工作区现有值相同。DSI、BSP、相册的三份锁均逐字节相同。未验证空缓存、全新操作系统或离线安装。

| 工程 | 本轮复测证据 | 边界 |
|---|---|---|
| [S3 Hello](../../esp32-hello/) | Xtensa，240 MHz、32 MB Flash、16 MB PSRAM，加载只读 SPI 卡 CS14，Hello 与 app_main 断点 | 日志有 OPI STR 回退 DIO。Hello 不访问卡文件 |
| [P4 Hello](../../esp32p4-hello/) | 两核、v3.1、400 MHz、32 MB 外置 Flash、32 MB X16 PSRAM 200 MHz，自检 OK | RISC-V GDB 在同源码改名副本验证 |
| [SDMMC](../../esp32p4-sdmmc/) | 独占可写的 64 MiB FAT32，读回 `Hello EMUSD!`、`Nihao EMUSD!`，卸载成功 | 禁止用保存原件的卡做写入实验 |
| [JPEG](../../esp32p4-jpeg/) | 完成解码和 Base64 回传，尺寸及误差如下 | 与官方 PPM 存在差异 |
| [PPA](../../esp32p4-ppa/) | 0.5 倍版本完成 SRM 与 Fill。中央 160×120 全部非零，边界为 x=80…239、y=60…179，8 像素边框颜色一致 | 180° 由源码确认。半倍结果缺独立逐像素金图 |
| [DSI](../../esp32p4-dsi/) | LVGL 示例经 co-sim 生成 1024×600 PNG | 通用面板配置 |
| [BSP](../../esp32p4-bsp/) | Waveshare 3.0.2、背光 80% 命令、LVGL adapter 启动并生成 1024×600 PNG | 不测实际亮度、触控与颜色 |
| [相册测试](../../esp32p4-album-test/) | 只读 FAT32 上的 `photo.jpg` → JPEG → PPA 2.5 倍 → LVGL 9.5.0 → BSP/DSI 虚拟输出 | 一张固定例图，未测轮播、替换与长时间资源回收 |

新镜像由 `tools/make-sdcard` 生成。检查 FAT、提取 JPEG 与仓库原件比对，测试重复调用、悬空符号链接、含空格路径和两次同时创建同一路径，只有一个创建者成功。原工作区卡、配置与既有备份保留。

### 图像复核

- 取 [官方 JPEG](../../esp32p4-jpeg/main/assets/image.jpg) 320×240、43,700 B。按行连接 `JPEG_DECODE_BASE64 ` 后的内容再 Base64 解码。230,400 B 按 BGR 换为 RGB，与 [P6 参考图](../../esp32p4-jpeg/golden_output.ppm)去掉文件头后的像素比对。令 d 为每通道绝对误差，MAE 为 d 均值，PSNR 为 `10 log10(255² / mean(d²))`。任一通道不同算一个差异像素。
- **本轮与用户此前结果一致**。MAE 2.8622，PSNR 31.57 dB，53,730 / 76,800 个像素不同，最大通道误差 72。未确定原因。下一步同输入、同参数分别取模拟器、实物和独立软件解码的原始数据，再逐项控制色度上采样、矩阵、截断和舍入。
- 对照实验单独复制该 SDK 的 `examples/peripherals/ppa/ppa_transform`，只设 P4 目标。提取 `IMAGE_BASE64 `，按小端 RGB565 读字，参考图按 R/B 取高 5 位、G 取高 6 位量化。原版 1 倍、180° 加填充的差异为 **0**。5 位用 `(v<<3) OR (v>>2)`，6 位用 `(v<<2) OR (v>>4)` 展开，RGB888 与[参考图](../../esp32p4-ppa/golden_result.ppm)完全一致。该结果复现了此前记录。仓库半倍版本与同图有 65,402 个差异像素，不能套用原版断言。
- 三份面板 PNG 均核对签名、块 CRC、IHDR 尺寸、IDAT 解压长度及 IEND。相册输出 RGB8，全 600 行左右各 112 个像素为抹茶绿 `#E8EFDF`，相邻内侧像素均不同于背景。`(1024−800)/2 = 112`。本次文件 SHA-256 为 `cd15a6c55ec6990d4961d523e9b04dae464a93f5c9d942547a9c66ccb3a00cfd`。PNG 编码可能变化，优先检查像素。等 `Photo display completed` 后的刷新再截帧。

### 双模拟器网络单独实验

用户历史记录包括 ESP-Hosted、Wi-Fi、DHCP 与 HTTP。本轮按[模拟器说明](https://github.com/espressif/esp-emulator/blob/v1.5.0/docs/guides/HOSTED.md)复用了父仓库外 `~/esp/esp_hosted/examples/wifi/sta/` 下已构建的 `cp` 和 `mcu_host`，版本日志为 3.1.0-133-gfe99f6ab，host 带本地改动。未将二进制、配置、凭据或该外部工程纳入归档。仅克隆父仓库不能重建这对固件。

先开 C6，后开 P4，分别给相应 ELF、合并镜像和 `--hosted bridge:slave:SOCKET`、`--hosted bridge:host:SOCKET`，SOCKET 替换为同一个临时 Unix socket 路径。用户态网络 `user,net=10.0.2.0/24`。本轮 STA 报告地址 10.0.2.2/24 和网关 10.0.2.1，取得地址的行为与 DHCP 一致，未单独抓包。虚拟网关 8080 转到本机回环的一次性测试端点，收到 `GET /test.txt`，固件收到 HTTP 200 和约定正文。未连接 ECS。没有验证真实射频、手机到相框的入站服务、C6 出厂固件或同时读卡和联网。

### 工具与非前缀名称

在临时工作树中把 P4 Hello 的输入复制为 `nanami-album`，临时工作区注册同名根。`tools/dev prepare` 定位工程、生成 ELF/GDB 链接。用工作区的 query-driver 运行 clangd 22.1.4，加载该目录的编译数据库和 RISC-V 驱动，零错误。按调试配置启动 server，以两套 GDB 18.1 分别在 S3 和改名 P4 命中 `app_main` 并读取调用栈。结束后检查 1234、5597、8080 无监听。独立临时文件也通过 C17、C++20 和 Python 3.15 虚拟环境运行。没有在父仓库创建正式工程。

**历史** 0.2.6.15 已测试 OpenDebugAD7 的断点、单步、停止与重启。当前轮未点击 VS Code F5 或 SDK Configuration Editor，未在 macOS、OpenOCD 和实物上验收。

## 最短复现路径

先按[开发指南](../../DEVELOPMENT.md)第 1、5 节准备 EIM、面板源码和三张测试卡。下列命令在父仓库根执行，SDMMC 使用可丢弃卡。面板任务逐个运行，等输出稳定再 Ctrl+C。

```bash
for p in esp32-hello esp32p4-{hello,sdmmc,jpeg,ppa,dsi,bsp,album-test}; do
    tools/dev merge-bin "$p/CMakeLists.txt" || break
done
tools/dev emu esp32-hello/CMakeLists.txt --server-only --exit-on 'Hello world!'
tools/dev emu esp32p4-hello/CMakeLists.txt --server-only --exit-on 'Hello world!'
tools/dev emu esp32p4-sdmmc/CMakeLists.txt --server-only --exit-on 'Card unmounted'
tools/dev emu esp32p4-jpeg/CMakeLists.txt --server-only --exit-on 'JPEG decode demo done'
tools/dev emu esp32p4-ppa/CMakeLists.txt --server-only --exit-on 'PPA image processing demo done'
tools/dev display esp32p4-album-test/CMakeLists.txt
```

### 归档来源与许可

[对应 IDF 示例树](https://github.com/espressif/esp-idf/tree/a49e5531691ca5205c2bba87236967e0823f00cd/examples)下的 `get-started/hello_world`、`storage/sd_card/sdmmc`、`peripherals/jpeg/jpeg_decode`、`peripherals/ppa/ppa_transform`、`peripherals/lcd/mipi_dsi` 是参考来源。两份输入 `image.jpg` 和 `image.rgb` 及两份 PPM 均与 SDK 对应文件逐字节核对。保留示例版权、测试脚本和 [Apache-2.0](licenses/Apache-2.0.txt)、[CC0](licenses/CC0-1.0.txt)、[Unlicense](licenses/Unlicense.txt) 文本，各文件以自身声明和上游条款为准。BSP 目录的 Hello pytest 是模板遗留。本轮未运行整套官方 pytest。
