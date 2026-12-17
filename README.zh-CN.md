# Skills by Frad ![](https://img.shields.io/badge/Agent-Skills-blue)

[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![Twitter Follow](https://img.shields.io/twitter/follow/FradSer?style=social)](https://twitter.com/FradSer)

[English](README.md) | **简体中文**

面向多种 agent 运行环境的技能集合，包含专项工作流与领域知识。

以下发布目录包含 19 个技能；仓库内部的
[skill-creator](.agents/skills/skill-creator/SKILL.md) 用于编写和验证技能。

## Codex 中的触发方式

`design-engineering`、`lark`、`marketing` 和 `swiftui` 允许根据任务自动匹配，其他技能需要明确点名，例如
`$assess-impact`。在 Codex CLI 和 IDE 中使用 `$` 或 `/skills` 选择技能，在桌面应用中使用 `@`。

每个技能通过 `agents/openai.yaml` 声明触发策略；安装或建立软链接时应保留这个目录。
原有的 `disable-model-invocation` frontmatter 是其他运行时的独立元数据。
若新会话未反映更新后的触发策略，请重启 Codex。

## 可用技能

7 个按需调用的技能改编自 Lauren Tan 的 [pstack](https://github.com/cursor/plugins/tree/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack)（MIT）。
内部 skill-creator 包含[配对评估](.agents/skills/skill-creator/references/evaluation.md)，
SwiftUI 包含适用于 E2E 截图的[视觉一致性检查](skills/swiftui/references/visual-parity.md)。
请在本仓库根目录执行下列安装命令。

### [add-guardrails](skills/add-guardrails/)

把智能体反复犯的错误变成可执行的约束，用历史失败用例回归验证。

**安装命令：**
```bash
pnpm dlx skills add . --skill add-guardrails
```

### [assess-impact](skills/assess-impact/)

在改动前追踪受影响的调用方、接口和下游行为，据此选择验证项。

**安装命令：**
```bash
pnpm dlx skills add . --skill assess-impact
```

### [audit-benchmark](skills/audit-benchmark/)

检查基准测试能否支撑性能结论，找出测量缺口。

**安装命令：**
```bash
pnpm dlx skills add . --skill audit-benchmark
```

### [create-prd](skills/create-prd/)

创建或修订 PRD，保留已有需求和指定格式。支持本地 Markdown，以及经授权通过 `lark-cli` 操作飞书/Lark 文档。

**安装命令：**
```bash
pnpm dlx skills add . --skill create-prd
```

### [design-engineering](skills/design-engineering/)

以统一的视觉品味、有目的性的动效、无障碍与可用性来设计、实现、打磨和审查产品界面；保留上游的界面质量与设计工程工作流作为参考资料。

**安装命令：**
```bash
pnpm dlx skills add . --skill design-engineering
```

### [lark](skills/lark/)

通过 `lark-cli` 路由飞书/Lark 请求，并使用 `lark-cli skills read <sub-skill>` 按需加载内置业务域指引。

**安装命令：**
```bash
pnpm dlx skills add . --skill lark
```

### [loop](skills/loop/)

使用宿主支持的调度机制，按固定或动态间隔重复执行提示词或技能，并提供停止条件和取消方式。

**安装命令：**
```bash
pnpm dlx skills add . --skill loop
```

### [marketing](skills/marketing/)

把营销请求路由到 50 个内置工作流，覆盖定位、文案、SEO 与 AI 搜索、转化优化、广告、生命周期邮件、定价、发布、分析与增长，同时只暴露一个技能。

**安装命令：**
```bash
pnpm dlx skills add . --skill marketing
```

### [missav](skills/missav/)

使用 agent-browser 浏览 missav.ws 列表，提取列表和详情数据，结合用户偏好进行推荐排序；按用户要求决定是否保存偏好。

**安装命令：**
```bash
pnpm dlx skills add . --skill missav
```

### [patent-architect](skills/patent-architect/)

检索现有技术并起草中文专利技术材料，保留可追溯来源并说明证据边界。

**安装命令：**
```bash
pnpm dlx skills add . --skill patent-architect
```

### [resume-task](skills/resume-task/)

接手中断任务时核实进度、执行权和未完成事项，再继续工作。

**安装命令：**
```bash
pnpm dlx skills add . --skill resume-task
```

### [statechart](skills/statechart/)

检查 TLA+ 模型或 Lean 证明，用 Mermaid 展示结果。

**安装命令：**
```bash
pnpm dlx skills add . --skill statechart
```

### [storm](skills/storm/)

通过可续跑的研究、提纲、写作和润色阶段生成有来源支撑的长文，支持可用检索工具或用户提供的材料。

**安装命令：**
```bash
pnpm dlx skills add . --skill storm
```

### [swiftui](skills/swiftui/)

根据项目部署目标构建、重构和审查 SwiftUI，涵盖状态、并发、导航、无障碍、性能，以及可用平台上的 Liquid Glass。

**安装命令：**
```bash
pnpm dlx skills add . --skill swiftui
```

### [sync-formal-model](skills/sync-formal-model/)

核对形式化模型和证明流程是否仍与实现一致。

**安装命令：**
```bash
pnpm dlx skills add . --skill sync-formal-model
```

### [sync-plan](skills/sync-plan/)

在支线与主对话之间核对已确认的方案、分歧和验收条件。单独调用 `$sync-plan` 只对比和起草。可指定「从主对话拉取最新方案」或「把已确认的改动发给主对话」。接手执行时使用 `$resume-task`。

**安装命令：**
```bash
pnpm dlx skills add . --skill sync-plan
```

### [trace-decision](skills/trace-decision/)

只读查阅项目历史，还原设计决策并核对当时的约束今天是否依然成立。

**安装命令：**
```bash
pnpm dlx skills add . --skill trace-decision
```

### [tropes](skills/tropes/)

审查公式化写作表达，保留作者事实、语气和格式；可读取分层写作偏好，不修改偏好文件。

**安装命令：**
```bash
pnpm dlx skills add . --skill tropes
```

### [update-readme](skills/update-readme/)

依据仓库事实更新指定的 README，保留已有结构和指定格式；存在相关译本时保持内容一致。

**安装命令：**
```bash
pnpm dlx skills add . --skill update-readme
```

## 添加新技能

1. 在 `skills/<skill-name>/` 下新建目录。
2. 添加 `SKILL.md`，包含 YAML frontmatter（`name`、`description`）及技能正文。
3. 可选：添加 `evals/evals.json` 作为评估用例。
4. 运行 `update-readme` skill 同步两个 README 文件。

## 验证

运行仓库测试：`uv run --with pyyaml --with "pillow>=10" python -m unittest discover -s tests -v`。
默认测试使用临时仓库和模拟服务，不发布 issue 或 PR、不向托管远端推送，也不验证真实账号或设备。
安装检查需按对应测试的说明显式开启。

用户授权独立模型测试后，可使用 [Codex 任务评估器](tools/skill_eval/README.md)。
它通过全新 CLI 会话调用全部 19 个源 skill，执行本地用例，保留原始调用与产物证据；
外部服务使用 fixture。这些用例验证显式任务行为，不代表隐式触发准确率或真实账号集成已通过。

使用简洁的触发描述，仅在任务需要时加载参考资料。修订技能时保留已有触发策略。
编写指引见[官方 skill 文档](https://learn.chatgpt.com/docs/build-skills)。

## License

[MIT](LICENSE)
