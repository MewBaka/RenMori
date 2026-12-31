English version: [usage.md](usage.md)

# CLI 使用

`renmori` 命令行工具用于保护**已构建**的 Ren'Py 8.x（Python 3）发行版构建。它不会改动游戏源码——你应在 Ren'Py 启动器 *Build Distributions* 的输出上运行它。

- 关于图形界面（`renmori gui`），参见 [gui.zh-CN.md](gui.zh-CN.md)
- 关于 CI 流水线与密钥管理，参见 [ci.md](ci.md)
- 关于发布到 Steam，参见 [steam-release.md](steam-release.md)
- 关于配置文件，参见 [`examples/renmori.toml`](../examples/renmori.toml)

---

## 安装

```bash
pip install renmori
renmori --version
```

需要 Python 3.9+（读取 `renmori.toml` 配置需要 3.11+，或在更低版本上安装 `tomli` 包）。首次完整保护时会自动下载对应平台的闭源插件，见下文「基线保护与完整保护」。

想改源码则从源码安装：

```bash
git clone https://github.com/MewBaka/RenMori.git
cd RenMori
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

---

## 快速上手

```bash
# 1. 在 Ren'Py 启动器里构建游戏（Build Distributions）
# 2. 保护构建产物，输入可以是构建目录，也可以是启动器打出的 .zip：
renmori protect ./dist/MyGame-1.0-pc -o ./dist/MyGame-1.0-pc-protected
renmori protect ./dist/MyGame-1.0-pc.zip          # 自动为你解压

