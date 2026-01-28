
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np
from datetime import datetime, timedelta

class ProfitCalculator:
    """利润计算器"""
    
    def __init__(self):
        # 根据需求文档修正燃料类型系数
        # 公式: Profit = FG - (SA × coeff + fixed_cost)
        # 其中 coeff 为纯碱消耗系数，固定成本为500
        self.fuel_types = {
            'natural_gas': {'coeff': 0.2, 'fixed_cost': 500},      # 天然气
            'coal_gas': {'coeff': 0.2, 'fixed_cost': 450},         # 煤制气
            'petroleum_coke': {'coeff': 0.2, 'fixed_cost': 400}    # 石油焦
        }
    
    def calculate_profit(self, fg_price, sa_price, fuel_type='natural_gas'):
        """
        计算玻璃生产利润
        公式: Profit = FG - (SA × coeff + fixed_cost)
        
        参数:
        - fg_price: 玻璃期货价格
        - sa_price: 纯碱期货价格
        - fuel_type: 燃料类型，可选 'natural_gas', 'coal_gas', 'petroleum_coke'
        
        返回:
        - 包含利润计算结果的字典
        """
        if fuel_type not in self.fuel_types:
            raise ValueError(
                f"不支持的燃料类型: {fuel_type}，"
                f"可选类型: {', '.join(self.fuel_types.keys())}"
            )
        
        coeff = self.fuel_types[fuel_type]['coeff']
        fixed_cost = self.fuel_types[fuel_type]['fixed_cost']
        
        # 计算利润
        raw_profit = fg_price - (sa_price * coeff + fixed_cost)
        profit = round(raw_profit, 2)
        
        return {
            'profit': profit,
            'fg_price': fg_price,
            'sa_price': sa_price,
            'fuel_type': fuel_type,
            'coeff': coeff,
            'fixed_cost': fixed_cost,
            'raw_formula': f"{fg_price} - ({sa_price} × {coeff} + {fixed_cost})",
            'calculation_time': datetime.now(),
            'formula': f"FG - (SA × {coeff} + {fixed_cost})"
        }
    
    def calculate_all_fuel_profits(self, fg_price, sa_price):
        """计算所有燃料类型的利润"""
        results = {}
        for fuel_type in self.fuel_types:
            results[fuel_type] = self.calculate_profit(fg_price, sa_price, fuel_type)
        return results
    
    def calculate_historical_stats(self, profit_history):
        """
        计算历史统计指标
        
        参数:
        - profit_history: 利润数据列表，每个元素是包含'profit'键的字典
        
        返回:
        - 统计信息字典，如果数据不足则返回None
        """
        if len(profit_history) < 20:  # 至少需要20个数据点
            return None
        
        try:
            # 确保 profit_history 是利润值的列表
            if isinstance(profit_history[0], dict):
                # 如果是字典列表，提取利润值
                profits = np.array([p['profit'] for p in profit_history])
            else:
                # 如果是数值列表
                profits = np.array(profit_history)
            
            # 计算基本统计
            mean = np.mean(profits)
            std = np.std(profits)
            min_val = np.min(profits)
            max_val = np.max(profits)
            
            # 计算当前Z分数
            current_zscore = 0.0
            if std > 0:
                current_zscore = (profits[-1] - mean) / std
            
            return {
                'mean': round(float(mean), 2),
                'std': round(float(std), 2),
                'current_zscore': round(float(current_zscore), 2),
                'min': round(float(min_val), 2),
                'max': round(float(max_val), 2),
                'data_points': len(profits),
                'median': round(float(np.median(profits)), 2),
                'q1': round(float(np.percentile(profits, 25)), 2),
                'q3': round(float(np.percentile(profits, 75)), 2),
            }
        except Exception as e:
            print(f"计算历史统计时出错: {e}")
            return None
    
    def check_deep_loss(self, profit_history, weeks=3, std_threshold=-2.0):
        """
        检查是否处于深亏损状态
        条件: 利润连续n周低于历史均值-2倍标准差
        """
        if len(profit_history) < weeks * 7:  # 假设每天一个数据点
            return False
        
        # 获取最近n周的数据
        recent_profits = profit_history[-weeks * 7:]
        
        # 计算历史统计
        stats = self.calculate_historical_stats(profit_history)
        if not stats:
            return False
        
        # 检查最近n周是否都低于阈值
        threshold = stats['mean'] + std_threshold * stats['std']
        for profit in recent_profits:
            if isinstance(profit, dict):
                profit_value = profit['profit']
            else:
                profit_value = profit
            
            if profit_value >= threshold:
                return False
        
        return True

