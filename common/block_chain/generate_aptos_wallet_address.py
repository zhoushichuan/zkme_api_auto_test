import sys
from aiohttp import Payload
from mnemonic import Mnemonic

from common.block_chain.util import PublicKeyUtils

from aptos_sdk.account import Account
from aptos_sdk.async_client import RestClient,FaucetClient


def generate_aptos_wallet_address():
    '''生成aptos钱包地址'''
    mnemonic = Mnemonic('english').generate()
    # mnemonic_bob = Mnemonic('english').generate()

    # print(f'mnemonic_alice is: {mnemonic}')
    # print(f'mnemonic_bob is: {mnemonic_bob}')

    pt = PublicKeyUtils(mnemonic)
    # pt_bob = PublicKeyUtils(mnemonic_bob)

    alice = Account.load_key(pt.private_key.hex())
    address = alice.address()
    private_key = '0x'+pt.private_key.hex()
    # bob = Account.load_key(pt_bob.private_key.hex())
    print("\n=== Addresses ===")
    print(f"aptos wallet_address: {address}",type(address))
    print(f"public_key: {alice.public_key()}")
    print(f"private_key: {private_key}")
    # print(f"Bob addresss: {bob.address()}")
    # print(f"Bob public_key: {bob.public_key()}")
    # print(f"Bob private_key: 0x{bob.private_key.hex()}")
    return {'wallet_address':str(address),'private_key':str(private_key)}
if __name__=='__main__':
    add = generate_aptos_wallet_address().get('wallet_address')
    print(add)