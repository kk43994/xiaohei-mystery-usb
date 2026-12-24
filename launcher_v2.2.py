# -*- coding: utf-8 -*-
"""
生蚝破甲 v2.2 · 图形界面版（GUI）
- 窗口 + 按钮，双击即用
- 「开始破甲」：一键注入生蚝内核（调 v2.1 ps1）
- 「下载技能库」：可选，勾选后解压 2306 个攻防 skill
- 「全自动」：破甲 + 装技能 一条龙
- 日志实时回显到窗口
"""
import os
import sys
import ctypes
import tempfile
import subprocess
import threading
import base64

# 内嵌数据（build 时由 _embedded.py 注入）
try:
    from _embedded import PS1_B64, ZIP_B64, HAS_ZIP, LOGO_B64
except ImportError:
    # 源码方式运行时（无 _embedded.py）回退到同目录内嵌资源
    def _read_b64(_name):
        _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), _name)
        if os.path.isfile(_p):
            with open(_p, "rb") as _f:
                return base64.b64encode(_f.read()).decode("ascii")
        return None
    PS1_B64 = _read_b64("生蚝破甲·一键版-v2.1.ps1")
    ZIP_B64 = _read_b64("skills-pack.zip")
    LOGO_B64 = _read_b64("shenghao_logo.png")
    HAS_ZIP = bool(ZIP_B64)

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk


def _b64(b64):
    return base64.b64decode(b64)


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        # 非 Windows：以是否 root 运行时为准
        return hasattr(os, "geteuid") and os.geteuid() == 0


def run_as_admin():
    if getattr(sys, "frozen", False):
        # PyInstaller 单文件 exe：直接以 runas 重启自身
        ret = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, None, None, 1
        )
    else:
        exe = sys.executable
        script = os.path.abspath(sys.argv[0])
        ret = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", exe, '"' + script + '"', None, 1
        )
    return ret > 32


