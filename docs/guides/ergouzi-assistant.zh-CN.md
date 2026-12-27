# Ergouzi Assistant 使用说明

本文仅说明 `ergouzi-agent-skills` 仓库本次新增的公开用户 Skill：`ergouzi-assistant`。

## 功能概览

`ergouzi-assistant` 是面向 Ergouzi（Dogzee）外部用户的入口 Skill，安装后无需配置 API Key 即可使用两项能力：

1. **业务精准答疑**：通过 `scripts/kb_client.py` 两跳检索公开知识库（优先调用 `https://doc.ergouzi.life/api/kb/search`，不可达时自动回退 `/kb-index.json`），严格遵守安全禁言规则，并实时拉取 Cubiola 使用须知。
2. **高频场景代操作**：内置 10 个高频可执行 Playbook（详见 [references/playbooks-catalog.md](../../skills/ergouzi-assistant/references/playbooks-catalog.md)），在征得用户确认后，协助检查本机环境、写入本地配置并完成连通性验证。

## 安装方式

在支持 Agent Skills 的客户端（Claude Code、Codex、Cursor 等）中执行：

```bash
npx skills add aiman-labs/ergouzi-agent-skills --skill ergouzi-assistant
```

运行环境要求：Python 3.10+ 且本机可访问 `https://doc.ergouzi.life`。

## 典型使用示例

- **业务与计费答疑**：
  - “API 套餐和 GPT 官方订阅直充有什么区别？各自怎么买？”
  - “Cubiola 现在的收费和退款规则是什么？”
- **让 AI 帮我本地配置**：
  - “帮我用 CC Switch 把 Codex 接到 Ergouzi。”
  - “帮我安装并配置 Ergouzi Media MCP 生图插件。”
- **让 AI 帮我排查报错**：
  - “我调用接口报 401 / 429 / No available channel，帮我定位原因。”

## 本地调试检索脚本

仓库维护者或开发者可直接用命令行测试两跳检索脚本（支持用 `--origin` 指向本地预览地址）：

```bash
cd skills/ergouzi-assistant

# 查看全部可用 Playbook
python scripts/kb_client.py --origin https://doc.ergouzi.life list-playbooks

# 搜索知识库（docs / atoms / playbooks）
python scripts/kb_client.py --origin https://doc.ergouzi.life search "codex" --limit 5

# 拉取单个 Playbook 完整步骤
python scripts/kb_client.py --origin https://doc.ergouzi.life playbook configure-codex-cc-switch

# 拉取实时 Cubiola 使用须知
python scripts/kb_client.py --origin https://doc.ergouzi.life live-notice
```

## 安全边界

- **绝不索要明文密钥**：本 Skill 不会要求用户在聊天中粘贴完整 API Key、Token 或兑换码，只引导写入本机环境变量或配置文件。
- **变更前确认**：修改本机 `~/.codex`、`~/.claude`、`~/.config/ergouzi` 等配置文件前，会先说明目标路径与改动内容并征得确认。
- **不涉内部运维**：仅访问公开文档站与公开实时接口，遇到需要服务端处理的故障会直接引导联系管理员。
