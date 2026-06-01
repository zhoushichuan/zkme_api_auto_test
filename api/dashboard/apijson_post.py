import json
from typing import Optional
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds


def apijson_post(payload: dict, version: str = 'adv'):
	"""
	Dashboard APIJSON POST接口
	:param payload: 请求体数据
	:param version: 版本类型 ('adv', 'std', 'spl')
	:return: 响应结果
	"""
	return post_ds(get_yaml_config('dashboard', 'apijson_post'), payload, version) 