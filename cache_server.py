import threading
import socket
import json
import time

# 读取配置文件
with open("config.json",'r') as f:
    config = json.load(f)

ip = config['listen']['ip']
port = config['listen']['port']
max_wait = config['listen']['max_wait']
coding_format = config["coding_format"]

server = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)# 创建流式TCP连接套字对象
server.bind((ip,port))

# 缓存单
cache:dict = {}

print("缓存服务开启")

# 转换为dict对象并做初步错误处理
def process_data(result) -> dict:
    try:
        data = json.loads(result.decode(coding_format))
        data["code"] = 200
        return data
    except Exception as e:
        return {"code":400,"message":"package broken"}

# get行为处理函数
def get(data):
    result = cache.get(data["key"]) # 取请求的键值
    if result:
        if compute_timeout(result): # 验证有效性
            return {"code":200,"data":result["value"]}

    return {"code":400,"message":"timeout"}

def compute_timeout(data_dict:dict) -> bool:
    """传入需要验证的字典，传出数据是否过期"""
    timeout_dict = data_dict.get("timeout")
    if timeout_dict: # 检验是否存在timeout字典
        if time.time() - timeout_dict["add_time"] < timeout_dict["timeout"]: # 如果现在时间减去添加时时间的差值小于有效时间，那么判定为有效
            return True
    
    return False # 其他情况均返回false

def add_timeout(timeout) -> dict:
    """为缓存添加时间标识,用于验证过期"""
    return {"add_time":time.time(),"timeout":timeout}
    
def add(data) -> dict:
    # 获取关键数据
    key = data.get("key")# 默认行为，有重复直接覆盖
    value = data.get("value")
    timeout = data.get("timeout")
    
    # 添加数据
    if key and value and timeout: # 确认3个值都存在
        result = {"value":value}
        timeout_dict = add_timeout(timeout)
        result["timeout"] = timeout_dict
        cache[key] = result
        return {"code":200}
    else:
        return {"code":400,"message":"缺少参数"}

def remove(data):
    key = data.get("key")
    if key: # 检查格式是否完整
        cache_key = cache.get(key)
        if cache_key: # 检查目标键值是否存在
            del cache[key] # 删除目标键值对
        return {"code":200} # 无论目标键值对是否存在，只要包格式完整，均返回200
    return {"code":400,"message":"缺少参数key"}


def send(data:dict,addr):
    data_str = json.dumps(data).encode(coding_format) # 编码数据为网络格式
    server.sendto(data_str,addr)


def GC():
    """GC过期检查"""
    while True:
        kill_list = []
        # 扫描
        for k,v in list(cache.items()): # 浅拷贝保守一波
            timeout_dict = v.get("timeout")
            if timeout_dict: # 检查是否存在
                if not compute_timeout(v):
                    kill_list.append(k)
        # 清除
        for i in kill_list:
            remove({"key":i}) # 模拟网络请求格式
        
        time.sleep(60)

GC_thread = threading.Thread(target=GC,daemon=True)
GC_thread.start()


def main():
    result = {} # 定义返回字典
    net_data,addr = server.recvfrom(1024)
    data = process_data(net_data) # 处理数据
    if data["code"] == 400:
        print("包体损坏！")
        result = data
    else:
        action = data["action"]
        if action == "GET":
            result = get(data)
        elif action == "REMOVE":
            result = remove(data)
        elif action == "ADD":
            result = add(data)

    print(cache)
    send(result,addr)    

while True:
    try:
        main()
    except Exception as e:
        print(f"出现错误:{e}")
