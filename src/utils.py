"""
工具函数模块
提供日志配置、随机延时、User-Agent 生成等通用功能
"""

import random
import time
import logging
import coloredlogs
from pathlib import Path
from datetime import datetime
from fake_useragent import UserAgent
from typing import Tuple, List


class Logger:
    """日志管理器"""
    
    @staticmethod
    def setup(config: dict) -> logging.Logger:
        """
        配置日志系统
        
        参数:
            config: 日志配置字典（来自 settings.yaml）
        
        返回:
            配置好的 logger 对象
        """
        log_level = config.get('level', 'INFO')
        log_dir = Path(config.get('log_dir', 'logs'))
        log_to_file = config.get('log_to_file', True)
        log_to_console = config.get('log_to_console', True)
        
        # 创建日志目录
        log_dir.mkdir(exist_ok=True)
        
        # 创建 logger
        logger = logging.getLogger('CompetitorScraper')
        logger.setLevel(getattr(logging, log_level))
        
        # 清除已有的 handlers（防止重复）
        logger.handlers.clear()
        
        # 日志格式
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        # 控制台输出（彩色）
        if log_to_console:
            coloredlogs.install(
                level=log_level,
                logger=logger,
                fmt=log_format,
                field_styles={
                    'asctime': {'color': 'green'},
                    'levelname': {'color': 'cyan', 'bold': True},
                    'name': {'color': 'magenta'}
                }
            )
        
        # 文件输出
        if log_to_file:
            log_file = log_dir / f"scraper_{datetime.now().strftime('%Y%m%d')}.log"
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(getattr(logging, log_level))
            file_handler.setFormatter(logging.Formatter(log_format))
            logger.addHandler(file_handler)
        
        return logger


class RandomDelay:
    """随机延时工具"""
    
    @staticmethod
    def wait(min_sec: float, max_sec: float) -> None:
        """
        随机等待一段时间（用于反爬虫）
        
        参数:
            min_sec: 最小等待秒数
            max_sec: 最大等待秒数
        """
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)
    
    @staticmethod
    def from_config(config: dict) -> None:
        """从配置文件读取延时范围并等待"""
        delay_range = config.get('scraper', {}).get('anti_detection', {}).get('random_delay_range', [1, 3])
        RandomDelay.wait(delay_range[0], delay_range[1])


class UserAgentRotator:
    """User-Agent 轮换器"""
    
    def __init__(self):
        """初始化 User-Agent 生成器"""
        try:
            self.ua = UserAgent()
        except Exception:
            # 如果 fake-useragent 库出问题，使用备用列表
            self.ua = None
            self.fallback_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            ]
    
    def get_random_agent(self) -> str:
        """
        获取一个随机的 User-Agent
        
        返回:
            User-Agent 字符串
        """
        if self.ua:
            try:
                return self.ua.random
            except Exception:
                pass
        return random.choice(self.fallback_agents)


class FileNameGenerator:
    """文件名生成器"""
    
    @staticmethod
    def generate(keyword: str, template: str = "{keyword}_{timestamp}") -> str:
        """
        根据模板生成文件名
        
        参数:
            keyword: 搜索关键词
            template: 文件名模板
        
        返回:
            生成的文件名（不含扩展名）
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = template.format(
            keyword=keyword.replace(' ', '_').lower(),
            timestamp=timestamp
        )
        return filename
    
    @staticmethod
    def sanitize(filename: str) -> str:
        """
        清理文件名中的非法字符
        
        参数:
            filename: 原始文件名
        
        返回:
            清理后的文件名
        """
        invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename


class RetryHelper:
    """重试辅助工具"""
    
    @staticmethod
    def retry_with_backoff(func, max_attempts: int = 3, backoff_multiplier: float = 2, logger=None):
        """
        使用指数退避策略重试函数
        
        参数:
            func: 要执行的函数
            max_attempts: 最大重试次数
            backoff_multiplier: 退避倍数
            logger: 日志记录器
        
        返回:
            函数执行结果
        """
        attempt = 0
        while attempt < max_attempts:
            try:
                return func()
            except Exception as e:
                attempt += 1
                if attempt >= max_attempts:
                    if logger:
                        logger.error(f"重试 {max_attempts} 次后仍失败: {str(e)}")
                    raise
                
                wait_time = backoff_multiplier ** attempt
                if logger:
                    logger.warning(f"第 {attempt} 次尝试失败，{wait_time}秒后重试: {str(e)}")
                time.sleep(wait_time)


def format_number(num_str: str) -> int:
    """
    将字符串数字转换为整数（处理 K, M, B 等单位）
    
    例如: "1.5K" -> 1500, "2M" -> 2000000
    
    参数:
        num_str: 数字字符串
    
    返回:
        整数
    """
    if not num_str or num_str == 'N/A':
        return 0
    
    num_str = num_str.strip().upper().replace(',', '').replace('+', '')
    
    multipliers = {
        'K': 1000,
        'M': 1000000,
        'B': 1000000000,
        '万': 10000,
        '亿': 100000000
    }
    
    for suffix, multiplier in multipliers.items():
        if suffix in num_str:
            try:
                number = float(num_str.replace(suffix, ''))
                return int(number * multiplier)
            except ValueError:
                return 0
    
    try:
        return int(float(num_str))
    except ValueError:
        return 0


def validate_config(config: dict) -> bool:
    """
    验证配置文件的完整性
    
    参数:
        config: 配置字典
    
    返回:
        是否通过验证
    """
    required_keys = ['target', 'search', 'scraper', 'storage']
    
    for key in required_keys:
        if key not in config:
            raise ValueError(f"配置文件缺少必需的字段: {key}")
    
    # 验证关键词不为空
    if not config['search'].get('keywords'):
        raise ValueError("至少需要配置一个搜索关键词")
    
    return True

