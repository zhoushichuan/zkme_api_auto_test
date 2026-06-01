# from ecdsa import SigningKey
from mnemonic import Mnemonic
from nacl.encoding import RawEncoder
from nacl.hash import blake2b



import os

from mnemonic import Mnemonic
from nacl.signing import SigningKey
from nacl.encoding import RawEncoder
from nacl.hash import blake2b
from requests import get,post
import json
import pytest

# from common.handle_yaml import get_yaml_config
# from common.http_utils import post_web, post_nest
#
# # #接口请求url
# # url = 'https://testzk-web-api.bitkinetic.com/api/checkEmail'
# # #请求头
# # headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36","Content-Type":"application/json;charset=UTF-8"}
# #请求数据
# data = {"email": "zhoushichuan@zkme.xyz"}
# #发送请求
# res = post_web(get_yaml_config('web','checkEmail'),data)
# r = res
# print(r)
#
#
# res1 = post_nest(get_yaml_config('nest','sendDigits'),data)
# r1 = res1
# print(r)



# a=1
# def test1():
#     print(a)
#
# test1()
#
#
# tinydict = {'Name': 'Zara', 'Age': 7}
# tinydict2 = {'Name': 'female' }
#
# tinydict.update(tinydict2)
# print ("Value : %s" %  tinydict)

def generate_wallet():
    mnemo = Mnemonic("english")
    seed_phrase = mnemo.generate(strength=256)  # 24 words
    seed = mnemo.to_seed(seed_phrase)
    signing_key = SigningKey(seed[:32])
    verify_key = signing_key.verify_key
    public_key_bytes = verify_key.encode(RawEncoder)
    address = blake2b(public_key_bytes, digest_size=32, encoder=RawEncoder).hex()
    wallet_private_key = signing_key.encode().hex()
    print('address:',address)
    return address, wallet_private_key, seed_phrase


import tqdm
from tonsdk.contract.wallet import Wallets, WalletVersionEnum


# Function to create wallets and save to file
def generate_wallets(count):
    output = ""
    for i in tqdm.tqdm(range(count), desc="Generating wallets"):
        mnemonics, pub_k, priv_k, wallet = Wallets.create(WalletVersionEnum.v4r2, workchain=0)
        wallet_address = wallet.address.to_string(True, True, False)

        output += "\n\n" + wallet_address + "\n" + ' '.join(mnemonics) + "\n"
    print('address',wallet_address)
    # with open("wallets.txt", "a") as f:
    #     f.write(output)


from pytoniq import LiteBalancer, WalletV4R2
import asyncio

# mnemonics = ["your", "mnemonics", "here"]

# async def main():
#     provider = LiteBalancer.from_mainnet_config(1)
#     await provider.start_up()
#
#     wallet = await WalletV4R2.from_mnemonic(provider=provider, mnemonics=mnemonics)
#
#     transfer = {
#         "destination": "DESTINATION ADDRESS HERE",    # please remember about bounceable flags
#         "amount":      int(10**9 * 0.05),             # amount sent, in nanoTON
#         "body":        "Example transfer body",       # may contain a cell; see next examples
#     }
#
#     await wallet.transfer(**transfer)
#     await provider.close_all()


if __name__=='__main__':
    generate_wallets(1)
    print(len('UQAL3BIteam_lE7_0kgJUYfiG8khEvEXBP8Q8zkibgFO7DCS'))