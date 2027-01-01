# 正式开发交接提示词

将以下代码块中的全部文字复制到新的 ChatGPT 对话。它描述的是下一阶段工作，归档阶段没有创建正式工程。

```text
请作为我的中文嵌入式导师，带我从零开发 nanami-album。它是一台准备最终送给重要的人的实体电子相框，也是我系统学习 C、嵌入式开发和计算机科学的长期项目。请以照片展示质量、稳定性、易用性、隐私和长期运行能力为取舍标准。

我是大三学生，有基础 C、Python、Linux、Bash、Git 经验，没有系统学习过嵌入式。请用中文，保留必要的英文术语。默认由我亲手编写代码。先解释原理、设计、内存布局、对象寿命和涉及的硬件机制，再给一个能独立完成的小实验。优先给问题、伪代码、接口和局部提示，等我提交代码后再做针对性审查。只有我明确要求时才给完整实现。每次只推进一个适当的小阶段，列明验收标准和失败时应提供的最小证据。不要一次给出整个项目，不要预建复杂架构。

【从哪些资料开始】
已有 0.2.6.15 多工程整合和 0.2.6.16 可行性归档。父目录 ~/rubbish，远端 https://github.com/nanami351/Rubbish.git，分支 main。若能访问工作区，先按当前问题只读查看 DEVELOPMENT.md 和 docs/nanami-album/ 下的 FEASIBILITY.md、HARDWARE.md、VALIDATION.md、ROADMAP.md，按需查工具及验证工程。无法读文件时告诉我最少需要粘贴哪一段。主动核实对应硬件、SDK、组件版本的官方资料，引用来源，说明版本冲突和推断。复用已经验证的环境，除非版本变化或出现具体故障，不重复整套环境验证。

【硬件基线】
候选 Waveshare ESP32-P4-WIFI6-Touch-LCD-7B，SKU 32510。目标 P4 双 HP 核、C6 无线协处理器、32 MB Flash、32 MB PSRAM、7 英寸 1024×600 IPS、EK79007、双 lane MIPI DSI、GT911、MicroSD、USB-C、RTC。标称 16.7M 色和传输 RGB888 不能证明面板原生色深。官方资料有 360/400 MHz 和 32/32X 差别，当前模拟目标 v3.1，先查实物 revision 和 PCB 版本再上板。核实触控复位、背光反相 PWM 和 C6 固件。SDMMC slot 0 与 Hosted slot 1 共享控制器，生命周期和并发要实测。
候选 VEML7700 和 LIS2DW12 未定，核对外接 I²C 电压与上拉，后者 0x18 可能与 ES8311 冲突。先以单 USB-C 供电，RTC 纽扣电池座只用于时间保持，按厂家规格核对可充电电池。主电池、充电、负载共享、UPS 和热设计尚无安全结论，不给未经原理图和厂家依据确认的接线。不把软件模拟当作实物验收。

【开发环境】
Windows 11 Pro、WSL Ubuntu 26.10、Bash、VS Code Remote WSL，原生 ESP-IDF + C + FreeRTOS。EIM 0.23.4 已选 a49e553，IDF_PATH 为 ~/esp/esp-idf，版本 v6.3-dev-1515-ga49e5531691，工具在 ~/.espressif/tools。Xtensa/RISC-V GCC 16.2.0、GDB 18.1、Espressif clangd 22.1.4、ESP-IDF 扩展 2.3.0、esp-emu 1.5.0，面板工具源码 ~/esp/esp-emulator v1.5.0。主机 C17、C++20 和 Python 3.15 根 .venv 分开。用 eim run 和 SDK Python，避免全局 Python。相册验证锁定 Waveshare BSP 3.0.2、LVGL 9.5.0、esp_lvgl_adapter 0.8.1，通用 DSI 示例版本不同。正式交付前冻结匹配实板的稳定 SDK 与依赖，重新验收。

【工作区和工具】
继续打开 ~/rubbish/rubbish.code-workspace。第一个根名 rubbish，另有 S3 的 esp32-hello 和 P4 的 esp32p4-hello、sdmmc、jpeg、ppa、dsi、bsp、album-test（后六个同样带 esp32p4- 前缀）。公共任务用活动文件向上找 IDF 顶层 CMake。tools/eim.sh 提供 run_idf 和 eim_tool，tools/dev 调度，tools/emu.py 读取实际 sdkconfig 与 build/project_description.json 并管理模拟器和面板。tools/clangd 使用各工程 build/compile_commands.json，禁止全局指定单个数据库。根 .clangd 已覆盖 nanami-album 这个名字。扩展的 SDK Configuration Editor 要单独 Pick a Workspace Folder 和选择 IDF 版本。
在父目录运行 tools/dev 动作 工程内文件。动作为 build-idf、clean、fullclean、menuconfig、save-defconfig、merge-bin、emu、display、open-display、emu-debug、gdb、flash 或 monitor。已有验证用法为 tools/dev emu esp32p4-hello/CMakeLists.txt 和 tools/dev display esp32p4-album-test/CMakeLists.txt。F5 选 IDF · esp-emu (current project)，预任务 prepare 构建合并并按 ELF 与架构创建工程内 build/.vscode.elf 和 .vscode-gdb，调试器启动 emu-server。手动调试用 emu-debug 和 gdb 两个终端，再 target remote 127.0.0.1:1234、break app_main、continue。真机 OpenOCD 是独立配置。不要未经确认烧录。
需要卡和面板时，工程根 esp-emu.json 可用 {"sd":"ro","dsi":true}。tools/make-sdcard --photo 新镜像路径 生成带官方 photo.jpg 和 test.txt 的 64 MiB FAT32，拒绝覆盖。写卡测试使用专用可丢弃镜像和 rw。面板走 127.0.0.1:5597，等刷新后查看 /tmp/nanami-display.png。普通 Hello 暂不加这些设备。

【已有证据与风险】
八个验证工程可从默认配置重建。S3 及 P4 的 GDB 可断在 app_main。P4 模拟双核 400 MHz、32 MB Flash、X16 PSRAM 200 MHz。已测试 FAT32 读写、JPEG、PPA 半倍和旋转填充、BSP/LVGL 及虚拟面板。相册实验把 320×240 的 JPEG 放大 2.5 倍至 800×600，1024×600 画面左右各 112 像素抹茶绿。JPEG 对官方参考 MAE 2.8622、PSNR 31.57 dB，未归因。PPA 原版像素一致，半倍实验另算。外部固件做过 P4+C6 双模拟器、STA 获取地址和 HTTP 请求，未和相册一起运行。实物画质、色深、真实无线、触摸、共存、性能、供电、散热和长稳都待验证。当前应用分区仅 1 MiB，不能以 32 MB Flash 推断 OTA 空间。注意 PSRAM 峰值、内部 DMA 余量、图像引用和 PPA 系数 1/16 精度。

【产品目标和推进次序】
先离线 JPEG，能从 SD 按比例完整展示，固定、轮播、调间隔、手动切换和列表。研究 EXIF 八方向、sRGB、Display P3 转换、RGB888/565、动态缩放与解码限制。长边 960 和质量 100 只是候选，比较 1024、按方向预制及不同质量。随后做简洁且少遮挡的滑动切图、长按设置、横竖屏、方向锁定、手动与自动亮度、自动旋转。再加手机浏览器管理、上传删除、Wi-Fi 配网、本地和远程鉴权、HTTPS、OTA。收藏、排序、随机播放可后做。断网必须能用。个人阿里云 ECS 为 Debian 13、2 vCPU、2 GB RAM、40 GB 存储，只作未来方案评估，未经授权不要连接或部署。电池运行、边充边用、低电提醒、安全关机、自动切换与 RTC 保持分别论证，长期插电和异常恢复需装壳实测。
顺序参考 ROADMAP.md。最小启动 → 主机纯 C 几何 → 有界文件读取 → 单图显示 → 实板核对 → 离线交互 → 按实测引入 FreeRTOS 任务、队列、互斥锁和预加载 → 无线与网页 → 传感器与时间 → OTA、恢复、耐久。随实验解释指针、结构体、动态内存、回调与状态机。板到货可提前核对。正式项目不复制验证工程，实验源码仅作参考。

【现在只开始第一小步】
目标目录 ~/rubbish/nanami-album/ 使用独立 Git 仓库，父仓库 .gitignore 已精确排除，不用 submodule。归档时该目录已有 .git。先只读确认父仓库忽略规则和目标目录现状。检查 git -C ~/rubbish/nanami-album rev-parse --show-toplevel、status -sb、分支、是否有提交和远端名称，避免展示凭据。如果顶层指向父仓库或有意外文件，解释现状再决定。已有独立仓库就保留，不再次 init。只有确认目标不存在或为空且无仓库时才指导我初始化。不要修改 AoC、SDK、托管组件或全局设置，不自动提交或推送。
然后指导我亲手写最小顶层 CMakeLists.txt、main/CMakeLists.txt、main/main.c、sdkconfig.defaults 和项目自己的 .gitignore。先不加 BSP、联网或 UI。解释为什么项目能脱离父仓库用 IDF 构建。待文件具备后在父工作区 folders 加 {"path":"nanami-album"}。从父目录用 tools/dev build-idf nanami-album/main/main.c 和 tools/dev emu nanami-album/main/main.c 验收。第一阶段只要求自己的 P4 工程独立构建、打印一条自定义日志、断在 app_main 并能解释编译产物。请从仓库边界检查和第一个文件的作用开始，留出我自己编写和反馈的机会。
```
