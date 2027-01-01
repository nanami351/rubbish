# rubbish 开发指南

用 VS Code Remote WSL 打开 `rubbish.code-workspace`。保留第一个根 `rubbish` 的名字与位置，clangd 扩展从这里找 `tools/clangd`，任务也通过这个根引用脚本。工作区另外列出八个工程根，指向同一棵目录下各自的工程目录。

| 目录 | 用途 | 模拟器附加设备 |
| --- | --- | --- |
| `C/`、`nweb/`、根目录与独立的 `AoC/` | 主机 C17、C++20、Python，根 `.venv` 与 `.build/` | 无 |
| `esp32-hello` | ESP32-S3，Xtensa | 可选 SPI 卡，只读，CS 14 |
| `esp32p4-hello` | P4 双核 RISC-V 启动和调试 | 无 |
| `esp32p4-sdmmc` | FAT 文件读写 | 可写 SDMMC 镜像 |
| `esp32p4-jpeg`、`esp32p4-ppa` | 内嵌图像解码、变换 | 无 |
| `esp32p4-dsi`、`esp32p4-bsp` | MIPI DSI 示例、Waveshare BSP 3.0.2 | dsi-view |
| `esp32p4-album-test` | SD → JPEG → PPA → LVGL RGB888 → DSI | 只读 SDMMC 与 dsi-view |

- 打开并保存一个工程内文件，运行 `Tasks: Run Task`。`tools/dev` 从 `${file}` 向上找引用 `tools/cmake/project.cmake` 的工程，切到工程目录后执行命令。主机任务使用原来的 `Current file` 调试项。
- 模拟调试选择 `IDF · esp-emu (current project)`。F9 在 `app_main` 内设断点，F5 自动构建、合并、启动模拟器和 GDB。换工程后继续使用同一调试项。
- 扩展按钮、Doctor、SDK Configuration Editor 跟随扩展选中的根。切换工程时请核对状态栏，具体见第 1 节。

除特别说明外，命令从仓库根目录执行。

## 1. 新机器初始化

1. 使用无空格的检出路径。WSL 建议放在 Linux 文件系统中，例如 `~/rubbish`，从 Ubuntu 终端运行 `code rubbish.code-workspace`，确认 VS Code 左下角显示 WSL。macOS 直接打开同一工作区文件。
2. Ubuntu 新机准备主机开发工具。`dosfstools` 和 `mtools` 仅在新建 FAT 镜像时需要。macOS 安装 Xcode Command Line Tools（`xcode-select --install`）、Python 3 和支持 C++20 的工具链，主机调试使用 LLDB。
3. 每台机器单独创建根虚拟环境。已有可用的 `.venv` 可跳过创建。依赖按脚本需要安装，AoC 独立检出到 `AoC/`。
4. 安装工作区推荐的 C/C++、clangd、Python、Python Debugger、Pylance 和 ESP-IDF 扩展。使用 WSL 时确认扩展在远端启用。只做主机开发时可用系统 clangd，不依赖 ESP-IDF。

```bash
# 仅 Ubuntu 新机
sudo apt update
sudo apt install git build-essential gdb clangd python3 python3-venv cmake ninja-build dosfstools mtools

# 在仓库根目录
python3 -m venv .venv
.venv/bin/python -V
.venv/bin/python -m pip check
```

### ESP-IDF 环境