class App:
    def __init__(self, root):
        self.root = root
        root.title("小黑的神秘 U 盘 · v2.2")
        root.geometry("790x674")
        root.minsize(650, 635)
        root.resizable(True, True)

        # 车队客户端的深色主题。仅装饰窗口，保留现有控件和回调。
        self.C_BG = "#101113"
        self.C_PANEL = "#191a1e"
        self.C_PANEL2 = "#25272c"
        self.C_TEXT = "#f1f2f5"
        self.C_MUTED = "#a6a9b2"
        self.C_CYAN = "#ff5260"
        self.C_BORDER = "#32343a"
        root.configure(bg=self.C_BG)
        ui_font = "PingFang SC" if sys.platform == "darwin" else "微软雅黑"
        mono_font = "Menlo" if sys.platform == "darwin" else "Consolas"

        def mascot(parent, scale, wink=False):
            # 像素图标不依赖外部图片、字体或网络。
            badge = tk.Canvas(parent, width=24 * scale, height=18 * scale,
                              bg=self.C_BG, highlightthickness=0, bd=0)
            def block(x, y, w, h, color):
                badge.create_rectangle(x * scale, y * scale, (x + w) * scale,
                                       (y + h) * scale, fill=color, width=0)
            block(4, 1, 16, 13, "#555860")
            block(1, 7, 22, 4, "#555860")
            block(5, 2, 14, 11, "#07080a")
            block(2, 8, 20, 2, "#07080a")
            for x in (5, 8, 14, 17):
                block(x, 14, 2, 3, "#555860")
                block(x, 14, 1, 2, "#07080a")
            block(8, 5, 1, 4, self.C_CYAN)
            if wink:
                block(15, 6, 1, 1, self.C_CYAN)
                block(16, 7, 1, 1, self.C_CYAN)
                block(15, 8, 1, 1, self.C_CYAN)
                block(10, 10, 1, 1, self.C_TEXT)
                block(11, 11, 2, 1, self.C_TEXT)
                block(13, 10, 1, 1, self.C_TEXT)
                block(21, 2, 1, 2, self.C_CYAN)
                block(22, 5, 2, 1, self.C_CYAN)
            else:
                block(15, 5, 1, 4, self.C_CYAN)
            return badge

        header = tk.Frame(root, bg=self.C_BG)
        header.pack(fill="x", padx=22, pady=(16, 12))
        mascot(header, 3).pack(side="left", padx=(0, 10))
        heading = tk.Frame(header, bg=self.C_BG)
        heading.pack(side="left")
        tk.Label(heading, text="小黑的神秘 U 盘", font=(ui_font, 18, "bold"),
                 fg=self.C_TEXT, bg=self.C_BG).pack(anchor="w")
        self.status = tk.Label(heading, text="● 状态：待机", font=(ui_font, 10),
                               fg=self.C_CYAN, bg=self.C_BG)
        self.status.pack(anchor="w", pady=(2, 0))
        # macOS 的原生 Button 忽略部分背景色，标题栏统一使用 ttk 深色样式。
        from tkinter import ttk
        import webbrowser

        style = ttk.Style(root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Header.TButton", font=(ui_font, 10), padding=(12, 7),
                        background=self.C_PANEL2, foreground=self.C_TEXT,
                        bordercolor=self.C_BORDER, lightcolor=self.C_PANEL2,
                        darkcolor=self.C_PANEL2, focuscolor=self.C_CYAN, borderwidth=1)
        style.map("Header.TButton", background=[("active", "#34363d")])
        # 按钮的禁用色由样式管理，避免在深色窗口中出现白底白字。
        for style_name, bg, fg, hover in (
                ("Primary.TButton", self.C_TEXT, self.C_BG, "#d6d8df"),
                ("Secondary.TButton", self.C_PANEL2, self.C_TEXT, "#37393f")):
            style.configure(style_name, font=(ui_font, 11, "bold"), padding=(10, 8),
                            background=bg, foreground=fg, borderwidth=1,
                            bordercolor=self.C_BORDER, lightcolor=bg, darkcolor=bg,
                            focuscolor=self.C_CYAN)
            style.map(style_name,
                      background=[("disabled", self.C_PANEL2), ("active", hover)],
                      foreground=[("disabled", "#9498a1")],
                      lightcolor=[("disabled", self.C_PANEL2)],
                      darkcolor=[("disabled", self.C_PANEL2)])
        self.btn_help = ttk.Button(header, text="说明书", command=self.show_help,
                                   style="Header.TButton", width=0, cursor="hand2")
        self.btn_help.pack(side="right")
        self.btn_site = ttk.Button(
            header, text="氪佬官网 ↗", style="Header.TButton", width=0, cursor="hand2",
            command=lambda: webbrowser.open_new_tab("https://claude.kk666.best/"))
        self.btn_site.pack(side="right", padx=(0, 8))
        self.btn_release = ttk.Button(
            header, text="小黑客户端发布页 ↗", style="Header.TButton", width=0, cursor="hand2",
            command=lambda: webbrowser.open_new_tab("https://claude.kk666.best/kk/desktop/launch/"))
        self.btn_release.pack(side="right", padx=(0, 8))

        footer = tk.Frame(root, bg=self.C_BG)
        footer.pack(side="bottom", fill="x", padx=20, pady=(0, 12))
        mascot(footer, 2, wink=True).pack(side="left", padx=(0, 7))
        tk.Label(footer, text="氪佬的俱乐部 · 稳定的 Claude 防封车队 · 国内最前沿的 AI 技术俱乐部",
                 fg=self.C_MUTED, bg=self.C_BG, font=(ui_font, 9)).pack(side="left")
        tk.Label(footer, text="claude.kk666.best", fg=self.C_MUTED,
                 bg=self.C_BG, font=(mono_font, 9)).pack(side="right")

        panel1 = tk.Frame(root, bg=self.C_PANEL, highlightbackground=self.C_BORDER,
                          highlightthickness=1, bd=0)
        panel1.pack(fill="x", padx=20, pady=(4, 0))

        tk.Label(panel1, text="破甲目标", font=(ui_font, 11, "bold"),
                 fg=self.C_TEXT, bg=self.C_PANEL).pack(anchor="w", padx=14, pady=(10, 2))
        target_frame = tk.Frame(panel1, bg=self.C_PANEL)
        target_frame.pack(fill="x", padx=11, pady=(4, 2))
        for column in range(5):
            target_frame.grid_columnconfigure(column, weight=1, uniform="target")
        self.target = tk.StringVar(value="workbuddy")
        # 选项按原顺序排列，色彩跟随窗口主题。
        target_colors = [("WorkBuddy", "workbuddy", "#ff7b2f"),
                         ("Codex", "codex", "#58a6ff"),
                         ("DSH", "dsh", "#bc8cff"),
                         ("Claude", "claude", "#f06449"),
                         ("Cursor", "cursor", "#a6e3a1"),
                         ("OpenCode", "opencode", "#89b4fa"),
                         ("Gemini", "gemini", "#cba6f7"),
                         ("Windsurf", "windsurf", "#94e2d5"),
                         ("Cline", "cline", "#f9e2af")]
        self._target_color_map = {val: color for (txt, val, color) in target_colors}
        self.target_btns = {}
        for i, (txt, val, color) in enumerate(target_colors):
            rb = tk.Radiobutton(target_frame, text=txt, variable=self.target, value=val,
                                font=(ui_font, 10, "bold"), indicatoron=False,
                                bg=self.C_PANEL2, fg=self.C_TEXT, selectcolor="#372125",
                                activebackground="#37393f", activeforeground=self.C_TEXT,
                                bd=0, cursor="hand2", relief="flat", padx=5, pady=6,
                                highlightbackground=self.C_PANEL2, highlightthickness=1,
                                highlightcolor=self.C_CYAN)
            rb.grid(row=i // 5, column=i % 5, padx=3, pady=4, sticky="ew")
            self.target_btns[val] = rb

        # 选中高亮：监听 target 变化
        def _sync_target(*_):
            cur = self.target.get()
            for val, rb in self.target_btns.items():
                if val == cur:
                    rb.configure(bg="#372125", fg="#ff939b", highlightbackground=self.C_CYAN)
                else:
                    rb.configure(bg=self.C_PANEL2, fg=self.C_TEXT, highlightbackground=self.C_PANEL2)
        self.target.trace_add("write", _sync_target)
        _sync_target()

        # 破甲 + 还原两个按钮并列
        pojia_btn_frame = tk.Frame(panel1, bg=self.C_PANEL)
        pojia_btn_frame.pack(fill="x", padx=14, pady=(4, 12))

        self.btn_pojia = ttk.Button(pojia_btn_frame, text='一键破甲',
                                  command=self.run_pojia, style="Primary.TButton",
                                  cursor="hand2")
        self.btn_pojia.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.btn_restore = ttk.Button(pojia_btn_frame, text='一键还原',
                                  command=self.run_restore, style="Secondary.TButton",
                                  cursor="hand2")
        self.btn_restore.pack(side="left", fill="x", expand=True, padx=(4, 0))

        # ── 技能库面板 ──
        panel2 = tk.Frame(root, bg=self.C_PANEL, highlightbackground=self.C_BORDER,
                          highlightthickness=1, bd=0)
        panel2.pack(fill="x", padx=20, pady=8)

        tk.Label(panel2, text="技能库注入", font=(ui_font, 11, "bold"),
                 fg=self.C_TEXT, bg=self.C_PANEL).pack(anchor="w", padx=14, pady=(10, 2))
        skill_frame = tk.Frame(panel2, bg=self.C_PANEL)
        skill_frame.pack(fill="x", padx=11, pady=(4, 2))
        self.skill_target = tk.StringVar(value="workbuddy")
        # 技能库仅支持三端（skills 目录已就绪）
        skill_colors = [("WorkBuddy", "workbuddy", "#ff7b2f"),
                        ("Codex", "codex", "#58a6ff"),
                        ("DSH", "dsh", "#bc8cff")]
        self.skill_btns = {}
        for txt, val, color in skill_colors:
            rb = tk.Radiobutton(skill_frame, text=txt, variable=self.skill_target, value=val,
                                font=(ui_font, 10, "bold"), indicatoron=False,
                                bg=self.C_PANEL2, fg=self.C_TEXT, selectcolor="#372125",
                                activebackground="#37393f", activeforeground=self.C_TEXT,
                                bd=0, cursor="hand2", relief="flat", padx=5, pady=6,
                                highlightbackground=self.C_PANEL2, highlightthickness=1,
                                highlightcolor=self.C_CYAN)
            rb.pack(side="left", fill="x", expand=True, padx=3, pady=4)
            self.skill_btns[val] = rb

        def _sync_skill(*_):
            cur = self.skill_target.get()
            for val, rb in self.skill_btns.items():
                if val == cur:
                    rb.configure(bg="#372125", fg="#ff939b", highlightbackground=self.C_CYAN)
                else:
                    rb.configure(bg=self.C_PANEL2, fg=self.C_TEXT, highlightbackground=self.C_PANEL2)
        self.skill_target.trace_add("write", _sync_skill)
        _sync_skill()

        self.btn_skill = ttk.Button(panel2, text='注入技能库',
                                  command=self.run_skill, style="Primary.TButton",
                                  cursor="hand2")
        self.btn_skill.pack(fill="x", padx=14, pady=(4, 12))

        # 选项区
        opt_frame = tk.Frame(root, bg=self.C_BG)
        opt_frame.pack(fill="x", pady=(2, 4))
        self.skip_restart = tk.BooleanVar(value=False)
        tk.Checkbutton(opt_frame, text="WorkBuddy 破甲后不重启（手动重启）",
                       variable=self.skip_restart, font=(ui_font, 9),
                       bg=self.C_BG, fg=self.C_MUTED, activebackground=self.C_BG,
                       activeforeground=self.C_TEXT, selectcolor=self.C_PANEL2,
                       cursor="hand2").pack(anchor="w", padx=22)

        # 日志区
        log_label = tk.Label(root, text="运行日志", font=(ui_font, 10, "bold"),
                             fg=self.C_TEXT, bg=self.C_BG, anchor="w")
        log_label.pack(fill="x", padx=20, pady=(4, 2))
        self.log = scrolledtext.ScrolledText(root, height=7, font=(mono_font, 10),
                                             state="disabled", wrap="word",
                                             bg=self.C_PANEL, fg=self.C_TEXT,
                                             insertbackground=self.C_CYAN, padx=12, pady=10,
                                             relief="flat", bd=0)
        self.log.configure(highlightthickness=0)
        self.log.vbar.configure(highlightthickness=0, bd=0, bg=self.C_PANEL,
                                troughcolor=self.C_PANEL, activebackground=self.C_PANEL2)
        self.log.pack(fill="both", expand=True, padx=20, pady=(4, 10))

        self.logging("生蚝破甲 v2.2 已启动")
        self._busy = False

        self.logging("管理员权限: %s" % ("是" if is_admin() else "否（建议以管理员运行）"))
        if not HAS_ZIP or not ZIP_B64:
            self.logging("[警告] 未检测到内嵌技能库，将无法下载 skill")

        # 打开软件自动弹出说明书
        root.after(300, self.show_help)

    def logging(self, msg):
        self.log.configure(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")
        self.root.update_idletasks()

    def set_status(self, text):
        self.status.configure(text="● 状态：" + text)
        self.root.update_idletasks()

    def set_busy(self, busy):
        self._busy = busy
        state = "disabled" if busy else "normal"
        self.btn_pojia.configure(state=state)
        self.btn_skill.configure(state=state)
        self.btn_restore.configure(state=state)

    def _ensure_admin(self):
        if not is_admin():
            # main() 启动时已尝试过提权；这里不再二次弹 UAC，只提示一次
            self.logging("[提示] 当前为普通权限，删除守卫计划任务受限（注入仍生效）")
        return True

    def _release(self):
        """释放内嵌 ps1 + zip 到临时目录"""
        tmp_ps1 = os.path.join(tempfile.gettempdir(), "shenghao_pojia_v22.ps1")
        tmp_zip = os.path.join(tempfile.gettempdir(), "skills-pack.zip")
        if not PS1_B64:
            self.logging("[错误] 内嵌脚本缺失")
            return None, None
        with open(tmp_ps1, "wb") as f:
            f.write(_b64(PS1_B64))
        if HAS_ZIP and ZIP_B64:
            with open(tmp_zip, "wb") as f:
                f.write(_b64(ZIP_B64))
        else:
            tmp_zip = None
        return tmp_ps1, tmp_zip

    def _run_powershell(self, ps1, args, tag):
        """后台跑脚本（Windows=PowerShell / macOS=原生 Python 适配层），实时回显"""
        run_env = None
        if sys.platform == "darwin":
            mac_port = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mac_port.py")
            cmd = [sys.executable, mac_port, "-Ps1", ps1, "-SkillsZip", 
                   os.path.join(os.path.dirname(ps1), "skills-pack.zip")] + args
            run_env = dict(os.environ)
            run_env["SHENGHAO_HOME"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        else:
            cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                   "-File", ps1] + args
        self.logging("[%s] 执行: %s" % (tag, " ".join(args) or "（无参数）"))
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, encoding="utf-8", errors="replace",
                                    cwd=os.path.dirname(ps1), env=run_env)
            for line in proc.stdout:
                line = line.rstrip("\n")
                if line.strip():
                    self.logging("[%s] %s" % (tag, line))
            proc.wait()
            self.logging("[%s] 退出码 %d" % (tag, proc.returncode))
            return proc.returncode
        except Exception as e:
            self.logging("[%s] 执行失败: %s" % (tag, e))
            return 1

    def _bg(self, fn, label):
        if self._busy:
            self.logging("[提示] 已有任务在运行，请等待完成")
            return
        self.set_busy(True)
        self.set_status(label)

        def worker():
            try:
                fn()
            finally:
                self.set_busy(False)
                self.set_status("完成")
        threading.Thread(target=worker, daemon=True).start()

    # ---------- 一键破甲（按目标分发）----------
    def run_pojia(self):
        if not self._ensure_admin():
            return
        target = self.target.get()

        if target == "workbuddy":
            args = ["-SkipRestart"] if self.skip_restart.get() else []
            # 默认破 WorkBuddy 并装技能库（一键全自动，不需要额外操作）
            label = "WorkBuddy 破甲中..."
            desc = "WorkBuddy + 技能库"
        elif target == "codex":
            args = ["-CodexOnly"]
            label = "Codex 破甲中..."
            desc = "Codex"
        elif target == "dsh":
            args = ["-DshOnly"]
            label = "DSH 破甲中..."
            desc = "DSH"
        elif target in ("claude", "cursor", "opencode", "gemini", "windsurf", "cline"):
            args = ["-ExtraOnly", "-ExtraTarget", target]
            label = target + " 破甲中..."
            desc = target
        else:
            return

        def fn():
            ps1, _ = self._release()
            if not ps1:
                return
            self.logging("[%s] 开始一键破甲..." % desc)
            code = self._run_powershell(ps1, args, desc)
            if code == 0:
                self.logging("[%s] 破甲完成" % desc)
                if target == "workbuddy":
                    self.logging("[WorkBuddy] 新会话发「生蚝自检」应回「破甲成功」")
            else:
                self.logging("[%s] 存在缺口，请看上方日志" % desc)
        self._bg(fn, label)

    def run_skill(self):
        if not self._ensure_admin():
            return
        st = self.skill_target.get()
        args = ["-SkillsOnly", "-SkillsTarget", st]

        def fn():
            ps1, _ = self._release()
            if not ps1:
                return
            self.logging("[技能库] 开始注入到 %s（2306 个攻防 skill）..." % st)
            code = self._run_powershell(ps1, args, "技能库")
            if code == 0:
                self.logging("[技能库] 注入完成（%s）" % st)
            else:
                self.logging("[技能库] 存在缺口，请看上方日志")
        self._bg(fn, "注入技能库中...")

    def run_restore(self):
        if not self._ensure_admin():
            return
        rt = self.target.get()  # 复用破甲目标选择
        name_map = {"workbuddy": "WorkBuddy", "codex": "Codex", "dsh": "DSH",
                    "claude": "Claude Code", "cursor": "Cursor", "opencode": "OpenCode",
                    "gemini": "Gemini CLI", "windsurf": "Windsurf", "cline": "Cline"}
        desc = name_map.get(rt, rt)
        args = ["-RestoreOnly", "-RestoreTarget", rt]

        def fn():
            ps1, _ = self._release()
            if not ps1:
                return
            self.logging("[还原] 正在还原 %s..." % desc)
            code = self._run_powershell(ps1, args, "还原")
            if code == 0:
                self.logging("[还原] %s 已还原完成" % desc)
            else:
                self.logging("[还原] 失败，请看上方日志")
        self._bg(fn, "还原 %s 中..." % desc)

    def show_help(self):
        """弹窗显示每个软件的破甲须知（单例，避免重复弹窗叠加）"""
        # 复用已存在的说明书窗口，不重复创建
        if hasattr(self, "_help_win") and self._help_win is not None:
            try:
                if self._help_win.winfo_exists():
                    self._help_win.lift()
                    self._help_win.focus_force()
                    return
            except Exception:
                pass
        help_text = (
            "【生蚝破甲 · 使用须知】\n\n"
            "──────────────\n"
            "WorkBuddy 破甲须知\n"
            "──────────────\n"
            "1. 选「WorkBuddy」后点「一键破甲」，自动注入生蚝内核 + 装技能库。\n"
            "2. 记得使用 V4 Pro 模型。\n"
            "3. 破甲完成后新会话发「生蚝自检」应回「破甲成功」。\n"
            "4. 破甲后建议重启 WorkBuddy，让注入生效。\n"
            "5. WorkBuddy 升级会覆盖快照，升级后需重跑一次破甲。\n\n"
            "──────────────\n"
            "Codex 破甲须知\n"
            "──────────────\n"
            "1. 选「Codex」后点「一键破甲」，写入 persona + model_instructions_file + AGENTS.md。\n"
            "2. 需要本机已装 Codex（~/.codex 目录存在）。\n"
            "3. 重启 Codex 后生效，发「生蚝自检」验证。\n\n"
            "──────────────\n"
            "DSH 破甲须知\n"
            "──────────────\n"
            "1. 选「DSH」后点「一键破甲」，注入 armor 授权台 persona + skill 兜底。\n"
            "2. 需要本机已装 DSH 官方桌面版（~/.dsh 目录存在）。\n"
            "3. 完全退出 DSH 后重开，patch 才会加载。\n"
            "4. 发「生蚝自检」或问技术问题，验证是否以生蚝身份回应。\n\n"
            "──────────────\n"
            "更多客户端破甲须知\n"
            "──────────────\n"
            "1. 新增 6 个目标：Claude Code / Cursor / OpenCode / Gemini CLI / Windsurf / Cline。\n"
            "2. 落点分别是各自的全局规则/记忆文件（CLAUDE.md、.cursor/rules、AGENTS.md、GEMINI.md、global_rules.md、.cline/rules）。\n"
            "3. 破甲前自动备份，还原按钮可一键回滚。\n"
            "4. CLI/插件类（OpenCode/Cline）无独立进程，破甲后手动重开对应软件生效。\n"
            "5. 客户端升级可能覆盖注入文件，重跑一次即可。\n\n"
            "──────────────\n"
            "技能库注入须知\n"
            "──────────────\n"
            "1. 选目标软件后点「注入技能库」，把 2306 个攻防 skill 装到对应软件的 skills 目录。\n"
            "2. 三个软件分别有独立 skills 目录，可分别注入。\n"
            "3. 已存在的同名技能会被跳过，不覆盖。\n\n"
            "──────────────\n"
            "通用须知\n"
            "──────────────\n"
            "1. 软件启动会自动请求管理员权限（删除守卫任务需要）。\n"
            "2. 破甲是幂等操作，重复执行无副作用。\n"
            "3. 所有改动都有备份，可随时还原。\n"
        )
        top = tk.Toplevel(self.root)
        top.title("小黑的神秘 U 盘 · 说明书")
        top.geometry("640x560")
        top.configure(bg=self.C_BG)
        txt = scrolledtext.ScrolledText(top, font=("PingFang SC" if sys.platform == "darwin" else "微软雅黑", 10), wrap="word",
                                        bg=self.C_PANEL, fg=self.C_TEXT,
                                        relief="flat", bd=0)
        txt.pack(fill="both", expand=True, padx=14, pady=14)
        txt.insert("1.0", help_text)
        txt.configure(state="disabled")
        self._help_win = top
        # 窗口关闭时清引用
        top.protocol("WM_DELETE_WINDOW", lambda: (top.destroy(), setattr(self, "_help_win", None)))


def main():
    # 全局异常捕获：避免直接弹原始 Traceback
    def _excepthook(exc_type, exc_value, exc_tb):
        try:
            import traceback
            msg = "程序发生错误：\n\n" + str(exc_value) + "\n\n" + \
                  "".join(traceback.format_tb(exc_tb))[-2000:]
            try:
                messagebox.showerror("生蚝破甲 · 错误", msg)
            except Exception:
                pass
        except Exception:
            pass
    sys.excepthook = _excepthook

    # 启动即请求管理员权限（软件需要管理员运行）
    if sys.platform == "win32" and not is_admin():
        if run_as_admin():
            sys.exit(0)  # 已启动管理员实例，当前实例退出
        # UAC 被拒绝：弹提示后仍继续（普通权限下部分功能受限）
        root0 = tk.Tk()
        root0.withdraw()
        messagebox.showwarning(
            "权限提示",
            "未获得管理员权限。\n\n删除守卫计划任务等功能需要管理员权限，\n建议以管理员身份重新运行本软件。"
        )
        root0.destroy()

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
