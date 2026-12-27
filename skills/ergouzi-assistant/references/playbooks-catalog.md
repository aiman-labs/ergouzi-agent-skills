# Ergouzi Executable Playbooks Catalog

High-frequency user workflows published at `https://doc.ergouzi.life/playbooks.json`.
Fetch the latest structured definition with:

```bash
python scripts/kb_client.py playbook <playbook-id>
```

| Playbook ID                       | Scenario                                              | Typical User Triggers                               |
| --------------------------------- | ----------------------------------------------------- | --------------------------------------------------- |
| `setup-api-key-and-verify`        | Create API Key & verify connectivity                  | 创建 API Key、选分组、首次调用、测试连通性          |
| `configure-codex-cc-switch`       | Configure Codex with CC Switch                        | Codex 配置、CC Switch 接入 Codex                    |
| `configure-claude-code-cc-switch` | Configure Claude Code with CC Switch                  | Claude Code 配置、Anthropic Base URL                |
| `configure-agent-desk-codex`      | Configure AgentDesk for Codex & plugins               | AgentDesk、Codex++、Codex 插件与会话管理            |
| `configure-cursor-my-cursor`      | Connect Cursor via my-cursor                          | Cursor 接入、my-cursor、400 invalid_request         |
| `configure-cherry-studio`         | Configure Cherry Studio desktop client                | Cherry Studio 添加提供商与拉取模型                  |
| `setup-media-skills`              | Install & run Dogzee image/video Skills               | 生图 Skill、生视频 Skill、ergouzi-image-gen         |
| `setup-media-mcp`                 | Install & verify Ergouzi Media MCP plugin             | Media MCP、ergouzi-media-mcp、check_configuration   |
| `troubleshoot-api-errors`         | Diagnose HTTP 400/401/403/404/429/5xx                 | 401、429、503、No available channel、余额不足、限流 |
| `choose-billing-or-subscription`  | Choose balance, API plan, GPT recharge, or Claude sub | 买兑换码、套餐、GPT 直充、Claude 订阅、Cubiola 须知 |
