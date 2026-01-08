"""
生成PPT所需的数据图表
包括：训练损失曲线、准确率曲线、性能对比图
"""
import matplotlib.pyplot as plt
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

# 创建输出目录
output_dir = 'charts'
os.makedirs(output_dir, exist_ok=True)


def generate_loss_curve():
    """生成训练损失曲线图"""
    # 数据（基于实际训练结果）
    epochs = np.arange(1, 21)
    train_loss = [4.40, 4.37, 4.32, 4.27, 4.18, 4.02, 3.73, 3.29, 3.01, 2.90,
                   2.76, 2.63, 2.57, 2.49, 2.44, 2.40, 2.35, 2.33, 2.30, 2.29]
    val_loss = [4.38, 4.36, 4.32, 4.25, 4.15, 3.97, 3.70, 3.62, 3.59, 3.49,
                3.37, 3.29, 3.20, 3.13, 3.05, 2.96, 2.89, 2.85, 2.83, 2.82]
    
    # 创建图表
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, train_loss, 'b-', label='训练损失 (Train Loss)', 
             linewidth=2.5, marker='o', markersize=6)
    plt.plot(epochs, val_loss, 'r-', label='验证损失 (Validation Loss)', 
             linewidth=2.5, marker='s', markersize=6)
    
    # 设置坐标轴
    plt.xlabel('训练轮数 (Epoch)', fontsize=14, fontweight='bold')
    plt.ylabel('损失值 (Loss)', fontsize=14, fontweight='bold')
    plt.title('GRU4Rec模型训练损失曲线', fontsize=16, fontweight='bold', pad=20)
    plt.legend(fontsize=12, loc='upper right')
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # 设置坐标轴范围
    plt.xlim(0, 21)
    plt.xticks(range(0, 21, 5))
    plt.ylim(0, 5)
    
    # 标注最终值
    plt.annotate(f'最终: {train_loss[-1]:.2f}', 
                 xy=(20, train_loss[-1]), 
                 xytext=(15, train_loss[-1]+0.4),
                 fontsize=11,
                 arrowprops=dict(arrowstyle='->', color='blue', lw=1.5),
                 bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
    plt.annotate(f'最终: {val_loss[-1]:.2f}', 
                 xy=(20, val_loss[-1]), 
                 xytext=(15, val_loss[-1]-0.4),
                 fontsize=11,
                 arrowprops=dict(arrowstyle='->', color='red', lw=1.5),
                 bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
    
    # 保存
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '训练损失曲线.png'), dpi=300, bbox_inches='tight')
    print(f"[OK] 训练损失曲线图已保存: {output_dir}/训练损失曲线.png")
    plt.close()


def generate_accuracy_curve():
    """生成准确率曲线图"""
    # 数据
    epochs = np.arange(1, 21)
    train_acc = [2.67, 13.33, 22.67, 25.33, 22.67, 26.67, 24.00, 20.00, 21.33, 16.00,
                 16.00, 18.67, 16.00, 18.67, 17.33, 20.00, 18.67, 20.00, 20.00, 18.67]
    val_acc = [5.26, 10.53, 10.53, 10.53, 5.26, 0.00, 0.00, 0.00, 5.26, 15.79,
               21.05, 21.05, 26.32, 10.53, 5.26, 5.26, 15.79, 10.53, 10.53, 10.53]
    topk_acc = [14.67, 61.33, 74.67, 73.33, 70.67, 70.67, 69.33, 73.33, 69.33, 66.67,
                66.67, 70.67, 70.67, 69.33, 69.33, 70.67, 70.67, 72.00, 76.00, 72.00]
    
    # 创建图表
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, train_acc, 'g-', label='训练准确率 (Train Accuracy)', 
             linewidth=2.5, marker='o', markersize=6)
    plt.plot(epochs, val_acc, 'orange', label='验证准确率 (Validation Accuracy)', 
             linewidth=2.5, marker='s', markersize=6)
    plt.plot(epochs, topk_acc, 'purple', linestyle='--', 
             label='Top-K准确率 (Top-K Accuracy, K=10)', 
             linewidth=2.5, marker='^', markersize=6)
    
    plt.xlabel('训练轮数 (Epoch)', fontsize=14, fontweight='bold')
    plt.ylabel('准确率 (%)', fontsize=14, fontweight='bold')
    plt.title('GRU4Rec模型训练准确率曲线', fontsize=16, fontweight='bold', pad=20)
    plt.legend(fontsize=11, loc='lower right')
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # 设置坐标轴
    plt.xlim(0, 21)
    plt.xticks(range(0, 21, 5))
    plt.ylim(0, 80)
    
    # 标注Top-K准确率
    plt.annotate(f'Top-K准确率: {topk_acc[-1]:.2f}%', 
                 xy=(20, topk_acc[-1]), 
                 xytext=(12, topk_acc[-1]+5),
                 fontsize=11,
                 arrowprops=dict(arrowstyle='->', color='purple', lw=1.5),
                 bbox=dict(boxstyle='round', facecolor='lavender', alpha=0.7))
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '准确率曲线.png'), dpi=300, bbox_inches='tight')
    print(f"[OK] 准确率曲线图已保存: {output_dir}/准确率曲线.png")
    plt.close()


