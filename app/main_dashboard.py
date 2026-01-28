
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 设置页面配置
st.set_page_config(
    page_title="玻璃期货智能监控系统",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 应用CSS样式
def apply_custom_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1A1A1A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #2D2D2D;
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .positive {
        color: #00CC00;
    }
    .negative {
        color: #FF0000;
    }
    .warning {
        color: #FFD700;
    }
    </style>
    """, unsafe_allow_html=True)

def create_price_profit_chart():
    """创建价格-利润双轴图"""
    # 创建示例数据
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    prices = 1600 + np.random.randn(30).cumsum() * 10
    profits = 150 + np.random.randn(30).cumsum() * 5
    
    fig = go.Figure()
    
    # 价格线
    fig.add_trace(go.Scatter(
        x=dates, y=prices,
        mode='lines',
        name='玻璃价格',
        line=dict(color='#00CC00', width=2),
        yaxis='y1'
    ))
    
    # 利润线
    fig.add_trace(go.Scatter(
        x=dates, y=profits,
        mode='lines',
        name='生产利润',
        line=dict(color='#FFD700', width=2),
        yaxis='y2'
    ))
    
    # 更新布局 - 修复 Plotly 6.5.2 的API变更
    fig.update_layout(
        title="近30日价格-利润双轴图",
        xaxis_title="日期",
        yaxis=dict(
            title="价格(元/吨)",
            title_font=dict(color="#00CC00"),  # 旧版本兼容
            tickfont=dict(color="#00CC00")
        ),
        yaxis2=dict(
            title="利润(元/吨)",
            title_font=dict(color="#FFD700"),  # 旧版本兼容
            tickfont=dict(color="#FFD700"),
            anchor="x",
            overlaying="y",
            side="right"
        ),
        template="plotly_dark",
        height=400,
        legend=dict(
            x=0.01,
            y=0.99,
            bgcolor='rgba(255, 255, 255, 0.1)',
            bordercolor='rgba(255, 255, 255, 0.2)'
        )
    )
    
    return fig

def create_price_profit_chart_new_api():
    """使用新的Plotly API创建图表（兼容6.5.2+）"""
    # 创建示例数据
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    prices = 1600 + np.random.randn(30).cumsum() * 10
    profits = 150 + np.random.randn(30).cumsum() * 5
    
    fig = go.Figure()
    
    # 价格线
    fig.add_trace(go.Scatter(
        x=dates, y=prices,
        mode='lines',
        name='玻璃价格 (FG)',
        line=dict(color='#00CC00', width=2),
        yaxis='y1'
    ))
    
    # 利润线
    fig.add_trace(go.Scatter(
        x=dates, y=profits,
        mode='lines',
        name='生产利润',
        line=dict(color='#FFD700', width=2),
        yaxis='y2'
    ))
    
    # 使用新的API - 兼容 Plotly 6.5.2
    fig.update_layout(
        title=dict(
            text="近30日价格-利润双轴图",
            font=dict(size=16, color='white')
        ),
        xaxis=dict(
            title="日期",
            gridcolor='rgba(128, 128, 128, 0.2)',
            showgrid=True
        ),
        yaxis=dict(
            title=dict(
                text="价格(元/吨)",
                font=dict(color="#00CC00")
            ),
            tickfont=dict(color="#00CC00"),
            gridcolor='rgba(128, 128, 128, 0.2)',
            side='left'
        ),
        yaxis2=dict(
            title=dict(
                text="利润(元/吨)",
                font=dict(color="#FFD700")
            ),
            tickfont=dict(color="#FFD700"),
            anchor="x",
            overlaying="y",
            side="right",
            gridcolor='rgba(128, 128, 128, 0.1)'
        ),
        template="plotly_dark",
        height=400,
        plot_bgcolor='rgba(40, 40, 40, 0.8)',
        paper_bgcolor='rgba(40, 40, 40, 0.8)',
        legend=dict(
            x=0.01,
            y=0.99,
            bgcolor='rgba(0, 0, 0, 0.5)',
            bordercolor='rgba(255, 255, 255, 0.2)',
            font=dict(color='white')
        ),
        margin=dict(l=50, r=50, t=50, b=50)
    )
    
    return fig

def create_basis_chart():
    """创建基差图表"""
    dates = pd.date_range(end=datetime.now(), periods=10, freq='D')
    basis = -50 + np.random.randn(10).cumsum() * 5
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates, y=basis,
        mode='lines+markers',
        name='基差',
        line=dict(color='#1E90FF', width=2),
        marker=dict(size=6)
    ))
    
    # 零线
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="white",
        opacity=0.5,
        annotation_text="零线",
        annotation_position="bottom right"
    )
    
    # 使用新的API
    fig.update_layout(
        title=dict(
            text="近10日基差演变趋势",
            font=dict(size=14, color='white')
        ),
        xaxis_title="日期",
        yaxis_title="基差(元/吨)",
        template="plotly_dark",
        height=300,
        showlegend=True
    )
    
    return fig

def main():
    """主界面"""
    apply_custom_css()
    
    # 标题
    st.markdown('<h1 class="main-header">🧊 玻璃期货智能监控系统</h1>', 
                unsafe_allow_html=True)
    
    # 顶部状态栏
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("系统状态", "✅ 运行中", delta=None)
    
    with col2:
        st.metric("数据更新", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    with col3:
        st.metric("API状态", "正常")
    
    with col4:
        st.metric("风险状态", "安全")
    
    with col5:
        # 市场信号灯
        signal_color = "🟢"  # 默认绿色
        signal_text = "观望"
        st.markdown(f"### 市场信号 {signal_color}")
        st.markdown(f"**{signal_text}**")
    
    st.divider()
    
    # 核心指标卡
    st.subheader("📊 核心指标")
    metric_cols = st.columns(4)
    
    with metric_cols[0]:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("玻璃价格(FG)", "1650", "+25 (+1.52%)")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with metric_cols[1]:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("纯碱价格(SA)", "2100", "+15 (+0.72%)")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with metric_cols[2]:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("生产利润", "180", "-20 (-9.09%)", delta_color="inverse")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with metric_cols[3]:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("基差", "-50", "高贴水", delta_color="off")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.divider()
    
    # 图表区
    st.subheader("📈 价格与利润走势")
    
    # 检测Plotly版本并选择合适的图表创建方法
    try:
        import plotly
        plotly_version = plotly.__version__
        st.caption(f"Plotly版本: {plotly_version}")
        
        # 根据版本选择API
        if tuple(map(int, plotly_version.split('.')[:2])) >= (6, 5):
            fig = create_price_profit_chart_new_api()
        else:
            fig = create_price_profit_chart()
    except Exception as e:
        st.warning(f"检测Plotly版本时出错: {e}")
        fig = create_price_profit_chart_new_api()  # 默认使用新API
    
    st.plotly_chart(fig, width='stretch')
    
    # 基差图表
    st.subheader("📊 基差走势")
    basis_fig = create_basis_chart()
    st.plotly_chart(basis_fig, width='stretch')
    
    # 新闻区域
    st.subheader("📰 实时新闻与解读")
    
    # 示例新闻数据
    news_data = [
        {"title": "系统部署成功，开始运行", "score": 8.5, "time": datetime.now().strftime("%H:%M"), "sentiment": "利多"},
        {"title": "数据采集模块工作正常", "score": 7.2, "time": (datetime.now() - timedelta(minutes=5)).strftime("%H:%M"), "sentiment": "利多"},
        {"title": "分析引擎就绪，等待市场数据", "score": 9.0, "time": (datetime.now() - timedelta(minutes=10)).strftime("%H:%M"), "sentiment": "利多"},
    ]
    
    for news in news_data:
        color = "#00CC00" if news["score"] > 0 else "#FF0000" if news["score"] < 0 else "#FFD700"
        with st.expander(f"{news['time']} - {news['title']}"):
            st.markdown(f"**AI评分:** <span style='color:{color}'>{news['score']}</span>", 
                       unsafe_allow_html=True)
            st.markdown(f"**情绪:** {news['sentiment']}")
            st.markdown("**解读摘要:** 这是系统部署成功的测试新闻。实际系统将使用LLM对实时新闻进行量化分析。")
    
    # 侧边栏
    with st.sidebar:
        st.title("⚙️ 系统设置")
        
        st.subheader("数据源配置")
        data_source = st.selectbox(
            "选择数据源",
            ["AkShare", "财联社API", "混合模式"]
        )
        
        st.subheader("更新频率")
        update_freq = st.slider("数据更新频率(秒)", 30, 300, 60)
        
        st.subheader("预警设置")
        warning_level = st.select_slider(
            "预警级别",
            options=["低", "中", "高"]
        )
        
        if st.button("保存设置", type="primary"):
            st.success("设置已保存")
        
        st.markdown("---")
        st.info("玻璃期货智能监控系统 v1.0")
        st.caption("基于多因子共振的自动化双向预警系统")
        st.markdown("**系统状态:** 🟢 正常")
        st.markdown("**最后检查:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        # 系统操作按钮
        st.markdown("---")
        st.subheader("系统操作")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("手动刷新", width='stretch'):
                st.rerun()
        with col2:
            if st.button("查看日志", width='stretch'):
                st.info("日志查看功能待实现")

if __name__ == "__main__":
    main()


