#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
import logging

class SignalDetector:
    """信号判定器"""
    
    def __init__(self):
        self.logger = logging.getLogger("SignalDetector")
        self.signals_history = []
        
        # 默认阈值配置
        self.thresholds = {
            'deep_loss': -2.0,      # 深亏损阈值（Z分数）
            'high_profit': 2.0,     # 高利润阈值（Z分数）
            'high_discount': -1.5,  # 高贴水阈值（Z分数）
            'high_premium': 1.5,    # 高升水阈值（Z分数）
            'news_score_threshold': 7,  # 新闻评分阈值
            'consecutive_weeks': 3      # 连续周数要求
        }
    
    def detect_long_signal(self, profit_stats, basis_stats, sentiment_score):
        """
        多头信号判定
        条件：深亏损 + 高贴水 + 舆情看多
        """
        conditions = {
            'deep_loss': profit_stats.get('current_zscore', 0) < self.thresholds['deep_loss'],
            'high_discount': basis_stats.get('current_zscore', 0) < self.thresholds['high_discount'],
            'bullish_sentiment': sentiment_score > self.thresholds['news_score_threshold']
        }
        
        signal_strength = sum(conditions.values()) / len(conditions)
        
        if all(conditions.values()):
            signal = {
                'direction': 'LONG',
                'strength': round(signal_strength, 2),
                'conditions_met': conditions,
                'timestamp': datetime.now(),
                'profit_zscore': profit_stats.get('current_zscore'),
                'basis_zscore': basis_stats.get('current_zscore'),
                'sentiment_score': sentiment_score
            }
            
            self.signals_history.append(signal)
            self.logger.info(f"检测到多头信号: {signal}")
            return signal
        
        return None
    
    def detect_short_signal(self, profit_stats, basis_stats, sentiment_score):
        """
        空头信号判定
        条件：高利润 + 高升水 + 舆情看空
        """
        conditions = {
            'high_profit': profit_stats.get('current_zscore', 0) > self.thresholds['high_profit'],
            'high_premium': basis_stats.get('current_zscore', 0) > self.thresholds['high_premium'],
            'bearish_sentiment': sentiment_score < -self.thresholds['news_score_threshold']
        }
        
        signal_strength = sum(conditions.values()) / len(conditions)
        
        if all(conditions.values()):
            signal = {
                'direction': 'SHORT',
                'strength': round(signal_strength, 2),
                'conditions_met': conditions,
                'timestamp': datetime.now(),
                'profit_zscore': profit_stats.get('current_zscore'),
                'basis_zscore': basis_stats.get('current_zscore'),
                'sentiment_score': sentiment_score
            }
            
            self.signals_history.append(signal)
            self.logger.info(f"检测到空头信号: {signal}")
            return signal
        
        return None
