import json
from typing import Optional
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds


def apijson_delete(payload: dict, version: str = 'adv'):
	"""
	Dashboard APIJSON DELETE接口
	:param payload: 请求体数据
	:param version: 版本类型 ('adv', 'std', 'spl')
	:return: 响应结果
	"""
	return post_ds(get_yaml_config('dashboard', 'apijson_delete'), payload, version)


def delete_recipient(recipient_id: str, version: str = 'adv'):
	"""
	删除指定的收件人
	:param recipient_id: 收件人ID
	:param version: 版本类型 ('adv', 'std', 'spl')
	:return: 响应结果
	"""
	payload = {
		"TdRecipient": {
			"recipient_id": recipient_id
		}
	}
	print(f"🗑️ 删除收件人，recipient_id: {recipient_id}")
	result = apijson_delete(payload, version)
	print(f"删除收件人响应: {result}")
	return result
