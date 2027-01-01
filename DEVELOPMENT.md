# rubbish 开发指南

在 WSL Ubuntu 或 macOS 中打开 `rubbish.code-workspace`。第一个根 `rubbish` 指向仓库，第二个根 `esp32-hello` 指向同一棵目录下的 ESP-IDF 工程。保留根名与顺序，clangd 扩展从第一个根找 `tools/clangd`，任务和调试配置按根名引用文件。

- 普通 C/C++、Python 和 AoC 选中源文件后，运行 `Tasks: Run Task` 或按 F5 选择对应的 `Current file` 配置。
- ESP-IDF 日常任务从当前文件向上找工程。扩展按钮和 Doctor 跟随 `ESP-IDF: Pick a Workspace Folder` 的选择。模拟调试 `esp32-hello · esp-emu` 固定使用第二个根，不依赖当前文件。
- 想直接调试示例，先完成下面的初始化，在 `app_main` 的 `printf` 行设断点，按 F5 选择 `esp32-hello · esp-emu`。无需预先启动 GDB server。

除特别说明外，命令从仓库根目录执行。

## 1. 新机器初始化

1. 使用无空格的检出路径。WSL 建议放在 Linux 文件系统中，例如 `~/rubbish`，从 Ubuntu 终端运行 `code rubbish.code-workspace`，确认 VS Code 左下角显示 WSL。macOS 直接打开同一工作区文件。
2. Ubuntu 新机准备主机开发工具。`dosfstools` 仅在新建 FAT 镜像时需要。macOS 安装 Xcode Command Line Tools（`xcode-select --install`）、Python 3 和支持 C++20 的工具链，主机调试使用 LLDB。
3. 每台机器单独创建根虚拟环境。已有可用的 `.venv` 可跳过创建。依赖按脚本需要安装，AoC 独立检出到 `AoC/`。
4. 安装工作区推荐的 C/C++、clangd、Python、Python Debugger、Pylance 和 ESP-IDF 扩展。使用 WSL 时确认扩展在远端启用。只做主机开发时可用系统 clangd，不依赖 ESP-IDF。

```bash
# 仅 Ubuntu 新机
sudo apt update
sudo apt install git build-essential gdb clangd python3 python3-venv cmake ninja-build dosfstools

# 在仓库根目录
python3 -m venv .venv
.venv/bin/python -V
.venv/bin/python -m pip check
```

### ESP-IDF 环境

