# Savitzky-Golay滤波器
import tkinter as tk
from tkinter import messagebox
import time
from ctypes import *
import matplotlib.pyplot as plt
from matplotlib.pylab import mpl
import numpy as np
from numpy.fft import ifft, fft, fftfreq
from scale_function import connect_interactive_functions
from plot_set import setup_plots  # 导入设置图形的函数
from scipy.signal import savgol_filter
# 创建主窗口——————————————————————————————————————————————————————————————
root = tk.Tk()
root.title("光谱采集系统")
root.geometry("350x250")

message_label = tk.Label(root, text="点击开始进行采集空气谱", font=("SimSun", 20))

# 创建消息标签
message_label.pack(pady=40)



# 前期准备——————————————————————————————————————————————————————————————
# 定义字体
mpl.rcParams['axes.unicode_minus'] = False  # 显示负号
mpl.rcParams['font.sans-serif'] = ['SimHei']  # 显示中文
error_code = 0
# 定义路径
lib = cdll.LoadLibrary(r"D:\mmi_spr\sdk4.1\sdk4.1\[4] USB Dome\[3] python demo for windows\SeaBreeze.dll")
devcount = lib.seabreeze_open_all_spectrometers(error_code)  # 打开所有光谱仪
# 定义预计算值
interp_wavelengths = np.arange(386.751, 1098.7, 0.1738156)  # 插值到指定波长间隔
n = len(interp_wavelengths)
freqs = np.fft.fftfreq(n, d=0.1738156)
# 定义MMI频率范围
lowcut =0.0221# Hz，带通滤波范围
highcut =0.0278 # Hz
# 定义SPR频率范围
spr_cut =0.004    # Hz
# 定义integration_time
integration_time = 500*1000  # 500ms


# 图预备————————————————（图的布局还要改）
# 调用 setup_plots 函数来设置图形
fig1, axs1, line1_1, line1_2, line1_3, concentration_text1, fig2, axs2, line2_1, line2_2, line2_3, concentration_text2 = setup_plots()


# 交互功能————————————————
# 绘制相同的图像参数到所有子图中
for ax in axs1:
    ax.plot([], [], lw=1, color='r', label='')
    ax.set_autoscale_on(False)  # 禁用自动缩放

for ax in axs2:
    ax.plot([], [], lw=1, color='r', label='')
    ax.set_autoscale_on(False)  # 禁用自动缩放

# 连接交互功能
connect_interactive_functions(fig1)
connect_interactive_functions(fig2)

# _______________________________________________________平滑处理函数
# window_size必须是奇数，越大平滑效果越明显，但是细节丢失；poly_order决定多项式拟合阶数太大容易过拟合。
# 窗口大小越大高频噪声越可能消失，多项式阶数越低越能去除高频噪声（推荐window7~21奇数，11开始；阶数3最好）
def savitzky_golay_smoothing(y, window_size, poly_order):
    return savgol_filter(y, window_size, poly_order)

# ——————————————————————————————————————————————————————————————————————————窗口开始及数据采集、处理

def start_air_spectrum_collection():
    global air_interpolated_intensity  # 定义air_interpolated_intensity为全局变量（让不同函数里能相互用里面的值）
    # 隐藏“开始”按钮
    start_button.pack_forget()

    # 显示"正在采集空气谱"消息
    message_label.config(text="正在采集空气谱……")
    root.update_idletasks()

    # 采集空气谱（第三次替代后取出数据）————————————————————————————————————
    for _ in range(3):  # 显得牛逼
        index = 0
        lib.seabreeze_set_integration_time_microsec(index, error_code, integration_time)  # 设置积分时间
        air_wavelengths_c = (c_double * 4096)()
        lib.seabreeze_get_wavelengths(index, error_code, air_wavelengths_c, 4096)  # 获取波长
        air_wavelengths_np = np.ctypeslib.as_array(air_wavelengths_c).astype(np.float64)

        lib.seabreeze_set_laser_power(index, error_code, 500)  # 设置激光器功率

        air_lightspec_c = (c_double * 4096)()
        lib.seabreeze_get_formatted_spectrum(index, error_code, air_lightspec_c, 4096)  # 获取亮光谱
        air_lightspec_np = np.ctypeslib.as_array(air_lightspec_c).astype(np.float64)

        lib.seabreeze_set_laser_power(index, error_code, 0)

    # 拿到第三次采集的样本点
    smoothing_y = savitzky_golay_smoothing(air_lightspec_np, 11, 3)
    air_interpolated_intensity = np.interp(interp_wavelengths, air_wavelengths_np,  smoothing_y)    # 给空气谱插值



    # 显示完成消息
    message_label.config(text="采集完成，是否开始测量？", font=("SimSun", 18))
    yes_button.pack(side=tk.LEFT, padx=45, pady=20)
    no_button.pack(side=tk.RIGHT, padx=45, pady=20)

