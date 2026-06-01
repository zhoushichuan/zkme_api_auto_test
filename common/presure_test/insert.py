import pymysql
import configparser
import json
import os
import random
from datetime import datetime
import sys
from eth_account import Account
from openpyxl import Workbook
import json
import codecs
import secrets
from eth_keys import keys


def connect_to_database():
    # 读取配置文件
    config = configparser.ConfigParser()
    config.read('config.ini')

    # 获取数据库配置信息
    username = config['database']['username']
    password = 
    host = config['database']['host']
    port = int(config['database']['port'])
    dbname = config['database']['dbname']

    # 连接到数据库
    connection = pymysql.connect(host=host, user=username, password= database=dbname, port=port)

    return connection


BASE_RANDOM_LOWERCASE_STR = "abcdefghijklmnopqrstuvwxyz"


def generate_random_lowercase_str(length: int) -> str:
    '''生成邮箱账号'''
    random_str = ""
    for _ in range(length):
        index = random.randint(0, len(BASE_RANDOM_LOWERCASE_STR) - 1)
        random_str += BASE_RANDOM_LOWERCASE_STR[index]
    return random_str


def set_user_data(connection, data_num):
    # 获取当前脚本所在目录
    current_directory = os.path.dirname(__file__)

    evm_map = {}
    path = os.path.join(current_directory, 'evm1.json')

    # 读取JSON文件并将内容存储在数组中
    with open(path, 'r') as file:
        data = json.load(file)
        evm_map = {key: value for key, value in data.items() if value == 1}  # 只保留值为 1 的数据项

    # 创建游标对象
    cursor = connection.cursor()

    # 从数据库读取数据
    query = """
        SELECT id, threshold_key, circuit_user_id, gender, country
	    FROM app_user_info
	    where id = "3948"
    """
    # 执行查询
    cursor.execute(query)

    # 获取查询结果
    result = cursor.fetchall()[0]
    print('查询结果', result)
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    insert_queries = []
    # 将钱包地址转换为列表，用于循环使用
    wallet_list = [k for k, v in evm_map.items() if v == 1]
    wallet_count = len(wallet_list)

    for i in range(int(data_num)):
        zkme_id = generate_random_lowercase_str(15)
        id, threshold_key, circuit_user_id, gender, country = result
        # 使用索引循环获取不同的钱包地址
        wallet_addr = wallet_list[i % wallet_count] if wallet_count > 0 else None
        if wallet_addr is not None:
            insert_query = f"INSERT INTO app_user_info (zkme_id, threshold_key, circuit_user_id, gender, country, mch_no, email, wallet_address, create_time, update_time, last_login_time) VALUES ('{zkme_id}', '{threshold_key}', '{circuit_user_id}', '{gender}', '{country}', 'M2024101669695518404906858616865', '{zkme_id}@test.com', '{wallet_addr}', '{current_time}', '{current_time}', '{current_time}');"
            insert_queries.append(insert_query)
            insert_query = f"INSERT INTO sys_contract_transaction_record (zkme_id, wallet_address, mch_no, blockchain, contract_name, operator_type, server_name) VALUES ('{zkme_id}', '{wallet_addr}', 'M2024101669695518404906858616865', 'Polygon_Mainnet', 'polygon_zkme_main', 'mint_sbt', 'popup');"
            insert_queries.append(insert_query)
            # insert_query = f"INSERT INTO sys_contract_transaction_record (zkme_id, wallet_address, mch_no, blockchain, contract_name, operator_type, server_name) VALUES ('{zkme_id}', '{wallet_addr}', 'M2023081104770043978725692078321', 'Polygon Amoy Testnet', 'polygon_zkme_amoy', 'set_data', 'popup');"
            # insert_queries.append(insert_query)
            # insert_query = f"INSERT INTO sys_contract_transaction_record (zkme_id, wallet_address, mch_no, blockchain, contract_name, operator_type, server_name) VALUES ('{zkme_id}', '{wallet_addr}', 'M2023081104770043978725692078321', 'Polygon_Mainnet', 'polygon_assets_main', 'mint_sbt', 'popup');"
            # insert_queries.append(insert_query)
            # insert_query = f"INSERT INTO sys_contract_transaction_record (zkme_id, wallet_address, mch_no, blockchain, contract_name, operator_type, server_name) VALUES ('{zkme_id}', '{wallet_addr}', 'M2023081104770043978725692078321', 'ZetaChain Athens3 Testnet', 'zeta_assets', 'set_data', 'popup');"
            # insert_queries.append(insert_query)
        else:
            print("No more available items in evm_map.")
            break

    batch_insert_query = "\n".join(insert_queries)

    # 执行多个 insert 语句
    cursor.execute(batch_insert_query)

    # 提交更改
    connection.commit()

    # 关闭游标
    cursor.close()


def main(data_num):
    num = data_num
    # 生成钱包地址
    save_wallet_address(num)
    # if len(sys.argv) > 1:
    #     data_num = sys.argv[1]

    # 连接数据库
    connection = connect_to_database()

    set_user_data(connection, num)

    # 关闭数据库连接
    connection.close()

    print("[info]insert success")


def generate_wallets(num_wallets):
    '''生成指定数量的钱包地址'''
    wallets = []
    for i in range(num_wallets):
        private_key = Account.create().key.hex()
        wallet = {
            'private_key': private_key,
            'address': Account.from_key(private_key).address
        }
        wallets.append(wallet)
    return wallets


def generate_public_key():
    '''生成公钥'''
    # 生成一个随机的私钥
    private_key_hex = secrets.token_hex(32)
    # 将私钥转换为32字节的形式
    decoder = codecs.getdecoder("hex_codec")
    private_key_bytes = decoder(private_key_hex)[0]
    # 使用eth-keys库生成公钥
    private_key = keys.PrivateKey(private_key_bytes)
    public_key = private_key.public_key.to_compressed_bytes().hex()
    print("Private Key:", private_key_hex)
    print("Public Key:", public_key)
    return public_key


def save_wallet_address(num_wallets=1):
    '''保存钱包地址'''
    # 生成钱包地址
    num_wallets = num_wallets
    wallets = generate_wallets(num_wallets)
    # # 创建Excel工作簿
    # workbook = Workbook()
    # # 选择活动工作表
    # worksheet = workbook.active
    # # 写入表头
    # worksheet['A1'] = 'Private Key'
    # worksheet['B1'] = 'Address'
    # # 写入钱包地址信息
    # for i, wallet in enumerate(wallets):
    #     row = i + 2
    #     worksheet.cell(row=row, column=1, value=wallet['private_key'])
    #     worksheet.cell(row=row, column=2, value=wallet['address'])
    # # 保存Excel文件
    # workbook.save('D:/wallet_address.xlsx')
    # 将钱包地址转换为JSON格式
    wallet_dict = {}
    for wallet in wallets:
        wallet_dict[wallet['address']] = 1
    # 将JSON字符串保存到文件
    # path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cur_path = os.getcwd()
    print(cur_path)
    with open(cur_path + '/evm1.json', 'w') as f:
        json.dump(wallet_dict, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main(200)
    a= True
    # current_directory = os.path.dirname(__file__)
    # print(current_directory)
    # path = os.path.join(current_directory, 'evm1.json')
    # print(path)