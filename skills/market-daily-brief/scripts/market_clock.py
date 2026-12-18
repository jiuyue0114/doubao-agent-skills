#!/usr/bin/env python3
"""判断 A 股/美股此刻处于什么交易时段，避免把盘中快照说成收盘。

用法：python3 market_clock.py [--tz Asia/Shanghai]

说明：只看星期与钟点，**不含法定节假日**。节假日（如国庆、圣诞）必须用行情数据的
「交易状态」字段确认，本脚本只负责挡住最常见的错误：周末/深夜把上一交易日说成"今天"。
"""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

SESSIONS = {
    "A股": {
        "tz": "Asia/Shanghai",
        "ranges": [((9, 30), (11, 30)), ((13, 0), (15, 0))],
        "label": "北京时间",
    },
    "美股": {
        "tz": "America/New_York",
        "ranges": [((9, 30), (16, 0))],
        "label": "美东时间",
    },
}


def state(now, ranges):
    if now.weekday() >= 5:
        return "休市（周末）"
    t = (now.hour, now.minute)
    for (sh, sm), (eh, em) in ranges:
        if (sh, sm) <= t < (eh, em):
            return "交易中"
    first_open = ranges[0][0]
    last_close = ranges[-1][1]
    if t < first_open:
        return "盘前（未开盘）"
    if t >= last_close:
        return "已收盘"
    return "午间休市"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tz", default="Asia/Shanghai", help="展示用的本地时区")
    a = ap.parse_args()
    local = ZoneInfo(a.tz)

    for name, cfg in SESSIONS.items():
        now = datetime.now(ZoneInfo(cfg["tz"]))
        st = state(now, cfg["ranges"])
        print("%s：%s %s → %s" % (name, now.strftime("%Y-%m-%d %H:%M"),
                                 cfg["label"], st))

    now_local = datetime.now(local)
    print("本地时间：%s %s" % (now_local.strftime("%Y-%m-%d %H:%M"), a.tz))
    if now_local.weekday() >= 5:
        print("提示：今天是周末，谈行情一律用「上一交易日收盘」，不要说「今天」。")
    print("提示：节假日休市需以行情工具返回的「交易状态」字段为准，本脚本不判节假日。")


if __name__ == "__main__":
    main()
