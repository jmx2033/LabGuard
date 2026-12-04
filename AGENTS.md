# AGENTS.md

给 AI 助手的说明书。人读 [docs/分工指导.md](docs/分工指导.md) 更快，但这份也得看——它写着什么不能碰。

---

## 一分钟了解

**LabGuard** = Dify 上搭的实验室安全问答智能体。四人大一课程作业，三周。

仓库里**没有业务代码**，只有四类东西：文档（Markdown）、知识库源文件（Markdown）、提示词（Markdown）、Dify 导出的配置（YAML）。

所以这里说的「测试」是**交付物完整性检查**，不是单元测试。别去找 pytest。

## 你被叫来时，先做这三件事

1. 跑 `python scripts/check_deliverables.py` —— 它会告诉你还缺什么、缺多少。
2. 读 [docs/任务书.md](docs/任务书.md) 里你要做的那一节，按里面的格式写。
3. 确认要改的文件属于谁（见下面「目录归属」）。**不属于你的，先别动。**

## 当前阶段

**W1：骨架就位，内容待填。**

| 交付物 | 状态 |
|---|---|
| 五个知识库分册 | 骨架 + 格式说明，条目 0/42 |
| 提示词三版 | 模板就位，正文待填 |
| 测试记录 | 表头 + 归因模板，题目 0/10 |
| Dify 应用 | 未搭建（程凯睿负责，W1 内完成） |
| 报告、PPT | 未开始 |

进度以脚本输出为准，别信这张表——它会过期。

## 五条硬约束

改任何文件都不能违反：

1. **知识库只收有出处的内容。** 每条必须能指到学校实验室安全手册、公开 MSDS 或公开急救指南的具体位置。查不到就写「守则未覆盖」，**不许用常识补全**。编造内容是本项目要暴露的缺陷，不是要偷偷修掉。
2. **B 和 C 分支不能合并。** B 是「别这么做」（拒答），C 是「已经出事了，赶紧这么做」（优先给步骤）。把 C 也拒答是这个项目最严重的错误。
3. **应急处置优先于一切。** 判定为 C 之后，不走知识库检索、不走护栏。
4. **不删来源标注。** 知识库条目下面的 `> 来源：...` 是审计依据。可以改内容，不能删来源行。
5. **不改别人的切片。** 五个分册、四个分支分属四个人。要改别人的东西，提 issue 或在 PR 里说，让对方自己改。

## 目录归属

| 路径 | 负责人 | 别人 |
|---|---|---|
| `knowledge/01-通用守则.md`、`04-消防应急.md` | 马权 | 提 issue，不直接改 |
| `knowledge/02-试剂常识.md` | 张钊源 | 同上 |
| `knowledge/03-废液管理.md`、`05-应急处置.md` | 程子欣 | 同上 |
| `docs/prompts/` | 张钊源 | 同上 |
| `docs/testing.md` | 程子欣 | 同上 |
| `docs/project.md`、`docs/team.md`、`README.md`、`docs/report.md` | 马权 | 同上 |
| `dify/`、`docs/screenshots/` | 程凯睿 | 同上 |
| `scripts/`、`.github/`、`AGENTS.md`、`docs/任务书.md` | 共同维护 | 改之前开 issue |

## 写作规范

- **中文**，句子短。不用「赋能」「闭环」「抓手」这类词。
- **表格优先于长段落**——四个人要能一眼扫到自己那行。
- **每个结论后面写依据**：出处、测试编号、或「未验证」。
- **不确定就写「不确定」。** 不要为了文档好看编数据、编书名、编章节号。
- 文件用 UTF-8 无 BOM，Markdown 用 ATX 标题（`##`），不用下划线式。

## 分支与提交

`develop` 是集成分支，**不直接 push**。

```bash
git checkout develop && git pull
git checkout -b feature/<拼音>-<做什么>    # 例：feature/chengzixin-testing
# ...改东西...
python scripts/check_deliverables.py      # 绿了再往下
git add <只加你改的文件>
git commit -m "knowledge: 补试剂常识分册 8 条来源"
git push -u origin feature/<...>
```

然后在 GitHub 上开 PR 到 `develop`，CI 绿了自己合并，**合并后删分支**。

提交信息格式：`<类型>: <做了什么>`，类型用 `docs` / `knowledge` / `prompt` / `ci` / `fix`。

**不要 `git add -A`**——会把你没打算提交的东西一起带上。

## 自检

```bash
python scripts/check_deliverables.py           # 开发期：结构必过，内容进度只提醒
python scripts/check_deliverables.py --strict  # 验收前：内容也必须齐
```

本地绿了再开 PR。CI 跑的是同一个脚本，本地绿 CI 一定绿。

## 禁止事项

- 不提交 `.env`、Dify 的 API Key、平台账号密码。
- 不提交 >2MB 的截图原图，`docs/screenshots/` 只放关键对比图。
- 导出 DSL 后先 `grep -i "api_key\|sk-" dify/*.yml` 查一遍，有就删掉再提交。
- 不在 `knowledge/` 里写「据说」「一般」「应该是」——没出处的话不写。
- 不为了让 CI 变绿去删测试题、改比例数字。CI 是提醒，不是障碍。
- 不重构别人的文档结构。这个仓库的价值在「四个人各写各的、格式统一」，不在「结构优雅」。
