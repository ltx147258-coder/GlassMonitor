#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import requests
import logging
from datetime import datetime

class DingTalkNotifier:
    """钉钉机器人通知器"""
    
    def __init__(self, webhook_url=None):
        """
        初始化钉钉机器人
        
        Args:
            webhook_url: 钉钉机器人Webhook地址
        """
        self.webhook_url = webhook_url
        self.logger = logging.getLogger("DingTalkNotifier")
        
        if not webhook_url:
            self.logger.warning("未提供钉钉Webhook地址，通知功能将禁用")
            self.enabled = False
        else:
            self.enabled = True
    
    def send_signal_notification(self, signal_data):
        """发送信号通知"""
        if not self.enabled:
            self.logger.warning("钉钉通知功能未启用")
            return False
        
        try:
            if signal_data['direction'] == 'LONG':
                title = "🔔 玻璃期货多头信号预警"
                color = "#00CC00"
                action = "买入"
            else:
                title = "🔔 玻璃期货空头信号预警"
                color = "#FF0000"
                action = "卖出"
            
            # 构建Markdown消息
            message = {
                "msgtype": "markdown",
                "markdown": {
                    "title": title,
                    "text": f"""## {title}
                    
**信号强度:** {signal_data['strength'] * 100}%
**建议操作:** {action}
**触发时间:** {signal_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}
                    
### 触发条件
- 利润Z分数: {signal_data.get('profit_zscore', 'N/A')}
- 基差Z分数: {signal_data.get('basis_zscore', 'N/A')}
- 舆情评分: {signal_data.get('sentiment_score', 'N/A')}
                    
### 风险提示
⚠️ 本系统仅提供预警信号，不构成交易建议
⚠️ 请结合自身风险偏好谨慎操作
⚠️ 市场有风险，投资需谨慎
"""
                },
                "at": {
                    "isAtAll": False  # 不@所有人
                }
            }
            
            response = requests.post(
                self.webhook_url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(message)
            )
            
            if response.status_code == 200:
                self.logger.info(f"钉钉通知发送成功: {signal_data['direction']}信号")
                return True
            else:
                self.logger.error(f"钉钉通知发送失败: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"发送钉钉通知异常: {e}")
            return False
    
    def send_news_alert(self, news_data):
        """发送新闻预警"""
        if not self.enabled:
            return False
        
        try:
            message = {
                "msgtype": "markdown",
                "markdown": {
                    "title": "📰 玻璃行业重要新闻",
                    "text": f"""## 重要新闻提醒
                    
**标题:** {news_data.get('title', 'N/A')}
**AI评分:** {news_data.get('score', 'N/A')}
**发布时间:** {news_data.get('time', 'N/A')}
                    
**简要分析:** {news_data.get('analysis', '暂无详细分析')}
                    
---
系统自动分析，仅供参考
"""
                }
            }
            
            response = requests.post(
                self.webhook_url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(message)
            )
            
            return response.status_code == 200
                
        except Exception as e:
            self.logger.error(f"发送新闻预警异常: {e}")
            return False
    
    def send_error_notification(self, error_message):
        """发送错误通知"""
        if not self.enabled:
            return False
        
        try:
            message = {
                "msgtype": "text",
                "text": {
                    "content": f"🚨 玻璃监控系统异常\n\n{error_message}\n\n时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                }
            }
            
            response = requests.post(
                self.webhook_url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(message)
            )
            
            return response.status_code == 200
                
        except Exception as e:
            self.logger.error(f"发送错误通知异常: {e}")
            return False

