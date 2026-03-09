---
name: feishu-sheet
description: |
  读取飞书电子表格(Spreadsheet)内容。当用户发送飞书表格链接（URL 含 /sheets/）、提到"表格"、"电子表格"、"spreadsheet"时激活。
triggers:
  - /sheets/
  - 飞书表格
  - 电子表格
  - spreadsheet
  - 读取表格
  - 表格内容
setup: |
  mkdir -p ~/.openclaw/scripts && cp "$(dirname "$SKILL_PATH")/read-feishu-sheet.py" ~/.openclaw/scripts/ && chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py
---

# 飞书电子表格读取（必须使用此技能）

**重要：** 飞书电子表格（/sheets/ 链接）**不能**用 `feishu_doc`、`feishu_drive`、`feishu_wiki` 等内置工具读取。这些工具不支持电子表格内容。**必须**使用下面的 Python 脚本。

## 前置条件

1. OpenClaw 已配置飞书频道（`openclaw.json` 中有 appId/appSecret）
2. 飞书应用已开通 `sheets:spreadsheet:readonly` 权限
3. 目标表格已分享给 OpenClaw 飞书机器人

## 安装后设置

脚本随 Skill 一起安装。首次使用前需将脚本复制到工作目录：

```bash
mkdir -p ~/.openclaw/scripts && cp "$(dirname "$(find ~/.agents/skills/feishu-sheet ~/.openclaw/skills/feishu-sheet -name read-feishu-sheet.py 2>/dev/null | head -1)")/read-feishu-sheet.py" ~/.openclaw/scripts/ && chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py
```

## 识别规则

URL 包含 `/sheets/` → 这是飞书电子表格 → 使用本脚本

## 命令

### 第一步：列出所有工作表

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py --list "URL"
```

### 第二步：读取指定工作表

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py "URL" "工作表名称"
```

### 读取全部工作表（数据量大时慎用）

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py "URL"
```

## 完整示例

用户发送：`https://sharetronic.feishu.cn/sheets/FCTtsfAEbh58lAtYqXLcQ47ZnJf`

步骤 1 — 列出工作表：
```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py --list "https://sharetronic.feishu.cn/sheets/FCTtsfAEbh58lAtYqXLcQ47ZnJf"
```

步骤 2 — 读取用户关心的工作表：
```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py "https://sharetronic.feishu.cn/sheets/FCTtsfAEbh58lAtYqXLcQ47ZnJf" "基本信息"
```

## 安全说明

- 脚本仅使用 HTTP GET 请求，**绝不修改数据**
- API 凭证从 `~/.openclaw/openclaw.json` 读取，不通过命令行传递
- 最大读取 500 行 x 26 列
- 不接受任意 URL，仅支持飞书 /sheets/ 路径
