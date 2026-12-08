import json
import time
import socket

class CacheClient:
    """客户端类"""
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

class CacheServer:
    """服务端类"""
    def __init__(self,ip:str,port:int,coding_format:str):
        self.server = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.server.bind((ip,port))
        
        self.coding_format = coding_format
        self.cache = {}

    def _process_data(self,data):
            """将网络包转换为dict对象"""
            result = json.loads(data.decode(self.coding_format))
            result["code"] = 200
            return result

    def _compute_timeout(self,data_dict:dict) -> bool:
        """传入需要验证的字典，传出数据是否过期"""
        timeout_dict = data_dict.get("timeout")
        if timeout_dict: # 检验是否存在timeout字典
            if time.time() - timeout_dict["add_time"] < timeout_dict["timeout"]: # 如果现在时间减去添加时时间的差值小于有效时间，那么判定为有效
                return True
        
        return False # 其他情况均返回false

    def _add_timeout(self,timeout) -> dict:
        """为缓存添加时间标识,用于验证过期"""
        return {"add_time":time.time(),"timeout":timeout}

    def get(self,data):
        """get行为处理函数"""
        key = data.get('key') # 读取请求的值
        if not key:
            return {"code":400,"message":"bad request"}
        result = self.cache.get(key) # 从缓存中取
        if not result:
            return {"code":400,"message":"no value"}
        
        if self._compute_timeout(result): # 验证有效性
            return {"code":200,"data":result["value"]}
        else:
            return {"code":400,"message":"timeout"}

    def add(self,data) -> dict:
        # 获取关键数据
        key = data.get("key")# 默认行为，有重复直接覆盖
        value = data.get("value")
        timeout = data.get("timeout")
        
        # 添加数据
        if key and value and timeout: # 确认3个值都存在
            result = {"value":value}
            timeout_dict = self._add_timeout(timeout)
            result["timeout"] = timeout_dict
            self.cache[key] = result
            return {"code":200}
        else:
            return {"code":400,"message":"缺少参数"}

    def remove(self,data):
        key = data.get("key")
        if key: # 检查格式是否完整
            cache_key = self.cache.get(key)
            if cache_key: # 检查目标键值是否存在
                del self.cache[key] # 删除目标键值对
            return {"code":200} # 无论目标键值对是否存在，只要包格式完整，均返回200
        return {"code":400,"message":"缺少参数key"}

    def send(self,data:dict,addr):
        data_str = json.dumps(data).encode(self.coding_format) # 编码数据为网络格式
        self.server.sendto(data_str,addr)