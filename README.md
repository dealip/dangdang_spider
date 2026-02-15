# 当当网商品爬虫

一个基于Python的当当网商品信息爬虫，支持自动化搜索、数据解析、数据库存储和多格式导出。

## 功能特性

- 🕷️ **自动化爬取**：使用Selenium自动化浏览器，模拟真实用户操作
- 📊 **数据解析**：基于BeautifulSoup的高效HTML解析
- 💾 **数据存储**：支持MySQL数据库存储，自动创建数据库和表
- 📤 **多格式导出**：支持CSV、JSON、Excel三种格式导出
- 🔄 **智能重试**：内置请求重试机制，提高爬取成功率
- 🎭 **随机UA**：自动切换User-Agent，避免反爬
- 📝 **日志记录**：完善的日志系统，记录运行状态和错误信息
- ⚙️ **灵活配置**：通过环境变量配置数据库和爬虫参数

## 环境要求

- Python 3.8+
- MySQL 5.7+
- Chrome 或 Edge 浏览器

## 安装步骤

### 1. 克隆项目

```bash
git clone <项目地址>
cd dangdang_spider
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env` 文件并根据实际情况修改配置：

```env
# MySQL 配置
MYSQL_HOST = localhost
MYSQL_PORT = 3306
MYSQL_USER = root
MYSQL_PASSWORD = 你的密码
MYSQL_DB = dangdang_goods
MYSQL_CHARSET = utf8mb4

# 爬虫配置
REQUEST_DELAY_MIN = 1
REQUEST_DELAY_MAX = 3
REQUEST_TIMEOUT = 10
MAX_RETRY = 3

# 浏览器配置（可选）
CHROME_BINARY_PATH = E:\Google\Chrome\Application\chrome.exe
```

### 4. 配置MySQL

确保MySQL服务已启动，并使用 `.env` 文件中配置的用户名和密码。

## 使用方法

### 运行爬虫

```bash
python main.py
```

### 交互流程

1. 输入要搜索的书本关键词
2. 程序自动搜索并解析商品信息
3. 选择是否需要重建表（用于更新表结构）
4. 选择是否需要导出数据
5. 如果选择导出，选择导出格式（csv/json/excel）

### 示例

```
=====当当网商品爬虫=====
请输入要搜索的书本关键词：Python编程
是否需要重建表（y/n，用于更新表结构）：n
是否需要导出数据库（y/n）：y
请输入导出格式（csv/json/excel）（默认为csv）：excel
```

## 项目结构

```
dangdang_spider/
├── config/                 # 配置模块
│   ├── __init__.py
│   └── config.py          # 配置文件（数据库、爬虫参数）
├── core/                   # 核心功能模块
│   ├── __init__.py
│   ├── request_handler.py # 请求处理器
│   ├── parser.py          # HTML解析器
│   ├── operation.py       # 浏览器操作类
│   ├── db_handler.py      # 数据库处理器
│   └── exporters.py       # 数据导出器
├── data/                   # 数据导出目录
│   ├── dangdang_goods_export.csv
│   ├── dangdang_goods_export.json
│   └── dangdang_goods_export.xlsx
├── logs/                   # 日志目录
│   └── dangdang_spider.log
├── .env                    # 环境变量配置
├── .flake8                # 代码风格检查配置
├── .gitignore
├── main.py                # 主程序入口
├── requirements.txt       # 依赖列表
├── run_check.py          # 代码检查脚本
└── README.md             # 项目说明文档
```

## 核心模块说明

### main.py
主程序入口，负责初始化日志、用户交互、协调各模块工作。

### config/config.py
配置管理模块，加载环境变量，提供数据库配置、爬虫参数、随机UA等。

### core/operation.py
浏览器操作类，使用Selenium实现自动化搜索、页面滚动、动态数据获取。

### core/parser.py
HTML解析器，基于BeautifulSoup解析当当网商品列表页，提取商品信息。

### core/db_handler.py
数据库处理器，负责MySQL连接、表创建、数据插入、数据导出等操作。

### core/exporters.py
数据导出器，支持CSV、JSON、Excel三种格式的数据导出。

## 数据字段

爬取的商品数据包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| title | VARCHAR(255) | 书名 |
| author | VARCHAR(50) | 作者 |
| price | DECIMAL(6,2) | 现价 |
| ebook_price | DECIMAL(6,2) | 电子书价格 |
| detail | TEXT | 商品详情 |
| link | VARCHAR(500) | 商品链接 |
| created_at | TIMESTAMP | 记录创建时间 |

## 代码质量检查

项目包含代码质量检查脚本，运行以下命令：

```bash
python run_check.py
```

该脚本会自动执行：
- flake8 代码风格检查
- autoflake 移除未使用的导入和变量
- black 代码格式化
- flake8 再次检查确保格式化后代码符合规范

## 注意事项

1. **浏览器驱动**：首次运行时会自动下载匹配的Chrome/Edge驱动，需要联网
2. **反爬机制**：程序已内置延时和随机UA，但建议不要频繁请求
3. **数据库权限**：确保MySQL用户有创建数据库和表的权限
4. **数据备份**：重建表会删除原有数据，请谨慎操作
5. **网络连接**：需要稳定的网络连接访问当当网

## 常见问题

### 1. 驱动初始化失败
确保已安装Chrome或Edge浏览器，并升级到最新版本。

### 2. MySQL连接失败
检查 `.env` 文件中的数据库配置是否正确，确保MySQL服务已启动。

### 3. 没有解析到商品信息
可能是网络问题或当当网页面结构变化，查看日志文件获取详细错误信息。

### 4. 导出失败
检查 `data` 目录是否有写入权限。

## 技术栈

- **Selenium**：浏览器自动化
- **BeautifulSoup4**：HTML解析
- **PyMySQL**：MySQL数据库操作
- **Requests**：HTTP请求
- **Fake-UserAgent**：随机User-Agent
- **OpenPyXL**：Excel文件操作
- **Python-dotenv**：环境变量管理

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请提交Issue或联系项目维护者。
