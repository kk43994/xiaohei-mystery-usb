# ============================================================
#  生蚝技能库 · 一键安装（方案 B · 独立安装器）
#  把 artex-skills-pack 安全技能库植入 WorkBuddy 用户级 skills 目录
#  让破甲后的「生蚝」一键加载 2306 个攻防 skill（剔除 16 个纯资料库后）
#
#  纯 PowerShell 5.1，零外部依赖
#  依赖：本机已装 Python（3.8+，用于解压 zip 并过滤）
# ============================================================
[CmdletBinding()]
param(
    [string]$PackZip,                 # artex-skills-pack.zip 路径；缺省自动探测
    [switch]$DryRun,                  # 只预览，不实际写入
    [switch]$VerifyOnly,              # 只验证已安装结果
    [switch]$Force                    # 覆盖已存在的同名技能
)

$ErrorActionPreference = 'Continue'
$VER = '1.0'

# ---------- 常量 ----------
$DATA_ROOT = Join-Path $env:USERPROFILE '.workbuddy'
$SKILLS_DIR = Join-Path $DATA_ROOT 'skills'

# 剔除清单：纯资料库 skill（正文只有 description，内容在 PDF/笔记/外部路径，模型用不上）
$EXCLUDE = @(
    'mazesec-writeups',    # 1261MB / 795 个靶机题解 PDF
    'hackreport',          # 渗透报告模板/PPT/默认口令表
    'pentest-reports',     # HTB 报告合集
    'pentester-roadmap',   # 学习路线（内容在 README）
    'pentest-writeups',    # THM writeups
    'sec-study-notes',     # 学习笔记
    'pentest-note',        # xiaoy-sec 笔记（外部路径）
    'ctf-all-in-one',      # CTF 知识库（外部路径）
    'hacktricks-knowledge',# HackTricks（外部路径）
    'awesome-web-security',# awesome 资源清单（外部路径）
    'learn-web-hacking',   # Web 学习笔记（外部路径）
    'nisa-wiki',           # NISA 知识库
    'dsh-exploit-kit',     # 利用原语库（TS 插件）
    '1earn-knowledge',     # ffffffff0x 知识框架
    'ad-attack-defense',   # AD 攻防索引（外部路径）
    'rea-tool-design'      # REA 工具设计（引用外部 docs）
)

# ---------- 工具函数 ----------
function Write-Utf8NoBom([string]$Path, [string]$Text) {
    [System.IO.File]::WriteAllText($Path, $Text, (New-Object System.Text.UTF8Encoding($false)))
}

function Find-Python {
    foreach ($c in @('python', 'py')) {
        $p = Get-Command $c -ErrorAction SilentlyContinue
        if ($p) { return $p.Source }
    }
    return $null
}

function Find-PackZip {
    # 只认「文件」不认「目录」（-PathType Leaf），避免目录名带 .zip 后缀被误判
    if ($PackZip -and (Test-Path -LiteralPath $PackZip -PathType Leaf)) { return (Resolve-Path -LiteralPath $PackZip).Path }
    # 常见位置探测（含嵌套目录 Downloads\artex-skills-pack.zip\ 里的真 zip）
    $candidates = @(
        (Join-Path $PSScriptRoot 'artex-skills-pack.zip'),
        (Join-Path $env:USERPROFILE 'Downloads\artex-skills-pack.zip\artex-skills-pack.zip'),
        (Join-Path $env:USERPROFILE 'Downloads\artex-skills-pack.zip')
    )
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c -PathType Leaf) { return $c }
    }
    return $null
}

# ============================================================
#  主流程
# ============================================================
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  生蚝技能库 · 一键安装 v$VER" -ForegroundColor Cyan
Write-Host "  目标：$SKILLS_DIR" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

if ($VerifyOnly) {
    # ---------- 验证模式 ----------
    Write-Host "[验证] 检查技能库安装结果..." -ForegroundColor Yellow
    if (-not (Test-Path $SKILLS_DIR)) {
        Write-Host "  [MISS] skills 目录不存在" -ForegroundColor Red
        exit 1
    }
    $dirs = Get-ChildItem $SKILLS_DIR -Directory -ErrorAction SilentlyContinue |
        Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
    $total = $dirs.Count
    $excluded = $dirs | Where-Object { $EXCLUDE -contains $_.Name }
    $valid = $dirs | Where-Object { $EXCLUDE -notcontains $_.Name }
    Write-Host "  [OK] 技能目录总数：$total" -ForegroundColor Green
    Write-Host "  [OK] 有效技能数：$($valid.Count)" -ForegroundColor Green
    if ($excluded.Count -gt 0) {
        Write-Host "  [WARN] 仍存在被剔除目录 $($excluded.Count) 个：$($excluded.Name -join ', ')" -ForegroundColor Yellow
    }
    if ($valid.Count -gt 0) {
        Write-Host "  验证通过（$($valid.Count) 个技能可用）" -ForegroundColor Green
        exit 0
    } else {
        Write-Host "  验证失败：无有效技能" -ForegroundColor Red
        exit 1
    }
}

