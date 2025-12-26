"""
数据存储模块
负责数据验证、清洗和多格式导出（CSV, Excel, JSON）
"""

import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import logging

from .utils import FileNameGenerator


class DataStorage:
    """数据存储管理器"""
    
    def __init__(self, config: dict, logger: logging.Logger):
        """
        初始化存储管理器
        
        参数:
            config: 配置字典
            logger: 日志记录器
        """
        self.config = config
        self.logger = logger
        
        # 创建存储目录
        self.raw_dir = Path(config['storage']['raw_data_dir'])
        self.processed_dir = Path(config['storage']['processed_data_dir'])
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        self.export_formats = config['storage']['export_formats']
        self.filename_template = config['storage']['filename_template']
    
    def save_raw_data(self, keyword: str, data: List[Dict]) -> Dict[str, Path]:
        """
        保存原始数据（未经处理）
        
        参数:
            keyword: 搜索关键词
            data: 插件信息列表
        
        返回:
            {格式: 文件路径} 的字典
        """
        if not data:
            self.logger.warning(f"关键词 '{keyword}' 没有数据，跳过保存")
            return {}
        
        self.logger.info(f"正在保存原始数据: {keyword} ({len(data)} 条记录)")
        
        # 生成文件名
        base_filename = FileNameGenerator.generate(keyword, self.filename_template)
        base_filename = FileNameGenerator.sanitize(base_filename)
        
        saved_files = {}
        
        # 转换为 DataFrame
        df = pd.DataFrame(data)
        
        for fmt in self.export_formats:
            try:
                if fmt.lower() == 'csv':
                    file_path = self.raw_dir / f"{base_filename}.csv"
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')
                    saved_files['csv'] = file_path
                    
                elif fmt.lower() == 'excel':
                    file_path = self.raw_dir / f"{base_filename}.xlsx"
                    df.to_excel(file_path, index=False, engine='openpyxl')
                    saved_files['excel'] = file_path
                    
                elif fmt.lower() == 'json':
                    file_path = self.raw_dir / f"{base_filename}.json"
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    saved_files['json'] = file_path
                
                self.logger.info(f"  ✓ 已保存 {fmt.upper()}: {file_path}")
                
            except Exception as e:
                self.logger.error(f"保存 {fmt} 格式失败: {str(e)}")
        
        return saved_files
    
    def save_processed_data(self, keyword: str, data: List[Dict]) -> Dict[str, Path]:
        """
        保存处理后的数据（清洗、验证后）
        
        参数:
            keyword: 搜索关键词
            data: 插件信息列表
        
        返回:
            {格式: 文件路径} 的字典
        """
        if not data:
            self.logger.warning(f"关键词 '{keyword}' 没有处理后的数据")
            return {}
        
        # 数据清洗
        cleaned_data = self.clean_data(data)
        
        # 数据验证
        validated_data = self.validate_data(cleaned_data)
        
        if not validated_data:
            self.logger.warning(f"关键词 '{keyword}' 验证后没有有效数据")
            return {}
        
        self.logger.info(f"正在保存处理后数据: {keyword} ({len(validated_data)} 条有效记录)")
        
        # 生成文件名
        base_filename = FileNameGenerator.generate(keyword, self.filename_template)
        base_filename = FileNameGenerator.sanitize(f"{base_filename}_processed")
        
        saved_files = {}
        df = pd.DataFrame(validated_data)
        
        for fmt in self.export_formats:
            try:
                if fmt.lower() == 'csv':
                    file_path = self.processed_dir / f"{base_filename}.csv"
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')
                    saved_files['csv'] = file_path
                    
                elif fmt.lower() == 'excel':
                    file_path = self.processed_dir / f"{base_filename}.xlsx"
                    df.to_excel(file_path, index=False, engine='openpyxl')
                    saved_files['excel'] = file_path
                    
                elif fmt.lower() == 'json':
                    file_path = self.processed_dir / f"{base_filename}.json"
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(validated_data, f, ensure_ascii=False, indent=2)
                    saved_files['json'] = file_path
                
                self.logger.info(f"  ✓ 已保存 {fmt.upper()}: {file_path}")
                
            except Exception as e:
                self.logger.error(f"保存 {fmt} 格式失败: {str(e)}")
        
        return saved_files
    
    def clean_data(self, data: List[Dict]) -> List[Dict]:
        """
        清洗数据（去除空值、格式化等）
        
        参数:
            data: 原始数据列表
        
        返回:
            清洗后的数据列表
        """
        cleaned = []
        
        for item in data:
            cleaned_item = {}
            
            for key, value in item.items():
                # 去除字符串两端空格
                if isinstance(value, str):
                    value = value.strip()
                    # 将空字符串转为 None
                    if value == '' or value == 'N/A':
                        value = None
                
                cleaned_item[key] = value
            
            cleaned.append(cleaned_item)
        
        return cleaned
    
    def validate_data(self, data: List[Dict]) -> List[Dict]:
        """
        验证数据（检查必填字段、数据合理性）
        
        参数:
            data: 待验证的数据列表
        
        返回:
            验证通过的数据列表
        """
        required_fields = self.config.get('fields', {}).get('required', ['name', 'url'])
        validated = []
        
        for i, item in enumerate(data, 1):
            # 检查必填字段
            is_valid = True
            for field in required_fields:
                if not item.get(field):
                    self.logger.warning(f"第 {i} 条记录缺少必填字段 '{field}'，已过滤")
                    is_valid = False
                    break
            
            if not is_valid:
                continue
            
            # 验证评分范围（如果有）
            if 'rating' in item and item['rating']:
                try:
                    rating = float(item['rating'])
                    if rating < 0 or rating > 5:
                        self.logger.warning(f"第 {i} 条记录评分异常: {rating}，已过滤")
                        continue
                except (ValueError, TypeError):
                    pass  # 评分可能为字符串或 None，不影响验证
            
            # 验证用户数（如果有）
            if 'user_count' in item and isinstance(item['user_count'], int):
                if item['user_count'] < 0:
                    self.logger.warning(f"第 {i} 条记录用户数异常: {item['user_count']}，已过滤")
                    continue
            
            validated.append(item)
        
        return validated
    
    def save_all_keywords(self, results: Dict[str, List[Dict]]) -> Dict[str, Dict[str, Path]]:
        """
        批量保存所有关键词的数据
        
        参数:
            results: {关键词: 插件列表} 的字典
        
        返回:
            {关键词: {格式: 文件路径}} 的嵌套字典
        """
        all_saved_files = {}
        
        for keyword, data in results.items():
            self.logger.info(f"\n--- 保存关键词 '{keyword}' 的数据 ---")
            
            # 保存原始数据
            raw_files = self.save_raw_data(keyword, data)
            
            # 保存处理后数据
            processed_files = self.save_processed_data(keyword, data)
            
            all_saved_files[keyword] = {
                'raw': raw_files,
                'processed': processed_files
            }
        
        return all_saved_files
    
    def generate_summary(self, results: Dict[str, List[Dict]]) -> Dict:
        """
        生成数据统计摘要
        
        参数:
            results: {关键词: 插件列表} 的字典
        
        返回:
            统计信息字典
        """
        summary = {
            'total_keywords': len(results),
            'total_extensions': sum(len(data) for data in results.values()),
            'keywords_detail': {}
        }
        
        for keyword, data in results.items():
            if data:
                df = pd.DataFrame(data)
                
                keyword_summary = {
                    'count': len(data),
                    'avg_rating': df['rating'].apply(lambda x: float(x) if x != 'N/A' and x else 0).mean(),
                    'total_users': df['user_count'].sum() if 'user_count' in df.columns else 0
                }
                
                summary['keywords_detail'][keyword] = keyword_summary
            else:
                summary['keywords_detail'][keyword] = {'count': 0}
        
        return summary
    
    def print_summary(self, results: Dict[str, List[Dict]]):
        """
        打印数据统计摘要到控制台
        
        参数:
            results: {关键词: 插件列表} 的字典
        """
        summary = self.generate_summary(results)
        
        print("\n" + "="*60)
        print("📊 数据抓取统计")
        print("="*60)
        print(f"总关键词数: {summary['total_keywords']}")
        print(f"总插件数: {summary['total_extensions']}")
        print("\n各关键词详情:")
        
        for keyword, detail in summary['keywords_detail'].items():
            print(f"\n  🔍 {keyword}")
            print(f"     - 插件数量: {detail['count']}")
            if detail['count'] > 0:
                print(f"     - 平均评分: {detail.get('avg_rating', 0):.2f}")
                print(f"     - 总用户数: {detail.get('total_users', 0):,}")
        
        print("\n" + "="*60)

