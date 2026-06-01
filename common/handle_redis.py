import json

import redis

from common.handle_ini import get_conf


def read_redis(db,key):
    '''读取redis的key值'''
    # 连接到本地运行的Redis服务
    redis_client = redis.StrictRedis(host=get_conf('db_redis', 'redis_host'), port=6379, db=db,password= decode_responses=True)
    # 获取键对应的值
    value = redis_client.get(key)
    if value is None:
        #关闭redis连接
        redis_client.close()
        print(value)
        return None
    else:
        print(value)
        v = json.loads(str(value))
        # 关闭连接
        print(type(v),v)
        redis_client.close()
        return v['randDigits']

def read_redis_new(db,key):
    '''读取redis的key值'''
    # 连接到本地运行的Redis服务
    redis_client = redis.StrictRedis(host=get_conf('db_redis', 'redis_host'), port=6379, db=db,password= decode_responses=True)
    # 获取键对应的值
    value = redis_client.get(key)
    if value is None:
        #关闭redis连接
        redis_client.close()
        print(value)
        return None
    else:
        print(value)
        v = json.loads(str(value))
        # 关闭连接
        print(type(v),v)
        redis_client.close()
        return v


def del_redis_key(db,key):
    '''读取redis的key值'''
    # 连接到本地运行的Redis服务
    redis_client = redis.StrictRedis(host=get_conf('db_redis', 'redis_host'), port=6379, db=db,password= decode_responses=True)
    # 获取键对应的值
    value = redis_client.exists('VERIFY_DIGITS_'+key)
    if value == False:
        #关闭redis连接
        redis_client.close()
        print(value)
        return None
    else:
        print(value)
        #删除key
        redis_client.delete('VERIFY_DIGITS_'+key)
        # 关闭连接
        redis_client.close()
        return value

def get_redis_hash(db,name,key):
    '''读取redis的key值'''
    # 连接到本地运行的Redis服务
    redis_client = redis.StrictRedis(host=get_conf('db_redis', 'redis_host'), port=6379, db=db,password= decode_responses=True)
    # 获取键对应的值
    value = redis_client.hget(name,key)
    if value is None:
        #关闭redis连接
        redis_client.close()
        print(value)
        return None
    else:
        print(value)
        v = json.loads(str(value))
        # 关闭连接
        print(type(v),v)
        redis_client.close()
        return v

def set_redis_hash(db,name,key,value):
    '''设置redis的key值'''
    # 连接到本地运行的Redis服务
    redis_client = redis.StrictRedis(host=get_conf('db_redis', 'redis_host'), port=6379, db=db,password= decode_responses=True)
    # 设置键值
    redis_client.hset(name,key,json.dumps(value))
    #关闭连接
    redis_client.close()
if __name__=='__main__':
    v = get_redis_hash('2','MCH_API_KEY','M2024071143992898216681625491527')
    v['permissionList']=[1,2,3]
    set_redis_hash('2','MCH_API_KEY','M2024071143992898216681625491527',v)