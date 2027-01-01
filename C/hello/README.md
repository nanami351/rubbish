# Apple Clang + VS Code

本目录使用 Apple Clang（C17 / C++20）、Microsoft C/C++ 代码补全和 CodeLLDB 调试。C 与 C++ 自动根据文件扩展名选择编译器。

## 打开

双击本目录的 `打开VSCode.command`，会用独立的 **Apple Clang** 配置档打开整个文件夹。请勿只单独打开源文件。首次询问是否信任此文件夹时，确认信任自己创建的代码即可运行任务和调试。

## 使用

先打开并保存 `.c` 或 `.cpp` 文件，保持该源文件为当前编辑器：

- **Command+Shift+B**：编译当前 C/C++ 文件。
- **F5**（部分键盘需 Fn+F5）：编译并调试；点击行号左侧设置断点；再次 F5 继续执行。
- **Control+F5**：运行但不调试，输入和输出在「终端」。
- 程序需要 `cin` / `scanf` 输入：F5 启动调试后，在自动打开的集成终端输入数据并回车。也可以选择「终端 → 运行任务 → Apple Clang: 编译并运行当前文件（支持输入）」，但该任务不会启用断点。

F5 使用集成终端，支持标准输入。首次调试加载系统信息可能需要约 20–30 秒。在终端手动执行程序不会启用 VS Code 断点。

`hello.cpp` 的第 8 行可验证断点与 `total = 15`；`hello.c` 的第 5 行可验证 `answer = 42`。生成文件在源文件旁的 `.build` 目录中，不覆盖源文件。

此配置用于每个程序由一个源文件构成的练习。多个源文件共同组成一个程序时需调整构建任务或使用 CMake。Apple Clang 不提供 GCC 专属的 `<bits/stdc++.h>`，请包含所需的标准头文件。

## 避免再次失效

- 本目录的 `.vscode` 保存编译和调试配置，请一并保留。
- 使用 **Apple Clang** 配置档，并确保该配置档中启用了 CodeLLDB（`vadimcn.vscode-lldb`）。当前调试配置的 `type` 为 `lldb`，不再使用 LLDB DAP 的终端启动器。
- 迁移到其他文件夹时复制 `.vscode` 和 `打开VSCode.command`，再用启动文件打开。

## 验证记录（2026-10-27）

- C17、C++20 示例编译运行成功，退出码均为 0。
- 使用当前 Apple `lldb-dap` 的调试协议实测：C++ 第 8 行断点命中，`total = 15`；C 第 5 行断点命中，`answer = 42`；继续执行均正常退出。
- `rubbish` 已关联 **Apple Clang** 配置档，C/C++ 和 LLDB DAP 已安装且未被禁用。
- 本次验证覆盖编译脚本与调试器协议；首次在 VS Code 中运行时仍需确认工作区信任提示。

## 调试修复与验证（2026-10-30）

- LLDB DAP 的集成终端启动出现 `Timed out trying to get messages from the runInTerminal launcher`，现改用 CodeLLDB，并在 Apple Clang 配置档中安装了该扩展。
- `.vscode/settings.json` 中的 `lldb.server` 指向本机 Command Line Tools 的 `debugserver`，解决 CodeLLDB 无法自动找到它的问题。
- 已在 VS Code 中验证：F5 命中 `main1.1.c` 第 101 行断点；F10 执行 `scanf` 后可在终端输入 `1+2`，暂停在第 102 行；F11 成功进入 `calculate` 第 8 行。
