#!/usr/bin/env python3
"""
飞书电子表格写入工具

功能：
  - 创建新的飞书电子表格
  - 向已有表格写入数据
  - 添加/删除工作表
  - 支持 PRD 模板快速创建

用法：
  # 创建空表格
  python3 write-feishu-sheet.py create --title "【PRD】产品名称"

  # 创建 PRD 模板表格（自动填充标准工作表）
  python3 write-feishu-sheet.py create-prd --title "【PRD】产品名称"

  # 向表格写入数据（JSON 格式）
  python3 write-feishu-sheet.py write <表格链接或token> <工作表名或ID> --data '[["A","B"],["1","2"]]'

  # 从 JSON 文件写入
  python3 write-feishu-sheet.py write <表格链接或token> <工作表名或ID> --file data.json

  # 追加行
  python3 write-feishu-sheet.py append <表格链接或token> <工作表名或ID> --data '[["新行1","值"],["新行2","值"]]'

  # 添加工作表
  python3 write-feishu-sheet.py add-sheet <表格链接或token> --name "新工作表"

  # 查看已有表格的工作表列表
  python3 write-feishu-sheet.py list <表格链接或token>
"""

import json
import os
import re
import sys
import urllib.request
import urllib.error
import ssl

CONFIG_PATH = os.path.expanduser("~/.openclaw/openclaw.json")
FOLDER_TOKEN = ""

PRD_TEMPLATE_SHEETS = [
    {
        "title": "基本信息",
        "headers": ["项目", "内容", "备注"],
        "rows": [
            ["项目名称", "", ""],
            ["产品名称(中文)", "", ""],
            ["产品名称(英文)", "", ""],
            ["典型使用场景", "", ""],
            ["市场定位", "", ""],
            ["ID图", "", ""],
            ["功能部分描述", "", ""],
            ["核心卖点", "", ""],
        ],
    },
    {
        "title": "硬件需求",
        "headers": [
            "模块", "参数项", "规格要求", "是否强制", "备注",
        ],
        "rows": [
            ["主控", "SOC", "", "是", ""],
            ["主控", "DDR", "", "是", ""],
            ["主控", "Flash", "", "是", ""],
            ["图像", "Sensor", "", "是", ""],
            ["图像", "镜头", "", "是", ""],
            ["图像", "FOV", "", "是", ""],
            ["图像", "分辨率", "", "是", ""],
            ["图像", "帧率", "", "是", ""],
            ["WiFi", "芯片", "", "是", ""],
            ["WiFi", "频段", "", "是", ""],
            ["WiFi", "蓝牙配网", "", "是", ""],
            ["音频", "麦克风", "", "是", ""],
            ["音频", "喇叭", "", "是", ""],
            ["音频", "工作模式", "", "是", ""],
            ["存储", "TF卡", "", "是", ""],
            ["存储", "云存储", "", "是", ""],
            ["补光灯", "红外灯", "", "否", ""],
            ["补光灯", "白光灯", "", "否", ""],
            ["供电", "电源规格", "", "是", ""],
            ["供电", "接口类型", "", "是", ""],
        ],
    },
    {
        "title": "软件需求",
        "headers": [
            "需求编号", "模块", "功能", "需求描述", "是否强制", "优先级", "备注",
        ],
        "rows": [
            ["SW-001", "配网", "蓝牙配网", "", "是", "P0", ""],
            ["SW-002", "配网", "AP配网", "", "是", "P0", ""],
            ["SW-003", "视频", "直播", "", "是", "P0", ""],
            ["SW-004", "视频", "回放", "", "是", "P0", ""],
            ["SW-005", "侦测", "人形检测", "", "是", "P0", ""],
            ["SW-006", "侦测", "移动检测", "", "是", "P0", ""],
            ["SW-007", "存储", "SD卡录像", "", "是", "P0", ""],
            ["SW-008", "存储", "云存储", "", "是", "P1", ""],
            ["SW-009", "智能家居", "Alexa", "", "否", "P1", ""],
            ["SW-010", "智能家居", "Google Home", "", "否", "P1", ""],
            ["SW-011", "语音", "双向对讲", "", "是", "P0", ""],
            ["SW-012", "推送", "事件推送", "", "是", "P0", ""],
        ],
    },
    {
        "title": "质量与性能",
        "headers": ["指标项", "要求", "测试方法", "是否强制", "备注"],
        "rows": [
            ["启动时间", "≤25s", "", "是", ""],
            ["直播出流", "≤2s (目标1s)", "", "是", ""],
            ["视频延迟", "≤1s", "", "是", ""],
            ["配网时间", "", "", "是", ""],
            ["工作温度", "-10°C~50°C", "", "是", ""],
            ["工作湿度", "10%~90% RH", "", "是", ""],
            ["防水等级", "", "", "否", ""],
            ["图像清晰度(中心)", "", "TVline", "是", ""],
            ["图像清晰度(四周)", "", "TVline", "是", ""],
            ["夜视距离", "", "", "是", ""],
            ["拾音距离", "5米", "", "是", ""],
        ],
    },
    {
        "title": "包装清单",
        "headers": ["序号", "物品", "数量", "备注"],
        "rows": [
            ["1", "摄像机主机", "1", ""],
            ["2", "电源适配器", "1", ""],
            ["3", "USB线", "1", ""],
            ["4", "QSG快速指南", "1", ""],
            ["5", "安装配件", "1", ""],
        ],
    },
    {
        "title": "需求变更记录",
        "headers": [
            "需求编号", "模块", "变更标题", "变更描述",
            "提出人", "日期", "优先级", "是否实现", "验收结果",
        ],
        "rows": [],
    },
    {
        "title": "全球认证要求",
        "headers": ["NO.", "SKU", "区域", "国家", "认证", "认证类型", "备注"],
        "rows": [
            ["1", "", "北美", "美国", "FCC", "强制", ""],
            ["2", "", "欧洲", "EU", "CE", "强制", ""],
            ["3", "", "亚太", "日本", "TELEC", "强制", ""],
        ],
    },
]


