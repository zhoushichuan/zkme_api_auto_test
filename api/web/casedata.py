# -*- coding:utf-8 -*-
"""
@project: API_Automation
@file: Casedata.py
@ide: PyCharm
"""


import pandas as pd
import numpy as np

import os

class Casedata(object):
	def __init__(self):
		self.filename=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"web","webcase.xlsx")

	def get_caselist(self,sheet_name):
		df = pd.read_excel(self.filename,sheet_name=sheet_name)
		df = df.replace({np.nan: ''})
		data_list = [tuple(row) for row in df.values]
		return data_list

	def get_caselist_title(self, sheet_name, column_name):
		# 读取 Excel 文件中的指定 sheet
		df = pd.read_excel(self.filename, sheet_name=sheet_name)

		# 检查指定列名是否在表头中
		if column_name in df.columns:
			# 返回指定列
			return df[column_name].tolist()
		else:
			raise ValueError(f"列 '{column_name}' 不存在于表头中")