按 [EIM 安装指南](https://docs.espressif.com/projects/idf-im-ui/en/latest/) 和[平台依赖说明](https://docs.espressif.com/projects/idf-im-ui/en/latest/prerequisites.html) 安装 ESP-IDF Installation Manager。已有安装先用 `eim list` 确认。为 ESP32-S3 准备 SDK、独立的 IDF Python 环境、CMake（工程要求 ≥ 3.22）、Ninja、Xtensa GCC/GDB、OpenOCD、Espressif clangd 与 esp-emu。确认 VS Code 任务环境也能找到 `eim`。

本机基线为 WSL Ubuntu 26.10、EIM 0.23.4、ESP-IDF `v6.3-dev-1515-ga49e5531691`、ESP-IDF 扩展 2.3.0、Python 3.15、Xtensa GCC 16.2.0、Xtensa GDB 18.1、Espressif clangd 22.1.4 和 EIM 管理的 esp-emu 1.5.0。开发版 SDK 的版本以实际命令输出为准。

```bash
eim list
# 仅在需要切换时执行，将参数替换为本机列表中的名称
eim select a49e553
eim run '"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" --version'
eim run 'command -v xtensa-esp32s3-elf-gcc xtensa-esp32s3-elf-gdb openocd esp-emu'
eim run 'esp-emu --version'
tools/clangd --version
tools/s3-gdb --version
```

`eim run '命令'` 在当前选中的环境内执行一次命令。外层单引号让 `IDF_PATH` 和 `IDF_PYTHON_ENV_PATH` 在激活后展开。单次指定其他安装可用 `eim run '命令' 安装名`。脚本通过 `tools/eim.sh` 使用默认选择，构建显式调用 IDF 自己的 Python。不要把 IDF 依赖装进根 `.venv`。

在扩展中选择工程根 `esp32-hello`，再用 `ESP-IDF: Select Current ESP-IDF Version` 选择与 CLI 相同的 SDK。切换后分别检查 `eim list` 和扩展状态栏。本机 `eim_config.toml` 可能保留旧安装参数，无法据此判断正在运行的版本。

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

根 `.clangd` 为普通文件选择主机编译器和语言标准，并排除 `esp32-hello/`。工程自己的 `.clangd` 使用 `build/compile_commands.json`，指定 `-mcpu=esp32s3` 并过滤 clangd 不支持的 GCC 选项。工作区 `--query-driver` 允许查询主机与 S3 编译器的系统头文件。编译器路径变化时检查白名单，只加入可信驱动。

首次打开、跨机器迁移或 Fullclean 后先运行 `IDF · Build`。检查数据库存在且编译器指向本机 SDK，再执行 `clangd: Restart language server`。单独调用 `tools/clangd --check=…` 时还需传入工作区的 `--query-driver` 参数。

## 4. 构建与配置 ESP32-S3

目标板为 **ESP32-S3-DEV-KIT-N32R16V-M**，32 MB Flash、16 MB Octal PSRAM、CPU 240 MHz、PSRAM 80 MHz。`sdkconfig.defaults` 选择 Octal Flash STR、Octal PSRAM、强栈保护、彩色日志和 Debug 日志上限。日志上限不改变默认 Info 输出级别。

以下任务需先选中工程内的文件。终端也可以直接传入 `esp32-hello/CMakeLists.txt`。

| 工作区任务 | `tools/dev` 动作 | 作用 |
| --- | --- | --- |
| `IDF · Build` | `build-idf` | 编译，生成 ELF、分区表、应用二进制与编译数据库 |
| `IDF · Clean` | `clean` | 清理构建产物，保留 CMake 配置 |
| `IDF · Fullclean` | `fullclean` | 清空该工程的构建目录，下一次重新配置 |
| `IDF · Menuconfig` | `menuconfig` | 交互修改本机 `sdkconfig` |
| `IDF · Save defconfig` | `save-defconfig` | 将最小配置写回受 Git 跟踪的 `sdkconfig.defaults` |

```bash
tools/dev build-idf esp32-hello/CMakeLists.txt
# 使用其他 idf.py 选项时直接在工程目录运行
cd esp32-hello
eim run '"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" build merge-bin'
```

本机实测 Clean 会留下旧的 `merged-binary.bin`。清理或单独 Build 后，先用 `./run.sh --build-only` 重新合并。调试时脚本会拒绝缺失 ELF 或 ELF 新于镜像的情况，但时间戳无法证明两个文件完全匹配。

现有 `sdkconfig` 的值优先。Fullclean 不会重置它。要验证全新默认值，在不含 `sdkconfig` 和 `build/` 的临时副本中构建。保存默认值前先检查已有修改，保存后审查 `git diff -- esp32-hello/sdkconfig.defaults`。不要用已有备份名覆盖旧文件。

## 5. esp-emu、SD 卡与网络

当前 QEMU Xtensa `9.2.2 (esp_develop_9.2.2_20260417)` 的 ESP32-S3 模型仅接受 2、4、8、16 MB Flash 镜像，已用临时 32 MB 镜像复现 `Drive size error`。本工程主要使用 **esp-emu**，保留目标板 32 MB 配置。

以下命令在 `esp32-hello/` 执行。`IDF · esp-emu` 等价于不带参数的 `./run.sh`。

```bash
./run.sh                                # 构建、合并、启动，Ctrl+C 停止
./run.sh --build-only                   # 只构建并生成 build/merged-binary.bin
./run.sh --server-only --exit-on 'Hello world!'  # 复用镜像，看到输出后退出
ESP_EMU_SD= ./run.sh --net user,net=10.0.3.0/24
```

- 两个模式开关只能放在首位并且互斥。`--build-only` 不接受额外参数。`--server-only` 跳过构建，需要已有非空镜像，只有传入 `--gdb` 才会监听调试端口。其他启动参数传给 esp-emu，可用 `eim run 'esp-emu --help'` 查看。
- 默认使用 `--chip esp32s3 --psram-size 16M` 和用户态网络 `user,net=10.0.2.0/24`。网关与 DNS 是 `10.0.2.1`，固件地址为 `10.0.2.2`。指定 `--net` 可覆盖默认后端。
- 默认寻找工程目录的 `sdcard.img`，以 `ro,cs=14` 只读方式挂到 SPI。不存在时提示并跳过。`ESP_EMU_SD="/path/to/my card.img" ./run.sh` 可切换镜像，路径不能含逗号。相对路径按工程目录解析。设为空可禁用 SD。不要用 `--save-state` 做普通试跑，它会改写固件镜像。
- 在 Ubuntu 新建额外的 64 MiB FAT 测试镜像可用 `mkfs.fat -C scratch.img 65536`，先确认文件名未占用。不要对已有镜像重新格式化。

**本机模拟验证**覆盖了 ROM 启动、`Hello world!`、32 MB Flash 容量报告、16 MB PSRAM 识别与内存自检、80 MHz PSRAM 和 240 MHz CPU 日志、只读镜像加载及用户态网络初始化。示例没有在固件中挂载 FAT 或发起网络请求。启动时可见 MSPI 调谐回退，模拟 Flash 被识别为 Quad 并从 OPI STR 切到 DIO。上述结果不能验证真机总线模式、时序或硬件稳定性。

## 6. F5 自动调试与手动备用流程

### 正常使用 F5

1. 确保端口 1234 空闲。在 `main/hello_world_main.c` 的 `app_main` 内按 F9 设断点，选择 `esp32-hello · esp-emu` 后按 F5。
2. `preLaunchTask` 运行 `IDF · Prepare esp-emu`，调用 `run.sh --build-only`，得到同次构建的 `build/hello_world.elf` 和 `build/merged-binary.bin`。
3. `cppdbg` 通过 `debugServerPath` 启动 `run.sh --server-only --gdb 1234 --gdb-halt`。脚本用 `exec` 让模拟器直接受调试适配器管理。模拟器暂停在复位入口。适配器在标准输出和错误输出中等待 `GDB stub listening on :1234`，最多 30 秒。
4. `tools/s3-gdb` 启动所选 EIM 环境中的 `xtensa-esp32s3-elf-gdb`。GDB 读取 ELF 符号，连接 `127.0.0.1:1234`，设置断点后自动继续。按 F10 单步，F5 继续，Shift+F5 停止。
5. 停止后检查进程和端口。esp-emu 1.5.0 实测监听 `0.0.0.0:1234`，仅在可信且受限的网络环境中开启调试，避免将端口转发到外部。

已用本机 C/C++ 扩展的调试适配器验证上述任务命令、断点、调用栈和停止流程。VS Code 界面快捷键未逐项实测。

### 手动启动 server

自动启动失败时，运行任务 `IDF · esp-emu GDB server`，或从仓库根目录使用下面两个终端。**不要同时启动自动 F5 配置**，否则会重复占用 1234。

```bash
# 终端 A，会构建并等待调试器
esp32-hello/run.sh --gdb 1234 --gdb-halt
# 刚执行过 --build-only 时，可改用
# esp32-hello/run.sh --server-only --gdb 1234 --gdb-halt
```

```bash
# 终端 B，在监听提示出现后执行
tools/s3-gdb esp32-hello/build/hello_world.elf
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

1. 先核对板型、Flash、PSRAM 和 USB 接口。使用支持数据传输的线连接板载 ESP32-S3 原生 USB Serial/JTAG 接口。WSL 还需把 USB 设备附加到 Ubuntu，检查 `lsusb` 和设备访问权限。仅串口可见不足以证明 JTAG 可用。参见 [S3 内置 JTAG](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-builtin-jtag.html)。
2. 选中 `esp32-hello` 与正确 SDK，确认 `idf.openOcdConfigs` 为 `board/esp32s3-builtin.cfg`。运行 `IDF · Build`，确保板上固件与当前 ELF 一致。需要更新时才单独执行烧录。扩展用 `ESP-IDF: Select Port to Use`，终端任务 `IDF · Flash (hardware)` 和 `IDF · Monitor (hardware)` 可通过环境变量 `ESPPORT` 指定串口。
3. 确认 3333 空闲，F5 选 `ESP-IDF · Hardware (OpenOCD)`。`gdbtarget` 使用 `attach`，`runOpenOCD: true` 让扩展启动服务，`buildFlashMonitor: false` 关闭自动构建、烧录和监视，初始断点为 `app_main`。查看 ESP-IDF 输出定位连接问题。
4. 需要单独检查硬件链路时，可在真机连接后运行 `eim run 'openocd -f board/esp32s3-builtin.cfg'`，观察是否识别目标。先用 Ctrl+C 停止手动服务，再使用自动配置。参见[扩展调试说明](https://docs.espressif.com/projects/vscode-esp-idf-extension/en/latest/debugproject.html)。

## 8. 迁移、增加工程与 Git 范围

**WSL ↔ macOS**　同步 Git 跟踪文件，另行检出 AoC，在目标平台重建 `.venv` 并通过 EIM 配置匹配主机架构的工具。保留 LF 行尾和脚本执行位。确认 VS Code 能看到终端中的 `eim`。重新选择 SDK、构建并检查编译数据库。不要复制带绝对路径的构建缓存或本机 SDK 记录。需要原有 SD 数据时单独备份和传输镜像。macOS 的工具可用性、LLDB 和模拟调试需在目标机复测。

**新增 ESP-IDF 工程**

1. 在仓库根下创建无空格目录，例如 `album/`。准备顶层 `CMakeLists.txt`（标准 `tools/cmake/project.cmake` 入口）、`main/` 和工程自己的 `sdkconfig.defaults`。在工作区 `folders` 末尾添加 `{"name":"album","path":"album"}`。
2. 将根 `.clangd` 的每个 `PathExclude` 改为 `(esp32-hello|album)/.*`。按工程创建 `.clangd`，核对目标 CPU、编译器兼容参数及工作区 `--query-driver`。在扩展中切换工程，先构建生成独立数据库。
3. 需要模拟时提供工程自己的可执行 `run.sh`。当前脚本依赖 `../tools/eim.sh`，需要同步修改脚本中的 ELF 文件名。按实际芯片、PSRAM、SD 接线和工具链调整。为新工程复制并重命名 Prepare 任务和模拟启动项，同步修改根名、任务引用、ELF 文件名及端口匹配文本。真机 OpenOCD 配置也要匹配目标。
4. 为新根补充本机设置、EIM 配置和额外构建目录的忽略规则。如需在该根运行 Doctor，也提供下面的兼容文件。

**共享与本机文件**

- 跟踪工作区、`tools/`、两级 `.clangd`、`.gitignore`、本文、源码、CMake 文件、`sdkconfig.defaults`、`sdkconfig.ci` 和工程使用的 `dependencies.lock`。入口脚本保留可执行位，`tools/eim.sh` 由 Bash 加载。
- 两个根的 `.vscode/launch.json` 和 `.vscode/c_cpp_properties.json` 都保留并纳入版本管理。扩展 2.3.0 的 Doctor 直接读取所选根的两个文件，未选择时回退到第一个根。文件只提供兼容所需的结构，调试入口统一写在工作区。根配置名 `Linux` 不指定编译器，工程文件保留空配置数组。若扩展改写了 `compileCommands` 或 `compilerPath`，提交前排除机器路径。
- `.vscode/settings.json` 与 `esp32-hello/.vscode/settings.json` 中的 `idf.currentSetup` 等属于本机。`.venv/`、`.build/`、`build/`、`esp32-hello/build-*/`、`esp32-hello/eim_config.toml`、`sdkconfig` 及本机备份、`managed_components/`、镜像和缓存均不共享。`AoC/` 属于独立 Git 仓库。

## 9. 常见问题

| 现象 | 检查顺序 |
| --- | --- |
| 终端能构建，VS Code 找不到工具 | 在远端集成终端检查 `command -v eim`、`eim list`、扩展的工程根和 SDK，更新 PATH 后重启远端会话 |
| IDF 头文件缺失或 `unknown target CPU 'esp32s3'` | 先构建，再看 `compile_commands.json`、`tools/clangd --version` 和 clangd 输出中的实际查询驱动 |
| 断点灰色或 30 秒启动超时 | 核对 ELF 与合并镜像来自同次构建，检查端口占用、模拟器版本和监听日志，必要时走手动流程 |
| Doctor 报 `ENOENT` | 确认选中的工作区根和其下两个兼容 JSON。分享报告前移除本机路径等敏感信息 |
| 脚本提示权限或解释器错误 | 检查 LF 行尾、Bash 和 `tools/dev`、`tools/clangd`、`tools/s3-gdb`、`esp32-hello/run.sh` 的执行位 |

停止调试后，在 WSL 运行以下命令。只处理确认属于本次会话的进程。macOS 可用 `lsof -nP -iTCP:1234 -sTCP:LISTEN` 检查端口。

```bash
pgrep -ax esp-emu
ss -lntp '( sport = :1234 or sport = :3333 )'
```
