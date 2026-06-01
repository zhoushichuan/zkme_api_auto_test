import time

import requests
import json
from datetime import datetime,timezone

from common.handle_time import get_cur_time_ctc
from common.test_scripts.report_generation_time import received_customer_input


def running_job():
    '''调用job'''
    url = 'https://test-job.bitkinetic.com/job/run?jobId=146&appId=4'
    hearder = {"content-type": "application/json",
               "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
               "x-test": "True",
               "cookie":"_ga=GA1.1.1224167888.1733383248; _ga_FVWC4GKEYS=GS1.1.1734598775.5.0.1734598775.0.0.0"
               }
    res = requests.get(url,headers=hearder)
    r = json.loads(res.text)
    print('r', r)
    return r
def modification_delete_tgid_job(tgid):
    '''调用job'''
    # 获取当前UTC时间
    current_utc_time = get_cur_time_ctc()
    url = 'https://test-job.bitkinetic.com/job/save'
    hearder = {"content-type": "application/json",
               "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
               "x-test": "True",
               "cookie":"_ga=GA1.1.1224167888.1733383248; _ga_FVWC4GKEYS=GS1.1.1734663798.6.0.1734663798.0.0.0"
               }
    data = {"id":146,"jobName":"清除TgID关联数据","jobDescription":"参数如1983,9882","appId":4,"jobParams":str(tgid),
            "timeExpressionType":"API","timeExpression":None,"executeType":"STANDALONE","processorType":"BUILT_IN","processorInfo":"cleanAllTgResultProcessor","maxInstanceNum":0,"concurrency":5,"instanceTimeLimit":0,"instanceRetryNum":0,"taskRetryNum":1,"enable":True,"nextTriggerTime":None,"nextTriggerTimeStr":"N/A","minCpuCores":0,"minMemorySpace":0,"minDiskSpace":0,
            "gmtCreate":"2024-11-30T03:25:39.198+00:00","gmtModified":current_utc_time,"designatedWorkers":"","maxWorkerCount":0,"notifyUserIds":[],"extra":None,"dispatchStrategy":"HEALTH_FIRST","dispatchStrategyConfig":None,"lifeCycle":None,"alarmConfig":{"alertThreshold":0,"statisticWindowLen":0,"silenceWindowLen":0},"tag":None,"logConfig":{"type":4,"level":2,"loggerName":None},"advancedRuntimeConfig":{"taskTrackerBehavior":None}}

    # data1 = {"id":146,"jobName":"清除TgID关联数据","jobDescription":"参数如1983,9882","appId":4,"jobParams":"7773162453","timeExpressionType":"API","timeExpression":null,"executeType":"STANDALONE","processorType":"BUILT_IN","processorInfo":"cleanAllTgResultProcessor","maxInstanceNum":0,"concurrency":5,"instanceTimeLimit":0,"instanceRetryNum":0,"taskRetryNum":1,"enable":true,"nextTriggerTime":null,"nextTriggerTimeStr":"N/A","minCpuCores":0,"minMemorySpace":0,"minDiskSpace":0,"gmtCreate":"2024-11-30T03:25:39.198+00:00","gmtModified":"2024-12-19T09:07:40.045+00:00","designatedWorkers":"","maxWorkerCount":0,"notifyUserIds":[],"extra":null,"dispatchStrategy":"HEALTH_FIRST","dispatchStrategyConfig":null,"lifeCycle":null,"alarmConfig":{"alertThreshold":0,"statisticWindowLen":0,"silenceWindowLen":0},"tag":null,"logConfig":{"type":4,"level":2,"loggerName":null},"advancedRuntimeConfig":{"taskTrackerBehavior":null}}
    res = requests.post(url,json=data,headers=hearder)
    r = json.loads(res.text)
    print('r', r)
    return r

def delete_tgid_data(tgid):
    '''清除tgid账号数据'''
    #1.修改tgid
    r1 = modification_delete_tgid_job(tgid)
    if r1.get('success')==True:
        #2.执行job
        for i in range(2):
            r2 = running_job()
        if r2.get('success')==True:
            print('删除成功！')
            return True
    else:
        return False



if __name__=='__main__':
    # modification_delete_tgid_job(7773162453)
    # running_job()
    delete_tgid_data(7773162453)
    time.sleep(3)
    received_customer_input(7773162453)