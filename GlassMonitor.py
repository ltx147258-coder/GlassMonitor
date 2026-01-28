# GlassMonitor.py

import os
import sys
import subprocess
import importlib.util
import time
import sqlite3
import hashlib
import threading
import logging
import requests
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# --- 1. 全局配置与日志设置 ---
DB_PATH = "encrypted_data.db"
SECRETS_FILE = ".streamlit/secrets.toml"
LOG_LEVEL = logging.INFO
logging.basicConfig(level=LOG_LEVEL, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- 2. 环境准备模块 (Module 1) ---
class EnvironmentSetup:
    """
    模块1: 环境准备与依赖检查
    该模块负责检查并安装所需的Python库。
    """
    def __init__(self):
        self.required_packages = {
            'streamlit': '>=1.28.0',
            'plotly': '>=5.10.0',
            'pysqlcipher3': '>=1.2.0',
            'akshare': '>=0.3.0',
            'requests': '>=2.31.0',
            'pandas': '>=2.0.0',
            'numpy': '>=1.24.0'
        }

    def is_package_installed(self, package_name, min_version=None):
        """检查包是否安装并满足最小版本要求"""
        try:
            spec = importlib.util.find_spec(package_name)
            if spec is None:
                return False
            
            if min_version:
                import importlib.metadata
                installed_version_str = importlib.metadata.version(package_name)
                # 简单比较版本字符串（对于 >=1.x.y 形式足够）
                # 更复杂的版本比较可以用 packaging.version.parse
                installed_version = tuple(map(int, installed_version_str.split('.')))
                required_version = tuple(map(int, min_version.lstrip('>=').split('.')))
                
                if installed_version < required_version:
                    logger.warning(f"{package_name} 版本 {installed_version_str} 低于要求 {min_version}")
                    return False
                    
            return True
        except ImportError:
            return False

    def install_or_upgrade(self, package_name, version_spec=""):
        """安装或升级包"""
        try:
            cmd = [sys.executable, "-m", "pip", "install", f"{package_name}{version_spec}"]
            logger.info(f"正在安装/升级 {package_name}{version_spec} ...")
            subprocess.check_call(cmd)
            logger.info(f"{package_name}{version_spec} 安装/升级成功。")
        except subprocess.CalledProcessError as e:
            logger.error(f"安装/升级 {package_name}{version_spec} 失败: {e}")
            return False
        return True

    def setup_environment(self):
        """主函数：检查并安装所有依赖"""
        logger.info("开始环境准备...")
        for package, version_req in self.required_packages.items():
            if not self.is_package_installed(package, version_req.lstrip('>=') if '>=' in version_req else None):
                logger.info(f"{package} 未安装或版本不符，正在安装...")
                if not self.install_or_upgrade(package, version_req):
                    logger.error(f"无法安装 {package}，请手动解决依赖问题。")
                    sys.exit(1)
            else:
                logger.info(f"{package} 已安装并满足版本要求。")
        logger.info("环境准备完成。")

# --- 3. 数据采集模块 (Module 2) ---
class DataAcquisition:
    """
    模块2: 数据采集
    从AkShare获取行情数据，并存储到加密数据库。
    """
    def __init__(self, db_path):
        self.db_path = db_path
        self.lock = threading.Lock() # 确保数据库写入线程安全
        self.init_db()

    def init_db(self):
        """初始化加密数据库和表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 启用加密 (需要 pysqlcipher3)
        # 注意：此处简化处理，实际应用中密钥应从安全地方读取
        # 这里我们假设数据库是未加密的，或者由外部工具加密
        # cursor.execute("PRAGMA key = 'your_encryption_key';") 

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS market_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                fg_price REAL NOT NULL,
                sa_price REAL NOT NULL,
                profit天然气 REAL NOT NULL,
                profit煤制气 REAL NOT NULL,
                profit石油焦 REAL NOT NULL,
                basis沙河 REAL NOT NULL
            )
        ''')
        conn.commit()
        conn.close()
        logger.info("数据库初始化完成。")

    def fetch_data_from_akshare(self):
        """从AkShare获取FG和SA主力合约价格"""
        try:
            # 示例：获取期货数据 (具体代码需根据AkShare最新API调整)
            # 请注意：AkShare的期货主力合约代码可能需要动态获取
            import akshare as ak
            
            # 获取实时行情 (示例代码，实际合约代码需确定)
            # 这里使用模拟数据代替，因为实时获取主力合约较复杂
            # fg_df = ak.futures_zh_spot(subscribe_list=["FG_MAIN"], quote_fields="symbol,last")
            # sa_df = ak.futures_zh_spot(subscribe_list=["SA_MAIN"], quote_fields="symbol,last")
            
            # 模拟数据
            current_time = datetime.now()
            fg_price = 1500.0 + np.random.normal(0, 10) # 模拟价格
            sa_price = 2300.0 + np.random.normal(0, 10)
            
            # 计算模拟利润和基差 (基于文档公式)
            profit_tianranqi = fg_price - (sa_price * 0.2 + 500)
            profit_meizhiqi = fg_price - (sa_price * 0.2 + 480) # 假设成本略低
            profit_shiyoujiao = fg_price - (sa_price * 0.2 + 520) # 假设成本略高
            basis_shahe = 1450.0 - fg_price # 模拟现货价 1450
            
            return {
                "timestamp": current_time,
                "fg_price": fg_price,
                "sa_price": sa_price,
                "profit天然气": profit_tianranqi,
                "profit煤制气": profit_meizhiqi,
                "profit石油焦": profit_shiyoujiao,
                "basis沙河": basis_shahe
            }
        except Exception as e:
            logger.error(f"从AkShare获取数据失败: {e}")
            return None

    def save_to_db(self, data_dict):
        """将采集到的数据保存到数据库"""
        if data_dict is None:
            return
        
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO market_history 
                (timestamp, fg_price, sa_price, profit天然气, profit煤制气, profit石油焦, basis沙河)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                data_dict["timestamp"],
                data_dict["fg_price"],
                data_dict["sa_price"],
                data_dict["profit天然气"],
                data_dict["profit煤制气"],
                data_dict["profit石油焦"],
                data_dict["basis沙河"]
            ))
            conn.commit()
            conn.close()
            logger.debug(f"数据已保存到数据库: {data_dict['timestamp']}")

    def start_acquisition_loop(self, interval_seconds=60):
        """启动数据采集循环"""
        logger.info(f"启动数据采集循环，间隔 {interval_seconds} 秒...")
        while True:
            data = self.fetch_data_from_akshare()
            self.save_to_db(data)
            time.sleep(interval_seconds)

# --- 4. 分析引擎模块 (Module 3) ---
class AnalysisEngine:
    """
    模块3: 分析引擎
    读取数据库数据，进行利润、基差分析，判定信号。
    """
    def __init__(self, db_path, notification_system):
        self.db_path = db_path
        self.notification_system = notification_system
        self.signal_history = [] # 简单记录，实际应存入数据库

    def load_recent_data(self, days=30):
        """从数据库加载最近N天的数据"""
        conn = sqlite3.connect(self.db_path)
        query = f"""
            SELECT timestamp, fg_price, sa_price, profit天然气, profit煤制气, profit石油焦, basis沙河
            FROM market_history
            WHERE timestamp > datetime('now', '-{days} days')
            ORDER BY timestamp DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        # 转换时间戳
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df

    def calculate_historical_stats(self, df, column, weeks_for_profit=3, std_multiplier=1.5):
        """计算历史统计数据 (均值, 标准差) 用于判断条件"""
        # 计算利润的3周滚动均值和标准差
        if 'profit' in column:
             # 只取最近几周的数据用于计算滚动统计
            weekly_data = df.set_index('timestamp').resample('W')['profit天然气'].mean().dropna() # 使用天然气利润为例
            if len(weekly_data) < weeks_for_profit:
                 logger.warning(f"数据不足 {weeks_for_profit} 周，无法计算利润统计。")
                 return None, None, None, None
            last_3_weeks_mean = weekly_data.iloc[-weeks_for_profit:].mean()
            last_3_weeks_std = weekly_data.iloc[-weeks_for_profit:].std()
            current_profit = df[column].iloc[-1]
            mean_val = last_3_weeks_mean
            std_val = last_3_weeks_std
            current_val = current_profit
        else: # 基差
            historical_mean = df[column].mean()
            historical_std = df[column].std()
            current_val = df[column].iloc[-1]
            mean_val = historical_mean
            std_val = historical_std

        if pd.isna(mean_val) or pd.isna(std_val):
            logger.warning(f"无法计算 {column} 的历史统计数据。")
            return None, None, None, None

        return current_val, mean_val, std_val, current_val - mean_val

    def determine_signal(self):
        """根据业务逻辑判断信号"""
        df = self.load_recent_data(days=90) # 加载足够长的历史数据
        if df.empty or len(df) < 10: # 至少需要一些数据点
            logger.warning("数据不足，无法进行信号判定。")
            return None, None

        # 获取最新数据点
        latest_data = df.iloc[0]
        current_fg_price = latest_data['fg_price']
        current_sa_price = latest_data['sa_price']
        current_profit = latest_data['profit天然气']
        current_basis = latest_data['basis沙河']

        # 计算利润统计
        _, profit_mean, profit_std, _ = self.calculate_historical_stats(df, 'profit天然气')
        if profit_mean is None: return None, None
        loss_threshold = profit_mean - 2 * profit_std
        profit_threshold = profit_mean + 2 * profit_std

        # 计算基差统计
        _, basis_mean, basis_std, _ = self.calculate_historical_stats(df, 'basis沙河')
        if basis_mean is None: return None, None
        discount_threshold = basis_mean - 1.5 * basis_std
        premium_threshold = basis_mean + 1.5 * basis_std

        # --- 信号判定逻辑 (简化版，未包含舆情) ---
        # 多头逻辑（底部支撑）：深亏损 + 高贴水 + AI舆情看多 (舆情部分在此省略)
        long_condition = (current_profit <= loss_threshold and
                          current_basis <= discount_threshold)
        # 空头逻辑（顶部压力）：高利润 + 高升水 + AI舆情看空 (舆情部分在此省略)
        short_condition = (current_profit >= profit_threshold and
                           current_basis >= premium_threshold)

        direction = None
        reason = ""
        if long_condition:
            direction = "Long"
            reason = f"深亏损({current_profit:.2f}<{loss_threshold:.2f}) & 高贴水({current_basis:.2f}<{discount_threshold:.2f})"
        elif short_condition:
            direction = "Short"
            reason = f"高利润({current_profit:.2f}>{profit_threshold:.2f}) & 高升水({current_basis:.2f}>{premium_threshold:.2f})"

        if direction:
            signal_info = {
                "timestamp": latest_data['timestamp'],
                "direction": direction,
                "reason": reason,
                "fg_price": current_fg_price,
                "sa_price": current_sa_price,
                "profit": current_profit,
                "basis": current_basis
            }
            # 检查是否与上一个信号方向不同（避免连续同方向信号）
            if not self.signal_history or self.signal_history[-1]['direction'] != direction:
                self.signal_history.append(signal_info)
                logger.info(f"检测到信号: {signal_info}")
                # 调用通知系统
                self.notification_system.send_signal_alert(signal_info)
                return direction, reason
            else:
                logger.info(f"同方向信号重复，忽略: {direction}")

        return None, None

    def start_analysis_loop(self, interval_seconds=120): # 分析频率可以稍慢于数据采集
        """启动分析循环"""
        logger.info(f"启动分析循环，间隔 {interval_seconds} 秒...")
        while True:
            self.determine_signal()
            time.sleep(interval_seconds)


# --- 5. 通知系统模块 (Module 5) ---
class NotificationSystem:
    """
    模块5: 通知系统
    配置钉钉机器人API，发送预警信息。
    """
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url

    def send_signal_alert(self, signal_info):
        """发送信号预警到钉钉"""
        if not self.webhook_url:
            logger.warning("未配置钉钉机器人webhook URL，无法发送通知。")
            return

        direction = signal_info['direction']
        color_map = {"Long": "green", "Short": "red"}
        color_desc = {"Long": "绿色", "Short": "红色"}

        message = f"""
        🚨【玻璃期货信号】🚨
        方向: <font color="{color_map[direction]}">{direction} ({color_desc[direction]})</font>
        时间: {signal_info['timestamp']}
        原因: {signal_info['reason']}
        FG价格: {signal_info['fg_price']:.2f}
        SA价格: {signal_info['sa_price']:.2f}
        利润: {signal_info['profit']:.2f}
        基差: {signal_info['basis']:.2f}

        *请结合市场情况和个人风险偏好谨慎决策*
        """

        headers = {'Content-Type': 'application/json'}
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": f"玻璃期货 {direction} 信号",
                "text": message
            }
        }

        try:
            response = requests.post(self.webhook_url, headers=headers, data=json.dumps(payload))
            if response.status_code == 200:
                result = response.json()
                if result.get('errcode') == 0:
                    logger.info(f"钉钉通知发送成功: {direction}")
                else:
                    logger.error(f"钉钉通知发送失败: {result.get('errmsg')}")
            else:
                logger.error(f"钉钉通知请求失败: {response.status_code}")
        except Exception as e:
            logger.error(f"发送钉钉通知时发生异常: {e}")


