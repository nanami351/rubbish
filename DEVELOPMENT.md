# rubbish 开发指南

在 Remote WSL 或 macOS 打开 **rubbish.code-workspace**，保留 rubbish 为第一个根。第二个根 esp32-hello 指向同一个子目录。扩展推荐、设置、任务和调试配置都在工作区文件里。ESP-IDF 2.3.0 可能在选择 SDK 或切换项目时自动生成 .vscode/settings.json，里面的 idf.currentSetup 仅供本机使用，Git 已忽略。

## 日常操作

用 Ctrl+Shift+P（macOS 用 ⇧⌘P）打开 Tasks: Run Task，任务按当前文件选择目录。F5 启动选中的调试配置，Ctrl+F5（macOS 用 ⌃F5）不调试运行，F9 切换断点，F10 单步，Shift+F5 停止。

- **C/C++**　在普通目录放入 .c、.cpp、.cc、.cxx 或 .C 文件。Ctrl+Shift+B（⇧⌘B）编译，C/C++ · Run 编译运行，F5 选 C/C++ · Current file。需要 cc、c++ 和 GDB，macOS 使用 Xcode Command Line Tools 与 LLDB。使用 C17/C++20，输出在 .build/相对文件名.out。单文件任务拒绝标准 IDF 工程。
- **Python**　把脚本和输入放同一目录。Python · Run 和 Python · Current file 固定使用根 .venv/bin/python，工作目录是脚本所在目录。运行按钮也使用文件目录。新机器在根目录单独创建 .venv，安装项目依赖。AoC 的 d1 至 d4 只用标准库。
- **代码导航**　使用 clangd 和 Pylance。若全局禁用了 clangd，在当前工作区启用它。C/C++ 扩展负责调试。tools/clangd 优先使用 ESP_CLANGD 或本机 Espressif clangd。普通文件由根 .clangd 指定主机编译器，IDF 工程先 Build 生成 build/compile_commands.json。

## ESP32-S3

本机验证版本为 IDF v6.3-dev-1515-ga49e5531691、扩展 2.3.0、esp-emu 1.7.0。每台机器独立安装 ESP-IDF、独立 IDF Python 环境、Ninja、CMake、Xtensa 工具链和 GDB、OpenOCD、esp-clangd。扩展从本机 EIM 安装记录选 SDK。脚本读取 IDF_PATH，默认在 ~/esp/esp-idf，工具默认在 ~/.espressif，可用 IDF_TOOLS_PATH 覆盖。模拟器放在 PATH 或 ~/.local/bin，或设置 ESP_EMU_PATH。

1. 用 ESP-IDF: Pick a Workspace Folder 选择工程根，确认状态栏显示 esp32-hello。扩展按钮跟随该选择。IDF · Build、Clean、Fullclean、Menuconfig、Flash、Monitor 任务跟随当前工程文件。Fullclean 清除该工程的构建缓存。硬件串口用扩展选择，终端任务可用 ESPPORT。
2. 工作区任务与 run.sh 使用 IDF 虚拟环境 bin/python3，与扩展一致。独立构建时在工程目录加载 SDK 的 export.sh，再使用 `"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" build`。直接运行裸 idf.py 的 shebang 可能选中 python。切换 SDK 或设备后重新生成 build。
3. **模拟**　IDF · esp-emu 或项目内 ./run.sh 先构建并合并固件。保留 32 MB Flash、16 MB PSRAM、user 网络和 SD 的 CS14。默认只读挂载 sdcard.img，ESP_EMU_SD 可指定另一个镜像，无镜像时跳过 SD。
4. **模拟调试**　先在 app_main 内可执行行按 F9，再运行 IDF · esp-emu GDB server，等待监听 1234 后 F5 选 esp32-hello · esp-emu。调试器连 127.0.0.1，不加载 OpenOCD 的 gdbinit/connect。只在可信网络使用，模拟器可能监听所有接口。结束后停止残留的模拟任务。
5. **硬件**　确认板型、Flash/PSRAM 与端口后再烧录。F5 选 ESP-IDF · Hardware，使用 ESP32-S3 内置 USB JTAG 和 OpenOCD，默认 3333，须确保端口空闲。调试配置不会自动烧录。

## 新工程与跨设备

- 新 IDF 工程用无空格路径，保留自己的 CMakeLists.txt、main/、.clangd 和 sdkconfig.defaults。将相对路径加入工作区 folders，并在根 .clangd 所有 PathExclude 中加入新项目，例如 (esp32-hello|album)/.*。项目 .clangd 中的 -mcpu 要与芯片匹配，其他芯片不要照搬 esp32s3。按需提供自己的 run.sh，并复制模拟调试条目，调整根名、芯片和 ELF 名。每个工程单独生成 sdkconfig 和 build/。
- Nanami Album 当前为空，路径含空格，Espressif 不支持。将来可在 Mac 上用无空格的检出目录。当前它没有独立 Git 仓库，暂时只能从根仓库检出或导出项目目录。未来有独立仓库后可单独克隆，按上述独立构建流程验证，无需复制工作区。Apple Silicon 与 Intel 分别安装兼容的工具，Monterey 需核对可用版本。
- 根仓库共享工作区文件、tools/、.clangd、.gitignore、本文、源码与项目构建配置。保留脚本执行位。设备间不复制虚拟环境、构建目录、SDK 路径、磁盘镜像或本机 sdkconfig。通过 save-defconfig 更新可共享默认值。AoC 由自己的 Git 仓库独立管理。新设备上需将 AoC 单独克隆到根目录下的 AoC/，脚本和输入文件的修改在该仓库提交。