def start_measurement():
    messagebox.showinfo("Tips", "开始测量！")
    # 开始测量——————————————————————————————————————————————————————————————
    # 放一些东西到循环外，减少工作量（for speed）
    plt.ion()  # 开启交互（只需一次）

    wavelengths_M = []
    wavelengths_S = []

    intensities_S = []
    m = 0
    while devcount > 0:  # 如果有光谱仪
        # 取数据————————————————————————
        index = 0
        lib.seabreeze_set_integration_time_microsec(index, error_code, integration_time)  # 设置积分时间

        wavelengths_c = (c_double * 4096)()
        lib.seabreeze_get_wavelengths(index, error_code, wavelengths_c, 4096)  # 获取波长
        wavelengths_np = np.ctypeslib.as_array(wavelengths_c).astype(np.float64)  # 波长转换类型（c-numpy类型）

        # 激光器控制（似无用）
        # lib.seabreeze_set_laser_switch(index, error_code, 0)  # 关闭激光器（ctrl+/加或解除注释）
        # lib.seabreeze_set_laser_switch(index, error_code, 1)  # 打开激光器
        # lib.seabreeze_set_laser_power(index, error_code, 500)  # 设置激光器功率

        lightspec_c = (c_double * 4096)()
        lib.seabreeze_get_formatted_spectrum(index, error_code, lightspec_c, 4096)  # 获取亮光谱（未去除背景）
        lightspec_np = np.ctypeslib.as_array(lightspec_c).astype(np.float64)  # 波长转换类型（c-numpy类型）

        # lib.seabreeze_set_laser_power(index, error_code, 0)

        # 数据处理——————————————————————————————————————————————————————————————————

        # 记录原始图
        # 线性插值（使不均匀变均匀）# MMI
        interpolated_intensity_M = np.interp(interp_wavelengths, wavelengths_np, lightspec_np)

        intensity_S = savitzky_golay_smoothing(lightspec_np, 11, 3)
        interpolated_intensity_S = np.interp(interp_wavelengths, wavelengths_np, intensity_S)
        line1_1.set_data(interp_wavelengths, interpolated_intensity_M)
        fig1.canvas.draw()  # 画图
        fig1.canvas.flush_events()   # 保持更新交互信息（入/出）
        # SPR
        spr_intensity = interpolated_intensity_S / air_interpolated_intensity  # spr除去空气谱原始光强(空气减溶液，正值)
        # spr_intensity_to1 = (spr_intensity - min(spr_intensity))/(max(spr_intensity) - min(spr_intensity))  # 归一化

        line2_1.set_data(interp_wavelengths, spr_intensity)
        fig2.canvas.draw()
        fig2.canvas.flush_events()

        # 傅里叶变换
        # MMI
        fft_result_M = fft(interpolated_intensity_M)    # fft_result是复数，alt取模
        alt1 = np.abs(fft_result_M) / n  # 归一化(两种fft常见归一化：1，除以点数；2，除以点数的平方根；此处用1)

        line1_2.set_data(freqs, alt1)
        fig1.canvas.draw()
        fig1.canvas.flush_events()

        # SPR
        fft_result_S = fft(spr_intensity)
        # alt2 = np.abs(fft_result_S) / n
        # 试一下(success)
        temp_alt = np.abs(fft_result_S) / n
        alt2 = (temp_alt - min(temp_alt)) / (max(temp_alt) - min(temp_alt))

        line2_2.set_data(freqs, alt2)
        fig2.canvas.draw()
        fig2.canvas.flush_events()

        # 简单滤波（手动设置，固定；但是范围精确度影响ifft结果细节“边缘效应”）：保留兴趣峰其他置0
        # MMI__________________________________________________________
        idx_low = np.argmin(np.abs(freqs - lowcut))
        idx_high = np.argmin(np.abs(freqs - highcut))

        if idx_low < 0:
            idx_low = 0
        if idx_high >= len(freqs):
            idx_high = len(freqs) - 1
        if idx_high < idx_low:
            idx_high, idx_low = idx_low, idx_high

        fft_filtered_M = np.zeros_like(fft_result_M, dtype=np.complex128)
        fft_filtered_M[idx_low:idx_high + 1] = fft_result_M[idx_low:idx_high + 1]
        fft_filtered_M[-idx_high:-idx_low + 1] = fft_result_M[-idx_high:-idx_low + 1]

        # 去除直流成分
        fft_filtered_M[0] = 0

        # 逆傅里叶变换
        ifft_result_M = np.real(ifft(fft_filtered_M))  # 取实部

        # min_index_M = np.argmin(ifft_result_M)  # 找到ifft_result最小值的索引
        # wavelength_M = interp_wavelengths[min_index_M]  # ifft最低谷对应波长值
        # wavelengths_M.append(wavelength_M)  # 更新值（添加）

        max_index_M = np.argmax(ifft_result_M)  # 找到ifft_result最大值的索引
        wavelength_M = interp_wavelengths[max_index_M]
        wavelengths_M.append(wavelength_M)

        line1_3.set_data(interp_wavelengths, ifft_result_M)

        delta_mmi = wavelengths_M[-1] - wavelengths_M[0]
        # 温度值_________________
        # 到时候直接替换成经验公式函数（自定义计算函数）
        # 用set_text方法更新文本内容
        concentration_text1.set_text(f'干涉最低谷追踪: {wavelength_M:.2f}')  # 格式化为两位小数
        fig1.canvas.draw()
        fig1.canvas.flush_events()

        # 打印最高峰对应波长和波长偏移量
        # print('干涉信号最高峰波长'+str(wavelength_M))
        # print('干涉信号偏移量：'+str(delta_mmi))  # 此处是先将传感器放于25度水（校准溶液），取两个ifft最高峰波长初值（SPR信号+MMI信号）

        # SPR___________________________________________________________
        idx_spr = np.argmin(np.abs(freqs - spr_cut))  # 定位spr_cut频率值对应索引值

        # 用于运算数组（实际输出）
        fft_filtered_S = np.zeros_like(fft_result_S, dtype=np.complex128)
        fft_filtered_S[1:idx_spr + 1] = fft_result_S[1:idx_spr + 1]

        # 逆傅里叶变换
        temp_result = np.real(ifft(fft_filtered_S))
        ifft_result_S = (temp_result-min(temp_result))/(max(temp_result)-min(temp_result))  # 取实部

        # 计算打印偏移量
        min_index_S = np.argmin(ifft_result_S)  # 找到ifft_result最大值的索引
        wavelength_S = interp_wavelengths[min_index_S]  # ifft最高峰对应波长值
        wavelengths_S.append(wavelength_S)  # 更新值（添加）

        line2_3.set_data(interp_wavelengths, ifft_result_S)

        delta_spr = wavelengths_S[-1] - wavelengths_S[0]
        # 定x看y
        # if m == 0:
        #     fir st_index_S = np.argmin(ifft_result_S)  # 找到第一次ifft_result最小值的索引
        #     m = m + 1
        #
        # intensity_S = ifft_result_S[first_index_S]  # 索引值不变对应波长，即同一个点的波长偏移
        # intensities_S.append(intensity_S)  # 更新值（添加）
        #
        # delta_spr = intensities_S[-1] - intensities_S[0]
        # line2_3.set_data(interp_wavelengths, ifft_result_S)
        # 浓度值_________________
        # 到时候直接替换成经验公式函数（自定义计算函数）
        # 用set_text方法更新文本内容
        concentration_text2.set_text(f'spr最低谷追踪: {wavelength_S:.2f}')  # 格式化为两位小数
        fig2.canvas.draw()
        fig2.canvas.flush_events()

        # 打印最高峰对应波长和波长偏移量
        # print('SPR信号最高峰波长' + str(wavelength_S))
        # print('SPR信号偏移量' + str(delta_spr))
        plt.pause(0.2)

    lib.seabreeze_close_all_spectrometers(error_code)   # 关闭所有光谱仪
    plt.ioff()  # 关图
    plt.show()
    root.after(100, root.destroy)  # 0.1 秒后关闭窗口

    # messagebox.showinfo("Tips", "样本谱采集完成")
    # root.after(100, root.destroy)  # 0.1 秒后关闭窗口

def quit_program():
    root.quit()

# 创建开始按钮
start_button = tk.Button(root, text="开始", command=start_air_spectrum_collection, font=("SimSun", 20), width=5, height=1)  # 连结按钮对应操作
start_button.pack(pady=20)  # pack（）方法将按钮放上主窗

# 创建“是”和“否”按钮
yes_button = tk.Button(root, text="是", command=start_measurement, font=("SimSun", 20), width=5, height=1)
no_button = tk.Button(root, text="否", command=quit_program, font=("SimSun", 20), width=5, height=1)

# 运行主循环
root.mainloop()
