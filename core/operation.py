import sys
import logging
import random
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import time
from config.config import CHROME_BINARY_PATH

logger = logging.getLogger(__name__)


def get_chrome_driver():
    # 从环境变量获取Chrome二进制路径
    """获取自动适配版本的Chrome驱动，无需手动配置"""
    # 配置Chrome选项（可选，增加稳定性）
    chrome_options = Options()
    # 如果没有指定Chrome二进制路径，则使用默认路径
    if not CHROME_BINARY_PATH:
        chrome_options.binary_location = (
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        )
    else:
        chrome_options.binary_location = CHROME_BINARY_PATH
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--log-level=3")
    # 解决兼容性问题
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    # 禁用GPU
    chrome_options.add_argument("--disable-gpu")
    # 禁用图片加载（提升速度）
    chrome_options.add_argument("--blink-settings=imagesEnabled=false")
    try:
        # 自动下载匹配当前Chrome版本的驱动，并启动
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print(f"❌ 驱动初始化失败：{e}")
        print("💡 解决建议：1. 确保本地安装了Chrome浏览器；2. 升级Chrome到最新版本")
        return None


def get_edge_driver():
    """获取自动适配版本的Edge驱动，无需手动配置"""
    from webdriver_manager.microsoft import EdgeChromiumDriverManager
    from selenium.webdriver.edge.options import Options as EdgeOptinos
    from selenium.webdriver.edge.service import Service as EdgeService

    # 配置Edge选项（可选，增加稳定性）
    edge_options = EdgeOptinos()
    edge_options.add_argument("--headless=new")
    edge_options.add_argument("--log-level=3")
    # 解决兼容性问题
    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    edge_options.add_experimental_option("useAutomationExtension", False)
    # 禁用GPU
    edge_options.add_argument("--disable-gpu")
    # 禁用图片加载（提升速度）
    edge_options.add_argument("--blink-settings=imagesEnabled=false")

    service = EdgeService(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=edge_options)
    return driver


def get_browser_driver():
    """获取指定浏览器的驱动"""
    # 先尝试Chrome
    driver = get_chrome_driver()
    if driver:
        return driver
        logger.info("✅ Chrome驱动初始化成功")
    logger.error("❌ Chrome驱动初始化失败，尝试Edge...")
    try:
        driver = get_edge_driver()
        if driver:
            return driver
            logger.info("✅ Edge驱动初始化成功")
    except Exception as e:
        logger.error(f"❌ Edge驱动初始化失败：{str(e)}")

    # 两种浏览器都失败
    logger.error("❌ 两种浏览器驱动初始化均失败")
    logger.error("💡 解决建议：安装Chrome/Edge浏览器，或检查网络（驱动需联网下载）")
    sys.exit(1)


class Operation:
    """操作类：包含所有页面操作"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.session = requests.Session()

    def search(self, keyword):
        """搜索商品：根据关键词在当当网搜索"""
        # 定位搜索框
        search_box = self.wait.until(EC.presence_of_element_located((By.NAME, "key")))
        # 输入关键词
        search_box.clear()
        search_box.send_keys(keyword)
        # 提交搜索
        search_box.submit()
        time.sleep(2)
        self._simple_scroll()
        return True

    def _simple_scroll(self):
        """简单滚动"""
        for _ in range(3):
            self.driver.execute_script("window.scrollBy(0, 500)")
            time.sleep(random.uniform(0.5, 1))

    def get_dynamic_data(self, url):
        """用selenium处理需要滚动的页面"""
        try:
            self.driver.get(url)
            time.sleep(2)
            self._simple_scroll()
            # 提取页面内容
            html = self.driver.page_source
            return html
        except Exception as e:
            print(f"❌ 获取动态数据失败：{str(e)}")
            return None

    def close(self):
        """关闭浏览器驱动"""
        if self.driver:
            self.driver.quit()
