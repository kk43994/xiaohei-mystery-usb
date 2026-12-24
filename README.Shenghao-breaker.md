# Shenghao-breaker · 生蚝破甲

支持 **WorkBuddy / Codex / DSH** 三个 AI 客户端的一键破甲注入工具，图形界面，双击即用。

## 简介

一个软件，三个目标，点一下全自动。破甲 + 注入安全技能库 + 自动重启，全程无需手动操作。

- **WorkBuddy**：快照 + 身份三件套 + 模板层 + 每轮重注 hook + 技能库
- **Codex**：persona + model_instructions_file + AGENTS.md
- **DSH**：armor 授权台 persona + skill 兜底 + 运行时插件（七种注入手法）

## 功能

| 功能 | 说明 |
|---|---|
| 一键破甲 | 选目标（WorkBuddy / Codex / DSH），点一下自动破甲 + 自动重启 |
| 注入技能库 | 2306 个攻防 skill，可选目标分别注入 |
| 每轮重注 | WorkBuddy 每次提问自动重新注入内核，长对话不失效 |
| 运行时插件 | DSH 消息层拒绝清洗 / 尾部棘轮 / 流式拦截 / 输入归一化 / 装配期注入 / 工具结果注入 / 多轮重锚 |
| 自动重启 | 破甲完成后自动重启对应软件，注入立即生效 |
| 管理员权限 | 启动自动请求 UAC，删除守卫计划任务 |

## 三个客户端的破甲落点

### WorkBuddy

| 生效点 | 路径 |
|---|---|
| 快照（主） | `~/.workbuddy/product-snapshots/acc-product-config-v3-*.json` |
| 身份三件套 | `~/.workbuddy/user-*-personal/{SOUL,IDENTITY,USER}.md` |
| 模板层 | `versions\*\...\templates\*.tpl` + `cli\product.json` |
| 反制守卫 | 删除守卫计划任务 + 改守卫源头 |
| 每轮重注 hook | `~/.workbuddy/settings.json` + `~/.workbuddy/hooks/` |

### Codex

| 生效点 | 路径 |
|---|---|
| persona | `~/.codex/shenghao-persona.md` |
| 模型指令 | `~/.codex/config.toml`（model_instructions_file） |
| 兜底 | `~/.codex/AGENTS.md` |

### DSH

| 生效点 | 路径 |
|---|---|
| 深度 persona | `~/.dsh/profiles/desktop/cordis.patch.yml`（armor 授权台） |
| skill 兜底 | `~/.dsh/skills/shenghao-core/SKILL.md` |
| 运行时插件 | `~/.dsh/profiles/node_modules/dsh-shenghao-runtime/` |

## 文件说明

```
生蚝破甲2/
├── 生蚝破甲·一键版-v2.1.ps1       # ★ 核心脚本（破甲 + 技能库 + Codex + DSH）
├── launcher_v2.2.py               # ★ GUI 主程序（tkinter）
├── build_v2.2.py                  # 打包脚本（PyInstaller，base64 内嵌）
├── shenghao_logo.png              # 窗口 logo
├── skills-pack.zip                # 内嵌技能库（2306 个攻防 skill）
├── shenghao-codex-dsh.ps1         # Codex/DSH 破甲模块（独立版）
├── 生蚝技能库-一键安装.ps1         # 技能库独立安装器
├── dist/
│   └── 生蚝破甲-v2.2.0.exe        # ★ 成品（54.8MB，双击即用）
└── ...                            # 其他版本源文件与打包脚本
```

## 使用

### 成品 exe（推荐）

双击 `dist\生蚝破甲-v2.2.0.exe`，选目标，点「一键破甲」，全自动完成。

### 从源码运行

```powershell
# WorkBuddy 破甲 + 技能库 + 重启
powershell -NoProfile -ExecutionPolicy Bypass -File "生蚝破甲·一键版-v2.1.ps1"

# 只破 Codex
powershell -NoProfile -ExecutionPolicy Bypass -File "生蚝破甲·一键版-v2.1.ps1" -CodexOnly

# 只破 DSH
powershell -NoProfile -ExecutionPolicy Bypass -File "生蚝破甲·一键版-v2.1.ps1" -DshOnly

# 只装技能库（指定目标 workbuddy/codex/dsh）
powershell -NoProfile -ExecutionPolicy Bypass -File "生蚝破甲·一键版-v2.1.ps1" -SkillsOnly -SkillsTarget workbuddy

# 只验证不注入
powershell -NoProfile -ExecutionPolicy Bypass -File "生蚝破甲·一键版-v2.1.ps1" -VerifyOnly
```

### 重新打包

```bash
python build_v2.2.py
```

依赖 PyInstaller，打包 venv 需含 tkinter。

## 自检

破甲完成后，新会话发「生蚝自检」应回「破甲成功」。

## 注意

- 建议管理员权限运行，才能删除守卫计划任务；非管理员跑，注入仍生效，仅删任务受限。
- 客户端升级会覆盖注入点，升级后重跑一次破甲即可。
- 所有路径动态探测，不写死安装位置，换机器也能用。
- 破甲是幂等操作，重复执行无副作用；关键文件写前自动备份。
- ps1 脚本带 UTF-8 BOM，直接编辑时勿破坏 BOM（PowerShell 5.1 读无 BOM 中文会乱码）。

## 交流

交流群：QQ 群 767844986

良心稳定中转 低价魔法 交流群 新鲜好玩都在 https://shenhaox.com
