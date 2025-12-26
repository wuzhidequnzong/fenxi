"""
数据分析示例脚本
对爬取的数据进行简单的可视化分析
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import glob

# 设置中文字体（避免乱码）
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 设置绘图风格
sns.set_style("whitegrid")


def load_latest_data(keyword: str) -> pd.DataFrame:
    """
    加载指定关键词的最新数据
    
    参数:
        keyword: 搜索关键词
    
    返回:
        DataFrame
    """
    processed_dir = Path("data/processed")
    pattern = f"{keyword}_*_processed.csv"
    files = glob.glob(str(processed_dir / pattern))
    
    if not files:
        raise FileNotFoundError(f"未找到关键词 '{keyword}' 的数据文件")
    
    # 获取最新文件
    latest_file = max(files, key=lambda x: Path(x).stat().st_mtime)
    print(f"加载数据: {latest_file}")
    
    return pd.read_csv(latest_file)


def analyze_ratings(df: pd.DataFrame, keyword: str):
    """分析评分分布"""
    plt.figure(figsize=(10, 6))
    
    # 转换评分为数值
    df['rating_num'] = pd.to_numeric(df['rating'], errors='coerce')
    
    # 绘制直方图
    plt.hist(df['rating_num'].dropna(), bins=20, edgecolor='black', alpha=0.7)
    plt.xlabel('评分')
    plt.ylabel('插件数量')
    plt.title(f'{keyword} - 插件评分分布')
    plt.grid(alpha=0.3)
    
    # 保存图片
    output_path = Path("analysis") / f"{keyword}_rating_distribution.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ 评分分布图已保存: {output_path}")
    plt.close()


def analyze_user_count(df: pd.DataFrame, keyword: str):
    """分析用户数量分布（Top 20）"""
    plt.figure(figsize=(12, 8))
    
    # 取前 20 名
    top20 = df.nsmallest(20, 'rank')
    
    # 绘制条形图
    plt.barh(top20['name'], top20['user_count'], color='steelblue')
    plt.xlabel('用户数量')
    plt.ylabel('插件名称')
    plt.title(f'{keyword} - Top 20 插件用户数')
    plt.gca().invert_yaxis()  # 反转 y 轴（排名从上到下）
    
    # 保存图片
    output_path = Path("analysis") / f"{keyword}_top20_users.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ 用户数排行图已保存: {output_path}")
    plt.close()


def generate_summary_report(df: pd.DataFrame, keyword: str):
    """生成统计摘要报告"""
    report = f"""
    {'='*50}
    📊 {keyword} - 数据分析报告
    {'='*50}
    
    基本信息:
    - 总插件数: {len(df)}
    - 有效评分数: {df['rating'].notna().sum()}
    
    评分统计:
    - 平均评分: {pd.to_numeric(df['rating'], errors='coerce').mean():.2f}
    - 最高评分: {pd.to_numeric(df['rating'], errors='coerce').max():.2f}
    - 最低评分: {pd.to_numeric(df['rating'], errors='coerce').min():.2f}
    
    用户数统计:
    - 总用户数: {df['user_count'].sum():,}
    - 平均用户数: {df['user_count'].mean():.0f}
    - 最高用户数: {df['user_count'].max():,}
    
    Top 5 插件（按用户数）:
    """
    
    top5 = df.nsmallest(5, 'rank')[['rank', 'name', 'rating', 'user_count']]
    for idx, row in top5.iterrows():
        report += f"\n    {row['rank']}. {row['name']}"
        report += f"\n       评分: {row['rating']} | 用户: {row['user_count']:,}"
    
    report += f"\n\n    {'='*50}\n"
    
    print(report)
    
    # 保存报告
    output_path = Path("analysis") / f"{keyword}_report.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"✅ 分析报告已保存: {output_path}")


def main():
    """主函数"""
    print("🔍 数据分析工具\n")
    
    # 输入关键词
    keyword = input("请输入要分析的关键词（如 etsy）: ").strip().lower()
    
    if not keyword:
        print("❌ 关键词不能为空")
        return
    
    try:
        # 加载数据
        df = load_latest_data(keyword)
        print(f"✅ 成功加载 {len(df)} 条记录\n")
        
        # 创建分析目录
        Path("analysis").mkdir(exist_ok=True)
        
        # 生成分析
        print("📊 正在生成分析...")
        generate_summary_report(df, keyword)
        analyze_ratings(df, keyword)
        analyze_user_count(df, keyword)
        
        print("\n✨ 分析完成！结果保存在 analysis/ 目录中")
        
    except FileNotFoundError as e:
        print(f"❌ {e}")
    except Exception as e:
        print(f"❌ 分析过程出错: {e}")


if __name__ == "__main__":
    main()