按 [EIM 安装指南](https://docs.espressif.com/projects/idf-im-ui/en/latest/) 和[平台依赖说明](https://docs.espressif.com/projects/idf-im-ui/en/latest/prerequisites.html) 安装 ESP-IDF Installation Manager。已有安装先用 `eim list` 确认。为 ESP32-S3 和 ESP32-P4 准备 SDK、独立的 IDF Python 环境、CMake（工程要求 ≥ 3.22）、Ninja、Xtensa 与 RISC-V GCC/GDB、OpenOCD、Espressif clangd 与 esp-emu。确认 VS Code 任务环境也能找到 `eim`。

本机基线为 WSL Ubuntu 26.10、EIM 0.23.4、ESP-IDF `v6.3-dev-1515-ga49e5531691`、ESP-IDF 扩展 2.3.0、Python 3.15、两套 GCC 16.2.0 和 GDB 18.1、Espressif clangd 22.1.4 和 EIM 管理的 esp-emu 1.5.0。开发版 SDK 的版本以实际命令输出为准。

```bash
eim list
# 仅在需要切换时执行，将参数替换为本机列表中的名称
eim select a49e553
eim run '"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" --version'
eim run 'command -v xtensa-esp32s3-elf-gcc xtensa-esp32s3-elf-gdb riscv32-esp-elf-gcc riscv32-esp-elf-gdb openocd esp-emu'
eim run 'esp-emu --version'
tools/clangd --version
tools/s3-gdb --version
```

`eim run '命令'` 在当前选中的环境内执行一次命令。外层单引号让 `IDF_PATH` 和 `IDF_PYTHON_ENV_PATH` 在激活后展开。单次指定其他安装可用 `eim run '命令' 安装名`。脚本通过 `tools/eim.sh` 使用默认选择，构建显式调用 IDF 自己的 Python。不要把 IDF 依赖装进根 `.venv`。

在命令面板运行 `ESP-IDF: Pick a Workspace Folder`，选择实际工程（例如 `esp32p4-album-test`），再用 `ESP-IDF: Select Current ESP-IDF Version` 选择与 CLI 相同的 SDK。运行 `ESP-IDF: SDK Configuration Editor`，确认目标后再保存，随后重新 Build。扩展 2.3.0 使用自己选中的工作区根，切换源文件不会替它切换。已打开旧配置页时先关闭再切换。也可以使用跟随活动文件的 `IDF · Menuconfig`。

**重新克隆**　按上述步骤恢复工具和根虚拟环境。用 `eim list` 和扩展状态栏核实 SDK，`eim_config.toml` 可能保留旧安装信息。确认所需交叉工具和 `esp-emu` 在 `eim run` 内可见。每个工程第一次 Build 从 `sdkconfig.defaults` 生成本地配置，依赖管理器按 `main/idf_component.yml` 和 `dependencies.lock` 恢复组件，需要可用的组件源或缓存。另行恢复 SD 镜像和显示工具（第 5 节）。八个工程的复测边界见[验证记录](docs/nanami-album/VALIDATION.md)。

## 2. 主机程序与 AoC

| 用途 | VS Code | 终端示例 |
| --- | --- | --- |
| 编译当前文件 | `C/C++ · Build`，Ctrl+Shift+B，macOS 用 ⇧⌘B | `tools/dev build test.c` |
| 编译并运行 | `C/C++ · Run` | `tools/dev run test.c` |
| 运行 Python | `Python · Run` | `tools/dev python path/to/script.py "参数 1"` |
| 调试 | F5 选择 `C/C++ · Current file` 或 `Python · Current file` | 主机 GDB 示例为 `gdb .build/test.c.out` |

C 使用 C17，C++（`.cpp`、`.cc`、`.cxx`、`.C`）使用 C++20。默认编译器是 `cc` 和 `c++`，`CC`、`CXX` 可分别指定单个可执行文件。单文件任务带调试信息并关闭优化，输出到 `.build/<相对文件名>.out`。检测到 IDF 工程会拒绝单文件编译。F5 先编译，再用 Linux GDB 或 macOS LLDB 启动。

`run` 和 `python` 会把文件名后的参数原样传给程序，工作目录为源文件所在目录，便于读取同目录输入。Python 任务和 debugpy 固定使用 `.venv/bin/python`。若编辑器运行按钮或 Pylance 指向别处，使用 `Python: Select Interpreter` 重新选择根环境。AoC 也可用这些任务，代码和输入由它自己的仓库管理。

## 3. clangd 与编译数据库

工作区关闭 C/C++ 扩展的 IntelliSense 和自动分析，保留其 `cppdbg` 调试器。`tools/clangd` 优先使用显式的 `ESP_CLANGD`，随后查询所选 EIM 环境的 `clangd`。查询失败时尝试 `IDF_TOOLS_PATH`（默认 `~/.espressif`）下的 `tools/esp-clangd` 或 `esp-clangd`，最后使用 PATH 中的 `clangd`。

根 `.clangd` 将 `esp32*` 和 `nanami-album` 目录排除在主机语言设置之外。现有 S3 的 `esp32-hello/.clangd` 指向自己的 `build`。`esp32p4-*`、`esp32s3-*` 和 `nanami-album` 用 clangd 的 Ancestors 搜索，从当前文件向上找最近的 `build/compile_commands.json`。新 S3 还加 `-mcpu=esp32s3`，P4 保留构建生成的 RISC-V 参数。两类规则只过滤不兼容的 GCC 选项。工作区 `--query-driver` 允许受信任的主机和两套交叉编译器提供系统头文件。不要在根设置全局 `--compile-commands-dir` 或把某工程的数据库复制到根目录。

从仓库根运行下面的检查（可选工具 `jq`），核对 `Loaded compilation database`、驱动路径和诊断。共享 SDK 头文件可能被多个工程引用，检查宏时请从所属工程的翻译单元进入。

```bash
tools/clangd "$(jq -r '.settings["clangd.arguments"][1]' rubbish.code-workspace)" \
  --check=esp32p4-album-test/main/hello_world_main.c
```

首次打开、跨机器迁移或 Fullclean 后先运行 `IDF · Build`。检查数据库存在且编译器指向本机 SDK，再执行 `clangd: Restart language server`。单独调用 `tools/clangd --check=…` 时还需传入工作区的 `--query-driver` 参数。

## 4. 构建与配置 ESP-IDF 工程

`esp32-hello` 的目标板为 **ESP32-S3-DEV-KIT-N32R16V-M**，32 MB Flash、16 MB Octal PSRAM、CPU 240 MHz、PSRAM 80 MHz。`sdkconfig.defaults` 选择 Octal Flash STR、Octal PSRAM、强栈保护、彩色日志和 Debug 日志上限。日志上限不改变默认 Info 输出级别。

`esp32p4-hello`、`esp32p4-bsp` 和 `esp32p4-album-test` 本机为双核 400 MHz、32 MB Flash 和 32 MB 16-Line PSRAM 200 MHz。SDMMC、JPEG、PPA 和 DSI 示例保留各自原有配置，包括 2 MB Flash，SDMMC 没有启用 PSRAM。模拟器提供的容量与固件是否启用该外设是两件事。

以下任务需先选中工程内的文件。终端也可以直接传入 `esp32-hello/CMakeLists.txt`。

| 工作区任务 | `tools/dev` 动作 | 作用 |
| --- | --- | --- |
| `IDF · Build` | `build-idf` | 编译，生成 ELF、分区表、应用二进制与编译数据库 |
| `IDF · Clean` | `clean` | 清理构建产物，保留 CMake 配置 |
| `IDF · Fullclean` | `fullclean` | 清空该工程的构建目录，本机 IDF 还会执行 remove_managed_components，下一次构建需重新恢复依赖 |
| `IDF · Menuconfig` | `menuconfig` | 交互修改本机 `sdkconfig` |
| `IDF · Save defconfig` | `save-defconfig` | 将最小配置写回工程的 `sdkconfig.defaults` |
| `IDF · Build and merge-bin` | `merge-bin` | 先构建，再生成 `build/merged-binary.bin` |
| `IDF · esp-emu` | `emu` | 构建、合并、运行，按工程配置自动启动面板 |
| `IDF · esp-emu GDB server` | `emu-debug` | 构建、合并，等待手动 GDB 连接 |
| `IDF · esp-emu + DSI view` | `display` | 联合启动，要求工程配置 DSI |
| `IDF · Open DSI PNG` | `open-display` | 用 `code --reuse-window` 打开最近一帧 |
| `IDF · Flash (hardware)` | `flash` | 烧录实物，执行前核对设备和端口 |
| `IDF · Monitor (hardware)` | `monitor` | 串口监视，Ctrl+] 退出 |