# 3. 校验：
renmori verify ./dist/MyGame-1.0-pc-protected
```

输入为任意包含 `game/` 子目录的目录，或一个这样目录的 `.zip`（启动器打出的 `*-pc.zip`、`*-mac.zip` 等）。传入 `.zip` 时会先就地解压——解到同级、以归档名命名的文件夹，或解到 `-o OUTPUT` 指定的目录，原归档保持不变可作为原件，因此不再另建 `_bak`。`protect` 会将 `game/` 下的全部内容打包进 `game/renmori.rmc`，转换编译后的脚本，删除明文原始文件，写入加载器扩展 `game/renmori.rpe`，并生成 `renmori-manifest.json`。

---

## 命令

### `renmori protect <game-dir | game.zip> [options]`

保护一个发行版构建。参数可以是构建目录，也可以是它的 `.zip`——传入 `.zip` 会先自动解压（见「快速上手」）

- **原地保护（默认）：** 覆盖该目录，但会先将原始目录复制到同级的 `<dir>_bak`——在交互式终端下会先打印摘要并询问 `[y/N]`，之后才改动任何文件
- **输出到新目录：** `-o OUTPUT` 保护一份副本并保持原目录不变（此模式下不创建备份）

### `renmori verify <protected-dir>`

依据受保护构建自身的 `renmori-manifest.json` 重新校验它：容器哈希、必需文件是否齐全、磁盘上是否不残留明文 `.rpa`/`.rpyc`/`.rpy`。可用作 CI 门禁。

### `renmori gui`

打开基于 Tkinter 的图形界面，在窗口中完成 `protect`、`verify` 与 `renmori.toml` 编辑，需要 Tkinter 与可用的图形显示，详见 [gui.zh-CN.md](gui.zh-CN.md)。

---

## 选项（`protect`）

| 参数 | 配置键 | 默认值 | 说明 |
|------|-----------|---------|-------|
| `-o, --output DIR` | — | 原地 | 在 DIR 中保护一份副本（DIR 必须不存在）；原目录保持不变 |
| `-c, --config FILE` | — | 自动探测 | 否则取 `<game-dir>/renmori.toml` 或 `./renmori.toml` |
| `--chunk-size N` | `chunk_size` | 65536 | 仅基线：容器分块大小（字节）；插件逐构建选取分块大小 |
| `--exclude GLOB` | `exclude` | 无 | 匹配到的文件保持不加密（可重复；在配置基础上追加） |
| `--strength S` | `strength` | full | 默认为完整保护（插件缺失时自动下载）；`baseline` 强制使用开源格式；`auto` 为可用时用完整、否则用基线（见下文） |
| `--plugin PATH` | — | `$RENMORI_PLUGIN` | 使用这个插件二进制,而非自动下载的那个 |
| `--platforms LIST` | `platforms` | 自动检测 | 仅插件：目标平台的逗号分隔列表，否则从构建的 `lib/py3-*` 检测 |
| `--launcher` / `--no-launcher` | `launcher` | 开 | 仅插件：将密钥绑定到原生启动器，并将其装配为各平台的入口点；`--no-launcher` 表示不使用启动器 |
| `--no-lockdown` | `lockdown` | 开 | 保持 console/developer/export 处于启用状态 |
| `--no-backup` | — | 关 | 原地保护时不创建 `<dir>_bak` 副本（对 `-o` 无效） |
| `--keep-plaintext` | `keep_plaintext` | 关 | 不删除已打包的原始文件（调试用） |
| `-y, --yes` | — | 关 | 跳过保护前的确认提示 |
| `--no-hints` | — | 关 | 成功后不打印 “package & publish” 指引 |

## 通用选项（所有命令均适用）

| 参数 | 默认值 | 说明 |
|------|---------|-------|
| `--lang {auto,en,zh}` | `auto` | 面向用户的输出语言；`auto` 跟随系统区域设置；亦可用 `RENMORI_LANG` |
| `--no-color` | 关 | 禁用 ANSI 颜色——非终端时自动关闭，并遵从 `NO_COLOR` |
| `--quiet` | 关 | 抑制所有带样式的 stderr 输出；仅打印最后一行 JSON |

---

## 输出与退出码

面向用户的进度信息（横幅、摘要面板、步骤行、结果面板与发布提示）输出到 **stderr**，带样式且本地化。**stdout 的最后一行始终是一个 JSON 对象**，其键名为稳定的英文：

```json
{"status": "ok", "output": "…", "manifest": {"file_count": 842, "container_sha256": "…", "strength": "baseline"}, "backup": "…"}
```

因此无论样式如何，CI 都能在任意区域设置下解析相同的输出。`verify` 打印 `{"status": "ok", "file_count": …, "container_sha256": "…"}` 或 `{"status": "error", "problems": [...]}`。

| 退出码 | 含义 |
|-----:|---------|
| 0 | 成功 |
| 2 | 用法 / 前置条件（无 `game/`、已受保护、备份或输出目录已存在、在提示处中止、参数或配置错误） |
| 1 | 运行时失败（打包错误，或 `verify` 不匹配） |

---

## 配置文件

将 `renmori.toml` 放在游戏目录旁（或通过 `-c` 指定）。所有字段均为可选；CLI 参数会覆盖它，而 `--exclude` 在其基础上追加。为便于 CI，键值可从环境变量读取。完整参考见 [`examples/renmori.toml`](../examples/renmori.toml) 与 [ci.md](ci.md)。

```toml
[protect]
chunk_size = 65536
exclude = ["thirdparty/*"]
lockdown = true

