import random
import string

# 方法1：使用 random.choices（推荐，最简洁）
def generate_random_string_v1(length=10):
    """生成指定长度的随机字母字符串"""
    letters = string.ascii_letters  # 包含大小写字母 a-z, A-Z
    print(''.join(random.choices(letters, k=length)))
    return ''.join(random.choices(letters, k=length))


if __name__=='__main__':
    generate_random_string_v1()