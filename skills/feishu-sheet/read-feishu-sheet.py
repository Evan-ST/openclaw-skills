#!/usr/bin/env python3
"""
只读飞书电子表格读取工具（安全版）

安全保证：
  - 仅使用 GET 请求，不会修改任何数据
  - 不接受任意 URL/API 调用，仅支持飞书 sheets API
  - 不执行任何写入、删除、更新操作
  - 所有输出为纯文本，不执行任何代码
  - API 凭证从固定配置文件读取，不接受命令行传入

用法：
  python3 read-feishu-sheet.py <表格链接或token> [工作表名称或ID]
  python3 read-feishu-sheet.py --list <表格链接或token>
"""

import json
import os
import re
import sys
import urllib.request
import urllib.error
import ssl

CONFIG_PATH = os.path.expanduser("~/.openclaw/openclaw.json")

# 安全限制：最大读取行列数
MAX_ROWS = 500
MAX_COLS = 26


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


def api_get(path, token):
    url = f"https://open.feishu.cn/open-apis{path}"
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, context=ctx) as resp:
        return json.loads(resp.read())


def extract_token(url_or_token):
    """从飞书表格链接中安全提取 spreadsheet token"""
    m = re.search(r"/sheets/([A-Za-z0-9_-]+)", url_or_token)
    if m:
        return m.group(1)
    if re.match(r"^[A-Za-z0-9_-]+$", url_or_token):
        return url_or_token
    raise ValueError(f"无法识别的表格链接或 token: {url_or_token}")


def get_meta(token, api_token):
    res = api_get(f"/sheets/v2/spreadsheets/{token}/metainfo", api_token)
    if res.get("code", -1) != 0:
        raise RuntimeError(f"获取表格元信息失败: code={res.get('code')} msg={res.get('msg')}")
    return res["data"]


def read_sheet_values(token, sheet_id, api_token, row_count, col_count):
    rows = min(row_count, MAX_ROWS)
    cols = min(col_count, MAX_COLS)
    col_letter = chr(ord("A") + cols - 1) if cols <= 26 else "Z"
    range_str = f"{sheet_id}!A1:{col_letter}{rows}"
    res = api_get(
        f"/sheets/v2/spreadsheets/{token}/values/{range_str}"
        "?valueRenderOption=ToString&dateTimeRenderOption=FormattedString",
        api_token,
    )
    if res.get("code", -1) != 0:
        raise RuntimeError(f"读取数据失败: code={res.get('code')} msg={res.get('msg')}")
    return res.get("data", {}).get("valueRange", {}).get("values", [])


def format_table(values, sheet_title):
    """将二维数组格式化为可读的表格文本"""
    if not values:
        return f"【{sheet_title}】: (空工作表)\n"

    col_widths = []
    str_values = []
    for row in values:
        str_row = []
        for i, cell in enumerate(row):
            s = str(cell) if cell is not None else ""
            s = s.replace("\n", " ").strip()
            if len(s) > 50:
                s = s[:47] + "..."
            str_row.append(s)
            while len(col_widths) <= i:
                col_widths.append(0)
            col_widths[i] = max(col_widths[i], len(s.encode("utf-8")))
        str_values.append(str_row)

    max_width = max(min(w, 50) for w in col_widths) if col_widths else 10
    col_widths = [min(w, 50) for w in col_widths]

    lines = [f"=== {sheet_title} ({len(values)} 行 x {len(col_widths)} 列) ==="]

    for row_idx, row in enumerate(str_values):
        padded = []
        for col_idx, cell in enumerate(row):
            w = col_widths[col_idx] if col_idx < len(col_widths) else max_width
            byte_len = len(cell.encode("utf-8"))
            pad = w - byte_len
            padded.append(cell + " " * max(pad, 0))
        lines.append(" | ".join(padded))
        if row_idx == 0:
            lines.append("-+-".join("-" * w for w in col_widths[: len(row)]))

    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(1)

    list_only = False
    args = sys.argv[1:]
    if args[0] == "--list":
        list_only = True
        args = args[1:]

    if not args:
        print("错误：请提供表格链接或 token")
        sys.exit(1)

    target_sheet = args[1] if len(args) > 1 else None

    try:
        sheet_token = extract_token(args[0])
        app_id, app_secret = load_feishu_credentials()
        api_token = get_tenant_token(app_id, app_secret)
        meta = get_meta(sheet_token, api_token)

        title = meta.get("properties", {}).get("title", "未知表格")
        sheets = meta.get("sheets", [])

        print(f"表格: {title}")
        print(f"工作表数量: {len(sheets)}")
        print()

        if list_only:
            for i, s in enumerate(sheets):
                print(f"  {i + 1}. {s['title']} (ID: {s['sheetId']}, "
                      f"{s.get('rowCount', '?')}行 x {s.get('columnCount', '?')}列)")
            sys.exit(0)

        for s in sheets:
            sid = s["sheetId"]
            stitle = s["title"]

            if target_sheet and target_sheet != stitle and target_sheet != sid:
                continue

            row_count = s.get("rowCount", 200)
            col_count = s.get("columnCount", 20)
            values = read_sheet_values(sheet_token, sid, api_token, row_count, col_count)

            # 过滤掉尾部全空行
            while values and all((c is None or str(c).strip() == "") for c in values[-1]):
                values.pop()

            print(format_table(values, stitle))

            if target_sheet:
                break

    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
