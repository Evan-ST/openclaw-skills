---
name: feishu-sheet
description: |
  飞书电子表格读写工具。读取飞书表格内容、创建PRD模板表格、向表格写入数据。当用户发送飞书表格链接（URL 含 /sheets/）、提到"表格"、"电子表格"、"spreadsheet"、"写PRD"、"创建PRD"时激活。
triggers:
  - /sheets/
  - 飞书表格
  - 电子表格
  - spreadsheet
  - 读取表格
  - 写入表格
  - 创建PRD
  - 写PRD
  - PRD模板
setup: |
  mkdir -p ~/.openclaw/scripts && cp "$(dirname "$SKILL_PATH")/read-feishu-sheet.py" ~/.openclaw/scripts/ && cp "$(dirname "$SKILL_PATH")/write-feishu-sheet.py" ~/.openclaw/scripts/ && chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py ~/.openclaw/scripts/write-feishu-sheet.py
---

# 飞书电子表格读写

**重要：** 飞书电子表格（/sheets/ 链接）**不能**用 `feishu_doc`、`feishu_drive`、`feishu_wiki` 等内置工具读取或写入。**必须**使用本技能提供的 Python 脚本。

## 前置条件

1. OpenClaw 已配置飞书频道（`openclaw.json` 中有 appId/appSecret）
2. 飞书应用已开通权限：
   - `sheets:spreadsheet:readonly`（读取）
   - `sheets:spreadsheet`（写入）
   - `drive:drive`（创建表格到云空间）
3. 目标表格已分享给 OpenClaw 飞书机器人

## 安装后设置

首次使用前将脚本复制到工作目录：

```bash
mkdir -p ~/.openclaw/scripts
cp "$(dirname "$(find ~/.agents/skills/feishu-sheet ~/.openclaw/skills/feishu-sheet -name read-feishu-sheet.py 2>/dev/null | head -1)")"/*.py ~/.openclaw/scripts/
chmod 755 ~/.openclaw/scripts/read-feishu-sheet.py ~/.openclaw/scripts/write-feishu-sheet.py
```

## 读取表格

### 列出工作表

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py --list "飞书表格链接"
```

### 读取指定工作表

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py "飞书表格链接" "工作表名称"
```

### 读取全部工作表

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py "飞书表格链接"
```

## 写入表格

### 创建 PRD 模板表格

自动生成标准 PRD 表格，含 7 个工作表：基本信息、硬件需求、软件需求、质量与性能、包装清单、需求变更记录、全球认证要求。

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py create-prd --title "【PRD】产品名称"
```

### 创建空表格

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py create --title "表格标题"
```

### 向工作表写入数据

数据格式为 JSON 二维数组：

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py write <表格token> <工作表名> --data '[["A1","B1"],["A2","B2"]]'
```

从 JSON 文件写入：

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py write <表格token> <工作表名> --file data.json
```

### 追加行到末尾

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py append <表格token> <工作表名> --data '[["新行数据"]]'
```

### 添加新工作表

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py add-sheet <表格token> --name "新工作表"
```

### 查看工作表列表

```bash
python3 ~/.openclaw/scripts/write-feishu-sheet.py list <表格链接或token>
```

## 完整示例

### 示例 1：读取 PRD

```bash
python3 ~/.openclaw/scripts/read-feishu-sheet.py --list "https://sharetronic.feishu.cn/sheets/FCTtsfAEbh58lAtYqXLcQ47ZnJf"
python3 ~/.openclaw/scripts/read-feishu-sheet.py "https://sharetronic.feishu.cn/sheets/FCTtsfAEbh58lAtYqXLcQ47ZnJf" "基本信息"
```

### 示例 2：创建新 PRD 并填写硬件需求

```bash
# 创建 PRD 模板
python3 ~/.openclaw/scripts/write-feishu-sheet.py create-prd --title "【PRD】新产品-5MP户外摄像机"

# 向硬件需求表写入具体规格
python3 ~/.openclaw/scripts/write-feishu-sheet.py write <返回的token> "硬件需求" --data '[
  ["模块","参数项","规格要求","是否强制","备注"],
  ["主控","SOC","SSC377DE","是",""],
  ["图像","Sensor","OS05A10","是",""],
  ["图像","镜头","2.8mm F1.6","是",""]
]'
```

## 安全说明

- **读取脚本**：仅使用 GET 请求，不修改任何数据
- **写入脚本**：使用 POST/PUT 请求，会创建和修改表格数据
- API 凭证从 `~/.openclaw/openclaw.json` 读取，不通过命令行传递
- 读取限制：最大 500 行 x 26 列
- 不接受任意 URL，仅支持飞书 /sheets/ 路径
