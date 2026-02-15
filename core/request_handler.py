import time
import random
import logging
import requests
from config.config import get_random_ua, REQUEST_CONFIG

# 配置日志
logger = logging.getLogger(__name__)


class RequestHandler:
    def __init__(self):
        self.session = requests.Session()
        self.delay_min, self.delay_max = REQUEST_CONFIG["delay"]
        self.max_retry = REQUEST_CONFIG["max_retry"]
        self.timeout = REQUEST_CONFIG["timeout"]

    def get(self, url, proxies=None):
        """
        发送 GET 请求，带重试、延时、随机 UA
        :param url: 请求 URL
        :param proxies: 代理配置
        :return: 响应对象 / None
        """
        # 模拟人工延时
        time.sleep(random.uniform(self.delay_min, self.delay_max))

        headers = {
            "User-Agent": get_random_ua(),
        }

        for retry in range(self.max_retry):
            try:
                response = self.session.get(
                    url, headers=headers, proxies=proxies, timeout=self.timeout
                )
                response.raise_for_status()  # 抛出HTTP错误
                response.encoding = "utf-8"
                logger.info(f"请求成功，URL：{url}（重试次数：{retry}）")
                return response
            except requests.exceptions.RequestException as e:
                logger.warning(
                    f"请求失败，URL：{url}，错误信息：{e}，重试次数：{retry + 1}/{self.max_retry}"
                )
                time.sleep(random.uniform(3, 6))  # 失败后延时更长

        logger.error(f"多次请求{url}失败，已重试{self.max_retry}次")
        return None

        def close(self):
            """
            关闭会话
            """
            self.session.close()
