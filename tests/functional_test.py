
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import sys
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from modules.data_collector.sources.akshare_collector import AkshareCollector
from modules.analysis_engine.calculators.profit_calculator import ProfitCalculator
from modules.analysis_engine.signals.signal_detector import SignalDetector

class TestFuturesMonitor(unittest.TestCase):
    """期货监控系统功能测试"""
    
    def setUp(self):
        """测试前置设置"""
        self.collector = AkshareCollector()
        self.calculator = ProfitCalculator()
        self.detector = SignalDetector()
    
    def test_profit_calculation(self):
        """测试利润计算"""
        # 测试用例1: 正常情况
        profit = self.calculator.calculate_profit(1600, 2000)
        
        self.assertIsInstance(profit, dict)
        self.assertIn('profit', profit)
        self.assertIn('fg_price', profit)
        self.assertIn('sa_price', profit)
        self.assertIn('fuel_type', profit)
        
        # 验证计算结果（使用天然气工艺）
        # 公式: 1600 - (2000 × 0.2 + 500) = 1600 - (400 + 500) = 1600 - 900 = 700
        expected = 700.0
        self.assertEqual(profit['profit'], expected)
        
        # 测试用例2: 不同燃料类型
        profit_coal = self.calculator.calculate_profit(1600, 2000, 'coal_gas')
        # 煤制气: 1600 - (2000 × 0.2 + 450) = 1600 - (400 + 450) = 1600 - 850 = 750
        self.assertEqual(profit_coal['profit'], 750.0)
        
        profit_petro = self.calculator.calculate_profit(1600, 2000, 'petroleum_coke')
        # 石油焦: 1600 - (2000 × 0.2 + 400) = 1600 - (400 + 400) = 1600 - 800 = 800
        self.assertEqual(profit_petro['profit'], 800.0)
    
    def test_signal_detection(self):
        """测试信号检测"""
        # 多头信号测试数据
        profit_stats = {'current_zscore': -2.5}
        basis_stats = {'current_zscore': -2.0}
        sentiment_score = 8.0
        
        signal = self.detector.detect_long_signal(
            profit_stats, basis_stats, sentiment_score
        )
        
        self.assertIsNotNone(signal)
        self.assertEqual(signal['direction'], 'LONG')
        self.assertGreater(signal['strength'], 0)
        
        # 测试空头信号
        profit_stats_short = {'current_zscore': 2.5}
        basis_stats_short = {'current_zscore': 2.0}
        sentiment_score_short = -8.0
        
        signal_short = self.detector.detect_short_signal(
            profit_stats_short, basis_stats_short, sentiment_score_short
        )
        
        self.assertIsNotNone(signal_short)
        self.assertEqual(signal_short['direction'], 'SHORT')
        self.assertGreater(signal_short['strength'], 0)
    
    def test_collector_initialization(self):
        """测试采集器初始化"""
        self.assertEqual(self.collector.source_name, 'akshare')
        self.assertIsNotNone(self.collector.logger)
    
    def test_profit_stats_calculation(self):
        """测试利润统计计算"""
        # 创建示例利润数据
        profit_history = []
        for i in range(30):
            profit = {
                'profit': 700 + i * 10,  # 线性增长
                'fg_price': 1600 + i,
                'sa_price': 2000 + i
            }
            profit_history.append(profit)
        
        stats = self.calculator.calculate_historical_stats(profit_history)
        
        self.assertIsNotNone(stats)
        self.assertIn('mean', stats)
        self.assertIn('std', stats)
        self.assertIn('current_zscore', stats)
        
        # 验证统计值
        self.assertGreater(stats['mean'], 0)
        self.assertGreater(stats['std'], 0)
    
    def test_deep_loss_check(self):
        """测试深亏损检查"""
        # 创建示例数据：先亏损，后恢复
        profit_history = []
        
        # 前20天：深亏损
        for i in range(20):
            profit = {'profit': -200 - i}
            profit_history.append(profit)
        
        # 后10天：正常
        for i in range(10):
            profit = {'profit': 700 + i}
            profit_history.append(profit)
        
        # 检查深亏损（使用最近3周数据）
        is_deep_loss = self.calculator.check_deep_loss(profit_history, weeks=3)
        
        # 由于最近10天数据正常，应该返回False
        self.assertFalse(is_deep_loss)
    
    def test_invalid_fuel_type(self):
        """测试无效燃料类型"""
        with self.assertRaises(ValueError):
            self.calculator.calculate_profit(1600, 2000, 'invalid_fuel')

if __name__ == '__main__':
    unittest.main(verbosity=2)