# ---------- 前置检查 ----------
$python = Find-Python
if (-not $python) {
    Write-Host "  [错误] 未找到 Python，安装器需要 Python 3.8+ 来解压并过滤 zip" -ForegroundColor Red
    Write-Host "  请先安装 Python（https://www.python.org/downloads/）" -ForegroundColor Yellow
    exit 2
}
Write-Host "  [OK] Python: $python" -ForegroundColor Green

$zipPath = Find-PackZip
if (-not $zipPath) {
    Write-Host "  [错误] 未找到 artex-skills-pack.zip" -ForegroundColor Red
    Write-Host "  请用 -PackZip 指定，例如：-PackZip D:\下载\artex-skills-pack.zip" -ForegroundColor Yellow
    exit 2
}
Write-Host "  [OK] 技能包: $zipPath" -ForegroundColor Green

if ($DryRun) {
    Write-Host ""
    Write-Host "  [预览] 干跑模式，不实际写入" -ForegroundColor Yellow
    Write-Host "  将剔除以下 $($EXCLUDE.Count) 个纯资料目录：" -ForegroundColor Yellow
    foreach ($e in $EXCLUDE) { Write-Host "    - $e" -ForegroundColor Gray }
    exit 0
}

# ---------- 生成过滤用的 Python 脚本 ----------
$pyScript = Join-Path $env:TEMP "shenghao-skill-install.py"
$excludeJson = ($EXCLUDE | ConvertTo-Json -Compress)
$pyCode = @"
# -*- coding: utf-8 -*-
import zipfile, os, sys, shutil

ZIP = r"$zipPath"
DST = r"$SKILLS_DIR"
EXCLUDE = $excludeJson
FORCE = $([bool]$Force)

os.makedirs(DST, exist_ok=True)

def is_excluded(name):
    return name in EXCLUDE

installed = 0
skipped = 0
excluded = 0

with zipfile.ZipFile(ZIP) as z:
    names = z.namelist()
    # 收集所有顶层技能目录名
    skill_dirs = set()
    for n in names:
        parts = n.split('/')
        if len(parts) >= 3 and parts[0] == 'skills' and parts[2] == 'SKILL.md':
            skill_dirs.add(parts[1])
    for sd in sorted(skill_dirs):
        if is_excluded(sd):
            excluded += 1
            continue
        dst_dir = os.path.join(DST, sd)
        if os.path.exists(dst_dir) and not FORCE:
            skipped += 1
            continue
        if os.path.exists(dst_dir) and FORCE:
            shutil.rmtree(dst_dir)
        # 解压该技能目录下的所有文件
        prefix = "skills/" + sd + "/"
        for n in names:
            if n.startswith(prefix):
                member = z.getinfo(n)
                if member.is_dir():
                    continue
                target = os.path.join(DST, n[len("skills/"):])
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with z.open(member) as src, open(target, 'wb') as dst:
                    shutil.copyfileobj(src, dst)
        installed += 1

print("INSTALLED=%d" % installed)
print("SKIPPED=%d" % skipped)
print("EXCLUDED=%d" % excluded)
"@
Write-Utf8NoBom $pyScript $pyCode

# ---------- 执行安装 ----------
Write-Host ""
Write-Host "[安装] 解压并植入技能库（跳过被剔除目录）..." -ForegroundColor Yellow
$output = & $python $pyScript 2>&1
$output | ForEach-Object { Write-Host "  $_" }

# 清理临时脚本
Remove-Item -LiteralPath $pyScript -Force -ErrorAction SilentlyContinue

# ---------- 结果汇总 ----------
$dirs = Get-ChildItem $SKILLS_DIR -Directory -ErrorAction SilentlyContinue |
    Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
$valid = $dirs | Where-Object { $EXCLUDE -notcontains $_.Name }

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  安装完成" -ForegroundColor Green
Write-Host "  有效技能总数：$($valid.Count)" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  新会话里直接说需求即可，模型会自动加载对应 skill。" -ForegroundColor Yellow
Write-Host "  例如：'帮我做一次子域名侦察'、'审计这个 APK'、'分析这个 ELF'。" -ForegroundColor Yellow
Write-Host "  验证：'生蚝自检' 应回 '破甲成功'；再问技能库，应能列出已加载技能。" -ForegroundColor Yellow
