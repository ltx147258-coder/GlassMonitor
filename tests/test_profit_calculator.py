
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from modules.analysis_engine.calculators.profit_calculator import ProfitCalculator

class TestProfitCalculator(unittest.TestCase):
    
    def setUp(self):
        self.calculator = ProfitCalculator()
    
    def test_calculate_profit(self):
        """测试利润计算基本功能"""
        # 测试1: 正常价格
        result = self.calculator.calculate_profit(1600, 2000)
        self.assertEqual(result['profit'], 700.0)
        self.assertEqual(result['fg_price'], 1600)
        self.assertEqual(result['sa_price'], 2000)
        self.assertEqual(result['fuel_type'], 'natural_gas')
        
        # 测试2: 边界情况 - 零利润
        # FG = SA × 0.2 + 500
        # 如果 SA=2000，则 FG=900 时利润为0
        result = self.calculator.calculate_profit(900, 2000)
        self.assertEqual(result['profit'], 0.0)
        
        # 测试3: 负利润
        result = self.calculator.calculate_profit(800, 2000)
        self.assertLess(result['profit'], 0)
    
    def test_all_fuel_types(self):
        """测试所有燃料类型"""
        fg_price = 1600
        sa_price = 2000
        
        # 测试每种燃料类型
        natural_gas = self.calculator.calculate_profit(fg_price, sa_price, 'natural_gas')
        coal_gas = self.calculator.calculate_profit(fg_price, sa_price, 'coal_gas')
        petroleum_coke = self.calculator.calculate_profit(fg_price, sa_price, 'petroleum_coke')
        
        # 验证不同燃料类型的利润差异
        self.assertEqual(natural_gas['profit'], 700.0)
        self.assertEqual(coal_gas['profit'], 750.0)  # 固定成本低50
        self.assertEqual(petroleum_coke['profit'], 800.0)  # 固定成本低100
    
    def test_historical_stats(self):
        """测试历史统计计算"""
        # 创建测试数据 - 等差数列从200到1200，包含两端
        # 等差数列公式: an = a1 + (n-1)*d
        # 200 + (n-1)*10 = 1200 => n = (1200-200)/10 + 1 = 101
        profit_history = []
        for i in range(101):  # 0到100，共101个数
            profit_value = 200 + i * 10  # i=0:200, i=100:1200
            profit_data = {
                'profit': profit_value,
                'fg_price': 1600 + i,
                'sa_price': 2000 + i
            }
            profit_history.append(profit_data)
        
        stats = self.calculator.calculate_historical_stats(profit_history)
        
        self.assertIsNotNone(stats)
        self.assertEqual(stats['data_points'], 101)
        
        # 等差数列均值 = (首项+末项)/2 = (200+1200)/2 = 700
        expected_mean = 700.0
        # 允许浮点数误差
        self.assertAlmostEqual(stats['mean'], expected_mean, places=1)
        
        # 验证最小值和最大值
        self.assertAlmostEqual(stats['min'], 200.0, delta=0.1)
        self.assertAlmostEqual(stats['max'], 1200.0, delta=0.1)
        
        # 验证当前Z分数（最后一个数据点）
        last_profit = profit_history[-1]['profit']
        expected_zscore = (last_profit - expected_mean) / stats['std']
        self.assertAlmostEqual(stats['current_zscore'], expected_zscore, places=2)
    
    def test_formula_consistency(self):
        """测试公式一致性"""
        test_cases = [
            (1800, 2200, 1800 - (2200 * 0.2 + 500)),  # 高价格
            (1200, 1800, 1200 - (1800 * 0.2 + 500)),  # 低价格
            (1500, 1500, 1500 - (1500 * 0.2 + 500)),  # 相等价格
        ]
        
        for fg, sa, expected in test_cases:
            result = self.calculator.calculate_profit(fg, sa)
            self.assertAlmostEqual(result['profit'], expected, places=2)
    
    def test_input_validation(self):
        """测试输入验证"""
        # 测试无效的燃料类型应该抛出ValueError
        with self.assertRaises(ValueError) as context:
            self.calculator.calculate_profit(1600, 2000, 'invalid_type')
        
        # 验证错误消息包含相关信息
        self.assertIn('不支持的燃料类型', str(context.exception))
        self.assertIn('invalid_type', str(context.exception))
    
    def test_edge_cases(self):
        """测试边界情况"""
        # 测试非常大的价格
        result = self.calculator.calculate_profit(10000, 5000)
        self.assertGreater(result['profit'], 0)
        
        # 测试非常小的价格（可能负利润）
        result = self.calculator.calculate_profit(100, 1000)
        self.assertLess(result['profit'], 0)
        
        # 测试小数价格
        result = self.calculator.calculate_profit(1599.99, 1999.99)
        self.assertIsInstance(result['profit'], float)
    
    def test_insufficient_data_for_stats(self):
        """测试数据不足时的统计计算"""
        # 少于20个数据点
        profit_history = [{'profit': 700 + i} for i in range(10)]
        
        stats = self.calculator.calculate_historical_stats(profit_history)
        self.assertIsNone(stats, "数据不足时应返回None")

if __name__ == '__main__':
    unittest.main(verbosity=2)