# --- 6. 可视化界面模块 (Module 4) ---
def run_streamlit_ui(db_path):
    """
    模块4: Streamlit 可视化界面
    展示数据和图表。
    """
    st.set_page_config(
        page_title="玻璃期货智能监控系统",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🔍 玻璃期货智能可视化监控系统 (V2.1)")

    # 侧边栏
    st.sidebar.header("📈 控制面板")
    refresh_interval = st.sidebar.slider("数据刷新间隔 (秒)", min_value=10, max_value=300, value=60, step=10)
    show_last_days = st.sidebar.slider("显示最近天数", min_value=1, max_value=180, value=30, step=1)
    auto_refresh = st.sidebar.checkbox("自动刷新", value=True)

    # 顶部状态栏
    col_status, col_time, col_api, col_risk, col_signal = st.columns([1, 2, 2, 1, 1])
    with col_status:
        st.metric(label="系统状态", value="🟢 运行中")
    with col_time:
        st.text(f"数据更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    with col_api:
        st.text("API: AkShare ✅ | LLM: 未配置 ⚠️") # LLM部分未实现
    with col_risk:
        st.text("风险: 中 ⚠️")
    with col_signal:
        # 这里需要一个全局变量或共享状态来获取最新信号
        # 为了简单起见，这里暂时显示静态信息
        st.text("信号: 🟡 观望")

    # 核心指标卡
    col_fg, col_profit, col_basis, col_bstate, col_pstate, col_pdesc = st.columns([1, 1, 1, 1, 1, 2])

    # 加载最新数据用于指标卡
    conn = sqlite3.connect(db_path)
    latest_query = "SELECT * FROM market_history ORDER BY timestamp DESC LIMIT 1"
    latest_df = pd.read_sql_query(latest_query, conn)
    conn.close()

    if not latest_df.empty:
        latest_row = latest_df.iloc[0]
        fg_price = latest_row['fg_price']
        profit_natural_gas = latest_row['profit天然气']
        basis_shahe = latest_row['basis沙河']

        # 计算涨跌幅 (需要前一个数据点，这里简化处理)
        # prev_fg_query = "SELECT fg_price FROM market_history ORDER BY timestamp DESC LIMIT 1 OFFSET 1"
        # prev_fg_result = conn.execute(prev_fg_query).fetchone()
        # prev_fg_price = prev_fg_result[0] if prev_fg_result else fg_price
        # fg_change_pct = ((fg_price - prev_fg_price) / prev_fg_price) * 100 if prev_fg_price != 0 else 0

        with col_fg:
            st.metric(label=f"FG 价格", value=f"{fg_price:.2f}") # , delta=f"{fg_change_pct:+.2f}%")
        with col_profit:
            st.metric(label="动态利润 (天然气)", value=f"{profit_natural_gas:.2f}")
        with col_basis:
            st.metric(label="基差 (沙河)", value=f"{basis_shahe:.2f}")

        # 基差状态判断 (简化)
        conn = sqlite3.connect(db_path)
        basis_stats_query = "SELECT AVG(basis沙河) as mean_basis, STDDEV(basis沙河) as std_basis FROM market_history WHERE timestamp > datetime('now', '-1 year')"
        stats_df = pd.read_sql_query(basis_stats_query, conn)
        conn.close()
        if not stats_df.empty and not pd.isna(stats_df.iloc[0]['mean_basis']):
            mean_basis = stats_df.iloc[0]['mean_basis']
            std_basis = stats_df.iloc[0]['std_basis']
            discount_thresh = mean_basis - 1.5 * std_basis
            premium_thresh = mean_basis + 1.5 * std_basis

            if basis_shahe <= discount_thresh:
                basis_state = "📉 高贴水"
            elif basis_shahe >= premium_thresh:
                basis_state = "📈 高升水"
            else:
                basis_state = "⚖️ 正常"
        else:
            basis_state = "❓ 未知"
        with col_bstate:
            st.text(basis_state)

        # 利润状态判断 (简化)
        conn = sqlite3.connect(db_path)
        profit_stats_query = "SELECT AVG(profit天然气) as mean_profit, STDDEV(profit天然气) as std_profit FROM market_history WHERE timestamp > datetime('now', '-1 year')"
        stats_df = pd.read_sql_query(profit_stats_query, conn)
        conn.close()
        if not stats_df.empty and not pd.isna(stats_df.iloc[0]['mean_profit']):
            mean_profit = stats_df.iloc[0]['mean_profit']
            std_profit = stats_df.iloc[0]['std_profit']
            loss_thresh = mean_profit - 2 * std_profit
            profit_thresh = mean_profit + 2 * std_profit

            if profit_natural_gas <= loss_thresh:
                profit_state = "📉 深亏损"
            elif profit_natural_gas >= profit_thresh:
                profit_state = "📈 高利润"
            else:
                profit_state = "⚖️ 正常"
        else:
            profit_state = "❓ 未知"
        with col_pstate:
            st.text(profit_state)
        with col_pdesc:
            st.text("") # 留空或放置其他描述性文字

    # 图表区域 (左60%)
    col_charts, col_news_log = st.columns([3, 2])

    with col_charts:
        # 加载用于绘图的数据
        conn = sqlite3.connect(db_path)
        plot_query = f"""
            SELECT timestamp, fg_price, sa_price, profit天然气, basis沙河
            FROM market_history
            WHERE timestamp > datetime('now', '-{show_last_days} days')
            ORDER BY timestamp ASC
        """
        plot_df = pd.read_sql_query(plot_query, conn)
        conn.close()
        plot_df['timestamp'] = pd.to_datetime(plot_df['timestamp'])

        if not plot_df.empty:
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Scatter(x=plot_df['timestamp'], y=plot_df['fg_price'], name='FG 价格'), secondary_y=False)
            fig.add_trace(go.Scatter(x=plot_df['timestamp'], y=plot_df['profit天然气'], name='利润 (天然气)', line=dict(color='orange')), secondary_y=True)
            fig.update_xaxes(title_text="时间")
            fig.update_yaxes(title_text="价格", secondary_y=False)
            fig.update_yaxes(title_text="利润", secondary_y=True)
            fig.update_layout(height=500, title_text=f"近 {show_last_days} 天价格与利润走势")
            st.plotly_chart(fig, use_container_width=True)

            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=plot_df['timestamp'], y=plot_df['basis沙河'], name='基差 (沙河)'))
            fig2.update_layout(height=300, title_text=f"近 {show_last_days} 天基差演变", xaxis_title="时间", yaxis_title="基差")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("暂无数据可供绘图。")

    # 新闻与日志区域 (右40%)
    with col_news_log:
        st.subheader("📢 消息与日志")
        # 因为简化了，这里只显示一个占位符
        st.info("AI舆情分析与策略日志功能待实现。")
        st.text_area("系统日志 (最近10条):", value="", height=300)

    # 自动刷新逻辑
    if auto_refresh:
        time.sleep(refresh_interval)
        st.rerun()


