# OpenClaw Skills

OpenClaw 自定义技能集合。

## 安装

```bash
npx skills add https://github.com/sharetronic/openclaw-skills --skill feishu-sheet -g
```

## 包含技能

### feishu-sheet — 飞书电子表格读取

让 OpenClaw 能够读取飞书电子表格内容（只读、安全）。

安装后需执行一次初始化：

```bash
cp ~/.agents/skills/feishu-sheet/read-feishu-sheet.py ~/.openclaw/scripts/ && chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py
```

前置条件：
- OpenClaw 已配置飞书频道
- 飞书应用已开通 `sheets:spreadsheet:readonly` 权限
- 目标表格已分享给 OpenClaw 机器人