```bash
tools/dev build-idf esp32-hello/CMakeLists.txt
# 使用其他 idf.py 选项时直接在工程目录运行
cd esp32-hello
eim run '"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" build merge-bin'
```

本机实测 Clean 会留下旧的 `merged-binary.bin`。清理或单独 Build 后，复用镜像前用 `IDF · Build and merge-bin` 重新合并。调试时脚本会拒绝缺失 ELF 或 ELF 新于镜像的情况，但时间戳无法证明两个文件完全匹配。

现有 `sdkconfig` 的值优先。Fullclean 不会重置它。要验证全新默认值，在不含 `sdkconfig` 和 `build/` 的临时副本中构建。保存默认值前先检查已有修改，保存后审查 `git diff -- esp32-hello/sdkconfig.defaults`。不要用已有备份名覆盖旧文件。

## 5. esp-emu、SD 卡与网络

当前 QEMU Xtensa `9.2.2 (esp_develop_9.2.2_20260417)` 的 ESP32-S3 模型仅接受 2、4、8、16 MB Flash 镜像，已用临时 32 MB 镜像复现 `Drive size error`。本工程主要使用 **esp-emu**，保留目标板 32 MB 配置。

### S3 兼容入口

以下命令在 `esp32-hello/` 执行。`IDF · esp-emu` 等价于不带参数的 `./run.sh`。

