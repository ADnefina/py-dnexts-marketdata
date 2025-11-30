import time
from utils.yml_config_util import YmlConfigUtil


print("Python job start...")
enable_proxies = YmlConfigUtil.load_bool("proxies.enable")
proxies_http = YmlConfigUtil.load_string("proxies.http")
proxies_https = YmlConfigUtil.load_string("proxies.https")
print(f"enable_proxies={ enable_proxies }")
print(f"proxies_http={ proxies_http }")
print(f"proxies_https={ proxies_https }")

time.sleep(5)  # 模拟执行耗时
print("Python job done.")
