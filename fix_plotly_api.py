
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复 Plotly API 兼容性问题
Plotly 6.5.2+ 移除了 titlefont 属性，改用 title_font
"""

import plotly
import sys

def check_plotly_version():
    """检查 Plotly 版本"""
    version = plotly.__version__
    print(f"当前 Plotly 版本: {version}")
    
    # 解析版本号
    major, minor, patch = version.split('.')[:3]
    major = int(major)
    minor = int(minor)
    
    if major >= 6 and minor >= 5:
        print("✅ 检测到 Plotly 6.5+，需要使用新API")
        return "new"
    else:
        print("✅ 检测到 Plotly 旧版本，使用旧API")
        return "old"

def fix_dashboard_file():
    """修复主仪表板文件"""
    file_path = "app/main_dashboard.py"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找并替换 titlefont 为 title_font
        if "titlefont=dict" in content:
            print("发现需要修复的 titlefont 属性")
            
            # 替换 yaxis 配置
            content = content.replace(
                "titlefont=dict(color=\"#00CC00\")",
                "title_font=dict(color=\"#00CC00\")"
            )
            content = content.replace(
                "titlefont=dict(color=\"#FFD700\")",
                "title_font=dict(color=\"#FFD700\")"
            )
            
            # 更通用的替换
            content = content.replace("titlefont=", "title_font=")
            
            print("✅ 已修复 titlefont -> title_font")
        
        # 检查是否还有其他API问题
        if "tickfont=" in content:
            print("✅ tickfont 属性正常")
        
        # 保存修复后的文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 已修复文件: {file_path}")
        
    except Exception as e:
        print(f"❌ 修复文件时出错: {e}")
        return False
    
    return True

def create_compatible_chart_code():
    """创建兼容新旧版本的图表代码"""
    
    compatible_code = '''
def create_compatible_chart():
    """创建兼容新旧Plotly版本的图表"""
    import plotly.graph_objects as go
    
    # 创建图表数据
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    prices = 1600 + np.random.randn(30).cumsum() * 10
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates, y=prices,
        mode='lines',
        name='玻璃价格',
        line=dict(color='#00CC00', width=2)
    ))
    
    # 检测Plotly版本
    try:
        import plotly
        version = plotly.__version__
        major_version = int(version.split('.')[0])
        
        if major_version >= 6:
            # 新版本API
            fig.update_layout(
                title=dict(text="价格走势", font=dict(size=16)),
                yaxis=dict(
                    title=dict(text="价格(元/吨)", font=dict(color="#00CC00")),
                    tickfont=dict(color="#00CC00")
                )
            )
        else:
            # 旧版本API
            fig.update_layout(
                title="价格走势",
                yaxis=dict(
                    title="价格(元/吨)",
                    titlefont=dict(color="#00CC00"),
                    tickfont=dict(color="#00CC00")
                )
            )
    except:
        # 默认使用新API
        fig.update_layout(
            title=dict(text="价格走势", font=dict(size=16)),
            yaxis=dict(
                title=dict(text="价格(元/吨)", font=dict(color="#00CC00")),
                tickfont=dict(color="#00CC00")
            )
        )
    
    return fig
'''
    
    print("\n=== 兼容性图表代码 ===")
    print(compatible_code)
    
    return compatible_code

def main():
    print("=" * 60)
    print("Plotly API 兼容性修复工具")
    print("=" * 60)
    
    # 检查版本
    api_version = check_plotly_version()
    
    # 修复文件
    print("\n" + "=" * 60)
    print("修复仪表板文件...")
    
    if fix_dashboard_file():
        print("\n✅ 文件修复完成")
    else:
        print("\n❌ 文件修复失败")
        sys.exit(1)
    
    # 提供兼容性建议
    print("\n" + "=" * 60)
    print("API 兼容性建议:")
    
    if api_version == "new":
        print("""
对于 Plotly 6.5+ 版本，请使用以下API格式：

✅ 正确的（新API）：
    fig.update_layout(
        yaxis=dict(
            title=dict(
                text="价格",
                font=dict(color="#00CC00")  # 注意：是 title=dict(...)
            ),
            tickfont=dict(color="#00CC00")
        )
    )

❌ 错误的（旧API）：
    fig.update_layout(
        yaxis=dict(
            title="价格",
            titlefont=dict(color="#00CC00")  # 已废弃
        )
    )
        """)
    else:
        print("""
您使用的是 Plotly 旧版本，可以继续使用旧API格式：

    fig.update_layout(
        yaxis=dict(
            title="价格",
            titlefont=dict(color="#00CC00"),  # 旧版本可用
            tickfont=dict(color="#00CC00")
        )
    )
        """)
    
    print("\n✅ 修复完成！请重启 Streamlit 应用。")

if __name__ == "__main__":
    main()


