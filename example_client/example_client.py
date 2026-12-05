import socket
import json

# 读取配置文件
with open("config.json",'r') as f:
    config = json.load(f)['net']

ip = config['ip']
port = config['port']
timeout = config['timeout']
cache_timeout = config['cache_timeout']
coding_format = config["coding_format"]

class CacheClient:
    def __init__(self,ip,port,timeout,cache_timeout,net_coding):
        self.client = socket.socket(socket.AF_INET,socket.SOCK_DGRAM) # 创建UDP通信
        self.server_addr = (ip,port) # 获取端口配置
        self.cache_timeout = cache_timeout
        self.net_coding = net_coding # 通信用编码

        self.client.settimeout(timeout) # 设置超时

    def _send(self,data:dict) -> dict:
        """内部方法，用于统一编码发送并接收返回数据"""
        net_package = json.dumps(data).encode(self.net_coding) # 进行一些编码
        self.client.sendto(net_package,self.server_addr) # 发送一些数据
        net_result,addr = self.client.recvfrom(1024) # 接收一些数据
        result = json.loads(net_result.decode(self.net_coding)) # 解码一些数据
        return result

    def send_add(self,key:str,value:str) -> bool:
        """缓存服务add操作,接受2个参数,key,value,返回bool值确认添加是否成功"""
        # 数据编码发送
        data = {"action":"ADD","key":key,"value":value,"timeout":self.cache_timeout} # 构造包体
        result = self._send(data) # 发送一些数据并接收一些数据
        if result['code'] == 200:
            return True
        else:
            return False
        
    def send_get(self,key:str) -> dict:
        """接收参数key,返回查询结果"""
        data = {"action":"GET","key":key}
        result = self._send(data)
        return result
    
    def send_remove(self,key:str) -> bool:
        """接受一个参数key,删除参数key的缓存"""
        data = {"action":"REMOVE","key":key}
        result = self._send(data)
        if result['code'] == 200:
            return True
        else:
            return False
cache_client = CacheClient(ip,port,timeout,cache_timeout,coding_format)

# 默认有效期600秒
timeout = 600

while True:
    result = {}
    action = input("请选择目标行为:\n1.GET\n2.ADD\n3.REMOVE")
    key = input("请输入键:")
    if action == "1":
        result = cache_client.send_get(key)
    elif action == "2":
        value = input("请输入值:")
        result = cache_client.send_add(key,value)
    elif action == "3":
        result = cache_client.send_remove(key)
    
    print(f"\n接收返回结果:{result}")