<div align="center">

<img src="assets/og-default.png" alt="xopen — 把所有 Open，汇于一册" width="760">

# xopen

**把开放生态的优秀项目与替代方案，安静地汇于一册。**  
一个支持 **English / 简体中文 / 日本語** 三语同步的开源生态图谱与开放替代品索引——基于零依赖 Python 静态站生成器构建，内置自动化雷达发现、链接健康巡检与三方数据合并机制。

[![线上站点](https://img.shields.io/badge/Live-xopen.io-16140f?style=flat-square)](https://xopen.io/zh/)
[![CI](https://github.com/kaminari9/xopen/actions/workflows/ci.yml/badge.svg)](https://github.com/kaminari9/xopen/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

[线上中文站](https://xopen.io/zh/) · [English README](README.md) · [开放替代品](https://xopen.io/zh/alternatives.html) · [雷达观察](https://xopen.io/zh/radar.html) · [贡献指南](CONTRIBUTING.md)

</div>

---

## 项目简介

**xopen** 是一个专注于开放方案的集合平台，把分散在各处的 `Open*` 开源项目与成熟开源替代品整理到同一张纸墨风格的索引册里，方便翻阅与发现。

- **Open Family 索引**（`data/open-family.json`）：收录 **45 个可见开源项目**（累计 **166 万+ GitHub Stars**），覆盖 `AI`、`开发工具`、`基础设施`、`安全`、`可观测性`、`公共知识` 六大领域，展示许可证、星标与最近活跃度，并为每个项目生成三语详情页（`p/<id>.html`）。
- **开放替代品矩阵**（`data/alternatives.json`）：从 **22 款常见闭源付费工具**出发，整理 **57 个开源替代项目**，标明许可证、是否可自托管以及真实迁移原因，并生成独立对比页（`alternatives/<id>.html`）。
- **自动化雷达与健康巡检**：定期从 GitHub / Hacker News 发现新的 `Open*` 候选项目，高信号项目自动入库，其余进入公开的 **Radar 雷达页**观察；每 3 天自动巡检存量链接可达性并记录日志。
- **严格三语一致**：所有页面均由同一份 JSON 单源数据生成英文、简体中文（`zh/`）、日文（`ja/`）版本，从机制上杜绝多语言漂移。
- **零第三方依赖**：核心生成器、自动巡检与数据合并脚本全部使用 Python 3 标准库实现，克隆即跑。

---

## 本地运行与构建

需要 **Python 3.10+**，无需安装任何第三方依赖：

```bash
# 1. 克隆仓库
git clone https://github.com/kaminari9/xopen.git
cd xopen

# 2. 校验数据与生成页面是否严格一致
python3 scripts/build_open_family.py --check

# 3. 本地重新生成全部三语页面与订阅源
python3 scripts/build_open_family.py
python3 scripts/build_alternatives.py
python3 scripts/make_about_pages.py
python3 scripts/make_guestbook_pages.py

# 4. 本地启动预览
python3 -m http.server 8000
# 浏览器打开 http://127.0.0.1:8000/zh/
```

---

## 参与贡献

欢迎通过 Issue 或 Pull Request 参与共建：

- 推荐新的 `Open*` 开源项目或优质开源替代方案
- 完善中文 / 日文文案与翻译
- 改进静态站生成器、自动化筛选算法或前端交互

详细 JSON 字段说明与提交流程请见 [CONTRIBUTING.md](CONTRIBUTING.md)。  
项目纠错、合作或维护者联系请发邮件至 [i@xopen.io](mailto:i@xopen.io)。

## 开源协议

本项目代码与数据以 [MIT License](LICENSE) 开源；`assets/brands/` 中的第三方项目标识版权归各自原作者与组织所有。
