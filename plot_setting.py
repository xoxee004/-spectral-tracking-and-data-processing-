import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches

def setup_plots():

    # 实际尺寸
    fig_width_cm = 15  # 总宽度
    fig_height_cm = 10  # 总高度

    # 创建 Figure
    fig1 = Figure(figsize=(fig_width_cm, fig_height_cm))

    # 计算比例
    width_ratios = [10 / fig_width_cm, 0.2 / fig_width_cm, 7.76 / fig_width_cm]  # 将厘米转换为相对于总宽度的比例
    height_ratios = [5 / fig_height_cm, 7 / fig_height_cm, 2.5 / fig_height_cm, 7 / fig_height_cm, 5 / fig_height_cm]

    # 使用 GridSpec 创建布局
    gs = gridspec.GridSpec(5, 3, figure=fig1, width_ratios=width_ratios, height_ratios=height_ratios)

    # 第一张图：左侧占据两行
    ax1 = fig1.add_subplot(gs[1:4, 0])  # 这一列占据第 1 到 3 行
    ax1.set_title('原始波形', fontsize=20)
    ax1.set_xlim(380, 1050)
    ax1.set_ylim(0, 12000)
    ax1.tick_params(axis='x',  labelsize=15)
    ax1.tick_params(axis='y', labelsize=15)
    ax1.set_xlabel('波长(nm)', fontsize=15)
    ax1.set_ylabel('光强(a.u.)', fontsize=15)
    line1_1, = ax1.plot([], [], lw=2, color='#54E78C', label='')

    # 第二张图：右上角
    ax2 = fig1.add_subplot(gs[0:2, 2])  # 右上角位置
    ax2.set_title('共振信号', fontsize=20)
    ax2.set_xlim(300, 1200)
    ax2.set_ylim(-0.1, 1.1)
    ax2.tick_params(axis='x', labelsize=15)
    ax2.tick_params(axis='y', labelsize=15)
    ax2.set_xlabel('波长(nm)', fontsize=15, loc='right')
    ax2.set_ylabel('光强(a.u.)', fontsize=15)


    line1_2, = ax2.plot([], [], lw=3, color='#FD0404', label='')

    # 第三张图：右下角
    ax3 = fig1.add_subplot(gs[3:, 2])  # 右下角位置
    ax3.set_title('干涉信号', fontsize=20)
    ax3.set_xlim(385, 1000)
    ax3.set_ylim(-800, 800)
    ax3.tick_params(axis='x', labelsize=15)
    ax3.tick_params(axis='y', labelsize=15)
    ax3.set_xlabel('波长(nm)', fontsize=15, loc='right')
    ax3.set_ylabel('光强(a.u.)', fontsize=15)
    line1_3, = ax3.plot([], [], lw=2, color='#3D64FF', label='')

    fig2 = Figure(figsize=(fig_width_cm, fig_height_cm))  # 使用任何plt相关（故不用plt创建图形），必然会默认fig1 fig2单独弹出，Figure就不会
    # 第四张图：浓度梯度图
    ax4 = fig2.add_subplot(111)  # 只有一张图时用这个参数
    ax4.set_title('浓度梯度图', fontsize=20)
    ax4.set_xlim(0, 180)
    ax4.set_ylim(610, 700)
    ax4.tick_params(axis='x', labelsize=18)
    ax4.tick_params(axis='y', labelsize=18)
    ax4.set_xlabel('时间(s)', fontsize=18)
    ax4.set_ylabel('共振波谷波长(nm)', fontsize=18)
    line2_1 = ax4.scatter([], [], s=50, color='r', label='')  # 点的大小颜色
    concentration_text1 = ax4.text(0.5, 0.9, '', transform=ax4.transAxes, fontsize=20, ha='center')
    concentration_text2 = ax4.text(0.5, 0.7, '', transform=ax4.transAxes, fontsize=20, ha='center')

    # 添加箭头从 ax1 指向 ax2
    ax1.annotate('', xy=(1.15, 0.75), xytext=(1, 0.5),
                 arrowprops=dict(facecolor='#0000FF', arrowstyle='->'),
                 xycoords='axes fraction', textcoords='axes fraction')

    # 添加箭头从 ax1 指向 ax3
    ax1.annotate('', xy=(1.15, 0.25), xytext=(1, 0.5),
                 arrowprops=dict(facecolor='#FF0000', arrowstyle='->'),
                 xycoords='axes fraction', textcoords='axes fraction')


    # 返回句柄
    return fig1, [ax1, ax2, ax3], [line1_1, line1_2, line1_3], concentration_text1, fig2, ax4, line2_1, concentration_text2