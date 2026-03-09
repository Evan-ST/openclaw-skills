# OpenClaw Skills

OpenClaw 自定义技能集合。

## 安装

```bash
npx clawhub add https://github.com/sharetronic/openclaw-skills --skill feishu-sheet -g
```

## 包含技能

### feishu-sheet — 飞书电子表格读写

让 OpenClaw 能够读取和写入飞书电子表格，支持创建 PRD 模板。

**功能：**

| 功能 | 说明 |
|------|------|
| 读取表格 | 读取飞书电子表格内容（所有或指定工作表） |
| 创建 PRD | 一键生成标准 PRD 模板（7 个工作表） |
| 写入数据 | 向指定工作表写入 JSON 数据 |
| 追加行 | 向工作表末尾追加新行 |
| 新建工作表 | 在已有表格中添加新工作表 |
| 创建空表 | 在飞书云空间创建新电子表格 |

**安装后初始化：**

```bash
mkdir -p ~/.openclaw/scripts
cp ~/.agents/skills/feishu-sheet/*.py ~/.openclaw/scripts/
chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py ~/.openclaw/scripts/write-feishu-sheet.py
```

**前置条件：**

- OpenClaw 已配置飞书频道
- 飞书应用已开通 `sheets:spreadsheet:readonly` 和 `sheets:spreadsheet` 权限
- 创建表格需额外开通 `drive:drive` 权限
- 目标表格已分享给 OpenClaw 机器人

## 许可

MIT
