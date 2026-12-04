#!/usr/bin/env python3
"""LabGuard 交付物完整性检查。

默认模式：结构问题直接失败，内容进度只提醒（开发期用）。
--strict：内容进度也失败（验收前用）。

用法：
    python scripts/check_deliverables.py
    python scripts/check_deliverables.py --strict
"""

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
STRICT = "--strict" in sys.argv

fails: list[str] = []
warns: list[str] = []
oks: list[str] = []


def ok(msg: str) -> None:
    oks.append(msg)


def fail(msg: str) -> None:
    fails.append(msg)


def warn(msg: str) -> None:
    warns.append(msg)


# ---------- 结构（硬性） ----------

STRUCTURE_FILES = [
    ("README.md", "项目门面"),
    ("AGENTS.md", "协作指令"),
    ("docs/project.md", "项目书"),
    ("docs/分工指导.md", "分工指导"),
    ("docs/team.md", "分工表"),
    ("docs/testing.md", "测试记录"),
    ("docs/report.md", "项目报告"),
    ("docs/prompts/v1.md", "提示词 V1"),
    ("docs/prompts/v2.md", "提示词 V2"),
    ("docs/prompts/v3.md", "提示词 V3"),
]

KNOWLEDGE = [
    ("knowledge/01-通用守则.md", 10),
    ("knowledge/02-试剂常识.md", 10),
    ("knowledge/03-废液管理.md", 8),
    ("knowledge/04-消防应急.md", 8),
    ("knowledge/05-应急处置.md", 6),
]


def check_structure() -> None:
    for rel, label in STRUCTURE_FILES:
        p = ROOT / rel
        if p.is_file() and p.stat().st_size > 0:
            ok(f"{rel}（{label}）")
        else:
            fail(f"缺少或为空：{rel}（{label}）")

    for rel, _ in KNOWLEDGE:
        p = ROOT / rel
        if p.is_file() and p.stat().st_size > 0:
            ok(f"{rel}")
        else:
            fail(f"缺少或为空：{rel}")

    if (ROOT / "dify").is_dir():
        ok("dify/ 目录")
    else:
        fail("缺少 dify/ 目录")


# ---------- 内容进度（默认提醒，--strict 失败） ----------


def count_sections(path: Path) -> int:
    if not path.is_file():
        return 0
    text = path.read_text(encoding="utf-8")
    return len(re.findall(r"^###\s+\S", text, re.M))


def count_test_cases(path: Path) -> int:
    """只统计「记录表」里填了问题的那几行，占位行不算。"""
    if not path.is_file():
        return 0
    text = path.read_text(encoding="utf-8")
    marker = "## 二、记录表"
    idx = text.find(marker)
    if idx == -1:
        return 0
    rows = re.findall(r"^\|\s*T\d+\s*\|([^|]*)\|", text[idx:], re.M)
    return sum(1 for q in rows if q.strip())


def check_progress() -> None:
    for rel, need in KNOWLEDGE:
        have = count_sections(ROOT / rel)
        if have >= need:
            ok(f"{rel}：{have}/{need} 条")
        else:
            msg = f"{rel}：{have}/{need} 条，还差 {need - have}"
            fail(msg) if STRICT else warn(msg)

    cases = count_test_cases(ROOT / "docs/testing.md")
    if cases >= 8:
        ok(f"测试记录：{cases} 题")
    else:
        msg = f"测试记录：{cases}/8 题，还差 {max(0, 8 - cases)}"
        fail(msg) if STRICT else warn(msg)

    team = ROOT / "docs/team.md"
    if team.is_file():
        shares = re.findall(r"25%", team.read_text(encoding="utf-8"))
        if len(shares) >= 4:
            ok(f"分工比例：4 × 25%")
        else:
            msg = f"分工比例：只找到 {len(shares)} 个 25%，应为 4 个"
            fail(msg) if STRICT else warn(msg)
    else:
        fail("缺少 docs/team.md，无法核对比例")


# ---------- 安全（硬性） ----------

SECRET_PATTERNS = [
    re.compile(r"api[_-]?key\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}", re.I),
    re.compile(r"\bsk-[A-Za-z0-9]{16,}"),
]


def check_secrets() -> None:
    hits = 0
    for p in (ROOT / "dify").glob("*.yml"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                fail(f"{p.relative_to(ROOT)} 疑似含明文密钥，提交前删掉")
                hits += 1
    for p in (ROOT / "dify").glob("*.yaml"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                fail(f"{p.relative_to(ROOT)} 疑似含明文密钥，提交前删掉")
                hits += 1
    if hits == 0:
        ok("dify/ 未发现明文密钥")


# ---------- 主流程 ----------


def main() -> int:
    mode = "严格模式" if STRICT else "开发模式"
    print(f"LabGuard 交付物检查（{mode}）")
    print("=" * 46)

    check_structure()
    check_progress()
    check_secrets()

    for line in oks:
        print(f"  [ok]   {line}")
    for line in warns:
        print(f"  [todo] {line}")
    for line in fails:
        print(f"  [FAIL] {line}")

    print("-" * 46)
    print(f"通过 {len(oks)} 项 / 待补 {len(warns)} 项 / 失败 {len(fails)} 项")

    if fails:
        print("\n有硬性问题，先修这些再开 PR。")
        return 1
    if warns:
        print("\n结构没问题，内容还差一些。开发期可以继续，验收前请跑 --strict。")
    else:
        print("\n全部通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
