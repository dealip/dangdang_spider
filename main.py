import os
import logging
from logging.handlers import RotatingFileHandler
from config.config import DD_SERCH_URL
from core.db_handler import MySQL_Handler
from core.operation import Operation, get_browser_driver
from core.parser import Dangdang_parser


# ================日志配置=====================
def setup_logging():
    """配置日志：输出到文件+控制台"""
    # 创建日志目录
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # 日志格式
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    # 日志文件配置(文件大小3MB,保留3个备份)
    file_handler = RotatingFileHandler(
        os.path.join(log_dir, "dangdang_spider.log"),
        maxBytes=3 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(log_format))
    # 控制台配置
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format))

    # 全局日志配置
    logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])


def main():
    # 初始化日志
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("开始运行当当网商品爬虫")

    # 1. 用户交互
    print("=====当当网商品爬虫=====")
    keyword = input("请输入要搜索的书本关键词：").strip()
    if not keyword:
        logger.error("用户未输入关键词")
        return
    try:
        # 2. 初始化核心组件
        driver = get_browser_driver()
        operation = Operation(driver)
        parser = Dangdang_parser()
        db_handler = MySQL_Handler()

        # 3. 打开网页并搜索
        logger.info(f"正在搜索关键词：{keyword}")
        driver.get(DD_SERCH_URL)

        # 4. 搜索商品
        search_result = operation.search(keyword)
        if not search_result:
            logger.error("搜索失败")
            return

        # 5. 获取页面HTML
        html = operation.get_dynamic_data(driver.current_url)
        if not html:
            logger.error("获取页面数据失败")
            return

        # 6. 解析商品数据
        good_lists = parser.parse_books(html)
        if not good_lists:
            logger.error("未解析到任何商品信息")
            return

        logger.info(f"成功解析到{len(good_lists)}条商品信息")

        # 7. 存储到数据库
        # 是否需要重建表（用于表结构更新）
        recreate_table = (
            input("是否需要重建表（y/n，用于更新表结构）：").strip().lower() == "y"
        )
        # 是否需要导出数据库
        need_export = input("是否需要导出数据库（y/n）：").strip().lower() == "y"
        if need_export:
            export_format = (
                input("请输入导出格式（csv/json/excel）（默认为csv）：").strip().lower()
                or "csv"
            )
            db_handler.process_goods(
                good_lists, need_export, export_format, recreate_table=recreate_table
            )
        else:
            db_handler.process_goods(good_lists, False, recreate_table=recreate_table)

        logger.info(f"成功存储{len(good_lists)}条商品信息到数据库")

        # 8. 关闭网页
        operation.close()

        # 9. 结束
        logger.info("当当网商品爬虫运行结束")
        input("按任意键结束...")
        # 10. 关闭项目
        exit(0)
    except Exception as e:
        logger.error(f"程序运行过程中发生错误：{str(e)}", exc_info=True)
        input("按任意键结束...")
        exit(1)


if __name__ == "__main__":
    main()
