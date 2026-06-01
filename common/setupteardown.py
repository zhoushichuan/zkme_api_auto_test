# -*- coding:utf-8 -*-
"""
@project: API_Automation
@file: SetupTeardown.py
@ide: PyCharm
@time: 2021/2/24
"""
import string
import time
import os

from common import consts,  assert_data, request, extract_data
import json
from api.web.casedata import Casedata

from test_cases.web import test_web_base
import re
from common.a35_auto_testing.lib.utils.MsgAesCryptor import MsgAesCryptor

class Setupteardownmethod(object):

    test = assert_data.Assertions()
    request = request.RequestInterface()
    extract = extract_data.Extractdata()


    def __init__(self):
        casedata = Casedata()
        self.case_list = casedata.get_caselist("web")

    '''
    封装前置操作:以英文分号分隔，提取前置内容
        1、内容为SQL，则执行SQL；
        2、字符串如果以case_开头，则执行用例
        3、字符串如果是变量名，则引用全局变量
    '''

    def setup_public(self, setup_data, param=None):
        try:
            #setup_list = setup_data.split(';')
            setup_list=re.split(r'(?<=})\s*(?={)', setup_data)
            param = param
            for i in range(0, len(setup_list)):
                try:
                    # print("进入setup_list循环", len(setup_list), i)
                    setup_list[i] = string.Template(setup_list[i]).substitute(consts.API_EXTRACTPARAM)
                    print("前置操作项%s"%setup_list[i])
                    setup_data = json.loads(setup_list[i])
                    #setup_data = setup_list[i]
                    if setup_data != '':
                        # 1.内容为SQL，则执行SQL；
                        if setup_data["type"] =="post_image":
                            zkmeid = consts.API_EXTRACTPARAM["zkmeId"]
                            BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                            print('base_dir======>', BASE_DIR)
                            img_path = os.path.join(BASE_DIR ,"ID_image" , "live_picture.jpeg")
                            # url = f'https://test-face-print.bitkinetic.com/post_image'
                            # url = f'https://testzk-zkserpopupapi.bitkinetic.com/appUserDid/post_image'
                            VERIFY_CODE = 'FaceRecognitionDemo20230101!'
                            # zkmeid = get_conf('user_info','zkmeid')
                            post_image = {
                                'encrypt_zkmeId': MsgAesCryptor.encrypt_text(zkmeid),
                                'encrypt_postData': MsgAesCryptor.encrypt_img(str(img_path)),
                                'encrypt_verifyCode': MsgAesCryptor.encrypt_text(VERIFY_CODE),
                                'encrypt_dataType': MsgAesCryptor.encrypt_text('face'),
                                'encrypt_sceneType': MsgAesCryptor.encrypt_text('search_face_vector')
                            }
                            consts.API_EXTRACTPARAM.update(post_image)


                        elif setup_data["type"] == "decrypt_base64":
                            c=setup_data["text"].split("=")
                            print("consts.API_EXTRACTPARAM(c[1])",consts.API_EXTRACTPARAM[c[1]])
                            consts.API_EXTRACTPARAM.update({c[0]:MsgAesCryptor.decrypt_base64(consts.API_EXTRACTPARAM[c[1]])})
                        # 2、字符串如果以case_开头，则执行用例
                        elif setup_data["type"] =="case":
                            try:
                                for j in range(0, self.n):
                                    num = self.case_list[j][0]
                                    if num != setup_data["text"]:
                                        continue
                                    title = self.case_list[j][1]
                                    domain = self.case_list[j][2]
                                    api = self.case_list[j][3]
                                    restype = self.case_list[j][4]
                                    headers = self.case_list[j][5]
                                    query = self.case_list[j][6]
                                    param = self.case_list[j][7]
                                    setup_data = self.case_list[j][9]
                                    teardown_data = self.case_list[j][10]
                                    expected_data = self.case_list[j][8]
                                    self.demo_api(num, title, domain, api, restype, headers, query, param,
                                                  expected_data, setup_data, teardown_data)
                                print('前置执行用例执行成功,%s' % num)
                            except:
                                continue
                        # 3、字符串如果是变量名，则引用全局变量
                        else:
                            setup_data = consts.API_EXTRACTPARAM[setup_data]
                            param = param.format(setup_data)
                    # print(param)
                except:
                    raise
            return param
        except:

            raise

    '''
    封装后置操作
    提取参数；格式：参数名 = 提取路径(以.分割)
    '''

    def teardown_public(self, response, param):
        # 提取参数；格式：参数名 = 提取路径(以.分割)
        #param = string.Template(param).substitute(Consts.API_EXTRACTPARAM)
        teardown = re.split(r'(?<=})\s*(?={)', param)
        print("teardown",teardown)
        #pa = {i.split("=")[0]: i.split("=")[1] for i in param.split(";")}
        for i in range(0, len(teardown)):
            try:
                teardown[i]=string.Template(teardown[i]).substitute(consts.API_EXTRACTPARAM)
                teardown_data = json.loads(teardown[i])
                if teardown_data["type"] =="response":
                    try:
                        pa = {i.split("=")[0]: i.split("=")[1] for i in teardown_data["text"].split(";")}
                        print("pa%s"%pa)
                        for name, value in pa.items():
                            opr = self.extract.public_extract(response, value)
                            print("opr%s"%opr)
                            print("name%s" % name)
                            a = {name: opr}
                            consts.API_EXTRACTPARAM.update(a)
                            print("后置提取参数值--%s:%s" % (name, opr))

                    except Exception as e:
                        print(e)
                        print("后置提取参数失败--%s:%s" % (response, pa))

                elif teardown_data["type"] =="response_conversation":


                    conversation_id =re.search(r'conversation_id":\s*"([^"]+)', response["text"]).group(1)
                    consts.API_EXTRACTPARAM.update({teardown_data["text"]: conversation_id})
                elif teardown_data["type"] == "response_key":

                    opr =list(response["body"].keys())[0]

                    a = {teardown_data["text"]: opr}
                    consts.API_EXTRACTPARAM.update(a)
                    print(a)
                    print("后置提取参数值--%s:%s" % (teardown_data["text"], opr))
                elif teardown_data["type"] =="wait":
                    print("等待时间：",teardown_data["text"])
                    time.sleep(teardown_data["text"])

            except:
                print("后置操作失败")
                raise


    def demo_api(self, num, title, domain, api, restype, headers, query, param, expected_data, setup_data,
                 teardown_data):
        try:
            # 判断是否需要前置操作
            if setup_data != '':
                test_web.Testapi.setup_test(setup_data, param)

            print("开始获取前置用例参数")
            api = string.Template(api).substitute(consts.API_EXTRACTPARAM)
            param = string.Template(param).substitute(consts.API_EXTRACTPARAM)
            headers = string.Template(headers).substitute(consts.API_EXTRACTPARAM)
            query = string.Template(query).substitute(consts.API_EXTRACTPARAM)
            response = self.request.http_request(interface_domain=domain, interface_api=api, headers=headers,
                                                 interface_param=param, interface_query=query, request_type=restype)

            data = response
            # print("data:" ,data)


            # 断言结果
            if expected_data != '':
                print("开始断言")
                assert self.test.assert_body(data, expected_data)

            # 判断是否需要后置操作
            if teardown_data != '':
                self.teardown_test(data, teardown_data)
        except:

            raise
