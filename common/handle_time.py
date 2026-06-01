import time
from datetime import datetime
import pytz
def get_cur_time_ms():
    '''获取当前时间戳(ms)'''
    # 获取当前时间，包括微秒
    now = datetime.now()
    # 获取微秒数并转换为毫秒
    milliseconds = now.microsecond // 1000  # // 是整数除法，直接得到毫秒数
    # 获取秒级时间戳并加上毫秒数（注意：这里得到的毫秒是从1970年开始的毫秒数，而不是从当前分钟或小时开始的）
    total_milliseconds = int(time.time() * 1000) + milliseconds
    print(total_milliseconds)
    return total_milliseconds

def get_cur_time_ctc():
    '''获取当前时间的UTC时间'''
    # 生成当前时间的UTC时间
    utc_time = datetime.now(pytz.utc)
    # 进行格式化输出
    formatted_time = utc_time.strftime("%Y-%m-%dT%H:%M:%S.%f%z")
    print(formatted_time)
    return formatted_time

if __name__=='__main__':

    get_cur_time_ms()