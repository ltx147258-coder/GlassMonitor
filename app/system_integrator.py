#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import logging
import threading
import time
from datetime import datetime
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from modules.data_collector.sources.akshare_collector import AkshareCollector
from modules.analysis_engine.calculators.profit_calculator import ProfitCalculator
from modules.analysis_engine.signals.signal_detector import SignalDetector
from modules.notification.dingtalk_notifier import DingTalkNotifier

class FuturesMonitorSystem:
    """玻璃期货监控系统集成器"""
    
    def __init__(self, config_path=None):
        # 初始化日志
        self._setup_logging()
        self.logger = logging.getLogger("System")
        
        # 初始化组件
        self.logger.info("正在初始化系统组件...")
        
        # 数据采集器
        self.data_collector = AkshareCollector()
        
        # 分析引擎
        self.profit_calculator = ProfitCalculator()
        self.signal_detector = SignalDetector()
        
        # 通知器（需要配置Webhook）
        self.notifier = DingTalkNotifier(
            webhook_url="https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN"
        )
        
        # 数据缓存
        self.price_history = []
        self.profit_history = []
        self.news_history = []
        
        # 系统状态
        self.is_running = False
        self.update_interval = 60  # 秒
        
        self.logger.info("系统初始化完成")
    
    def _setup_logging(self):
        """设置日志系统"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f"system_{datetime.now().strftime('%Y%m%d')}.log"),
                logging.StreamHandler()
            ]
        )
    
    def collect_market_data(self):
        """收集市场数据"""
        try:
            self.logger.info("开始收集市场数据...")
            
            # 收集玻璃价格
            fg_data = self.data_collector.fetch_price_data("FG")
            if fg_data:
                self.price_history.append(fg_data)
                self.logger.info(f"FG价格: {fg_data['price']}")
            
            # 收集纯碱价格
            sa_data = self.data_collector.fetch_price_data("SA")
            if sa_data and fg_data:
                # 计算利润
                profit_data = self.profit_calculator.calculate_profit(
                    fg_data['price'],
                    sa_data['price']
                )
                self.profit_history.append(profit_data)
                self.logger.info(f"生产利润: {profit_data['profit']}")
            
            # 清理历史数据（保留最近1000条）
            if len(self.price_history) > 1000:
                self.price_history = self.price_history[-1000:]
            if len(self.profit_history) > 1000:
                self.profit_history = self.profit_history[-1000:]
                
        except Exception as e:
            self.logger.error(f"收集市场数据失败: {e}")
            # 发送错误通知
            self.notifier.send_error_notification(f"数据收集失败: {str(e)}")
    
    def analyze_signals(self):
        """分析市场信号"""
        if len(self.profit_history) < 20:
            self.logger.warning("数据不足，跳过信号分析")
            return
        
        try:
            # 计算利润统计
            profit_stats = self.profit_calculator.calculate_historical_stats(
                self.profit_history[-30:]  # 使用最近30个数据点
            )
            
            if not profit_stats:
                return
            
            # 示例：检测信号（实际需要更多数据）
            # 这里使用示例数据
            basis_stats = {'current_zscore': -1.6}  # 基差Z分数
            sentiment_score = 8.2  # 舆情评分
            
            # 检测多头信号
            long_signal = self.signal_detector.detect_long_signal(
                profit_stats, basis_stats, sentiment_score
            )
            
            if long_signal:
                self.logger.info(f"发现多头信号，强度: {long_signal['strength']}")
                # 发送通知
                self.notifier.send_signal_notification(long_signal)
            
            # 检测空头信号
            short_signal = self.signal_detector.detect_short_signal(
                profit_stats, basis_stats, sentiment_score
            )
            
            if short_signal:
                self.logger.info(f"发现空头信号，强度: {short_signal['strength']}")
                # 发送通知
                self.notifier.send_signal_notification(short_signal)
                
        except Exception as e:
            self.logger.error(f"信号分析失败: {e}")
    
    def run_data_collection_loop(self):
        """数据采集循环"""
        while self.is_running:
            try:
                self.collect_market_data()
                self.analyze_signals()
            except Exception as e:
                self.logger.error(f"数据采集循环异常: {e}")
            
            # 等待下次更新
            time.sleep(self.update_interval)
    
    def start(self):
        """启动系统"""
        if self.is_running:
            self.logger.warning("系统已在运行中")
            return
        
        self.logger.info("启动玻璃期货监控系统...")
        self.is_running = True
        
        # 启动数据采集线程
        data_thread = threading.Thread(
            target=self.run_data_collection_loop,
            daemon=True
        )
        data_thread.start()
        
        self.logger.info("系统启动完成，数据采集线程已启动")
    
    def stop(self):
        """停止系统"""
        self.logger.info("正在停止系统...")
        self.is_running = False
        time.sleep(2)  # 等待线程结束
        self.logger.info("系统已停止")
    
    def get_system_status(self):
        """获取系统状态"""
        return {
            "status": "running" if self.is_running else "stopped",
            "components": {
                "data_collector": self.data_collector.get_status(),
                "price_history_count": len(self.price_history),
                "profit_history_count": len(self.profit_history),
                "signal_history_count": len(self.signal_detector.signals_history)
            },
            "last_update": datetime.now().isoformat(),
            "update_interval": self.update_interval
        }

if __name__ == "__main__":
    # 启动系统
    system = FuturesMonitorSystem()
    
    try:
        system.start()
        
        # 保持主线程运行
        print("\n系统正在运行...")
        print("按 Ctrl+C 停止\n")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n收到停止信号")
        system.stop()
        print("系统已安全停止")

