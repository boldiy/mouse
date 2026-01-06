#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从网站返回的收益记录 JSON 生成柱状图（PNG）。

用法示例：
  python sales_bar_chart.py --input sales.json --output sales_bar_chart.png
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable, Optional


@dataclass(frozen=True)
class OrderRecord:
    order_id: str
    created_at: datetime
    price: Decimal


def _parse_decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        # 避免 float 二进制误差
        return Decimal(str(value))
    if isinstance(value, str):
        return Decimal(value.strip())
    raise InvalidOperation(f"Unsupported decimal value type: {type(value)}")


def _find_page_result(obj: Any) -> Optional[list[dict[str, Any]]]:
    """
    兼容多层嵌套结构：
    StatusData -> ResultData -> PageResult
    """
    if not isinstance(obj, dict):
        return None

    # 常见路径
    cur: Any = obj
    for k in ("StatusData", "ResultData", "PageResult"):
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            cur = None
            break
    if isinstance(cur, list):
        return cur  # type: ignore[return-value]

    # 另一种常见路径：StatusData -> ResultData -> ResultData -> PageResult
    cur = obj
    for k in ("StatusData", "ResultData", "ResultData", "PageResult"):
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            cur = None
            break
    if isinstance(cur, list):
        return cur  # type: ignore[return-value]

    return None


def parse_orders(raw: Any) -> list[OrderRecord]:
    page_result = _find_page_result(raw)
    if not page_result:
        raise ValueError("未找到 PageResult。请确认输入 JSON 的结构包含 PageResult 列表。")

    orders: list[OrderRecord] = []
    for item in page_result:
        if not isinstance(item, dict):
            continue
        order_id = str(item.get("Id", "")).strip()
        created = str(item.get("CreateDate", "")).strip()
        price_raw = item.get("Price", None)
        if not order_id or not created or price_raw is None:
            continue

        try:
            created_at = datetime.strptime(created, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            # 兜底：只要能被 datetime.fromisoformat 解析就行
            created_at = datetime.fromisoformat(created.replace(" ", "T"))

        price = _parse_decimal(price_raw)
        orders.append(OrderRecord(order_id=order_id, created_at=created_at, price=price))

    orders.sort(key=lambda x: x.created_at)
    if not orders:
        raise ValueError("PageResult 存在，但未解析出任何有效订单（缺少 Id/CreateDate/Price）。")
    return orders


def group_daily(orders: Iterable[OrderRecord]) -> list[tuple[datetime, Decimal]]:
    daily: dict[datetime, Decimal] = defaultdict(lambda: Decimal("0"))
    for o in orders:
        day = datetime(o.created_at.year, o.created_at.month, o.created_at.day)
        daily[day] += o.price
    return sorted(daily.items(), key=lambda x: x[0])


def make_chart(
    orders: list[OrderRecord],
    output_path: Path,
    title: str,
    mode: str = "both",
) -> None:
    import warnings
    import matplotlib

    matplotlib.use("Agg")  # 服务器/无GUI环境安全
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    # 尽量选择可显示中文的字体（不同系统字体名称不一致）
    preferred_fonts = [
        "Noto Sans CJK SC",
        "Noto Sans CJK",
        "WenQuanYi Zen Hei",
        "SimHei",
        "Microsoft YaHei",
        "PingFang SC",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    chosen = next((name for name in preferred_fonts if name in installed), "DejaVu Sans")
    plt.rcParams["font.family"] = [chosen, "sans-serif"]
    plt.rcParams["axes.unicode_minus"] = False

    daily = group_daily(orders)
    total = sum((o.price for o in orders), Decimal("0"))

    if mode not in {"order", "daily", "both"}:
        raise ValueError("mode 只能是 order/daily/both")

    if mode == "both":
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), constrained_layout=True)
    else:
        fig, ax = plt.subplots(1, 1, figsize=(14, 5), constrained_layout=True)
        ax1 = ax2 = ax  # type: ignore[assignment]

    if mode in {"order", "both"}:
        x = list(range(len(orders)))
        y = [float(o.price) for o in orders]
        labels = [o.created_at.strftime("%m-%d\n%H:%M") for o in orders]
        ax1.bar(x, y, color="#4C78A8")
        ax1.set_title(f"{title}（单笔订单）  合计：{total} 元")
        ax1.set_ylabel("金额（元）")
        ax1.set_xticks(x)
        ax1.set_xticklabels(labels, rotation=0, fontsize=8)
        ax1.grid(axis="y", linestyle="--", alpha=0.35)

    if mode in {"daily", "both"}:
        x2 = list(range(len(daily)))
        y2 = [float(v) for _, v in daily]
        labels2 = [d.strftime("%Y-%m-%d") for d, _ in daily]
        ax2.bar(x2, y2, color="#F58518")
        ax2.set_title(f"{title}（按天汇总）")
        ax2.set_ylabel("金额（元）")
        ax2.set_xticks(x2)
        ax2.set_xticklabels(labels2, rotation=45, ha="right", fontsize=9)
        ax2.grid(axis="y", linestyle="--", alpha=0.35)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    # 如果系统没有中文字体，matplotlib 可能会输出大量“Glyph missing”警告；图仍然会生成。
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=r"Glyph .* missing from font")
        fig.savefig(output_path, dpi=200)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="从收益记录 JSON 生成柱状图（PNG）")
    parser.add_argument(
        "--input",
        required=True,
        help="输入 JSON 文件路径（把你贴的返回内容原样保存为 .json）",
    )
    parser.add_argument("--output", default="sales_bar_chart.png", help="输出 PNG 路径")
    parser.add_argument("--title", default="卖游戏币收益记录", help="图表标题")
    parser.add_argument(
        "--mode",
        default="both",
        choices=["order", "daily", "both"],
        help="order=单笔订单；daily=按天汇总；both=两张子图",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    raw = json.loads(input_path.read_text(encoding="utf-8"))
    orders = parse_orders(raw)
    make_chart(orders=orders, output_path=output_path, title=args.title, mode=args.mode)
    print(f"已生成：{output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

