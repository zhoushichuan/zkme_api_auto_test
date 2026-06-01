import hashlib

import aptc
from eth_account import Account
from openpyxl import Workbook
import json
import codecs
import secrets
from eth_keys import keys
# from base58 import b58encode_check
from ecdsa import SECP256k1, SigningKey
from hashlib import sha3_256, sha256
import binascii
from cosmospy import BIP32DerivationError, seed_to_privkey, privkey_to_pubkey, pubkey_to_address, privkey_to_address
from cosmospy.typing import Wallet
import mnemonic
import tqdm
from tonsdk.contract.wallet import Wallets, WalletVersionEnum
from solders.keypair import Keypair
# import sys
# from aiohttp import Payload
# from mnemonic import Mnemonic
#
# from common.block_chain.util import PublicKeyUtils
#
# from aptos_sdk.account import Account
# from aptos_sdk.async_client import RestClient,FaucetClient
#
#
# def generate_aptos_wallet_address():
#     '''生成aptos钱包地址'''
#     mnemonic = Mnemonic('english').generate()
#     # mnemonic_bob = Mnemonic('english').generate()
#
#     print(f'mnemonic_alice is: {mnemonic}')
#     # print(f'mnemonic_bob is: {mnemonic_bob}')
#
#     pt = PublicKeyUtils(mnemonic)
#     # pt_bob = PublicKeyUtils(mnemonic_bob)
#
#
#     alice = Account.load_key(pt.private_key.hex())
#     # bob = Account.load_key(pt_bob.private_key.hex())
#
#     print("\n=== Addresses ===")
#     print(f"aptos addresss: {alice.address()}")
#     print(f"public_key: {alice.public_key()}")
#     print(f"private_key: 0x{pt.private_key.hex()}")
#     # print(f"Bob addresss: {bob.address()}")
#     # print(f"Bob public_key: {bob.public_key()}")
#     # print(f"Bob private_key: 0x{bob.private_key.hex()}")
def generate_wallets(num_wallets=1):
    '''生成指定数量的evm钱包地址'''
    wallets = []
    for i in range(num_wallets):
        private_key = Account.create().key.hex()
        wallet = {
            'private_key': private_key,
            'address': Account.from_key(private_key).address
        }
        wallets.append(wallet)
        print('private_key',wallets[i].get('private_key'))
    print('wallets',wallets,len(wallets[0].get('address')))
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
    # print("Private Key:", private_key)
    print("Public  Key:", public_key,type(public_key))
    return public_key
# def generate_private_key():
#     '''生成私钥'''
#     # 生成一个随机的私钥
#     private_key_hex = secrets.token_hex(32)
#     # 将私钥转换为32字节的形式
#     decoder = codecs.getdecoder("hex_codec")
#     private_key_bytes = decoder(private_key_hex)[0]
#     # 使用eth-keys库生成私钥
#     private_key = keys.PrivateKey(private_key_bytes)
#     print("Private Key:", private_key)
#     print("Private Key:", private_key_hex)
#     return private_key_hex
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
    workbook.save('D:/wallet_address.xlsx')
    # 将钱包地址转换为JSON格式
    wallet_dict = {}
    for wallet in wallets:
        wallet_dict[wallet['address']] = 1
    # 将JSON字符串保存到文件
    with open('D:/wallet_address.json', 'w') as f:
        json.dump(wallet_dict, f)


def generate_eth_address():
    '''生成evm钱包地址'''
    # 生成一个新的私钥
    sk = SigningKey.generate(curve=SECP256k1)
    # 获取私钥对应的公钥
    pk = sk.get_verifying_key()

    # 将公钥转换为二进制格式（不包含前缀0x）
    public_key_bytes = pk.to_string().hex()

    # 计算公钥的Keccak-256哈希
    hashed_public_key = sha3_256(bytes.fromhex(public_key_bytes)).hexdigest()

    # 取哈希值的最后40个十六进制字符作为以太坊地址
    eth_address = hashed_public_key[-40:]
    eth_address_hex = '0x' + eth_address
    # print('sk_str',sk_str)
    print('eth_address_hex', eth_address_hex,len(eth_address_hex))

    return eth_address_hex