def load_feishu_credentials():
    with open(CONFIG_PATH, "r") as f:
        config = json.load(f)
    acct = config["channels"]["feishu"]["accounts"]["default"]
    return acct["appId"], acct["appSecret"]


def get_tenant_token(app_id, app_secret):
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    data = json.dumps({"app_id": app_id, "app_secret": app_secret}).encode()
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, context=ctx) as resp:
        result = json.loads(resp.read())
    if result.get("code", -1) != 0:
        raise RuntimeError(f"获取 token 失败: {result.get('msg')}")
    return result["tenant_access_token"]


def api_request(method, path, token, body=None):
    url = f"https://open.feishu.cn/open-apis{path}"
    ctx = ssl.create_default_context()
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, context=ctx) as resp:
        return json.loads(resp.read())


def api_get(path, token):
    return api_request("GET", path, token)


def api_post(path, token, body):
    return api_request("POST", path, token, body)


def api_put(path, token, body):
    return api_request("PUT", path, token, body)


def extract_token(url_or_token):
    m = re.search(r"/sheets/([A-Za-z0-9_-]+)", url_or_token)
    if m:
        return m.group(1)
    if re.match(r"^[A-Za-z0-9_-]+$", url_or_token):
        return url_or_token
    raise ValueError(f"无法识别的表格链接或 token: {url_or_token}")


def create_spreadsheet(title, token, folder_token=""):
    body = {"title": title}
    if folder_token:
        body["folder_token"] = folder_token
    res = api_post("/sheets/v3/spreadsheets", token, body)
    if res.get("code", -1) != 0:
        raise RuntimeError(f"创建表格失败: code={res.get('code')} msg={res.get('msg')}")
    ss = res["data"]["spreadsheet"]
    return ss["spreadsheet_token"], ss.get("url", "")


def get_meta(sheet_token, api_token):
    res = api_get(f"/sheets/v2/spreadsheets/{sheet_token}/metainfo", api_token)
    if res.get("code", -1) != 0:
        raise RuntimeError(f"获取元信息失败: code={res.get('code')} msg={res.get('msg')}")
    return res["data"]


