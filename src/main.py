import random
from datetime import datetime, timedelta
import pandas as pd
from typing import List, Union


def generate_random_times_in_intervals(
    start_time: Union[str, datetime],
    end_time: Union[str, datetime],
    interval_minutes: int,
    num_times_per_interval: int = 1,
    time_format: str = "%Y-%m-%d %H:%M:%S",
    seed: int = None
) -> List[datetime]:
    """
    在起始和结束时间之间，按固定间隔划分区间，在每个区间内生成随机时间
    
    参数:
    ----------
    start_time : str 或 datetime
        起始时间
    end_time : str 或 datetime
        结束时间
    interval_minutes : int
        间隔分钟数（将时间段划分为多个等长的子区间）
    num_times_per_interval : int, 可选
        每个区间内生成的时间数量，默认为1
    time_format : str, 可选
        当start_time或end_time为字符串时的格式，默认为"%Y-%m-%d %H:%M:%S"
    seed : int, 可选
        随机种子，用于重现结果
    
    返回:
    ----------
    List[datetime]
        生成的时间列表，按时间顺序排序
    
    示例:
    ----------
    >>> times = generate_random_times_in_intervals(
    ...     "2023-01-01 09:00:00",
    ...     "2023-01-01 17:00:00",
    ...     interval_minutes=60,
    ...     num_times_per_interval=2
    ... )
    """
    
    # 设置随机种子（如果需要重现结果）
    if seed is not None:
        random.seed(seed)
    
    # 将输入转换为datetime对象
    if isinstance(start_time, str):
        start_time = datetime.strptime(start_time, time_format)
    if isinstance(end_time, str):
        end_time = datetime.strptime(end_time, time_format)
    
    # 验证时间范围有效性
    if start_time >= end_time:
        raise ValueError("起始时间必须早于结束时间")
    
    if interval_minutes <= 0:
        raise ValueError("间隔分钟数必须大于0")
    
    # 计算总分钟数和区间数
    total_minutes = int((end_time - start_time).total_seconds() / 60)
    num_intervals = total_minutes // interval_minutes
    
    # 如果没有完整的区间，返回空列表
    if num_intervals == 0:
        return []
    
    generated_times = []
    
    # 遍历每个区间
    for i in range(num_intervals):
        # 计算当前区间的起始和结束时间
        interval_start = start_time + timedelta(minutes=i * interval_minutes)
        interval_end = start_time + timedelta(minutes=(i + 1) * interval_minutes)
        
        # 在每个区间内生成指定数量的随机时间
        for _ in range(num_times_per_interval):
            # 计算区间的秒数范围
            interval_seconds = (interval_end - interval_start).total_seconds()
            
            # 生成随机偏移秒数（在0到区间秒数之间）
            random_seconds = random.uniform(0, interval_seconds)
            
            # 创建随机时间
            random_time = interval_start + timedelta(seconds=random_seconds)
            generated_times.append(random_time)
    
    # 按时间顺序排序
    generated_times.sort()
    
    return generated_times


print(generate_random_times_in_intervals("2023-01-01 09:00:00", "2023-01-01 17:00:00", interval_minutes=60, num_times_per_interval=2))




