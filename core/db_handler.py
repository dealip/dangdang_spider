import logging
import pymysql
from core.exporters import DataExporter
from config.config import MYSQL_CONFIG

logger = logging.getLogger(__name__)


class MySQL_Handler:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def _connect(self):
        """
        连接MySQL 数据库（如果数据库不存在则自动创建）
        :return: None
        """
        try:
            conn = pymysql.connect(
                host=MYSQL_CONFIG["host"],
                port=MYSQL_CONFIG["port"],
                user=MYSQL_CONFIG["user"],
                password=MYSQL_CONFIG["password"],
                charset=MYSQL_CONFIG["charset"],
                cursorclass=pymysql.cursors.DictCursor,
            )
            cursor = conn.cursor()

            cursor.execute(f"SHOW DATABASES LIKE '{MYSQL_CONFIG['db']}'")
            result = cursor.fetchone()

            if not result:
                cursor.execute(
                    f"CREATE DATABASE {MYSQL_CONFIG['db']} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
                logger.info(f"数据库 {MYSQL_CONFIG['db']} 创建成功")

            cursor.close()
            conn.close()

            self.conn = pymysql.connect(
                host=MYSQL_CONFIG["host"],
                port=MYSQL_CONFIG["port"],
                user=MYSQL_CONFIG["user"],
                password=MYSQL_CONFIG["password"],
                db=MYSQL_CONFIG["db"],
                charset=MYSQL_CONFIG["charset"],
                cursorclass=pymysql.cursors.DictCursor,
            )
            self.cursor = self.conn.cursor()
            logger.info("MySQL 连接成功")
        except pymysql.MySQLError as e:
            logger.error(f"MySQL 连接失败：{str(e)}")
            raise e

    def _create_table(self):
        """
        创建商品表（如果不存在）
        :return: None
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS dangdang_goods (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '商品id',
            title VARCHAR(255) COMMENT '书名',
            author VARCHAR(50) COMMENT '作者',
            price DECIMAL(6,2) COMMENT '现价',
            ebook_price DECIMAL(6,2) COMMENT '电子书价格',
            detail TEXT COMMENT '商品详情',
            link VARCHAR(500) COMMENT '商品链接',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间'
        )
        """
        try:
            self.cursor.execute(create_table_sql)
            self.conn.commit()
            logger.info("商品表创建成功（如果不存在）")
        except pymysql.MySQLError as e:
            logger.error(f"商品表创建失败：{str(e)}")
            self.conn.rollback()
            raise e

    def _recreate_table(self):
        """
        删除并重建商品表（用于表结构更新）
        :return: None
        """
        drop_table_sql = "DROP TABLE IF EXISTS dangdang_goods"
        try:
            self.cursor.execute(drop_table_sql)
            self.conn.commit()
            logger.info("旧表已删除")
            self._create_table()
        except pymysql.MySQLError as e:
            logger.error(f"重建表失败：{str(e)}")
            self.conn.rollback()
            raise e

    def _close(self):
        """
        关闭数据库连接
        :return: None
        """
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("MySQL 连接已关闭")

    def _delete_all_data(self):
        """
        删除商品表中的所有数据
        :return: None
        """
        delete_sql = "DELETE FROM dangdang_goods"
        try:
            self.cursor.execute(delete_sql)
        except pymysql.MySQLError as e:
            logger.error(f"商品表数据删除失败：{str(e)}")
            self.conn.rollback()
            raise e

    def insert_good(self, goods_list):
        if not goods_list:
            logger.error("插入商品失败：商品信息为空")
            return

        insert_sql = """
        INSERT IGNORE INTO dangdang_goods (title, author, price, ebook_price, detail,link)
        VALUES (%s,%s,%s,%s,%s,%s)
        """
        # 构造插入数据元组
        insert_data = [
            (
                item["title"],
                item["author"],
                item["price"],
                item["ebook_price"],
                item["detail"],
                item["link"],
            )
            for item in goods_list
            if item.get("title")
            and item.get("title").strip()
            and item.get("title") != "暂无书名"
        ]

        if not insert_data:
            logger.warning(f"过滤后没有有效数据可插入，原始数据量：{len(goods_list)}")
            return

        try:
            # 每次插入前删除商品表中的旧数据
            self._delete_all_data()
            self.cursor.executemany(insert_sql, insert_data)
            self.conn.commit()
            logger.info(
                f"已经成功删除旧数据并且成功插入 {len(insert_data)} 条新的商品数据"
            )
        except pymysql.MySQLError as e:
            logger.error(f"商品数据批量插入失败：{str(e)}")
            self.conn.rollback()
            raise e

    def get_all_goods(self):
        """
        获取商品表中的所有数据
        :return: 商品数据列表（字典套列表）
        """
        if not self.conn:
            logger.error("未连接数据库，无法查询商品数据")
            return None
        try:
            select_sql = "SELECT * FROM dangdang_goods"
            self.cursor.execute(select_sql)
            data = self.cursor.fetchall()
            logger.info(f"成功查询到 {len(data)} 条商品数据")
            return data
        except Exception as e:
            logger.error(f"商品数据查询失败：{str(e)}")
            return None

    def export_data(self, export_format="csv", export_path=None):
        """
        导出商品数据到指定格式文件
        :param export_format: 导出格式（csv/json/excel）
        :param export_path: 导出路径（不传则用默认路径）
        :return: 导出结果（bool）
        """
        data = self.get_all_goods()
        if not data:
            logger.error("导出商品数据失败：商品数据为空")
            return False
        return DataExporter.export(data, export_format, export_path)

    @classmethod
    def process_goods(
        cls,
        goods_list,
        need_export=True,
        export_format="csv",
        export_path=None,
        recreate_table=False,
    ):
        """
        处理商品数据：删除重复项并插入数据库
        :param goods_list: 商品数据列表
        :param need_export: 是否需要导出（默认True）
        :param export_format: 导出格式（默认csv）
        :param export_path: 导出路径（默认None）
        :param recreate_table: 是否重建表（默认False）
        :return: None
        """
        handler = cls()
        try:
            # 内部自动执行私有方法
            handler._connect()
            if recreate_table:
                handler._recreate_table()
            else:
                handler._create_table()
            handler.insert_good(goods_list)
            if need_export:
                return handler.export_data(export_format, export_path)
        except Exception as e:
            logger.error(f"商品数据处理失败：{str(e)}", exc_info=True)
            return False
        finally:
            handler._close()