def add_sheets(sheet_token, api_token, sheet_titles):
    requests = []
    for title in sheet_titles:
        requests.append({"addSheet": {"properties": {"title": title}}})
    body = {"requests": requests}
    res = api_post(f"/sheets/v2/spreadsheets/{sheet_token}/sheets_batch_update", api_token, body)
    if res.get("code", -1) != 0:
        raise RuntimeError(f"添加工作表失败: code={res.get('code')} msg={res.get('msg')}")
    replies = res.get("data", {}).get("replies", [])
    return [r.get("addSheet", {}).get("properties", {}) for r in replies]


def delete_sheet(sheet_token, api_token, sheet_id):
    body = {"requests": [{"deleteSheet": {"sheetId": sheet_id}}]}
    res = api_post(f"/sheets/v2/spreadsheets/{sheet_token}/sheets_batch_update", api_token, body)
    if res.get("code", -1) != 0:
        raise RuntimeError(f"删除工作表失败: code={res.get('code')} msg={res.get('msg')}")


def write_values(sheet_token, api_token, sheet_id, values, start_row=1):
    if not values:
        return
    cols = max(len(row) for row in values)
    col_letter = chr(ord("A") + min(cols, 26) - 1) if cols <= 26 else "Z"
    end_row = start_row + len(values) - 1
    range_str = f"{sheet_id}!A{start_row}:{col_letter}{end_row}"
    body = {
        "valueRange": {
            "range": range_str,
            "values": values,
        }
    }
    res = api_put(
        f"/sheets/v2/spreadsheets/{sheet_token}/values",
        api_token,
        body,
    )
    if res.get("code", -1) != 0:
        raise RuntimeError(f"写入失败: code={res.get('code')} msg={res.get('msg')}")
    return res.get("data", {})


def append_values(sheet_token, api_token, sheet_id, values):
    if not values:
        return
    cols = max(len(row) for row in values)
    col_letter = chr(ord("A") + min(cols, 26) - 1) if cols <= 26 else "Z"
    range_str = f"{sheet_id}!A1:{col_letter}1"
    body = {
        "valueRange": {
            "range": range_str,
            "values": values,
        }
    }
    res = api_post(
        f"/sheets/v2/spreadsheets/{sheet_token}/values_append",
        api_token,
        body,
    )
    if res.get("code", -1) != 0:
        raise RuntimeError(f"追加失败: code={res.get('code')} msg={res.get('msg')}")
    return res.get("data", {})


def find_sheet_id(meta, name_or_id):
    for s in meta.get("sheets", []):
        if s["title"] == name_or_id or s["sheetId"] == name_or_id:
            return s["sheetId"]
    return None


def cmd_create(args, api_token):
    title = None
    for i, a in enumerate(args):
        if a == "--title" and i + 1 < len(args):
            title = args[i + 1]
    if not title:
        print("错误：请用 --title 指定表格标题", file=sys.stderr)
        sys.exit(1)
    token, url = create_spreadsheet(title, api_token)
    print(f"创建成功!")
    print(f"Token: {token}")
    print(f"URL: https://sharetronic.feishu.cn/sheets/{token}")


def cmd_create_prd(args, api_token):
    title = None
    for i, a in enumerate(args):
        if a == "--title" and i + 1 < len(args):
            title = args[i + 1]
    if not title:
        print("错误：请用 --title 指定 PRD 标题", file=sys.stderr)
        sys.exit(1)

    print(f"正在创建 PRD 表格: {title}")
    ss_token, url = create_spreadsheet(title, api_token)
    print(f"  表格已创建: {ss_token}")

    meta = get_meta(ss_token, api_token)
    default_sheet_id = meta.get("sheets", [{}])[0].get("sheetId")

    template_titles = [t["title"] for t in PRD_TEMPLATE_SHEETS]
    new_sheets = add_sheets(ss_token, api_token, template_titles)
    print(f"  添加了 {len(new_sheets)} 个工作表")

    if default_sheet_id:
        try:
            delete_sheet(ss_token, api_token, default_sheet_id)
        except Exception:
            pass

    meta = get_meta(ss_token, api_token)

    for tmpl in PRD_TEMPLATE_SHEETS:
        sheet_id = find_sheet_id(meta, tmpl["title"])
        if not sheet_id:
            continue
        all_rows = [tmpl["headers"]] + tmpl["rows"]
        if all_rows:
            write_values(ss_token, api_token, sheet_id, all_rows)
            print(f"  [{tmpl['title']}] 写入 {len(all_rows)} 行")

    print()
    print(f"PRD 创建完成!")
    print(f"Token: {ss_token}")
    print(f"URL: https://sharetronic.feishu.cn/sheets/{ss_token}")


