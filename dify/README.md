# dify/

这里放 Dify 相关的配置和说明。

| 文件 | 说明 |
|---|---|
| `工作流设计.md` | 四分支怎么搭，节点清单和每个节点的配置要点 |
| `labguard.dsl.yml` | 导出的应用配置（在界面搭完、验证通过后才有） |

## 导出 DSL

Dify → 打开应用 → 右上角菜单 → 导出 DSL → 存成本目录下的 `labguard.dsl.yml`。

## 提交前必须查一遍

```bash
grep -i "api_key\|sk-" dify/*.yml
```

有输出就说明配置文件里带了密钥，删掉那几行再提交。`scripts/check_deliverables.py` 也会检查这一项，但它只认常见的密钥格式，不能全靠它。
