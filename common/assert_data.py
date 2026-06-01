# -*- coding:utf-8 -*-
"""
@project: AutoTesting_pulsar
@file: Assert.py
@ide: PyCharm
@time: 2021/1/25
封装Assert方法
"""
import string

from common import consts
import json
import jsonpath

import re


class Assertions:



    def status_code(self, body, expected_data):
        """
        验证response body中任意属性的值
        :param body:
        :param body_msg:
        :param expected_msg:
        :return:
        """
        expected_data = {i.split("=")[0]:i.split("=")[1] for i in expected_data.split(";")}

        for key,value in expected_data.items():
            # realdata = body['status_code']
            print("%s实际返回值:%s"%(key, body))
            print("%s预期值:%s"%(key, value))
            if str(body) == str(value):
                result = True
                continue
            else:
                result = False
        return result
    def assert_body(self, body, expected_data):
        """
        验证response body中任意属性的值
        :param body:
        :param body_msg:
        :param expected_msg:
        :return:
        """
        expected_data = {i.split("=")[0]:i.split("=")[1] for i in expected_data.split(";")}

        for key,value in expected_data.items():
            realdata = jsonpath.jsonpath(body['body'], key)
            print("%s实际返回值:%s"%(key, realdata[0]))
            print("%s预期值:%s"%(key, value))
            if str(realdata[0]) == str(value):
                result = True
                continue
            else:
                result = False
        return result

    def assert_in_text(self, body, expected_data):
        """
        验证response body中是否包含预期字符串
        :param body:
        :param expected_msg:
        :return:
        """
        expected_data = {i.split(" in ")[0]:i.split(" in ")[1] for  i in expected_data.split(";")}

        for key,value in expected_data.items():
            realdata = jsonpath.jsonpath(body['body'], value)
            print("%s实际返回值:%s"%(value, realdata[0]))
            print("%s预期值:%s"%(value, key))
            if str(key) in str(realdata[0]):
                result = True
                continue
            else:
                print("%s实际返回值:%s" % (value, realdata[0]))
                print("%s预期值:%s" % (value, key))
                result = False
        return result

    def assert_text(self, body, expected_msg):
        """
        验证response body中是否等于预期字符串
        :param body:
        :param expected_msg:
        :return:
        """
        try:
            assert body == expected_msg
            return True

        except:

            consts.RESULT_LIST.append('fail')

            raise

    def assert_time(self, time, expected_time):
        """
        验证response body响应时间小于预期最大响应时间,单位：毫秒
        :param body:
        :param expected_time:
        :return:
        """
        try:
            assert eval(expected_time.replace("time",time))
            return True

        except:

            consts.RESULT_LIST.append('fail')

            raise

    def assert_equals(self, data, expected_data):
            """
            验证data等于预期
            :param data:
            :param expected_data:
            :return:
            """
            try:
                assert data == expected_data

                return True

            except:

                consts.RESULT_LIST.append('fail')
                raise

    def assert_notequals(self, data, expected_data):
            """
            验证data不等于预期
            :param data:
            :param expected_data:
            :return:
            """
            expected_data = {i.split("!=")[0]: i.split("!=")[1] for i in expected_data.split(";")}

            for key, value in expected_data.items():
                realdata = jsonpath.jsonpath(expected_data['body'], key)
                print("%s实际返回值:%s" % (key, realdata[0]))
                print("%s预期值:%s" % (key, value))
                if str(realdata[0]) == str(value):
                    result = False
                    continue
                else:
                    result = True
            return result

    def assert_method(self, data, expected_data):
        #断言参数处理

        expected_data = re.split(r'(?<=})\s*(?={)', expected_data)
        # try:
        for i in expected_data:
            i= string.Template(i).substitute(consts.API_EXTRACTPARAM)
            i=json.loads(i)
            print("i%s" % i)
            if i['type']=="status_code":
                assert self.status_code(data["status_code"], i['text'])
                continue
            elif i['type']=="response_body":
                assert self.assert_body(data, i['text'])
                continue
            elif i['type']=="response_incloud":
                assert self.assert_in_text(data, i['text'])
                continue
            elif i['type']=="response_notequal":
                assert self.assert_notequals(data, i['text'])
                continue
            elif i['type']=="time":
                assert self.assert_time(data["time_total"], i['text'])
                continue

        return True
        # except:
        #     return False



    def assert_sql(self,expected_data):

        """
        验证data不等于预期
        :param data:
        :param expected_data:
        :return:
        """

        try:
            try:
                db = MysqlDb(expected_data["database"])
                print("sql连接成功")
            except Exception as e:
                print("数据库连接失败%s"%e)
            realdata = db.select_db(expected_data["order"])
            #将返回结果转为列表
            c = [item[key] for item in realdata for key in item]
            #断言处理
            expectedresult=expected_data["text"].split("=")
            if expectedresult[0]=="result":
                realdata=c[0]
            else:
                realdata = c[int(re.findall(r'[[](.*?)[]]', expectedresult[0])[0])]
            assert realdata == expectedresult[1]
            print("数据库断言失败")
            return True

        except:
            print("数据库断言失败")

            consts.RESULT_LIST.append('fail')
            return False
            raise