```bash
./run.sh                                # 构建、合并、启动，Ctrl+C 停止
./run.sh --build-only                   # 只构建并生成 build/merged-binary.bin
./run.sh --server-only --exit-on 'Hello world!'  # 复用镜像，看到输出后退出
ESP_EMU_SD= ./run.sh --net user,net=10.0.3.0/24
```

- 两个模式开关只能放在首位并且互斥。`--build-only` 不接受额外参数。`--server-only` 跳过构建，需要当前工程的构建元数据、ELF 和非空合并镜像，只有传入 `--gdb` 才会监听调试端口。其他启动参数传给 esp-emu，可用 `eim run 'esp-emu --help'` 查看。
- 默认使用 `--chip esp32s3 --psram-size 16M` 和用户态网络 `user,net=10.0.2.0/24`。网关与 DNS 是 `10.0.2.1`，固件地址为 `10.0.2.2`。指定 `--net` 可覆盖默认后端。
- 默认寻找工程目录的 `sdcard.img`，以 `ro,cs=14` 只读方式挂到 SPI。不存在时提示并跳过。`ESP_EMU_SD="/path/to/my card.img" ./run.sh` 可切换镜像，路径不能含逗号。相对路径按工程目录解析。设为空可禁用 SD。不要用 `--save-state` 做普通试跑，它会改写固件镜像。
- 在 Ubuntu 新建额外的 64 MiB FAT 测试镜像可用 `mkfs.fat -C scratch.img 65536`，先确认文件名未占用。不要对已有镜像重新格式化。

**本机模拟验证**覆盖了 ROM 启动、`Hello world!`、32 MB Flash 容量报告、16 MB PSRAM 识别与内存自检、80 MHz PSRAM 和 240 MHz CPU 日志、只读镜像加载及用户态网络初始化。示例没有在固件中挂载 FAT 或发起网络请求。启动时可见 MSPI 调谐回退，模拟 Flash 被识别为 Quad 并从 OPI STR 切到 DIO。上述结果不能验证真机总线模式、时序或硬件稳定性。

### P4 与工程级参数

