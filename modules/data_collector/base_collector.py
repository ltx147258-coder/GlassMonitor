#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import logging
from datetime import datetime
from abc import ABC, abstractmethod

class BaseDataCollector(ABC):
    """数据采集器基类"""
    
    def __init__(self, source_name):
        self.source_name = source_name
        self.logger = self._setup_logger()
        self.last_update_time = None
        
    def _setup_logger(self):
        """设置日志记录器"""
        logger = logging.getLogger(f"Collector.{self.source_name}")
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    @abstractmethod
    def fetch_price_data(self, symbol):
        """获取价格数据"""
        pass
    
    @abstractmethod
    def fetch_news_data(self, keywords):
        """获取新闻数据"""
        pass
    
    def record_update(self):
        """记录更新时间"""
        self.last_update_time = datetime.now()
        self.logger.info(f"数据更新完成于: {self.last_update_time}")
    
    def get_status(self):
        """获取采集器状态"""
        return {
            "source": self.source_name,
            "last_update": self.last_update_time,
            "status": "active" if self.last_update_time else "inactive"
        }
