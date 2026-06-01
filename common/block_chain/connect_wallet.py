
def connect_property_wallet():
    '''连接资产钱包'''
    #请求data
    data = {"method":"eth_call","params":[{"to":"0xcbbc8a347dc5916d056c0d14dd91f4c2e0480e4d","data":"0x19648d8800000000000000000000000043d490d1ef2985974731878a2a43ef6153bd13df0000000000000000000000006708137f086828b651bc0acf9600984cad906082"},"latest"],"id":1,"jsonrpc":"2.0"}
    # post_block_chain()




if __name__=='__main__':
    connect_property_wallet()