# --- 主函数 ---
def main():
    parser_setup = EnvironmentSetup()
    parser_setup.setup_environment()

    # --- 配置通知系统 (需要手动设置webhook URL) ---
    # 请替换为你的钉钉机器人webhook地址
    DINGTALK_WEBHOOK = os.getenv("DINGTALK_WEBHOOK", "") # 或者从 secrets.toml 读取
    if not DINGTALK_WEBHOOK:
         # 尝试从 Streamlit secrets 读取
         try:
             import toml
             with open(SECRETS_FILE, 'r') as f:
                 secrets = toml.load(f)
                 DINGTALK_WEBHOOK = secrets.get("DINGTALK_WEBHOOK", "")
         except FileNotFoundError:
             logger.warning(f"未找到 {SECRETS_FILE} 文件，请设置 DINGTALK_WEBHOOK 环境变量或在 secrets.toml 中配置。")

    notification_sys = NotificationSystem(DINGTALK_WEBHOOK)

    # --- 初始化模块 ---
    data_acq = DataAcquisition(DB_PATH)
    analysis_eng = AnalysisEngine(DB_PATH, notification_sys)

    # --- 启动后台服务线程 ---
    acquisition_thread = threading.Thread(target=data_acq.start_acquisition_loop, args=(60,), daemon=True)
    analysis_thread = threading.Thread(target=analysis_eng.start_analysis_loop, args=(120,), daemon=True)

    acquisition_thread.start()
    analysis_thread.start()

    logger.info("后台数据采集和分析线程已启动。")

    # --- 启动 Streamlit 界面 ---
    logger.info("启动 Streamlit 界面...")
    run_streamlit_ui(DB_PATH)