def cmd_write(args, api_token):
    if len(args) < 2:
        print("错误：请提供 <表格token> <工作表名>", file=sys.stderr)
        sys.exit(1)
    ss_token = extract_token(args[0])
    sheet_name = args[1]
    data_str = None
    file_path = None
    for i, a in enumerate(args[2:], 2):
        if a == "--data" and i + 1 < len(args):
            data_str = args[i + 1]
        elif a == "--file" and i + 1 < len(args):
            file_path = args[i + 1]
    if file_path:
        with open(file_path, "r") as f:
            values = json.load(f)
    elif data_str:
        values = json.loads(data_str)
    else:
        print("错误：请用 --data 或 --file 提供数据", file=sys.stderr)
        sys.exit(1)

    meta = get_meta(ss_token, api_token)
    sheet_id = find_sheet_id(meta, sheet_name)
    if not sheet_id:
        raise RuntimeError(f"找不到工作表: {sheet_name}")
    result = write_values(ss_token, api_token, sheet_id, values)
    print(f"写入成功: {len(values)} 行")


def cmd_append(args, api_token):
    if len(args) < 2:
        print("错误：请提供 <表格token> <工作表名>", file=sys.stderr)
        sys.exit(1)
    ss_token = extract_token(args[0])
    sheet_name = args[1]
    data_str = None
    file_path = None
    for i, a in enumerate(args[2:], 2):
        if a == "--data" and i + 1 < len(args):
            data_str = args[i + 1]
        elif a == "--file" and i + 1 < len(args):
            file_path = args[i + 1]
    if file_path:
        with open(file_path, "r") as f:
            values = json.load(f)
    elif data_str:
        values = json.loads(data_str)
    else:
        print("错误：请用 --data 或 --file 提供数据", file=sys.stderr)
        sys.exit(1)

    meta = get_meta(ss_token, api_token)
    sheet_id = find_sheet_id(meta, sheet_name)
    if not sheet_id:
        raise RuntimeError(f"找不到工作表: {sheet_name}")
    result = append_values(ss_token, api_token, sheet_id, values)
    print(f"追加成功: {len(values)} 行")


def cmd_add_sheet(args, api_token):
    if len(args) < 1:
        print("错误：请提供 <表格token>", file=sys.stderr)
        sys.exit(1)
    ss_token = extract_token(args[0])
    name = None
    for i, a in enumerate(args[1:], 1):
        if a == "--name" and i + 1 < len(args):
            name = args[i + 1]
    if not name:
        print("错误：请用 --name 指定工作表名称", file=sys.stderr)
        sys.exit(1)
    result = add_sheets(ss_token, api_token, [name])
    print(f"添加成功: {name}")


def cmd_list(args, api_token):
    if len(args) < 1:
        print("错误：请提供 <表格链接或token>", file=sys.stderr)
        sys.exit(1)
    ss_token = extract_token(args[0])
    meta = get_meta(ss_token, api_token)
    title = meta.get("properties", {}).get("title", "未知表格")
    sheets = meta.get("sheets", [])
    print(f"表格: {title}")
    print(f"工作表数量: {len(sheets)}")
    for i, s in enumerate(sheets):
        print(f"  {i + 1}. {s['title']} (ID: {s['sheetId']}, "
              f"{s.get('rowCount', '?')}行 x {s.get('columnCount', '?')}列)")


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    try:
        app_id, app_secret = load_feishu_credentials()
        api_token = get_tenant_token(app_id, app_secret)

        if command == "create":
            cmd_create(args, api_token)
        elif command == "create-prd":
            cmd_create_prd(args, api_token)
        elif command == "write":
            cmd_write(args, api_token)
        elif command == "append":
            cmd_append(args, api_token)
        elif command == "add-sheet":
            cmd_add_sheet(args, api_token)
        elif command == "list":
            cmd_list(args, api_token)
        else:
            print(f"未知命令: {command}", file=sys.stderr)
            print("可用命令: create, create-prd, write, append, add-sheet, list")
            sys.exit(1)

    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
