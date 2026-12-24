# 图设文件
import matplotlib.pyplot as plt

def setup_plots():
    # 图1：原始光谱图（插值后）
    fig1, axs1 = plt.subplots(1, 3, figsize=(15, 6))  # 1行3列

    axs1[0].set_xlim(385, 1100)
    axs1[0].set_ylim(0, 6500)
    axs1[0].set_xlabel('wavelengths', fontsize=15)
    axs1[0].set_ylabel('Intensity', fontsize=15)
    axs1[0].set_title('原始波形', fontsize=15)

    line1_1, = axs1[0].plot([], [], lw=1, color='r', label='')  # 同一轴只有一条线，不用改

    # 图2：频谱图（插值后）
    axs1[1].set_xlim(0, 0.06)
    axs1[1].set_ylim(0, 330)
    axs1[1].set_xlabel('frequency', fontsize=15)
    axs1[1].set_ylabel('Intensity', fontsize=15)
    axs1[1].set_title('频谱图', fontsize=15)

    line1_2, = axs1[1].plot([], [], lw=1, color='r', label='')  # 同一轴只有一条线，不用改

    # 图3：ifft图（插值后）
    axs1[2].set_xlim(385, 1100)
    axs1[2].set_ylim(-500, 500)
    axs1[2].set_xlabel('wavelengths', fontsize=15)
    axs1[2].set_ylabel('Intensity', fontsize=15)
    axs1[2].set_title('干涉信号', fontsize=15)

    line1_3, = axs1[2].plot([], [], lw=1, color='r', label='')  # 同一轴只有一条线，不用改
    concentration_text1 = axs1[2].text(0.5, 0.9, '', transform=axs1[0].transAxes, fontsize=15, ha='center')

    # 图4：原始光谱图（插值后）
    fig2, axs2 = plt.subplots(1, 3, figsize=(15, 6))  # 1行3列

    axs2[0].set_xlim(300, 1200)
    axs2[0].set_ylim(0, 1)
    axs2[0].set_xlabel('wavelengths', fontsize=15)
    axs2[0].set_ylabel('Intensity', fontsize=15)
    axs2[0].set_title('原始波形', fontsize=15)

    line2_1, = axs2[0].plot([], [], lw=1, color='r', label='')  # 同一轴只有一条线，不用改

    # 图5：频谱图（插值后）
    axs2[1].set_xlim(0, 0.075)
    axs2[1].set_ylim(0, 0.04)
    axs2[1].set_xlabel('frequency', fontsize=15)
    axs2[1].set_ylabel('Intensity', fontsize=15)
    axs2[1].set_title('频谱图', fontsize=15)

    line2_2, = axs2[1].plot([], [], lw=1, color='r', label='')  # 同一轴只有一条线，不用改

    # 图6：ifft图（插值后）
    axs2[2].set_xlim(300, 1200)
    axs2[2].set_ylim(0, 1)
    axs2[2].set_xlabel('wavelengths', fontsize=15)
    axs2[2].set_ylabel('Intensity', fontsize=15)
    axs2[2].set_title('SPR信号', fontsize=15)

    line2_3, = axs2[2].plot([], [], lw=3, color='r', label='')  # 同一轴只有一条线，不用改
    concentration_text2 = axs2[2].text(0.5, 0.9, '', transform=axs2[0].transAxes, fontsize=15, ha='center')

    return fig1, axs1, line1_1, line1_2, line1_3, concentration_text1, fig2, axs2, line2_1, line2_2, line2_3, concentration_text2
