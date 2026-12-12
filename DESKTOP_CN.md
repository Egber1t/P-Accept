# P-Accept · Codex Desktop

此入口使用 v2.7 单阶段评审，核心代码在 `src/p_accept_desktop/`，与仓库中的 v3.0 命令行流程分开。两者共用论文目录和配置。桌面版不运行 v3.0 的 Oral / Award 第二阶段。

## 快速开始

1. 用 Codex 桌面端打开包含 `desktop.py` 的仓库根目录，保留隐藏的 `.agents` 文件夹。
2. 准备 Python 3.10 或更高版本。可以让 Codex 在虚拟环境中执行 `python -m pip install -r requirements-desktop.txt`。无需安装 Codex CLI 或提供模型 API 密钥。
3. 在新对话里明确指定桌面技能。如果未自动发现，请让 Codex 读取 `.agents/skills/p-accept-desktop/SKILL.md` 后按其步骤操作。

> $p-accept-desktop 评估“论文.pdf”投 ICLR 2026 的录用机会。先尝试下载同领域录用论文，下载不足就给我清单。创建独立评审对话前请告诉我数量。

已有本地 PDF 时可以说：

> $p-accept-desktop 使用 refs 文件夹中的参考论文评估“论文.pdf”投 ICLR 2026，只用本地参考资料。

## 评审和恢复

自动模式可能联网查询会议、主题关键词和公开论文。手动模式指定本地参考目录。资料不足时查看运行目录中的 SUGGESTED_PAPERS_TO_DOWNLOAD.md，按提示补充 PDF，再告诉主对话“继续上次评估”。如果没有匹配目录，清单可能没有候选链接。请核实参考文献的年份、研究方向和录用记录。

默认分四批生成 35 个评审任务，分别为 11 份图文分析、3 次综合排名、15 次分项排名和 6 次双向比较。每个任务单独开启对话。若客户端无法自动创建新对话，在同一项目新对话中粘贴对应 handoff.txt 的内容。独立对话仍可能共享项目文件，无法保证权限隔离。盲审材料会交给桌面模型处理。

运行目录的 status.json 记录进度。needs_references 表示资料不足，needs_reviews 表示有待评审或需修正的回包，complete 表示已生成 report.pdf、report.md 和 report.json。评审开始后请勿替换论文或移动项目。不要把运行目录、稿件或回包提交到公开仓库。

原版权重尚未针对桌面模型重新校准，分数仅供参考。

## English quick start

Open the repository root in Codex Desktop. Use Python 3.10+ and install dependencies with
`python -m pip install -r requirements-desktop.txt`. No model API key or Codex CLI is required.
If the skill is not discovered, ask Codex to read `.agents/skills/p-accept-desktop/SKILL.md`.

> $p-accept-desktop Evaluate draft.pdf for ICLR 2026 using the papers in refs. Ask before starting separate review conversations.

The v2.7 workflow uses 35 review tasks by default. If automatic chat creation is unavailable, copy each handoff.txt into its own fresh project chat. Supply missing PDFs from the suggested list, then ask the main chat to resume. The model sees anonymized materials. Separate chats do not enforce filesystem isolation. Keep the run directory private. Desktop probabilities use the original weights without model-specific validation. The v3.0 Oral/Award stage is excluded.

For a local smoke test with synthetic PDFs and simulated answers, install pytest and run
`python -X utf8 -m pytest -q tests/test_desktop.py`. This does not require a live model.
