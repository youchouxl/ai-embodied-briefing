# AI 与具身智能前沿简报站

自动汇总并归档全球 AI 与具身智能领域（通用大模型、开源权重、VLA、JEPA、世界模型、人形机器人与重点 arXiv 论文）每日与每周前沿动态。

- **在线阅读（GitHub Pages）**：https://youchouxl.github.io/ai-embodied-briefing/
- **核心文件**：
  - `index.html`：自包含交互式简报站（点击任意卡片展开侧滑详读抽屉）
  - `briefing_archive.json`：结构化全量归档数据（含 `detail` 通俗解读与核验 `media`）
  - `build_briefing.py`：由归档 JSON 构建 `index.html` 的单文件脚本
  - `verify_media.py`：自动化媒体与防 YouTube Error 153 校验脚本
