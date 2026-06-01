import json
import os

import requests

from common.handle_ini import get_conf
import platform


def read_json(json_file_path='/test_reports/pytest_result/report.json'):
    '''读取json文件'''
    # 指定JSON文件的路径
    cur_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print('===cur_dir===',cur_dir)
    file_path = cur_dir+json_file_path
    # 打开文件并读取内容
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

# 现在，data是一个Python对象（例如列表或字典），你可以像操作普通的Python对象一样操作它
    print(data)
    test_report_summary = data['summary']
    print('report===>',test_report_summary,type(test_report_summary))
    return test_report_summary
def get_os_type():
    '''获取操作系统类型'''
    os_name = platform.system()
    os_type = os_name.lower()
    if os_type == 'windows':
        print("当前操作系统为 Windows")
        return os_type
    elif os_type == 'linux':
        print("当前操作系统为 Linux")
        return os_type
    else:
        print(f"当前操作系统为 {os_type}")
        return os_type

def send_autotest_report():
    '''发送自动化测试结果'''

    #header
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_3_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Mobile/15E148 Safari/604.1",
        "Content-Type": "application/json;charset=UTF-8"
    }
    #获取测试报告数据
    test_report_summary = read_json()
    # 机器人Webhook地址
    # 要发送的文本消息内容
    keys = list(test_report_summary.keys())
    if 'total' in keys:
        total = test_report_summary.get('total')
    else:
        total = 0
    if 'passed' in keys:
        passed = test_report_summary.get('passed')
    else:
        passed = 0
    if 'failed' in keys:
        failed = test_report_summary.get('failed')
    else:
        failed = 0
    if 'skipped' in keys:
        skipped = test_report_summary.get('skipped')
    else:
        skipped = 0


    if skipped:
        execute_total = total - skipped
        passing_rate = str((passed/execute_total)*100).split('.')
    else:
        execute_total =total
        passing_rate = str((passed/total)*100).split('.')
    passed_rate = passing_rate[0]+'.'+passing_rate[1][:2]+'%'
    # msg_content = {"text":"======接口自动化测试报告======\n"+\
    #                "环境：测试环境\n"+\
    #                "用例总数:{}\n".format(total)+\
    #                "用例执行通过数:{}\n".format(passed)+\
    #                "用例执行失败数:{}\n".format(failed)+\
    #                "用例通过率:{}".format(passed_rate)}
    # message = {
    #     "msg_type": 'text',
    #     "content": json.dumps(msg_content)
    # }
    #获取当前操作系统类型
    os_type = get_os_type()
    if os_type=='linux':
        text = '点击查看测试报告'
        DRONE_BUILD_NUMBER = os.environ.get('DRONE_BUILD_NUMBER')
        href = f"https://zk-test-reports.bitkinetic.com/{DRONE_BUILD_NUMBER}/reports/index.html"
        rebot_webhook_key = get_conf('rebot_key', 'key')
        key_list = str(rebot_webhook_key).split(',')
    else:
        text = '本地调试(请忽略)'
        href = f"https://testzk-popupdemo.bitkinetic.com/"
        rebot_webhook_key = '9a99138d-7ac5-4d62-8be1-61e4e9024134'
        key_list = [rebot_webhook_key]
    message_body = {
        "msg_type": "post",
        "content": {
            "post": {
                "zh_cn": {
                    "title": "==接口自动化测试报告==",
                    "content": [
                        [{
                            "tag": "text",
                            "text":
                                    f"环境: 测试环境\n"
                                    f"用例总数:{execute_total} \n"
                                    f"用例成功数: {passed}\n"
                                    f"用例失败数: {failed}\n"
                                    f"用例跳过数: {skipped}\n"
                                    f"用例通过率: {passed_rate}\n"
                        },
                            {
                                "tag": "a",
                                "text": text,
                                "href": href
                            }
                        ]
                    ]
                }
            }
        }
    }

    # 发送POST请求到飞书机器人Webhook地址
    for key in key_list:
        response = requests.post('https://open.larksuite.com/open-apis/bot/v2/hook/'+key, json=message_body,headers=headers,verify=False)
    # 打印响应结果
        print(json.loads(response.text))



if __name__=='__main__':
    get_os_type()