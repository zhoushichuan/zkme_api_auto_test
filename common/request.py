# -*- coding: utf-8 -*-

import requests
import allure

from common import consts
import json


class RequestInterface(object):
	def __is_json(self, param):
		try:
			json_object = json.loads(param)
		except ValueError as e:
			return False
		return True
	def __new_param(self, param):
		try:
			if isinstance(param, str) and self.__is_json(param):
				new_param = json.loads(param)
			elif param == None:
				new_param = ''
			else:
				new_param = param
		except Exception as error:
			new_param = ''
		return new_param
	def __http_post(self, get_url, interface_param, headers,file):
		try:


			temp_interface_param = self.__new_param(interface_param)
			print("interface_param:", type(temp_interface_param))
			print("get_url:", get_url)
			print("headers:", headers)
			print("method:", "POST")

			response = consts.APIREQUEST.post(url=get_url, json=temp_interface_param,headers=headers,files=file)
			time_consuming = response.elapsed.microseconds / 1000
			time_total = response.elapsed.total_seconds()
			consts.STRESS_LIST.append(time_consuming)
			response_dicts = dict()
			response_dicts['status_code'] = response.status_code
			response_dicts['headers'] = response.headers
			try:
				response_dicts['body'] = response.json()
			except Exception as e:
				response_dicts['body'] = ''
			response_dicts['text'] = response.text
			response_dicts['time_consuming'] = time_consuming
			response_dicts['time_total'] = time_total
			print("response_dicts:", response_dicts)
			return response_dicts
		except requests.RequestException as e:
			print('%s%s' % ('RequestException url: ', get_url))
			raise
	def __http_patch(self, get_url, interface_param, headers):
		try:


			temp_interface_param = self.__new_param(interface_param)
			print("interface_param:", type(temp_interface_param))
			print("get_url:", get_url)
			print("headers:", headers)
			print("method:", "patch")

			response = consts.APIREQUEST.patch(url=get_url, json=temp_interface_param,headers=headers)
			time_consuming = response.elapsed.microseconds / 1000
			time_total = response.elapsed.total_seconds()
			consts.STRESS_LIST.append(time_consuming)
			response_dicts = dict()
			response_dicts['headers'] = response.headers
			response_dicts['status_code'] = response.status_code
			try:
				response_dicts['body'] = response.json()
			except Exception as e:
				response_dicts['body'] = ''
			response_dicts['text'] = response.text
			response_dicts['time_consuming'] = time_consuming
			response_dicts['time_total'] = time_total
			print("response_dicts:", response_dicts)
			return response_dicts
		except requests.RequestException as e:
			print('%s%s' % ('RequestException url: ', get_url))
			raise

	def __http_get(self, get_url, interface_param,headers):
		try:
			temp_interface_param = self.__new_param(interface_param)
			print("get_url:", get_url)
			print("headers:", headers)
			print("interface_param:", type(interface_param))

			response = consts.APIREQUEST.get(url=get_url,params=temp_interface_param,headers=headers)
			time_consuming = response.elapsed.microseconds / 1000
			time_total = response.elapsed.total_seconds()
			consts.STRESS_LIST.append(time_consuming)
			response_dicts = dict()
			response_dicts['headers'] = response.headers
			response_dicts['status_code'] = response.status_code
			try:
				response_dicts['body'] = response.json()
			except Exception as e:
				response_dicts['body'] = ''
			response_dicts['text'] = response.text
			response_dicts['time_consuming'] = time_consuming
			response_dicts['time_total'] = time_total
			print("response_dicts:", response_dicts)
			return response_dicts
		except requests.RequestException as e:
			print('%s%s' % ('RequestException url: ', get_url))
			raise

	# put请求
	def __http_put(self, get_url, interface_param, headers):
		try:
			temp_interface_param = self.__new_param(interface_param)
			print("get_url:", get_url)
			print("headers:", headers)
			print("interface_param:", interface_param)
			response = consts.APIREQUEST.put(url=get_url, json=temp_interface_param,headers=headers)
			time_consuming = response.elapsed.microseconds / 1000
			time_total = response.elapsed.total_seconds()
			consts.STRESS_LIST.append(time_consuming)
			response_dicts = dict()
			response_dicts['headers'] = response.headers
			response_dicts['status_code'] = response.status_code
			try:
				response_dicts['body'] = response.json()
			except Exception as e:
				response_dicts['body'] = ''
			response_dicts['text'] = response.text
			response_dicts['time_consuming'] = time_consuming
			response_dicts['time_total'] = time_total
			print("response_dicts:", response_dicts)
			return response_dicts
		except requests.RequestException as e:
			print('%s%s' % ('RequestException url: ', get_url))
			raise

		# delete，参数在body中
	def __http_delete(self, get_url, interface_param, headers):
			'''
	            interface_url:接口地址
	            interface_param：接口请求参数
	            return 返回字典形式结果
	        '''
			try:
				temp_interface_param = self.__new_param(interface_param)
				print("get_url:", get_url)
				print("headers:", headers)
				response = consts.APIREQUEST.delete(url=get_url, json=temp_interface_param, headers=headers)
				time_consuming = response.elapsed.microseconds / 1000
				time_total = response.elapsed.total_seconds()
				consts.STRESS_LIST.append(time_consuming)
				response_dicts = dict()
				response_dicts['headers']=response.headers
				response_dicts['status_code'] = response.status_code
				try:
					response_dicts['body'] = response.json()
				except Exception as e:
					response_dicts['body'] = ''
				response_dicts['text'] = response.text
				response_dicts['time_consuming'] = time_consuming
				response_dicts['time_total'] = time_total
				print("response_dicts:", response_dicts)
				return response_dicts
			except requests.RequestException as e:
				print('%s%s' % ('RequestException url: ', get_url))
				raise

	# 统一处理http请求
	def http_request(self, interface_domain, interface_api,interface_query,interface_param, request_type, headers,file):
		print('===', interface_query, '====', interface_param, '==========')
		get_url = interface_domain + interface_api
		loginheader = consts.Logintoken
		#header引入预登录token
		headers = self.__new_param(headers)
		if not headers:
			headers =loginheader
		else:
			headers.update(loginheader)
		print("headers:",headers)
		allure.attach(
			body="【url】\n{}\n\n【headers】\n{}\n\n【method】\n{}\n\n【query】\n{}\n\n【param】\n{}\n\n【file】\n{}\n".format(interface_domain+interface_api, str(headers), request_type,interface_query,interface_param,file),
			name="请求参数",
			attachment_type=allure.attachment_type.TEXT
		)
		# try:
		if get_url != ''and request_type != '':
			if request_type.lower() == 'get':
				result = self.__http_get(get_url, interface_query, headers)
			elif request_type.lower() == 'post':
				result = self.__http_post(get_url, interface_param, headers,file)
			elif request_type.lower() == 'put':
				result = self.__http_put(get_url, interface_param, headers)
			elif request_type.lower() == 'delete':
				result = self.__http_delete(get_url, interface_query, headers)
			elif request_type.lower() == 'patch':
				result = self.__http_patch(get_url, interface_param, headers)
			else:
				result = {'code': '1000', 'message': '请求类型错误', 'data': request_type}
		else:
			result = {'code': '8888', 'message': 'url / param / request_type参数错误', 'data': []}
		allure.attach(
			body="【response】\n{}\n\n【其他】\n{}".format(str(result["text"]),str(result)),
			name="返回参数",
			attachment_type=allure.attachment_type.TEXT
		)
		# except Exception as e:
		# 	result = {'code': '9999', 'message': '系统异常', 'data': []}
		return result