def generate_cosmos_wallet_sei(*, path: str = "m/44'/118'/0'/0/0", hrp: str = "sei") -> Wallet:
    # 12字註記詞設定128，24字設定256
    while True:
        phrase = mnemonic.Mnemonic(language="english").generate(strength=128)
        try:
            privkey = seed_to_privkey(phrase, path=path)
            # 使用binascii.b2a_hex()转换为十六进制表示的字节串
            hex_data = binascii.b2a_hex(privkey)

            # 将十六进制表示的字节串转换为普通字符串
            hex_str = hex_data.decode('utf-8')
            print('nei privkey',hex_str)
            break
        except BIP32DerivationError:
            pass
    pubkey = privkey_to_pubkey(privkey)
    address = pubkey_to_address(pubkey, hrp=hrp)
    print('sei钱包地址:',address,len(address))
    return {
        "seed": phrase,
        "derivation_path": path,
        "private_key": privkey,
        "public_key": pubkey,
        "address": address,
    }
def generate_cosmos_wallet_neutron(*, path: str = "m/44'/118'/0'/0/0", hrp: str = "neutron") -> Wallet:
    # 12字註記詞設定128，24字設定256
    while True:
        phrase = mnemonic.Mnemonic(language="english").generate(strength=128)
        try:
            privkey = seed_to_privkey(phrase, path=path)
            # 使用binascii.b2a_hex()转换为十六进制表示的字节串
            hex_data = binascii.b2a_hex(privkey)
            # 将十六进制表示的字节串转换为普通字符串
            hex_str = hex_data.decode('utf-8')
            print('neutron privkey',hex_str)
            break
        except BIP32DerivationError:
            pass
    pubkey = privkey_to_pubkey(privkey)
    address = pubkey_to_address(pubkey, hrp=hrp)
    print('neutron钱包地址:',address,len(address))
    return {
        "seed": phrase,
        "derivation_path": path,
        "private_key": privkey,
        "public_key": pubkey,
        "address": address,
    }
def generate_cosmos_wallet_ton(*, path: str = "m/44'/118'/0'/0/0", hrp: str = "ton") -> Wallet:
    # 12字註記詞設定128，24字設定256
    while True:
        phrase = mnemonic.Mnemonic(language="english").generate(strength=128)
        try:
            privkey = seed_to_privkey(phrase, path=path)
            # 使用binascii.b2a_hex()转换为十六进制表示的字节串
            hex_data = binascii.b2a_hex(privkey)
            # 将十六进制表示的字节串转换为普通字符串
            hex_str = hex_data.decode('utf-8')
            print('neutron privkey',hex_str)
            break
        except BIP32DerivationError:
            pass
    pubkey = privkey_to_pubkey(privkey)
    address = pubkey_to_address(pubkey, hrp=hrp)
    print('neutron钱包地址:',address,len(address))
    return {
        "seed": phrase,
        "derivation_path": path,
        "private_key": privkey,
        "public_key": pubkey,
        "address": address,
    }
def generate_wallet_for_ton(count=1):
    output = ""
    for i in tqdm.tqdm(range(count), desc="Generating wallets"):
        mnemonics, pub_k, priv_k, wallet = Wallets.create(WalletVersionEnum.v4r2, workchain=0)
        wallet_address = wallet.address.to_string(True, True, False)

        # output += "\n\n" + wallet_address + "\n" + ' '.join(mnemonics) + "\n"
    print('address', wallet_address)
    return wallet_address
def generate_wallet_for_solana(count=1):
    output = ""
    for i in tqdm.tqdm(range(count), desc="Generating wallets"):
        # 生成新的密钥对
        new_wallet = Keypair()        # 获取公钥
        public_key = new_wallet.pubkey() # 获取钱包地址
        # 获取私钥
        private_key = new_wallet.secret()
        print(f"钱包地址: {new_wallet}")
        print(f"钱包地址: {public_key}")
    return str(public_key)
if __name__=='__main__':
    generate_wallets(3)
    # generate_aptos_wallet_address()
    # generate_wallets()
    # generate_cosmos_wallet_neutron()
    # generate_aptos_wallet()
    # print('-----------',generate_cosmos_wallet_sei().get('address'))