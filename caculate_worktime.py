import os

import pandas as pd
from chinese_calendar import is_holiday, is_workday
import chinese_calendar as calendar
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl.styles.stylesheet")

def format_minutes(diff: int) -> str:
    sign = "-" if diff < 0 else ""
    diff = abs(diff)
    return f"{sign}{diff // 60}:{diff % 60:02d}"

def caculate_worktime(file_path, log_callback):
    def log(message=""):
        log_callback(message)

    week_map = {
        'Monday': '星期一',
        'Tuesday': '星期二',
        'Wednesday': '星期三',
        'Thursday': '星期四',
        'Friday': '星期五',
        'Saturday': '星期六',
        'Sunday': '星期日'
    }

    log(
        "该脚本会自动计算xlsx文件中的加班时长，会帮你正确处理工作日、节假日、周末、年假、病假等逻辑（PS:前提是保证文件数据是对的，若不对则请手动修改文件对应数据再使用本脚本）!")
    log("温馨提示:")
    log("-- 周六、周日和节假日视作加班")
    log("-- 周六、周日、节假日加班不会扣除午休时长")
    log("-- 病假算作正常时长的70%")
    log("-- 年假等同于节假日")
    log()

    # 去除路径首尾可能出现的空格、引号
    file_path = file_path.strip().strip('"').strip("'")
    if not file_path:
        log("请输入文件路径")
        return None
    # 如果没有后缀则加上
    if not file_path.endswith(('.xlsx', '.xls')):
        file_path += '.xlsx'
    #  判断文件是否存在
    if not os.path.exists(file_path):
        log("文件不存在")
        return None
    # 读取xlsx文件
    df = pd.read_excel(file_path)
    # 读取文件的第A列、第I列、第J列 得到日期、上班打卡时间、下班打卡时间
    dates = pd.to_datetime(df.iloc[:, 0].str.split().str[0], format='%Y/%m/%d', errors='coerce')
    begin_times = pd.to_datetime(df.iloc[:, 8], format='%H:%M', errors='coerce').dt.time
    end_times = pd.to_datetime(df.iloc[:, 9], format='%H:%M', errors='coerce').dt.time
    ask_for_leave = df.iloc[:, 13]
    need_work_count = 0
    # 遍历每一天
    total_work_time = 0
    nian_jia_count = 0
    bing_jia_count = 0
    for i in range(len(dates)):
        if pd.isna(dates[i]):
            continue
        if pd.isna(ask_for_leave[i]):
            ask_for_leave[i] = '--'
        begin_time = begin_times[i]
        end_time = end_times[i]

        # 处理休息日
        if is_holiday(dates[i]):
            if pd.isna(begin_time) and pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 节假日休息")
                continue
            if pd.isna(begin_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打上班卡，请校验数据")
                continue
            if pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打下班卡，请校验数据")
                continue
            begin_datetime = datetime.combine(dates[i], begin_time)
            end_datetime = datetime.combine(dates[i], end_time)
            work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            total_work_time += work_duration
            log(
                f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d} 加班时长为: {int(work_duration / 60)}:{int(work_duration % 60):02d} (休息日加班)"
            )
        # 处理年假
        elif '年假' in ask_for_leave[i]:
            if is_workday(dates[i]):
                need_work_count += 1
            if pd.isna(begin_time) and pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 年假休息")
                total_work_time += 480
                continue
            if pd.isna(begin_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打上班卡，请校验数据")
                continue
            if pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打下班卡，请校验数据")
                continue
            begin_datetime = datetime.combine(dates[i], begin_time)
            end_datetime = datetime.combine(dates[i], end_time)
            work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            total_work_time += work_duration
            log(
                f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d} 加班时长为: {int(work_duration / 60)}:{int(work_duration % 60):02d} (年假加班)"
            )
        # 处理病假
        elif '病假' in ask_for_leave[i]:
            if is_workday(dates[i]):
                need_work_count += 1
            if pd.isna(begin_time) and pd.isna(end_time):
                log(
                    f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 病假休息 上班时长: {int((480 * 0.7) / 60)}:{int((480 * 0.7) % 60):02d}(正常上班的70%时长)"
                )
                total_work_time += (480 * 0.7)
                continue
            if pd.isna(begin_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打上班卡，请校验数据")
                continue
            if pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打下班卡，请校验数据")
                continue
            begin_critical_time = datetime.combine(dates[i], datetime.strptime("12:00", "%H:%M").time())
            end_critical_time = datetime.combine(dates[i], datetime.strptime("13:30", "%H:%M").time())
            begin_datetime = datetime.combine(dates[i], begin_time)
            end_datetime = datetime.combine(dates[i], end_time)
            noon_break_time = 90
            if begin_datetime < begin_critical_time and end_datetime < begin_critical_time:
                work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            elif begin_datetime < begin_critical_time and end_datetime < end_critical_time:
                work_duration = (begin_critical_time - begin_datetime).total_seconds() / 60
            elif begin_datetime > begin_critical_time and end_datetime < end_critical_time:
                work_duration = 0
            elif begin_critical_time < begin_datetime < end_critical_time:
                work_duration = (end_datetime - end_critical_time).total_seconds() / 60
            elif begin_datetime > end_critical_time:
                work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            else:
                work_duration = (end_datetime - begin_datetime - timedelta(minutes=noon_break_time)).total_seconds() / 60

            if work_duration < 480:
                insufficient = 480 - work_duration
                work_duration += (insufficient * 0.7)
            total_work_time += work_duration

            if work_duration < 480:
                remaining_minutes = 480 - work_duration
                remaining_hours = remaining_minutes // 60
                remaining_minutes = remaining_minutes % 60
                log(
                    f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d} 加班时长为:-{int(remaining_hours)}:{int(remaining_minutes):02d}"
                )
            else:
                log(
                    f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d}(正常上班的70%时长) 加班时长为: {int((work_duration - 480) / 60)}:{int((work_duration - 480) % 60):02d}"
                )
        # 处理工作日
        elif is_workday(dates[i]):
            need_work_count += 1
            if pd.isna(begin_time) and pd.isna(end_time):
                if '调休' in ask_for_leave[i]:
                    log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 调休")
                elif '事假' in ask_for_leave:
                    log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 事假")
                else:
                    log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 旷工")
                continue
            if pd.isna(begin_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打上班卡，请校验数据")
                continue
            if pd.isna(end_time):
                log(f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} 未打下班卡，请校验数据")
                continue

            begin_critical_time = datetime.combine(dates[i], datetime.strptime("12:00", "%H:%M").time())
            end_critical_time = datetime.combine(dates[i], datetime.strptime("13:30", "%H:%M").time())
            begin_datetime = datetime.combine(dates[i], begin_time)
            end_datetime = datetime.combine(dates[i], end_time)
            noon_break_time = 90
            if begin_datetime < begin_critical_time and end_datetime < begin_critical_time:
                work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            elif begin_datetime < begin_critical_time and end_datetime < end_critical_time:
                work_duration = (begin_critical_time - begin_datetime).total_seconds() / 60
            elif begin_datetime > begin_critical_time and end_datetime < end_critical_time:
                work_duration = 0
            elif begin_critical_time < begin_datetime < end_critical_time:
                work_duration = (end_datetime - end_critical_time).total_seconds() / 60
            elif begin_datetime > end_critical_time:
                work_duration = (end_datetime - begin_datetime).total_seconds() / 60
            else:
                work_duration = (end_datetime - begin_datetime - timedelta(minutes=noon_break_time)).total_seconds() / 60

            total_work_time += work_duration
            if work_duration < 480:
                remaining_minutes = 480 - work_duration
                remaining_hours = remaining_minutes // 60
                remaining_minutes = remaining_minutes % 60
                log(
                    f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d} 加班时长为:-{int(remaining_hours)}:{int(remaining_minutes):02d}"
                )
            else:
                log(
                    f"{dates[i].date()} {week_map.get(dates[i].date().strftime('%A'), '')} {begin_datetime.strftime('%H:%M')}-{end_datetime.strftime('%H:%M')} 上班时长: {int(work_duration / 60)}:{int(work_duration % 60):02d} 加班时长为: {int((work_duration - 480) / 60)}:{int((work_duration - 480) % 60):02d}"
                )
        else:
            log(f"ErrorDate!{dates[i].date()}")

    need_work_time = (need_work_count - nian_jia_count - bing_jia_count) * 8 * 60
    if nian_jia_count == 0 and bing_jia_count == 0:
        log(
            f"本月需要上班天数: {need_work_count}天 本月需要上班时长: {int(need_work_time / 60)}:{int(need_work_time % 60):02d}")
    else:
        log(
            f"本月需要上班天数: {need_work_count}-{nian_jia_count}（年假）-{bing_jia_count}(病假)天 本月需要上班时长: {int(need_work_time / 60)}:{int(need_work_time % 60):02d}")
    log(
        f"本月总上班时长: {int(total_work_time / 60)}:{int(total_work_time % 60):02d} (注:由于精确到分钟计算，所以可能存在误差)")
    diff = total_work_time - need_work_time
    log(f"本月加班时长: {format_minutes(int(diff))} (注:由于精确到分钟计算，所以可能存在误差)")
    return int(diff)

# pyinstaller --onefile --console main.py --name 计算加班时长 --icon=favicon.ico
