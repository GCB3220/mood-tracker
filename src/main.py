# === 1. 导入模块 ===
import random
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import simpledialog, messagebox
import json
from pathlib import Path
import threading
import time


# === 2. 核心函数（按调用顺序或逻辑分组）===
def generate_stratified_mood_times(start_hour=9, end_hour=22, num_points=5):
    """
    将指定时间段等分为 num_points 段，在每段内随机生成一个时间点。
    
    参数:
        start_hour (int): 起始小时（24小时制，包含）
        end_hour (int): 结束小时（24小时制，不包含）
        num_points (int): 时间点数量（即分段数）
    
    返回:
        List[datetime]: 每段一个随机时间点，按时间顺序排列（天然有序）
    
    示例:
        >>> times = generate_stratified_mood_times(9, 22, 5)
        >>> for t in times: print(t.strftime("%H:%M"))
        10:23
        12:45
        15:10
        17:55
        20:30
    """
    if not (0 <= start_hour < end_hour <= 24):
        raise ValueError("起始小时必须小于结束小时，且均在0-24之间")
    if num_points <= 0:
        raise ValueError("时间点数量必须大于0")

    # 获取今天的日期（年月日），时间为00:00:00
    today_base = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    
    total_minutes = (end_hour - start_hour) * 60
    segment_size = total_minutes // num_points
    remainder = total_minutes % num_points  # 最后一段多出的分钟数

    time_points = []
    
    current_offset = 0  # 当前段的起始偏移（分钟）
    
    for i in range(num_points):
        # 计算本段的起始和结束偏移（相对于 start_hour:00）
        seg_start = current_offset
        seg_end = current_offset + segment_size
        
        # 最后一段加上余数
        if i == num_points - 1:
            seg_end += remainder
        
        # 在 [seg_start, seg_end) 范围内随机选一个分钟偏移
        random_offset = random.randint(seg_start, seg_end - 1)
        
        # 转换为具体时间：start_hour:00 + random_offset 分钟
        mood_time = today_base.replace(hour=start_hour, minute=0) + timedelta(minutes=random_offset)
        
        time_points.append(mood_time)
        current_offset = seg_end  # 更新下一段起始位置

    return time_points  


def prompt_mood_score():
    """
    弹出窗口提示用户输入心情评分（1-5分）
    
    返回:
        int or None: 用户输入的整数评分（1-5），若取消则返回 None
    """
    # 创建隐藏的主窗口（tkinter 必须有 root）
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口，只显示对话框
    root.attributes('-topmost', True)  # 置顶，确保用户看到

    try:
        # 弹出输入框
        score = simpledialog.askinteger(
            "心情记录 🌤️", 
            "请为当前心情打分（1-5）：\n1=非常差 😞\n5=非常好 😊",
            minvalue=1,
            maxvalue=5,
            parent=root
        )
        return score
    except Exception as e:
        # 某些系统可能不支持 GUI（如服务器），优雅降级
        print(f"GUI 弹窗失败，尝试命令行输入（仅开发调试用）: {e}")
        try:
            score = int(input("请输入心情评分 (1-5): "))
            if 1 <= score <= 5:
                return score
            else:
                print("评分必须在1-5之间")
                return None
        except:
            return None
    finally:
        root.destroy()  # 关闭 tkinter

