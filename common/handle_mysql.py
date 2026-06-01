import pymysql
import yaml
from common.handle_ini import get_conf


class HandleMysql():
    def __init__(self,db_env,db_name):
        self.db_env = db_env
        self.db_name = db_name
    def conn_mysql(self):
        """连接数据库"""
        if self.db_env == 'test':
            host = get_conf('db_mysql',"host_test" )
            port = get_conf("db_mysql",'port_test')
            user = get_conf("db_mysql",'user_test')
            password = 
            db_name = self.db_name
            charset = 'utf8'
        elif self.db_env == 'sit':
            host = get_conf('db_mysql', "host_test")
            port = get_conf("db_mysql", 'password_test')
            user = get_conf("db_mysql", 'user_test')
            password =  'password_test')
            db_name = self.db_name
            charset = 'utf8'
        elif self.db_env == 'tidb':
            host = get_conf('db_mysql', "host_test")
            port = get_conf("db_mysql", 'password_test')
            user = get_conf("db_mysql", 'user_test')
            password =  'password_test')
            db_name = self.db_name
            charset = 'utf8'
        self.conn = pymysql.connect(host=host, user=user, password= port= int(port), db=db_name, charset=charset)
        #得到一个可以执行SQL语句并且将结果作为字典返回的游标
        self.cur = self.conn.cursor(cursor=pymysql.cursors.DictCursor)

    def execute_sql(self, sql):
        """执行操作数据的sql(增,删,改)"""
        self.conn_mysql()
        try:
            # 执行sql语句
            self.cur.execute(sql)
            # 提交事务
            self.conn.commit()
        except IOError as e:
            #有异常，回滚事务
            self.conn.rollback()
            print('插表失败，请检查！',e)
        #关闭数据库连接
        self.close_mysql()
    def query_sql(self, sql):
        """执行查询数据库sql"""
        self.conn_mysql()
        self.cur.execute(sql)
        # 使用 fetchall() 方法获取所有数据
        res = self.cur.fetchall()
        #关闭数据库连接
        self.close_mysql()
        return res

    def close_mysql(self):
        """关闭数据库连接"""
        # 关闭光标对象
        self.cur.close()
        # 关闭数据库连接
        self.conn.close()


if __name__ == '__main__':
    hd = HandleMysql('test','zkme')
    res = hd.query_sql("select * from zkme.app_user_info aui where email ='auto_test@zkme.xyz';")
    print(res)