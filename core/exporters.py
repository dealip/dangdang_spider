import csv
import json
import logging
from openpyxl import Workbook
import os
from decimal import Decimal
from datetime import datetime
from config.config import EXPORT_CONFIG

logger = logging.getLogger(__name__)


class DataExporter:
    """数据导出工具类，支持多种格式"""

    class DecimalEncoder(json.JSONEncoder):
        """自定义JSON编码器，处理Decimal和datetime类型"""

        def default(self, obj):
            if isinstance(obj, Decimal):
                return float(obj)
            if isinstance(obj, datetime):
                return obj.isoformat()
            return super().default(obj)

    @staticmethod
    def export_to_csv(data, export_path="dangdang.csv", encoding="utf-8-sig"):
        """导出为csv格式"""
        if not data:
            logger.warning("无数据可导出为csv")
            return False
        try:
            path = os.path.join(EXPORT_CONFIG, export_path)
            with open(path, "w", newline="", encoding=encoding) as f:
                fieldnames = data[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            logger.info(f"成功导出{len(data)}条数据到{path}")
            return True
        except Exception as e:
            logger.error(f"导出csv失败:{e}")
            return False

    @staticmethod
    def export_to_json(data, export_path="dangdang.json", encoding="utf-8-sig"):
        """导出为json格式"""
        if not data:
            logger.warning("无数据可导出为json")
            return False
        try:
            path = os.path.join(EXPORT_CONFIG, export_path)
            with open(path, "w", encoding=encoding) as f:
                json.dump(
                    data,
                    f,
                    ensure_ascii=False,
                    indent=4,
                    cls=DataExporter.DecimalEncoder,
                )
            logger.info(f"成功导出{len(data)}条数据到{path}")
            return True
        except Exception as e:
            logger.error(f"导出json失败:{e}")
            return False

    @staticmethod
    def export_to_excel(data, export_path="dangdang.xlsx"):
        """导出为excel格式"""
        if not data:
            logger.warning("无数据可导出为excel")
            return False

        try:
            path = os.path.join(EXPORT_CONFIG, export_path)
            wb = Workbook()
            ws = wb.active
            ws.title = "当当网商品数据"
            headers = list(data[0].keys())
            ws.append(headers)
            for item in data:
                ws.append(list(item.values()))
            wb.save(path)
            logger.info(f"成功导出{len(data)}条数据到{path}")
            return True
        except Exception as e:
            logger.error(f"导出excel失败:{e}")
            return False

    @classmethod
    def export(cls, data, export_format="csv", export_path=None):
        """
        统一导出入口，自动匹配格式
        :param data: 待导出的数据（列表套字典）
        :param export_format: 导出格式（csv/json/excel）
        :param export_path: 导出路径（不传则用默认路径）
        :return: 导出结果（bool）
        """
        # 默认路径
        default_path = {
            "csv": "dangdang_goods_export.csv",
            "json": "dangdang_goods_export.json",
            "excel": "dangdang_goods_export.xlsx",
        }
        export_path = export_path or default_path.get(
            export_format, "dangdang_goods_export.csv"
        )

        # 匹配导出方法
        format_map = {
            "csv": cls.export_to_csv,
            "json": cls.export_to_json,
            "excel": cls.export_to_excel,
        }
        export_method = format_map.get(export_format)
        if not export_method:
            logger.error(f"不支持的导出格式:{export_format}")
            return False
        return export_method(data, export_path)
