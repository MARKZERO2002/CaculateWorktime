import re
from datetime import datetime, date

def parse_datetime_string(s: str, default_date: date = None) -> datetime:
    """
    从字符串中解析时间字段，返回 datetime 对象。
    - 支持完整时间（Y/M/D H:M:S）
    - 支持仅日期（补00:00:00）
    - 支持仅时间（补当前日期或传入日期）
    """

    # 提取所有数字部分
    parts = list(map(int, re.findall(r'\d+', s)))

    now = datetime.now()

    if default_date is None:
        default_date = now.date()

    try:
        if len(parts) >= 6:
            # 完整：Y M D H M S
            return datetime(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])
        elif len(parts) == 3:
            # 判定为仅日期或仅时间（模糊处理）
            y, m, d = parts
            if y > 60:  # 很可能是年月日
                return datetime(y, m, d, 0, 0, 0)
            else:  # 很可能是时分秒
                return datetime(default_date.year, default_date.month, default_date.day, y, m, d)
        elif len(parts) == 2:
            # 可能是时间（无秒）：H M
            return datetime(default_date.year, default_date.month, default_date.day, parts[0], parts[1], 0)
        elif len(parts) == 1:
            # 仅小时
            return datetime(default_date.year, default_date.month, default_date.day, parts[0], 0, 0)
        elif len(parts) == 5:
            # Y M D H M (无秒)
            return datetime(parts[0], parts[1], parts[2], parts[3], parts[4], 0)
        elif len(parts) == 4:
            # Y M D H
            return datetime(parts[0], parts[1], parts[2], parts[3], 0, 0)
        elif len(parts) == 0:
            raise ValueError("无法解析任何数字")
        elif len(parts) == 6:
            return datetime(*parts[:6])
        else:
            raise ValueError("无法识别的时间格式")
    except ValueError as e:
        raise ValueError(f"无效时间格式或字段错误：{e}")
