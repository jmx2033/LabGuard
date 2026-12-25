import sys
from pptx import Presentation

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SRC = r"C:\Users\MQ223\Documents\LabGuard-答辩演示.pptx"
DST = r"D:\LLM\LabGuard\docs\slides\LabGuard-答辩演示.pptx"

prs = Presentation(SRC)


def set_text_keep_format(shape, new_text):
    """尽量保留第一个 run 的字体格式；若整段只有一个 run 则直接替换。"""
    tf = shape.text_frame
    if not tf.paragraphs:
        return
    p0 = tf.paragraphs[0]
    if p0.runs:
        p0.runs[0].text = new_text
        for r in p0.runs[1:]:
            r.text = ""
    else:
        p0.text = new_text
    for p in tf.paragraphs[1:]:
        for r in p.runs:
            r.text = ""


def replace_in_shape(obj, old, new):
    """在保留 run 结构的前提下替换文本；obj 可为 shape 或 TextFrame。"""
    tf = obj.text_frame if hasattr(obj, "text_frame") else obj
    changed = False
    for p in tf.paragraphs:
        for r in p.runs:
            if old in r.text:
                r.text = r.text.replace(old, new)
                changed = True
    return changed


def replace_in_notes(slide, old, new):
    if not slide.has_notes_slide:
        return False
    return replace_in_shape(slide.notes_slide.notes_text_frame, old, new)


# 1) 删除完全重复的第 8 页（index 7）
slide_id = prs.slides._sldIdLst[7]
prs.part.drop_rel(slide_id.rId)
prs.slides._sldIdLst.remove(slide_id)
# 现在 16 页，页脚 "/ 16" 恰好正确

# 2) 逐个替换过时表述（索引已按删除后的页数重排）
for i, slide in enumerate(prs.slides, 1):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        # 名字统一为干子欣（仓库与群内已确认）
        replace_in_shape(shape, "程子欣", "干子欣")
        # 第 12 页（原 12）脚注
        replace_in_shape(
            shape,
            "正式 T1–T10 仍待回填。",
            "正式 T1–T10 已于 12-25 回填完毕（4 合格 / 6 未达判据）。",
        )
        # 第 15 页（原 15）两处过时
        replace_in_shape(
            shape,
            "但 docs/testing.md 正式实测仍仅 1/10（T8），其余待回填。",
            "docs/testing.md 已完成 10/10 实测回填：4 题合格，6 题未达判据。",
        )
        replace_in_shape(
            shape,
            "录屏与正式 10 题回填待完成。",
            "兜底录屏已完成（存本机，不入库）；V2 环境复现与三版对比截图仍缺。",
        )
    if slide.has_notes_slide:
        replace_in_notes(slide, "程子欣", "干子欣")
        replace_in_notes(
            slide,
            "注意：V2/V3 的具体回答原文与对比截图以测试记录回填后为准。",
            "注意：V2 环境未实跑，具体对比截图仍缺，不把 V3 结果冒充 V2。",
        )
        replace_in_notes(
            slide,
            "截至 2026-12-25，docs/testing.md 已列完 10 题并定好判据，但正式实测仅 T8 的 1/10；其余多处仍是预期回答或待实测，不能宣称通过率。程凯睿另留有重建最终索引后的原始回答记录 dify/测试原始回答-2026-12-25.md，供测试负责人核对回填；正式记录与评分仍由程子欣确认。",
            "截至 2026-12-25，docs/testing.md 已完成 10/10 实测回填：4 题合格（T1/T2/T4/T8）、6 题未达判据（T3/T5/T6/T7/T10 与部分合格的 T9）。主要短板是 economy 关键词 top_k=3 漏召回，而不是编造。原始回答见 dify/测试原始回答-2026-12-25.md。",
        )
        replace_in_notes(
            slide,
            "T9 的预设根因是提示词判据只看关键词、不看用户意图，改进后 V3 实机走 A、不再误拦；V2 的误拦复现仍需正式回填。",
            "T9 的 V2 误拦是设计案例，V2 环境未实跑复现；V3 实机走 A、不再误拦，但手册也未写领取地点，故按约束回退。",
        )
        replace_in_notes(
            slide,
            "两题正式原文与评分以 docs/testing.md 回填为准，原始输出见 dify/测试原始回答-2026-12-25.md。",
            "正式失败案例已改为 T3/T5/T7（检索漏召回）与 T10（回退未点明未知项），详见 docs/testing.md 第三节。",
        )
        replace_in_notes(
            slide,
            "正式 T1–T10 仍只有 T8 实测，其余以测试负责人回填为准。",
            "正式 T1–T10 已于 12-25 全部回填，详见 docs/testing.md。",
        )
        replace_in_notes(
            slide,
            "但 docs/testing.md 的正式实测仍只有 T8 一题，其余待回填，不能把内容齐全说成 10 题通过。",
            "docs/testing.md 已于 12-25 完成 10/10 实测回填：4 题合格、6 题未达判据，没有把内容齐全说成 10 题通过。",
        )
        replace_in_notes(
            slide,
            "兜底录屏和正式实测回填仍待完成。",
            "兜底录屏已完成（存本机不入库）；V2 环境复现与三版逐字对比截图仍缺。",
        )

def replace_notes_containing(slide, needle, new_text):
    """若备注某段含 needle，则整段替换为 new_text，保留首 run 格式。"""
    if not slide.has_notes_slide:
        return False
    for p in slide.notes_slide.notes_text_frame.paragraphs:
        full = "".join(r.text for r in p.runs)
        if needle in full:
            if p.runs:
                p.runs[0].text = new_text
                for r in p.runs[1:]:
                    r.text = ""
            else:
                p.text = new_text
            return True
    return False


# 3) 第 8 页（原 9）备注整段替换（跨 run，按子串命中整段改写）
replace_notes_containing(
    prs.slides[7],
    "但正式实测仅 T8 的 1/10",
    "【干子欣 · 3:30–4:00】介绍测试设计：不只考知识问答对不对，还专门放了边界题、诱导题、超范围题和两个缺陷题。截至 2026-12-25，docs/testing.md 已完成 10/10 实测回填：4 题合格（T1/T2/T4/T8）、6 题未达判据（T3/T5/T6/T7/T10 与部分合格的 T9）。主要短板是 economy 关键词 top_k=3 漏召回，所有题均未编造。原始回答见 dify/测试原始回答-2026-12-25.md。",
)

# 4) 第 9 页（原 10）有一条正文写「正式复现待回填」
for shape in prs.slides[8].shapes:
    if shape.has_text_frame:
        replace_in_shape(shape, "正式复现待回填", "V2 环境未实跑复现")

# 5) 第 9 页（原 10）备注整段替换
replace_notes_containing(
    prs.slides[8],
    "T9 的预设根因",
    "【干子欣 · 约 30 秒】正式失败案例已改为 T3/T5/T7（检索漏召回，知识库有条目但 top_k=3 未命中）与 T10（回退未点明未知项），详见 docs/testing.md 第三节。T9 的 V2 误拦是设计案例，V2 环境未实跑复现；V3 实机走 A、不再误拦，但手册也未写领取地点，故按约束回退。归因只认三类：提示词约束不够 / 知识库缺内容 / 工作流分支缺失。",
)


prs.save(DST)
print("已保存:", DST, "| 页数:", len(prs.slides))