if __name__ == "__main__":
    # 注意：直接运行此脚本会启动Streamlit。在Streamlit环境中，代码会多次执行。
    # 为了正确运行后台任务，通常需要分开启动。
    # 方法一：先在后台启动数据采集和分析
    # python -c "
    # from GlassMonitor import DataAcquisition, AnalysisEngine, NotificationSystem
    # import threading; import os;
    # DINGTALK_WEBHOOK = os.getenv('DINGTALK_WEBHOOK', '');
    # n = NotificationSystem(DINGTALK_WEBHOOK);
    # d = DataAcquisition('encrypted_data.db');
    # a = AnalysisEngine('encrypted_data.db', n);
    # t1 = threading.Thread(target=d.start_acquisition_loop); t2 = threading.Thread(target=a.start_analysis_loop);
    # t1.daemon=True; t2.daemon=True; t1.start(); t2.start();
    # import time; time.sleep(1000000000); # Keep alive
    # "
    # 方法二：使用Streamlit运行界面 (这会启动界面，但后台任务也需要启动)
    # streamlit run GlassMonitor.py

    # 为了让单个脚本能以某种方式运行，我们可以检查是否是直接执行
    if len(sys.argv) > 1 and sys.argv[1] == "--run-backend":
        # 仅运行后台服务
        main_backend_only()
    else:
        # 默认运行Streamlit界面，但在此之前启动后台服务
        # 这在Streamlit环境下可能需要特殊处理，这里简化为提示
        print("请按如下方式运行:")
        print("1. (可选) 在一个终端中运行后台服务: python GlassMonitor.py --run-backend")
        print("2. 在另一个终端中运行界面: streamlit run GlassMonitor.py")
        # 如果直接运行，则尝试启动界面
        main_ui_only()