`tools/dev` 用 `tools/eim.sh` 的 `run_idf` 构建，`eim_tool` 定位所选 SDK 环境中的模拟器、Python 与调试器。`tools/emu.py` 用 Python 标准库读取构建元数据、配置设备和启动进程。S3 的 `run.sh` 只保留原命令行入口。`tools/clangd` 与 `tools/s3-gdb` 分别提供语言服务器和原有 Xtensa GDB 入口。

```bash
tools/dev emu esp32p4-hello/main/hello_world_main.c --exit-on 'Hello world!'
tools/dev merge-bin esp32p4-ppa/CMakeLists.txt
tools/dev emu esp32p4-ppa/CMakeLists.txt --server-only
tools/dev display esp32p4-album-test/main/hello_world_main.c
```

目标取自工程的 `sdkconfig`，并与 `build/project_description.json` 的 `target` 与 `project_path` 交叉检查。P4 默认传 `--chip esp32p4 --psram-size 32M`，两种芯片共用 `--firmware build/merged-binary.bin --net user,net=10.0.2.0/24`。显式 `--net`、`--psram-size`、`--sd` 或 `--cosim-tcp` 会代替对应默认项，自己传 co-sim 地址时自行管理面板。

普通 P4 无需 `esp-emu.json`。需要设备时在工程根放一个 JSON 对象，例如相册测试使用 `{"sd":"ro","dsi":true}`。`sd` 可取 `"ro"`、`"rw"`、`"ro,cs=14"` 或 `null`，`dsi` 是布尔值。镜像缺失时会提示并省略 `--sd`，此时依赖卡的固件无法完成测试。相册测试需要 FAT32 根目录存在 `photo.jpg`。新建镜像后可用 `mtools` 的 `mcopy -i sdcard.img photo.jpg ::/photo.jpg` 写入照片，使用前先停模拟器并核对目标。

**SDMMC 示例会写卡。** `"rw"` 会传裸镜像路径，建议使用可丢弃的副本。例如从仓库根执行以下命令。不要给多个工程共用一张可写镜像。

```bash
work=$(mktemp -d)
cp esp32p4-sdmmc/sdcard.img "$work/card.img"
ESP_EMU_SD="$work/card.img" tools/dev emu esp32p4-sdmmc/CMakeLists.txt --exit-on 'Card unmounted'
```

### 从零恢复三个测试镜像

从父仓库根执行所需的行。每行创建独立的 64 MiB FAT32 裸卷，根目录均含 `test.txt`。无需 root、loop 设备或挂载。先停止使用目标卡的模拟器。

```bash
tools/make-sdcard esp32-hello/sdcard.img
tools/make-sdcard esp32p4-sdmmc/sdcard.img
tools/make-sdcard --photo esp32p4-album-test/sdcard.img
fsck.fat -n esp32p4-album-test/sdcard.img
mdir -i esp32p4-album-test/sdcard.img ::
mtype -i esp32p4-album-test/sdcard.img ::/photo.jpg | cmp - esp32p4-jpeg/main/assets/image.jpg
```

`--photo` 只复制仓库中的官方 JPEG 到 `/photo.jpg`。脚本先在同目录生成镜像，再用硬链接发布，需目录已存在且支持硬链接。已有文件或符号链接会导致拒绝创建。旧卡要保留时换新文件名，通过 `ESP_EMU_SD` 指向新卡。只读由模拟器参数控制，S3 和 album-test 默认只读，SDMMC 需要独占可写卷。时间戳、卷序列号可能不同，按文件内容和 FAT 检查验收。

### MIPI DSI 虚拟面板

准备与 esp-emu 1.5.0 对应的官方 `esp-emulator` v1.5.0 源码，默认放在 `~/esp/esp-emulator`，其他路径用 `ESP_EMULATOR_DIR` 指向源码根。选择 dsi、bsp 或 album-test 内的文件，运行 `IDF · esp-emu + DSI view`。普通 `IDF · esp-emu`、手动 GDB server 和 F5 也会按 `dsi` 自动启动面板。无需另开终端。