def append_to_markdown_log(timestamp: datetime, score: int):
    """
    将心情记录追加到 Markdown 日志文件（按日期分组）
    新增「节点序号」列，从1开始递增
    
    表格格式：
    | 节点 | 时间 | 心情评分 | 情绪描述 |
    |------|------|--------|--------|
    | 1    | 14:30 | 4     | 😊 良好 |
    """
    # 情绪描述映射
    # 情绪描述映射（新增 -1 情况）
    if score == -1:
        mood_text = "⚠️ 未记录"
    else:
        mood_text = {
            1: "😞 非常差",
            2: "😔 较差",
            3: "😐 一般",
            4: "😊 良好",
            5: "😄 非常好"
        }.get(score, "❓ 未知")

    # 格式化时间
    time_str = timestamp.strftime("%H:%M")
    date_str = timestamp.strftime("%Y-%m-%d")

    # 读取现有内容
    if MARKDOWN_LOG_FILE.exists():
        content = MARKDOWN_LOG_FILE.read_text(encoding='utf-8')
    else:
        content = ""

    # 检查今天是否已有表格
    date_header = f"## {date_str}"
    table_header = "| 节点 | 时间 | 心情评分 | 情绪描述 |\n|------|------|--------|--------|"
    # 提前初始化 new_index
    new_index = 1  # 默认是第1条

    if date_header not in content:
        # 第一次记录今天：创建新表格，序号从1开始
        new_row = f"| 1 | {time_str} | {score} | {mood_text} |\n"
        if content:
            content += "\n\n"
        content += f"{date_header}\n{table_header}\n{new_row}"
    else:
        # 今天已有记录：计算当前行数以确定新序号
        date_start = content.find(date_header)
        table_start = content.find(table_header, date_start)
        table_end = content.find("\n\n", table_start)
        if table_end == -1:
            table_end = len(content)

        # 提取今天的表格部分
        table_section = content[table_start:table_end]
        
        # 统计数据行数量（排除表头）
        lines = table_section.strip().split('\n')
        data_lines = [line for line in lines if line.startswith('|') and not line.startswith('|--')]
        current_count = len(data_lines)
        
        # 新序号 = 当前数量 + 1
        new_index = current_count + 1
        new_row = f"| {new_index} | {time_str} | {score} | {mood_text} |\n"
        
        # 插入新行
        updated_section = table_section.rstrip() + '\n' + new_row
        content = content[:table_start] + updated_section + content[table_end:]

    # 写回文件
    MARKDOWN_LOG_FILE.write_text(content, encoding='utf-8')
    print(f"📝 已写入 Markdown 日志: 节点{new_index if date_header in content else 1} - {time_str} - {score}分")

def start_reminder_scheduler(time_points):
    """
    为每个时间点启动一个后台线程，到期时触发提醒
    
    参数:
        time_points (List[datetime]): 由 generate_stratified_mood_times 生成的时间列表
    """
    print(f"⏰ 已设置 {len(time_points)} 个提醒时间点：")
    for t in time_points:
        print(f"  - {t.strftime('%H:%M')}")

    for target_time in time_points:
        # 为每个时间点创建独立线程
        thread = threading.Thread(
            target=_wait_and_remind,
            args=(target_time,time_points),
            daemon=True  # 主程序退出时自动终止
        )
        thread.start()

def _wait_and_remind(target_time: datetime, all_times: list):
    """
    等待到目标时间，但如果超时30分钟或已到下个时间点，则跳过并记录为未响应
    """
    try:
        idx = all_times.index(target_time)
    except ValueError:
        print(f"⚠️ 警告：{target_time} 不在时间列表中")
        return

    deadline = target_time + timedelta(minutes=30)
    next_time = all_times[idx + 1] if idx + 1 < len(all_times) else None

    while True:
        now = datetime.now()
        # 还没到时间，继续等待
        if now < target_time:
            time.sleep(30)
            continue
        
        if now >= target_time:
            too_late = now > deadline # 超过30分钟未响应
            next_arrived = next_time and now >= next_time # 已到下个时间点
            
            # 超时或进入下一时间段则跳过
            if too_late or next_arrived:
                print(f"⏭️ 跳过提醒 {target_time.strftime('%H:%M')}（已超时或进入下一时间段）")
                # 👇 关键修改：即使跳过，也写入日志
                append_to_markdown_log(target_time, -1)
                break
            
            # 正常记录
            score = prompt_mood_score()
            if score is not None:
                append_to_markdown_log(target_time, score)
            else:
                # 用户点击了取消 → 也视为未记录
                append_to_markdown_log(target_time, -1)
            break
        
        time.sleep(30)


# === 3. 配置常量 ===
DEFAULT_START_HOUR = 9
DEFAULT_END_HOUR = 22
DEFAULT_NUM_POINTS = 7
MARKDOWN_LOG_FILE = Path("mood_log.md")


# === 4. 主程序 ===
def main():
    times = generate_stratified_mood_times(DEFAULT_START_HOUR, DEFAULT_END_HOUR, DEFAULT_NUM_POINTS)
    start_reminder_scheduler(times)
    
    print("\n🟢 心情追踪器已启动！保持程序运行...")
    print("   按 Ctrl+C 退出\n")
    
    try:
        # 主线程保持运行
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n👋 程序已退出")

if __name__ == "__main__":
    main()