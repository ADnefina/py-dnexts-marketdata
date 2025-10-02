import time
from utils import YmlConfigUtil


print("Python job start...")
enable_proxies = YmlConfigUtil.load_bool(f"proxies.enable")
proxies_http = YmlConfigUtil.load_string(f"proxies.http")
proxies_https = YmlConfigUtil.load_string(f"proxies.https")
print(f"enable_proxies={ enable_proxies }")
print(f"proxies_http={ proxies_http }")
print(f"proxies_https={ proxies_https }")

time.sleep(5)  # 模拟执行耗时
print("Python job done.")
