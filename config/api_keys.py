"""
API密钥配置文件
注意：将此文件添加到.gitignore，不提交到版本控制
"""

# 财联社API（需要自行申请）
CAILIANPRESS_API_KEY = "your_cailianpress_api_key_here"
CAILIANPRESS_SECRET = "your_cailianpress_secret_here"

# 其他备用数据源配置
AKSHARE_CACHE_PATH = "./cache/akshare_data"

# 数据更新频率（秒）
DATA_UPDATE_INTERVAL = 60

# 数据源优先级
DATA_SOURCE_PRIORITY = [
    "cailianpress",  # 财联社API
    "akshare",       # AkShare库
    "manual_input"   # 手动输入
]
