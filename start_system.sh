#!/bin/bash

echo "========================================"
echo "  玻璃期货智能监控系统 - 优化启动脚本"
echo "========================================"
echo "启动时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 检查虚拟环境
if [ -d "venv" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
else
    echo "创建虚拟环境..."
    python3.12 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
fi

# 检查并安装 Watchdog（可选但推荐）
echo "检查依赖..."
if python -c "import watchdog" &> /dev/null; then
    echo "✅ Watchdog 已安装"
else
    echo "安装 Watchdog 以提升性能..."
    pip install watchdog -q
fi

# 检查关键依赖
REQUIRED_MODULES=("streamlit" "plotly" "akshare" "pandas" "numpy")
for module in "${REQUIRED_MODULES[@]}"; do
    if python -c "import $module" &> /dev/null; then
        echo "✅ $module 可用"
    else
        echo "❌ $module 未安装，正在安装..."
        pip install $module -q
    fi
done

echo ""
echo "系统信息:"
python --version
echo "Streamlit $(python -c "import streamlit; print(streamlit.__version__)")"
echo "Plotly $(python -c "import plotly; print(plotly.__version__)" 2>/dev/null || echo 'N/A')"

echo ""
echo "请选择启动模式:"
echo "1. 🚀 启动 Web 可视化界面 (推荐)"
echo "2. 🧪 运行完整测试套件"
echo "3. 🔧 系统配置检查"
echo "4. 📊 数据采集测试"
echo "5. 🛑 停止所有相关进程"
read -p "请输入选项 (1-5): " mode

case $mode in
    1)
        echo "启动 Web 可视化界面..."
        echo "访问地址: http://localhost:8501"
        echo "按 Ctrl+C 停止服务"
        echo ""
        # 启用详细日志和性能优化
        streamlit run app/main_dashboard.py \
            --server.enableCORS=false \
            --server.enableXsrfProtection=false \
            --browser.gatherUsageStats=false
        ;;
    2)
        echo "运行完整测试套件..."
        python -m pytest tests/ -v
        ;;
    3)
        echo "系统配置检查..."
        python check_env.py
        ;;
    4)
        echo "数据采集测试..."
        python -c "
import akshare as ak
try:
    data = ak.futures_main_sina('FG0')
    print('✅ 玻璃期货数据获取成功:')
    print(data[['最新价', '涨跌额', '涨跌幅']].head())
except Exception as e:
    print(f'❌ 数据获取失败: {e}')
"
        ;;
    5)
        echo "停止所有相关进程..."
        pkill -f "streamlit" 2>/dev/null || true
        pkill -f "python.*GlassMonitor" 2>/dev/null || true
        echo "✅ 已停止相关进程"
        ;;
    *)
        echo "无效选项"
        exit 1
        ;;
esac
