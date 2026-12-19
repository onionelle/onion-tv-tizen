# Samsung QN85A (Tizen 6.0) Root 相关资料整理

**整理日期**: 2026-12-16
**目标机型**: Samsung QN85A（2021 年款 Neo QLED）
**系统**: Tizen 6.0
**平台**: NikeM2（21_NIKEM2_QTV）

> **适用范围说明：**本文整理的是 QN85A / NikeM2 机型的公开研究资料。当前洋葱影院目标电视为 `QA65QX2AAJXXZ`；该机型与本文目标并不相同，本文的案例和命令不能据此推定在目标电视上适用。本文仅作公开资料索引，实际操作前应先核对设备型号、固件和上游项目的兼容性及风险说明。

---

## 1. 已确认的成功案例

### 1.1 QN85A 直接成功报告
- **Issue**: https://github.com/chris-ritsen/samsung-tv-root/issues/31
- **机型**: QA85QN85AAUXZN (QN85A)
- **固件**: T-NKM2UABC-2301.1
- **Tizen**: 6.0.0
- **结果**: 使用 `samsung-tv-root` v0.0.12 的 **archive-root** 路线成功获取 `uid=0`
- **备注**: 发帖人遇到网络 SNAT 导致回调失败，后通过修改诊断脚本独立验证成功。原始 payload 无需修改。

### 1.2 同代/同平台相关成功报告
| 机型 | 固件示例 | Issue / 资料 | 路线 |
|------|----------|--------------|------|
| QN95A (2021) | T-NKM2DEUC-2310.0 | https://github.com/chris-ritsen/samsung-tv-root/issues/29 | archive-root + 后续尝试 untethered |
| QN90A (2021) | T-NKM2AKUC-2301.1 等 | 项目 COMPATIBILITY.md 及 Couchroot 记录 | archive-root |
| Q80A (2021) | — | Reddit 帖 + GitHub 写 up（Remote PC SMB 注入） | 另一种注入方式 |

---

## 2. 主要相关仓库

### 2.1 最相关（推荐优先查看）
| 仓库 | 地址 | 说明 | 对 QN85A 适用性 |
|------|------|------|------------------|
| **chris-ritsen/samsung-tv-root** | https://github.com/chris-ritsen/samsung-tv-root | 主流工具链，包含 archive-root | **高**（已有直接成功报告） |
| DavidNgugi/samsung-tv-unlock | https://github.com/DavidNgugi/samsung-tv-unlock | 无 root 换界面 / Home 键接管 | 中（Tizen 6.0 通用支持） |
| splitcipher/couchroot | https://github.com/splitcipher/couchroot | 自定义启动器 + 部分 root 工具 | 中（主要测试 QN90A） |

### 2.2 其他参考
| 仓库 | 地址 | 说明 |
|------|------|------|
| cfloinc/samsung-q70t-tizen-root | https://github.com/cfloinc/samsung-q70t-tizen-root | 2020 年 Q70T 完整持久化 root（USB + 内核利用），平台不同 |
| gtalusan/samsung-q90t-tizen-root | https://github.com/gtalusan/samsung-q90t-tizen-root | 同上系列研究笔记 |
| levkropp/samsung-tv-root-untethered | https://github.com/levkropp/samsung-tv-root-untethered | 基于上游的 untethered 尝试（主要新机型） |

---

## 3. 关键文档链接（archive-root 路线）

项目要求从官方文档开始，以下为核心入口：

- **项目主页**: https://github.com/chris-ritsen/samsung-tv-root
- **快速开始 (QUICKSTART.md)**: https://github.com/chris-ritsen/samsung-tv-root/blob/master/QUICKSTART.md
- **兼容性列表 (COMPATIBILITY.md)**: https://github.com/chris-ritsen/samsung-tv-root/blob/master/docs/user/COMPATIBILITY.md
- **Releases（下载工具）**: https://github.com/chris-ritsen/samsung-tv-root/releases
- **文档总览**: https://github.com/chris-ritsen/samsung-tv-root/blob/master/docs/README.md

**archive-root 基本命令形式**（来自项目 README / QUICKSTART）：
```bash
./samsung-tv-root archive-root probe <电视IP>
./samsung-tv-root archive-root root <电视IP> --command 'id'
```
（需要 v0.0.9+，并正确配置 sdb 路径）

---

## 4. 前置条件（项目公开要求）

1. 电视开启 **Developer Mode**（开发者模式）
2. 电脑与电视在同一局域网
3. 电脑安装 `sdb`（Tizen Studio 自带，或独立获取）
4. 下载项目对应平台的 release 包（Linux/macOS/Windows）
5. 建议先记录当前固件版本（设置 → 支持 → 关于本机）

---

## 5. 风险与注意事项

- 这些均为**研究性质**项目，非官方工具。
- 成功案例针对**特定固件版本**，系统更新后可能失效。
- 操作可能导致系统异常、变砖、保修失效。
- archive-root 目前多为**临时 root**（需要主机重新获取），持久化方案更复杂且风险更高。
- 强烈建议在操作前完整阅读项目自带的风险说明和快速开始文档。

---

## 6. 建议给 AI 的处理方向

1. 优先阅读 `chris-ritsen/samsung-tv-root` 的 **QUICKSTART.md** 和 **COMPATIBILITY.md**。
2. 对照 Issue #31 和 Issue #29 的成功报告，确认固件接近程度。
3. 如只需界面清理，可同时评估 `samsung-tv-unlock`（无 root 方案）。
4. 不要直接套用 2020 年 NIKEM 平台的 USB 内核利用方案到 QN85A。

---

**资料来源**: 以上均为公开 GitHub 仓库、Issue 及项目文档内容整理，无额外推断。
