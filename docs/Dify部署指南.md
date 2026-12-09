# Dify 部署指南（Windows）

> 给程凯睿。**这一步不通，全组都没法往下做**——知识库要往上传、四分支要在里面搭。
> 内容依据 Dify 官方部署文档（2026-11 版）。界面细节会随版本变，以实际为准。

---

## 0. 动手前先确认三件事

1. **内存 ≥8GB。** 官方最低 4GB，但 Windows 上 Docker 自己要吃掉一大块，8GB 才够用。
2. **磁盘 ≥20GB 空闲。** 第一次拉镜像要几个 GB。
3. **一个模型 API Key。** Dify 自己**不含模型**，装好了不接模型等于装了个空壳——问它话它会报错。这条最容易漏。

---

## 1. 两条路，先选一条

| | 本地 Docker | 云版 |
|---|---|---|
| 花钱 | 免费，调用次数无限制 | 有免费额度，用完要买 |
| 网络 | 要能拉 Docker Hub 镜像 | 要能访问 cloud.dify.ai |
| 数据 | 在自己电脑上 | 在云端 |
| 适合 | **测试阶段反复试错** | 本地跑不动时兜底 |

**建议本地部署。** 你们要跑 10 题 × 3 版迭代 + 反复调试，云版额度很容易卡住，而且卡住的时候正忙着改提示词，很烦。

**如果电脑跑不动**（内存 8GB 以下、或者装不上 WSL2）：用云版，或者组里挑一台配置最好的机器装，其他人连它的地址用。

---

## 2. 本地部署步骤

### 2.1 装 WSL2

Docker Desktop 在 Windows 上依赖 WSL2。

```powershell
wsl --status
```

如果提示没装，执行下面这条，然后**重启电脑**：

```powershell
wsl --install
```

### 2.2 装 Docker Desktop

去 Docker 官网下 Windows 版，安装，启动，等右下角鲸鱼图标变绿（不再转圈）。

装完验证：

```powershell
docker --version
docker compose version
```

`docker compose version` 要 **2.35.0 以上**。低了就升级 Docker Desktop。

> 注意是 `docker compose`（中间有空格），不是老的 `docker-compose`。

### 2.3 拉代码

**在 WSL 的文件系统里操作，不要放在 `C:\` 或 `D:\` 下。** 官方明确建议放 Linux 文件系统，放 Windows 盘符下会因为跨文件系统 I/O 慢得离谱，甚至起不来。

打开 WSL 终端（开始菜单搜 Ubuntu，或者 PowerShell 里敲 `wsl`）：

```bash
cd ~
git clone --branch <版本号> --depth 1 https://github.com/langgenius/dify.git
cd dify/docker
```

`<版本号>` 去 https://github.com/langgenius/dify/releases 选**最新稳定版**的 tag，例如 `1.x.x` 这种。别用 main 分支。

### 2.4 配置 .env

```bash
cp .env.example .env
openssl rand -hex 32
```

把上面命令吐出来的那串随机字符，填到 `.env` 里的这一行：

```
DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN=<刚才那串>
```

> 官方文档说这个 token 是 agent 后端和本地沙箱共用的，不填启动会失败。

### 2.5 启动

```bash
docker compose up -d
docker compose ps --all
```

第一次要拉好几个 GB 的镜像，慢是正常的，可能十几分钟。

**怎么判断成功了**：

- 长驻服务（api、web、db、redis、weaviate 等）显示 `Up` 或 `healthy`
- `init_permissions` 显示 `Exited (0)` —— **这是正常的**，它只跑一次就退出，不是报错

### 2.6 建管理员

浏览器打开：

```
http://localhost/install
```

按提示建第一个账号。建完从 `http://localhost` 登录。

### 2.7 接模型（最容易漏的一步）

装完不接模型，问它话会直接报错，很多人卡在这里以为是装坏了。

进 Dify → 右上角头像 → **设置 → 模型供应商** → 选一个 → 填 API Key。

国内能用的几个（按便宜程度）：

| 供应商 | 说明 |
|---|---|
| DeepSeek | 便宜，中文好，学生常用 |
| 通义千问 | 阿里，有免费额度 |
| 智谱 GLM | 有免费额度 |
| Moonshot | 长上下文 |