def generate_performance_comparison():
    """生成性能对比图"""
    # 数据
    scenarios = ['无缓存', '有缓存(Redis)']
    response_times = [750, 50]  # 毫秒
    colors = ['#ff6b6b', '#51cf66']
    
    # 创建柱状图
    plt.figure(figsize=(8, 6))
    bars = plt.bar(scenarios, response_times, color=colors, width=0.6, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # 添加数值标签
    for i, (bar, time) in enumerate(zip(bars, response_times)):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
                 f'{time}ms', ha='center', va='bottom', fontsize=14, fontweight='bold')
    
    # 添加提升标注
    plt.annotate('', xy=(1, 50), xytext=(0, 750),
                 arrowprops=dict(arrowstyle='<->', color='red', lw=3))
    plt.text(0.5, 400, '提升93.3%', ha='center', fontsize=16, 
             fontweight='bold', color='red',
             bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7, edgecolor='red', linewidth=2))
    
    plt.ylabel('响应时间 (毫秒)', fontsize=14, fontweight='bold')
    plt.title('Redis缓存性能提升对比', fontsize=16, fontweight='bold', pad=20)
    plt.ylim(0, 850)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    
    # 添加说明文字
    plt.text(0.5, -100, 'Redis缓存显著提升系统性能，响应时间减少93.3%', 
             ha='center', fontsize=11, style='italic')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '性能对比图.png'), dpi=300, bbox_inches='tight')
    print(f"[OK] 性能对比图已保存: {output_dir}/性能对比图.png")
    plt.close()


def generate_data_distribution():
    """生成数据分布饼图"""
    # 数据
    labels = ['商品数据', '用户数据', '行为记录']
    sizes = [81, 10, 104]
    colors = ['#4ecdc4', '#95e1d3', '#f38181']
    explode = (0.1, 0, 0)  # 突出商品数据
    
    # 创建饼图
    plt.figure(figsize=(8, 8))
    plt.pie(sizes, explode=explode, labels=labels, colors=colors,
            autopct='%1.1f%%', shadow=True, startangle=90,
            textprops={'fontsize': 12, 'fontweight': 'bold'})
    
    plt.title('数据集分布', fontsize=16, fontweight='bold', pad=20)
    
    # 添加图例
    plt.legend(labels=[f'{label}: {size}' for label, size in zip(labels, sizes)],
               loc='upper left', fontsize=11)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '数据分布图.png'), dpi=300, bbox_inches='tight')
    print(f"[OK] 数据分布图已保存: {output_dir}/数据分布图.png")
    plt.close()


def main():
    """主函数"""
    print("=" * 60)
    print("生成PPT数据图表")
    print("=" * 60)
    print()
    
    try:
        generate_loss_curve()
        generate_accuracy_curve()
        generate_performance_comparison()
        generate_data_distribution()
        
        print()
        print("=" * 60)
        print("[OK] 所有图表生成完成！")
        print("=" * 60)
        print(f"\n图表保存位置: {os.path.abspath(output_dir)}/")
        print("\n生成的图表文件:")
        print("  - 训练损失曲线.png")
        print("  - 准确率曲线.png")
        print("  - 性能对比图.png")
        print("  - 数据分布图.png")
        print("\n可以直接插入到PPT中使用！")
        
    except Exception as e:
        print(f"[ERROR] 生成图表时出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