模拟器监听 `--cosim-tcp 127.0.0.1:5597`，官方 `tools/cosim-tcp.py 5597 dsi-view --out /tmp/nanami-display.png` 作为客户端接入。输出文件在三项测试之间共享，可用绝对路径 `ESP_EMU_PNG` 覆盖。看到 `Photo display completed` 后还要等后续帧写出，再用 `IDF · Open DSI PNG` 查看。该任务需要 Remote WSL 的 `code` 命令，打开的是最近写出的 PNG，启动前的旧图不会自动清空。过早使用 `--exit-on` 会只得到初始化画面。

用 Ctrl+C、终止对应任务或 Shift+F5 停止。脚本用目录锁阻止同工程重复操作，面板独占一个会话。启动前检查端口，模拟器通过 `exec` 保持调试适配器所管理的 PID。面板在连接关闭后写出末帧并退出，尚未连上时官方客户端最多重试约 5 秒。无需清理 PID 文件。不要用全局 `pkill`。ESP-Hosted P4+C6 双模拟器仍使用原有手动流程。

## 6. F5 自动调试与手动备用流程

### 正常使用 F5

1. 选中实际工程内源文件，在 `app_main` 的可执行行按 F9。确保 1234 空闲，显示工程还需要 5597。选择 `IDF · esp-emu (current project)`，按 F5。
2. `preLaunchTask` 运行 `IDF · Prepare esp-emu`，核对 `${fileWorkspaceFolder}` 和活动文件对应的工程，执行 `build merge-bin`。失败时先排错，避免选择继续调试旧产物。
3. VS Code 的启动参数需要确定路径。每个工程在自己的 `build/` 下生成 `.vscode.elf` 和 `.vscode-gdb` 两条符号链接。前者来自 `project_description.json` 的 `app_elf`，后者按实际目标指向 `xtensa-esp32s3-elf-gdb` 或 `riscv32-esp-elf-gdb`。多个工程都叫 `hello_world.elf` 也可以独立调试。
4. `cppdbg` 以 `tools/dev emu-server` 启动已构建的镜像，附加 `--gdb 1234 --gdb-halt`。模拟器暂停在复位入口。适配器在标准输出和错误输出中等待 `GDB stub listening on :1234`，最多 30 秒。GDB 读取 ELF、连接 `127.0.0.1:1234`，设置断点后继续。F10 单步，F5 继续，Shift+F5 停止。
5. esp-emu 1.5.0 实测监听 `0.0.0.0:1234`。只在可信且受限的网络中调试，避免将端口转发到外部。停止后可按第 9 节检查。

本机通过 C/C++ 扩展的 OpenDebugAD7 适配器测试了任务命令、两种架构的断点、调用栈、单步、停止与再次启动。VS Code 窗口快捷键和 SDK Configuration Editor 界面仍需在编辑器中确认。

### 手动启动 server

自动启动失败时，运行任务 `IDF · esp-emu GDB server`，或从仓库根目录使用下面两个终端。**不要同时启动自动 F5 配置**，否则会重复占用 1234。

```bash
# 终端 A，会构建并等待调试器
tools/dev emu-debug esp32p4-hello/main/hello_world_main.c
# 刚完成 merge-bin 时，可改用
# tools/dev emu esp32p4-hello/CMakeLists.txt --server-only --gdb 1234 --gdb-halt
```

```bash
# 终端 B，在监听提示出现后执行。两个终端传同一工程的文件。
tools/dev gdb esp32p4-hello/main/hello_world_main.c
# S3 也可继续用 esp32-hello/run.sh --gdb 1234 --gdb-halt
# 搭配 tools/s3-gdb esp32-hello/build/hello_world.elf
```

```gdb
set remotetimeout 20
target remote 127.0.0.1:1234
break app_main
continue
bt
```

