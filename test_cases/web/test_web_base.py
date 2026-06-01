
import allure
import pytest
import string
import asyncio
import aiohttp
import json
import uuid;
from common.http_utils import post_nest, post_web
from common import request
from common import consts
from common import assert_data, consts,setupteardown
from common.handle_yaml import get_yaml_config

from common.handle_ini import get_conf

import os
from api.web.casedata import Casedata
from common.block_chain.P_256_encrypt import encrypt_private_key
import secrets
from datetime import datetime, timezone;
class Testweb(object):

    test = assert_data.Assertions()
    request = request.RequestInterface()
    casedata= Casedata()
    case_list = casedata.get_caselist("web")
    case_list_title=casedata.get_caselist_title("web","title")
    case_list_project = casedata.get_caselist_title("web", "project")




    def generate_ids(val):
        return [str(x[0]) for x in val]

    SetupTeardown=setupteardown.Setupteardownmethod()



    @pytest.mark.parametrize(
        "num, project,title,ifrun,model,level,discription,domain, api, restype, headers, query,param, file, setup_data, teardown_data,expected_data", case_list)
    def test_web(self, num, project,title,ifrun,model,level,discription,domain, api, restype, headers, query,param, file, setup_data, teardown_data,expected_data):
        print("-----------------------------------------------------------------------------")
        print("当前执行用例：%s(%s)" % (num, title))
        # 判断是否需要后置操作
        print("setup_data", setup_data)
        if setup_data != '':
            self.SetupTeardown.setup_public(setup_data)
        if ifrun=="是":
            try:
                # print("Consts.API_EXTRACTPARAM%s" % consts.API_EXTRACTPARAM)
                domain_real=get_conf("host","web_domain")
                api = string.Template(api).safe_substitute(consts.API_EXTRACTPARAM)
                print("api:",api)
                param = string.Template(param).safe_substitute(consts.API_EXTRACTPARAM)
                # print("param:", param)
                headers = string.Template(headers).safe_substitute(consts.API_EXTRACTPARAM)
                print("headers:", headers)
                query = string.Template(query).safe_substitute(consts.API_EXTRACTPARAM)
                print("query:", query)
                print("restype",restype)
                filepath=None
                # response = post_web(api,param,token= get_conf('token','web_token'))
                response = self.request.http_request(interface_domain=domain_real, interface_api=api, headers=headers,
                                                     interface_param=param, interface_query=query, request_type=restype,
                                                  file=filepath)
                data = response
                allure.dynamic.story(model)
                allure.dynamic.title(title)




                # 断言结果
                if expected_data != '':
                    assert self.test.assert_method(data, expected_data)

                #判断是否需要后置操作
                print("teardown_data",teardown_data)
                if teardown_data != '':
                    self.teardown_test(data, teardown_data)
            except:
                print("用例执行失败")
                raise

    #     # 后置操作
    def teardown_test(self, response, param):
        self.SetupTeardown.teardown_public(response, param)



# if __name__ == '__main__':
#     pytest.main(['-vs', '-n=auto'])