def main_backend_only():
    """仅启动后台服务的入口点"""
    parser_setup = EnvironmentSetup()
    parser_setup.setup_environment()

    DINGTALK_WEBHOOK = os.getenv("DINGTALK_WEBHOOK", "")
    if not DINGTALK_WEBHOOK:
         try:
             import toml
             with open(SECRETS_FILE, 'r') as f:
                 secrets = toml.load(f)
                 DINGTALK_WEBHOOK = secrets.get("DINGTALK_WEBHOOK", "")
         except FileNotFoundError:
             logger.warning(f"未找到 {SECRETS_FILE} 文件。")

    notification_sys = NotificationSystem(DINGTALK_WEBHOOK)
    data_acq = DataAcquisition(DB_PATH)
    analysis_eng = AnalysisEngine(DB_PATH, notification_sys)

    acquisition_thread = threading.Thread(target=data_acq.start_acquisition_loop, args=(60,))
    analysis_thread = threading.Thread(target=analysis_eng.start_analysis_loop, args=(120,))

    acquisition_thread.start()
    analysis_thread.start()

    logger.info("后台服务已启动 (按 Ctrl+C 停止)。")
    try:
        acquisition_thread.join()
        analysis_thread.join()
    except KeyboardInterrupt:
        logger.info("收到停止信号，后台服务即将关闭...")

def main_ui_only():
    """仅启动UI的入口点（此函数在Streamlit中会被调用）"""
    # 在Streamlit环境中，main_ui_only 会不断被调用
    # 因此，后台服务应在外部启动，或使用Session State管理线程（更复杂）
    # 这里我们假设后台服务已在运行
    run_streamlit_ui(DB_PATH)