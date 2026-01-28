#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复 Streamlit API 弃用警告
将 use_container_width 替换为 width 参数
"""

import os
import re

def fix_streamlit_api(file_path):
    """修复单个文件中的 Streamlit API 弃用问题"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 替换 use_container_width=True 为 width='stretch'
    content = re.sub(
        r'use_container_width=True',
        "width='stretch'",
        content
    )
    
    # 替换 use_container_width=False 为 width='content'
    content = re.sub(
        r'use_container_width=False',
        "width='content'",
        content
    )
    
    # 替换 st.plotly_chart(fig, use_container_width=True)
    content = re.sub(
        r'st\.plotly_chart\(([^,]+),\s*use_container_width=True\)',
        r"st.plotly_chart(\1, width='stretch')",
        content
    )
    
    # 替换 st.altair_chart(chart, use_container_width=True)
    content = re.sub(
        r'st\.altair_chart\(([^,]+),\s*use_container_width=True\)',
        r"st.altair_chart(\1, width='stretch')",
        content
    )
    
    # 替换按钮中的 use_container_width
    content = re.sub(
        r'use_container_width=True',
        "width='stretch'",
        content
    )
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 已修复: {file_path}")
        return True
    else:
        print(f"⚠️  无需修复: {file_path}")
        return False

def main():
    print("=" * 60)
    print("Streamlit API 弃用警告修复工具")
    print("=" * 60)
    
    files_to_check = [
        "app/main_dashboard.py",
        "app/dashboard_simple.py",
    ]
    
    fixed_count = 0
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            if fix_streamlit_api(file_path):
                fixed_count += 1
    
    print(f"\n总共检查了 {len(files_to_check)} 个文件，修复了 {fixed_count} 个文件")
    
    if fixed_count > 0:
        print("\n✅ 修复完成！请重启 Streamlit 应用。")
    else:
        print("\n✅ 所有文件都已是最新API。")

if __name__ == "__main__":
    main()