填完点「测试」，显示可用再保存。

### 2.8 建哪种应用（选错这一步，后面全白搭）

Dify 有五种应用类型，**只有一种能搭四分支**：

| 类型 | 界面长什么样 | 能不能用 |
|---|---|---|
| 聊天助手 | 提示词框 + 知识库 | ❌ 没有分支画布 |
| 文本生成 | 单次问答 | ❌ |
| Agent | 自主调工具 | ❌ 不可控 |
| **Chatflow（对话流）** | **节点画布** | ✅ 用这个 |
| Workflow（工作流） | 节点画布，单次执行 | ⚠️ 能搭，但没有对话记忆 |

**操作**：工作室 → 创建空白应用 → 类型选 **Chatflow**。

**怎么判断建对了**：进去后看到的是一个**画布**，中间是「开始」节点，鼠标移上去能加下一个节点。

**如果看到的是提示词输入框，就是建错了**——那说明建成了「聊天助手」，它只有提示词和知识库两个部件，做不了问题分类和条件分支。

> 聊天助手不是没用，它能做出「查资料回答问题」这一种能力。但我们的系统核心是**判断该不该答**，这必须有分支。

---

## 3. 云版（本地跑不动时的兜底）

1. 打开 https://cloud.dify.ai
2. 注册
3. 直接建应用，跳过上面所有步骤

缺点：免费额度有限，跑测试可能不够；数据在云端。

---

## 4. 常见报错

| 现象 | 原因 | 解决 |
|---|---|---|
| 打不开 `localhost`，或提示端口占用 | 80 端口被 IIS 或其它服务占了 | 在 `.env` 里设 `EXPOSE_NGINX_PORT=8080`，然后访问 `http://localhost:8080` |
| `docker` 命令不存在 | Docker Desktop 没启动，或没装 | 启动 Docker Desktop，等鲸鱼图标变绿 |
| WSL 相关报错 | 没装 WSL2 | `wsl --install` 后重启 |
| `docker pull` 超时 / TLS 失败 | 网络拉不到 Docker Hub | 配镜像加速：Docker Desktop → Settings → Docker Engine，加 `registry-mirrors`。具体可用的镜像地址经常变，搜「Docker 镜像加速 可用地址」找当前的 |
| `git clone` 卡住不动 | GitHub 网络问题 | 换网络、挂代理，或用 GitHub 加速站 |
| `docker compose` 报未知命令 | Docker 版本太老 | 升级 Docker Desktop（要 2.35.0+） |
| 容器反复 restart | 内存不够 | Docker Desktop → Settings → Resources，给 WSL 分配 ≥4GB |
| 页面 502 Bad Gateway | 服务还没起来 | 等 1–2 分钟，`docker compose ps --all` 看状态 |
| 问它话报模型相关错误 | 没接模型 | 回到 2.7 |
| `init_permissions` 显示 Exited (0) | **正常现象** | 不用管 |

---

## 5. 装完立刻做这三件事

别急着搭工作流，先把地基验一遍：

- [ ] 建一个空白应用，问一句「你好」，确认能正常回答（证明模型通了）
- [ ] 把 `knowledge/` 里**一个**分册传进知识库，问一个该分册能回答的问题，确认能召回（证明 RAG 通了）
- [ ] 截图存到 `docs/screenshots/`，文件名叫 `dify-启动成功.png`、`dify-知识库召回测试.png`

三件事都过了，在群里发一句：**Dify 已经能用了，地址是 xxx，大家可以去传自己的分册**。

---

## 6. 两个容易踩的坑

**坑一：把代码放在 `/mnt/c/` 或 `/mnt/d/` 下。**
跨文件系统读写极慢，Dify 起不来或者卡死。一定放在 WSL 的家目录（`~/dify`）。

**坑二：忘了模型是按次计费的。**
测试时反复问同一句话会烧额度。测之前想清楚要问什么，别拿它闲聊。

---

## 附：官方文档

- 部署总览：https://docs.dify.ai/en/self-host/deploy/quick-start/docker-compose
- 版本列表：https://github.com/langgenius/dify/releases
- 环境变量说明：https://docs.dify.ai/en/self-host/deploy/configuration/environments

文档更新了就以官方为准，这份指南只是把踩坑点提前标出来。