[keys]
# master_env = "RENMORI_MASTER_KEY"   # 64 hex chars; from your CI secret store
# script_env = "RENMORI_SCRIPT_KEY"
```

---

## 常见工作流

**保护一份副本，保留原件：**

```bash
renmori protect ./dist/MyGame-1.0-pc -o ./dist/MyGame-1.0-pc-protected
```

**原地保护（保留 `MyGame-1.0-pc_bak` 备份）：**

```bash
renmori protect ./dist/MyGame-1.0-pc
```

**非交互 / CI（无提示，仅 JSON）：**

```bash
renmori protect ./build/MyGame-pc --no-backup --quiet -y
```

**强制指定语言（例如在容器中）：**

```bash
RENMORI_LANG=en renmori protect ./build/MyGame-pc
# or: renmori protect ./build/MyGame-pc --lang en
```

**在真实引擎中的端到端校验（可选）：**

```bash
python tools/verify_in_renpy.py --sdk /path/to/renpy-8.5.2-sdk --game /path/to/your-game
```

---

## 故障排查

| 现象 | 原因 / 处理 |
|---------|-------------|
| `has no 'game/' directory` | 将 RenMori 指向包含 `game/` 的构建目录（或它的 `.zip`），而非 `game/` 本身 |
| `no 'game/' directory found in the archive` | 该 `.zip` 不是 Ren'Py 构建——请传入启动器打出的、含 `game/` 的发行归档 |
| `the archive holds more than one game build` | 该 `.zip` 里打包了多个构建——先解压，再把 RenMori 指向你要的那一个 |
| `is already protected` | 目标已含 `renmori.rmc`；请从全新构建（或 `_bak`）重新开始 |
| `backup <dir>_bak already exists` | 删除它，或传入 `--no-backup`，或用 `-o` 保护一份副本 |
| `full protection needs the closed plugin` | 下载被拒绝或禁用了；放行自动下载、设 `--plugin` / `$RENMORI_PLUGIN`,或改用 `--strength baseline`（见下文） |
| `Downloaded plugin failed its checksum` | 二进制与 CLI 内置的该版本校验和不符；重试,检查 `RENMORI_PLUGIN_BASE_URL`,或升级 `renmori` |
| CI 中始终不出现提示 | 设计如此——仅在交互式 TTY 下提示 |

---

## 基线保护与完整保护

**完整保护**——每次构建的结构多态、运行时密钥派生、原生核心，以及原生启动器（默认开启）——是**闭源**组件：只有源码闭源,插件本身是免费的预编译二进制。它是**默认**,且无需手动安装:第一次做完整保护时,`renmori` 会从公开 Release 下载对应平台的插件,按 CLI 内置的校验和校验后缓存起来。

```bash
renmori protect ./dist/MyGame-1.0-pc -o ./dist/MyGame-1.0-pc-protected
# 终端里首次运行:
#   ? 完整保护需要闭源插件。从下面下载 renmori-plugin-…?[Y/n]
```

在终端里会先征询,在 CI(或 `-y` / `--quiet`)下直接下载。二进制缓存在 `~/.cache/renmori/`(Windows 为 `%LOCALAPPDATA%\renmori\`),之后的构建无需联网。可用环境变量控制:

| 环境变量 | 作用 |
|---------|------|
| `RENMORI_PLUGIN` | 指向你已有的插件,完全跳过下载(等同 `--plugin`) |
| `RENMORI_NO_DOWNLOAD=1` | 从不下载;插件缺失时直接失败(`auto` 下则退回基线) |
| `RENMORI_PLUGIN_BASE_URL` | 从这里取二进制,而非公开 Release(用于内网镜像);必须是同一份二进制 |
| `RENMORI_PLUGIN_TAG` | 拉取哪个 Release 标签;非 CLI 自带的标签按该 Release 的 `SHA256SUMS` 校验 |

无插件且禁用下载时,完整保护会**直接失败**,而不会悄悄退化为较弱的基线。

**基线**流水线——固定的容器格式,加载器扩展中内嵌一个占位密钥——需经 `--strength baseline` 显式启用。它能挫败 `unrpa`、`unrpyc` 等现成工具,但密钥与读取器以明文随附,因此面对有决心的攻击者并非真正的保护。传入 `--strength auto` 可获得"有插件时用完整、否则用基线"的平滑行为。`--platforms` 与 `--launcher`/`--no-launcher` 仅对插件生效,工具与插件之间的进程契约在 [interface.md](interface.md) 中规定。

无论哪条流水线,都能处理用启动器归档构建的游戏:`.rpa` 封包会在保护时被解开,其中的条目作为独立文件打进容器,这样封包消失后引擎仍能找到脚本与素材。

RenMori 面向 **Ren'Py 8.x（Python 3）**。其运行时已在 Windows、Linux（CI，无头）与 macOS 的真实 Ren'Py 引擎中验证，各平台上亦运行单元、黄金容器与密钥派生任务；在 Proton 下的 Steam Deck 运行仍待完成。发行前请在你的目标平台上测试。