结束时在 GDB 内执行 `kill` 并确认，然后 `quit`。若终端 A 仍在运行，用 Ctrl+C 或 `Tasks: Terminate Task` 停止对应任务。不要在模拟调试时加载 `build/gdbinit/connect`，它连接 OpenOCD 的 3333 并发送硬件复位命令。

## 7. OpenOCD 真机调试（待上板验证）

工作区保留 S3 默认配置。P4 真机调试前需在扩展选中对应工程，在该根的本机设置中按接线选择 OpenOCD 配置，内置 USB JTAG 可核对 `board/esp32p4-builtin.cfg`。模拟器的芯片自动选择不会改写真机配置。以下是 S3 原流程。

1. 先核对板型、Flash、PSRAM 和 USB 接口。使用支持数据传输的线连接板载 ESP32-S3 原生 USB Serial/JTAG 接口。WSL 还需把 USB 设备附加到 Ubuntu，检查 `lsusb` 和设备访问权限。仅串口可见不足以证明 JTAG 可用。参见 [S3 内置 JTAG](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-builtin-jtag.html)。
2. 选中 `esp32-hello` 与正确 SDK，确认 `idf.openOcdConfigs` 为 `board/esp32s3-builtin.cfg`。运行 `IDF · Build`，确保板上固件与当前 ELF 一致。需要更新时才单独执行烧录。扩展用 `ESP-IDF: Select Port to Use`，终端任务 `IDF · Flash (hardware)` 和 `IDF · Monitor (hardware)` 可通过环境变量 `ESPPORT` 指定串口。
3. 确认 3333 空闲，F5 选 `ESP-IDF · Hardware (OpenOCD)`。`gdbtarget` 使用 `attach`，`runOpenOCD: true` 让扩展启动服务，`buildFlashMonitor: false` 关闭自动构建、烧录和监视，初始断点为 `app_main`。查看 ESP-IDF 输出定位连接问题。
4. 需要单独检查硬件链路时，可在真机连接后运行 `eim run 'openocd -f board/esp32s3-builtin.cfg'`，观察是否识别目标。先用 Ctrl+C 停止手动服务，再使用自动配置。参见[扩展调试说明](https://docs.espressif.com/projects/vscode-esp-idf-extension/en/latest/debugproject.html)。

## 8. 迁移、增加工程与 Git 范围

**WSL ↔ macOS**　同步 Git 跟踪文件，另行检出 AoC，在目标平台重建 `.venv` 并通过 EIM 配置匹配主机架构的工具。保留 LF 行尾和脚本执行位。确认 VS Code 能看到终端中的 `eim`。重新选择 SDK、构建并检查编译数据库。不要复制带绝对路径的构建缓存或本机 SDK 记录。需要原有 SD 数据时单独备份和传输镜像。macOS 的工具可用性、LLDB 和模拟调试需在目标机复测。

**新增 ESP-IDF 工程**

1. 在仓库根下用 `esp32s3-名称` 或 `esp32p4-名称` 建立无空格工程目录，准备顶层 `CMakeLists.txt`、`main/` 和 `sdkconfig.defaults`。默认配置中写入 `CONFIG_IDF_TARGET="esp32s3"` 或 `CONFIG_IDF_TARGET="esp32p4"`，核对实际板卡参数。已有 `sdkconfig` 优先，切勿随意运行会重置配置的 `set-target`。
2. 在工作区 `folders` 末尾增加一项，例如 `{"path":"esp32p4-demo"}`。按上述命名即可复用根 clangd 规则，其他目录名需要调整 `PathExclude` 与 `PathMatch`。无需复制任务、调试配置或 `run.sh`。
3. 按需写 `esp-emu.json`。打开该工程文件，先 Build，确认数据库和 `project_description.json`，再模拟运行和调试。需要 SDK 配置编辑器时，按第 1 节选工程根和 SDK。

**独立相册工程**　父仓库已预留精确路径 `/nanami-album/`，根 `.clangd` 已覆盖该名称。将来在独立工程具备顶层 CMake、`main/`、P4 默认配置后，才在工作区 `folders` 添加 `{"path":"nanami-album"}`。不要再次初始化已有 Git 仓库。任务按文件定位，模拟器和 GDB 按构建配置识别芯片。项目本身应能脱离父目录用 IDF 构建。详见[交接提示词](docs/nanami-album/HANDOFF.md)。

**共享与本机文件**

- 共享工作区、`tools/`、两级 `.clangd`、`.gitignore`、本文、源码、示例的输入和比对资产、CMake 文件、`sdkconfig.defaults*`、`sdkconfig.ci*`、`esp-emu.json`、组件清单和 `dependencies.lock`。入口脚本保留执行位，`tools/eim.sh` 由 Bash 加载。
- 仓库根和原 S3 根的 `.vscode/launch.json`、`.vscode/c_cpp_properties.json` 保留。扩展 2.3.0 的 Doctor 直接读取所选根的兼容文件，未选择时回退到第一个根。根配置名 `Linux` 不指定编译器，S3 工程保留空配置数组。P4 无需批量复制兼容文件，Doctor 可能单独报告缺失。扩展生成的机器路径不要提交。
- `.vscode/settings.json` 中的 `idf.currentSetup` 等属于本机。`.venv/`、`.build/`、`build/`、额外构建目录、`eim_config.toml`、`sdkconfig`、本机备份、`managed_components/`、镜像、日志和缓存均不共享。`AoC/` 与 `nanami-album/` 在父仓库排除，分别独立管理，不使用 submodule。

## 9. 常见问题

| 现象 | 检查顺序 |
| --- | --- |
| 终端能构建，VS Code 找不到工具 | 在远端集成终端检查 `command -v eim`、`eim list`、扩展的工程根和 SDK，更新 PATH 后重启远端会话 |
| IDF 头文件缺失或 `unknown target CPU 'esp32s3'` | 先构建，再看 `compile_commands.json`、`tools/clangd --version` 和 clangd 输出中的实际查询驱动 |
| 断点灰色或 30 秒启动超时 | 核对 ELF 与合并镜像来自同次构建，检查端口占用、模拟器版本和监听日志，必要时走手动流程 |
| Doctor 报 `ENOENT` | 确认选中的工作区根和其下两个兼容 JSON。分享报告前移除本机路径等敏感信息 |
| 脚本提示权限或解释器错误 | 检查 LF 行尾、Bash 和 `tools/dev`、`tools/clangd`、`tools/s3-gdb`、`esp32-hello/run.sh` 的执行位 |
| 选错工程或 F5 提示工作区根不匹配 | 确认以 Remote WSL 打开工作区，工程已列入 `folders`，选择工程内文件后重试。扩展选根只控制扩展命令 |
| `Project busy` 或端口冲突 | 先停止本工程已启动的任务。若其他项目正在使用 1234 或 5597，等其结束。目录锁会随进程结束释放 |
| 无显示或图片不更新 | 检查源码路径、面板连接、是否停在断点、SD 上的 `photo.jpg` 和后续帧日志，检查输出路径可写 |
| clangd 有诊断但头文件已找到 | SDMMC 示例 `sd_card_example_main.c` 的 `fprintf(f, data)` 会触发 `-Wformat-security`。`--check` 对部分 DSI、PPA 宏还会报告 `SwapBinaryOperands` 重写冲突。以 LSP 诊断和实际编译结果区分源码问题与重构动作失败 |

停止调试后，在 WSL 运行以下命令。只处理确认属于本次会话的进程。macOS 可用 `lsof -nP -iTCP:1234 -sTCP:LISTEN` 检查端口。

```bash
pgrep -ax esp-emu
pgrep -af '[c]osim-tcp.py.*dsi-view'
ss -lntp '( sport = :1234 or sport = :3333 or sport = :5597 )'
```
