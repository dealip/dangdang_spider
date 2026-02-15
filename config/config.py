import os
import random
from dotenv import load_dotenv
from fake_useragent import UserAgent

# 加载环境变量
load_dotenv()

# 导出数据配置
EXPORT_CONFIG = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(EXPORT_CONFIG, exist_ok=True)
# MySQL 配置
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "db": os.getenv("MYSQL_DB", "test"),
    "charset": os.getenv("MYSQL_CHARSET", "utf8mb4"),
}

# 爬虫基础配置
REQUEST_CONFIG = {
    "delay": (
        float(os.getenv("REQUEST_DELAY_MIN")),
        float(os.getenv("REQUEST_DELAY_MAX")),
    ),
    "max_retry": int(os.getenv("MAX_RETRY")),
    "timeout": int(os.getenv("REQUEST_TIMEOUT")),
}


# 随机User-Agent
def get_random_ua():
    try:
        ua = UserAgent()
        return ua.random
    except Exception:
        # 备用 User-Agent 列表
        ua_list = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0",
        ]
        return random.choice(ua_list)


# 当当网搜索 URL 模板
DD_SERCH_URL = "https://www.dangdang.com/"

# 浏览器配置
CHROME_BINARY_PATH = os.getenv("CHROME_BINARY_PATH")
