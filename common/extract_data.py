# -*- coding:utf-8 -*-
"""
@project: Api_Automation
@file: Extract_data.py
@ide: PyCharm
@time: 2021/2/22
封装Extract_data方法:data_id, data_msg, data_items, data_code, msg,
"""
import json

import jsonpath


class Extractdata(object):

	def __init__(self):
		pass

	def extractparam(self, param):
		try:
			#提取路径(以.分割)
			pa = param.split('.')
			return pa
		except:

			raise

	def public_extract(self,response,extract_param):
		response = jsonpath.jsonpath(response, extract_param)#以json字符格式提取返回参数
		return response[0]
