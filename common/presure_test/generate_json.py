from eth_account import Account
from openpyxl import Workbook
import json
import codecs
import secrets
from eth_keys import keys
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
def generate_wallets2(num_wallets):
    '''生成指定数量的钱包地址'''
    wallets = []
    for i in range(num_wallets):
        private_key = Account.create().key.hex()
        wallet = {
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
    # 创建Excel工作簿
    workbook = Workbook()
    # 选择活动工作表
    worksheet = workbook.active
    # 写入表头
    worksheet['A1'] = 'Private Key'
    worksheet['B1'] = 'Address'
    # 写入钱包地址信息
    for i, wallet in enumerate(wallets):
        row = i + 2
        worksheet.cell(row=row, column=1, value=wallet['private_key'])
        worksheet.cell(row=row, column=2, value=wallet['address'])
    # 保存Excel文件
    workbook.save('D:/wallet_address1.xlsx')
    # 将钱包地址转换为JSON格式
    wallet_dict = {}
    for wallet in wallets:
        wallet_dict[wallet['address']] = 1
    # 将JSON字符串保存到文件
    with open('D:/work1/pytest/pytest/evm1.json', 'w') as f:
        json.dump(wallet_dict, f)
def save_wallet_address2(num_wallets=1):
    '''保存wallet address+amount'''
    # 生成钱包地址
    num_wallets = num_wallets
    wallets = generate_wallets2(num_wallets)
    # 创建Excel工作簿
    workbook = Workbook()
    # 选择活动工作表
    worksheet = workbook.active
    # 写入表头
    worksheet['A1'] = 'Wallet Address'
    worksheet['B1'] = 'Amount'
    # 写入钱包地址信息
    for i, wallet in enumerate(wallets):
        row = i + 2
        worksheet.cell(row=row, column=1, value=wallet['address'])
        worksheet.cell(row=row, column=2, value=100)
    # 保存Excel文件
    workbook.save('D:/工作/token distribution/wallet_address15.xlsx')
    # 将钱包地址转换为JSON格式
    wallet_json = []
    for wallet in wallets:
        wallet_dict = {
            'Wallet Address': wallet['address'],
            'Amount': 100
        }
        wallet_json.append(wallet_dict)
    # 将JSON字符串保存到文件
    with open('D:/工作/token distribution/wallet_address15.json', 'w') as f:
        # 添加缩进和分隔符实现格式化输出
        json.dump(wallet_json, f, indent=2, separators=(',', ': '))
    print('钱包地址生成成功！！！')
if __name__=='__main__':
    save_wallet_address2(50000)