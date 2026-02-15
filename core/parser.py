import logging
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class Dangdang_parser:

    # 私有方法1：：通用提取标签属性（适配title/href等）
    @staticmethod
    def _get_tag_attr(item, selector, attr_name, default="暂无信息"):
        """
        私有方法1：：通用提取标签属性（适配title/href等）
        :param item: 商品项（BeautifulSoup 元素）
        :param selector: CSS 选择器
        :param attr_name: 属性名（如"title","href"等）
        :param default: 默认值（未找到时返回）
        :return: 属性值（或默认值）
        """
        tag = item.select_one(selector)
        return tag.get(attr_name, default) if tag else default

    # 私有方法2：：提取纯净价格（处理"¥"和空）
    @staticmethod
    def _get_price_text(item, selector, default=-1):
        """
        私有方法2：：提取纯净价格（处理"¥"和空）
        :param item: 商品项（BeautifulSoup 元素）
        :param selector: CSS 选择器
        :param default: 默认值（未找到时返回）
        :return: 价格数值（或默认值）
        """
        tag = item.select_one(selector)
        if not tag:
            return default
        price_str = tag.get_text(strip=True).replace("¥", "")
        return price_str if price_str else default

    # 私有方法3：：通用提取文本
    @staticmethod
    def _get_tag_text(item, selector, default="暂无信息"):
        """
        私有方法3：：通用提取文本
        :param item: 商品项（BeautifulSoup 元素）
        :param selector: CSS 选择器
        :param default: 默认值（未找到时返回）
        :return: 文本内容（或默认值）
        """
        tag = item.select_one(selector)
        return tag.get_text(strip=True) if tag else default

    # 解析商品列表页
    @staticmethod
    def parse_books(html):
        """
        解析当当商品列表页
        :param html: 页面HTML 文本
        :return: 商品列表
        """
        if not html:
            logger.error("解析失败：HTML 为空")
            return []

        soup = BeautifulSoup(html, "html.parser")
        goods_list = []
        ul = soup.select_one(".bigimg")
        if not ul:
            logger.error("解析失败：未找到商品列表容器")
            return []
        # 遍历商品项
        for item in ul.select("li"):
            # 提取商品信息：
            try:
                # 书名：
                title = Dangdang_parser._get_tag_attr(
                    item, "a[class='pic']", "title", "暂无书名"
                )
                # 作者：
                author = Dangdang_parser._get_tag_text(
                    item, "a[name='itemlist-author']", "无作者"
                )
                # 现价：
                price = Dangdang_parser._get_price_text(
                    item, "span[class='search_now_price']", -1
                )
                # 电子书的价格：
                ebook_price = Dangdang_parser._get_price_text(
                    item, "a[class='search_e_price'] i", -1
                )
                # 详细介绍：
                detail = Dangdang_parser._get_tag_text(
                    item, "p[class='detail']", "无详细介绍"
                )
                # 商品链接：
                link = Dangdang_parser._get_tag_attr(
                    item, "a[class='pic']", "href", None
                )
                # 将数据组织为字典
                goods_info = {
                    "title": title,
                    "author": author,
                    "price": price,
                    "ebook_price": ebook_price,
                    "detail": detail,
                    "link": link,
                }
                goods_list.append(goods_info)
                logger.info(f"已解析{len(goods_list)}条商品信息")

            except Exception as e:
                logger.error(f"解析商品信息失败：{e}")
                continue

        return goods_list
