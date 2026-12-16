# Agent Note: AutoRetainer 上游同步冲突与汉化失效修复

Status: implemented

## Problem

自动同步工作流使用 `git merge upstream/master -X theirs` 合并上游，并且没有检查 `localize.py` / `patch_cn.py` 的退出码。上游改动与本地汉化、国服补丁碰到同一批文件时，冲突会被静默按上游版本覆盖；补丁失配也不会终止流程，仍然继续提交并进入构建。

2026-12-06 的同步因此留下了部分应用的状态：`Config.cs` 引用了 `GCHandinDelay*` 字段但字段定义被漏掉，`EntrustPlan` 和 `InventoryManagementSettings` 缺少上游 `c32b728` 新引用的字段，后续 `Build plugin` 失败，Release 停在旧版本 `v4.6.2.15`；同时多批新增界面文本仍是英文。

## Decision

- 同步工作流改为普通 `git merge upstream/master --no-edit`；合并失败时列出冲突文件并以非零退出，不再自动选择上游版本，交由人工审核后再推送到 `master`。
- 合并步骤检查 `pip`、`localize.py`、`patch_cn.py` 的退出码；任一失败立即中止，不提交半成品。
- 在构建前增加幂等的 `localize.py` + `patch_cn.py` 重放步骤，覆盖 `push` 和手动构建不会走上游合并步骤的情况。
- 工作流环境统一设置 `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`，避免 Windows runner 以 CP1252 输出中文时 `localize.py` / `patch_cn.py` 在打印摘要处触发 `UnicodeEncodeError` 并退出 1。
- `tools/patch_cn.py` 随上游新结构更新失效补丁，并补上 `AutoRetainerAPI` 中缺失的 `EntrustPlan.ExcludeItems` / `Forced`、`InventoryManagementSettings.CabinetOnlyNonGear` 字段。
- `tools/zh-CN.json` 补入上游新增界面文本的中文翻译；调试区和纯占位/ID 字符串不纳入本轮。

## Alternatives considered

- 继续使用 `-X theirs` 并把缺失字段合并后人工补齐：被否决。冲突仍会被静默吞掉，且补丁脚本失败会被当成成功继续执行。
- 直接把缺失字段提交到上游 `AutoRetainerAPI` 子模块：不采用。当前没有该仓库的推送权限，且不应改动上游子模块历史；改用 `patch_cn.py` 在构建工作区幂等补充，GitHub Actions 的 `submodules: recursive` 检出后会在构建前应用。

## Consequences

- 上游合并若出现冲突，同步任务会停在失败状态，需要人工处理并推送后再重跑；不会再自动丢汉化。
- 构建依赖 `patch_cn.py` 同时维护主仓库翻译和 `AutoRetainerAPI` 缺失字段补丁；以后上游修改这些结构时，补丁失配会让流程明确失败而不是悄悄生成坏构建。
- 验证：`localize.py --report` 显示 0 文件改动，`patch_cn.py` 259/259 通过，CN Dalamud SDK 15.0.4.2 下 `dotnet build` 0 错误。
