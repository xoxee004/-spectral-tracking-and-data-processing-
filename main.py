import tkinter as tk
from tkinter import messagebox, ttk
import time
import numpy as np
import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.pylab import mpl
from scipy.signal import savgol_filter
from tkinter import messagebox
from ctypes import *
from numpy.fft import ifft, fft, fftfreq
from scale_change import connect_interactive_functions
from plot_setting import setup_plots  # 导入设置图形的函数
matplotlib.use('TkAgg')     # 换了matplotlib版本后就要加这个


# 前期准备——————————————————————————————————————————————————————————————
# 定义字体
mpl.rcParams['axes.unicode_minus'] = False  # 显示负号
mpl.rcParams['font.sans-serif'] = ['SimHei']  # 显示中文
error_code = 0
# 定义路径
lib = cdll.LoadLibrary(r"D:\Py_Test\sdk4.1\[4] USB Dome\[3] python demo for windows\SeaBreeze.dll")
devcount = lib.seabreeze_open_all_spectrometers(error_code)  # 打开所有光谱仪
# 定义预计算值
interp_wavelengths = np.arange(386.751, 1098.7, 0.1738156)  # 插值到指定波长间隔
n = len(interp_wavelengths)
freqs = np.fft.fftfreq(n, d=0.1738156)
# 定义MMI频率范围
lowcut = 0.02  # Hz，带通滤波范围
highcut = 0.024  # Hz
# 定义SPR频率范围
spr_cut = 0.0027 # Hz
# 定义integration_time
integration_time = 500*1000  # 500ms


# 鼠标定位坐标显示字体
class CustomNavigationToolbar2Tk(NavigationToolbar2Tk):
    def __init__(self, canvas, window):
        super().__init__(canvas, window)
        # 初始化自定义的标签
        self.custom_message_label = tk.Label(self, text="", font=("Times New Roman", 18), anchor="w")
        self.custom_message_label.pack(side=tk.RIGHT)

    def set_message(self, message):
        self.custom_message_label.config(text=message)

# 平滑函数
def savitzky_golay_smoothing(y, window_size, poly_order):
    return savgol_filter(y, window_size, poly_order)

# 矩阵求解
def matrix_solving(shift_M, shift_S):
    # 定义传感矩阵
    matrix = np.array([
        [0, 0.0346],
        [380, 0.32]
    ])
    # 求逆
    inverse_matrix = np.linalg.inv(matrix)
    # 定义偏移量向量
    shift_vector = np.array([shift_M, shift_S])
    # 将行向量转换为列向量
    shift_vector_column = shift_vector.reshape(-1, 1)
    # 计算浓度、温度变化值
    result = np.dot(inverse_matrix, shift_vector_column)

    return result

# 定义标签页窗口界面
def show_plot_window():
    # 创建新的Tkinter窗口
    plot_window = tk.Tk()
    plot_window.title("信号分析结果")
    # 窗口尺寸
    window_width = 950
    window_height = 800
    plot_window.geometry(f"{window_width}x{window_height}")

    # 创建一个Style对象
    style = ttk.Style()
    # 设置样式
    style.configure('TNotebook.Tab', font=('Times New Roman', 18))  # 调整字体和大小
    # 正确地创建带样式的Notebook（就是集合两个标签页的本子）
    notebook = ttk.Notebook(plot_window, style='TNotebook')
    notebook.pack(pady=10, expand=True)

    # 创建标签页
    tab1 = ttk.Frame(notebook)
    tab2 = ttk.Frame(notebook)
    notebook.add(tab1, text='信号解调')
    notebook.add(tab2, text='测量结果')

    # 调用 setup_plots 函数来设置图形
    # 接收plot_setting的设定
    fig1, axs1, lines1, concentration_text1, fig2, axs2, lines2, concentration_text2 = setup_plots()

    # 鼠标位置更新函数
    def update_cursor_position(event, toolbar):
        if event.inaxes:
            x, y = event.xdata, event.ydata
            toolbar.set_message(f"光标位置：x={x:.2f} y={y:.2f}")

    # 将第一个图形嵌入到第一个标签页
    canvas1 = FigureCanvasTkAgg(fig1, master=tab1)
    toolbar1 = CustomNavigationToolbar2Tk(canvas1, tab1)
    toolbar1.update()
    toolbar1.pack(side=tk.BOTTOM, fill=tk.X)    # 导航工具栏1放置

    canvas1.draw()
    canvas1.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    canvas1.mpl_connect('motion_notify_event', lambda event: update_cursor_position(event, toolbar1))

    # 将第二个图形嵌入到第二个标签页
    canvas2 = FigureCanvasTkAgg(fig2, master=tab2)
    toolbar2 = CustomNavigationToolbar2Tk(canvas2, tab2)
    toolbar2.update()
    toolbar2.pack(side=tk.BOTTOM, fill=tk.X)    # 导航工具栏2放置

    canvas2.draw()
    canvas2.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    canvas2.mpl_connect('motion_notify_event', lambda event: update_cursor_position(event, toolbar2))

    # 放标签页
    notebook.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

    # 连接交互功能（自定义的scale功能连接处）
    connect_interactive_functions(fig1)
    connect_interactive_functions(fig2)

    # 数据处理过程及动态图内容更新
    def process_and_update():
        wavelengths_M = []
        wavelengths_S = []
        times = []
        wavelengths_shifts = []
        start_time = time.time()
        while devcount > 0:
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

            # 数据处理—————————————————————

            # 记录原始图
            # 【线性插值】（使不均匀变均匀）
            interpolated_intensity_M = np.interp(interp_wavelengths, wavelengths_np, lightspec_np)

            intensity_S = savitzky_golay_smoothing(lightspec_np, 11, 3)
            interpolated_intensity_S = np.interp(interp_wavelengths, wavelengths_np, intensity_S)

            # 显示的原始谱：高平滑
            show_intensity = savitzky_golay_smoothing(interpolated_intensity_M, 20, 7)

            # SPR
            spr_intensity = interpolated_intensity_S / air_interpolated_intensity  # spr除去空气谱原始光强(空气减溶液，正值)

            # 【傅里叶变换】
            # MMI
            fft_result_M = fft(interpolated_intensity_M)  # fft_result是复数，alt取模
            # 此处用于fft图显示，暂不需要
            # alt1 = np.abs(fft_result_M) / n  # 归一化(两种fft常见归一化：1，除以点数；2，除以点数的平方根；此处用1)
            # SPR
            fft_result_S = fft(spr_intensity)
            temp_alt = np.abs(fft_result_S) / n
            # 此处用于fft图显示，暂不需要
            # alt2 = (temp_alt - min(temp_alt)) / (max(temp_alt) - min(temp_alt))

            # 【简单滤波】（手动设置，固定；但是范围精确度影响ifft结果细节“边缘效应”）：保留兴趣峰其他置0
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

            # 【逆傅里叶变换】
            ifft_result_M = np.real(ifft(fft_filtered_M))  # 取实部

            max_index_M = np.argmin(ifft_result_M)  # 找到ifft_result最大值的索引
            wavelength_M = interp_wavelengths[max_index_M]
            wavelengths_M.append(wavelength_M)
            delta_M = wavelengths_M[-1] - wavelengths_M[0]

            # SPR___________________________________________________________
            idx_spr = np.argmin(np.abs(freqs - spr_cut))  # 定位spr_cut频率值对应索引值

            # 用于运算数组（实际输出）
            fft_filtered_S = np.zeros_like(fft_result_S, dtype=np.complex128)
            fft_filtered_S[1:idx_spr + 1] = fft_result_S[1:idx_spr + 1]

            # 【逆傅里叶变换】
            temp_result = np.real(ifft(fft_filtered_S))
            ifft_result_S = (temp_result - min(temp_result)) / (max(temp_result) - min(temp_result))  # 取实部

            # 计算打印偏移量
            min_index_S = np.argmin(ifft_result_S)  # 找到ifft_result最大值的索引
            wavelength_S = interp_wavelengths[min_index_S]  # ifft最高峰对应波长值
            wavelengths_S.append(wavelength_S)  # 更新值（添加）

            # 记录当前时间
            current_time = time.time() - start_time
            times.append(current_time)

            # 假设 wavelength_shift 是某种波长偏移量（需自行定义计算逻辑）
            delta_S = wavelengths_S[-1]-wavelengths_S[0]  # 这里应该是你计算的波长偏移量
            wavelengths_shifts.append(delta_S)

            two_result = matrix_solving(delta_M, delta_S)

            # 【更新图形内容】
            # lines1[0].set_data(interp_wavelengths, interpolated_intensity_M)
            lines1[0].set_data(interp_wavelengths, show_intensity)
            lines1[1].set_data(interp_wavelengths, ifft_result_S)
            lines1[2].set_data(interp_wavelengths, ifft_result_M)
            # concentration_text1.set_text(f'干涉最低谷追踪: {wavelength_M:.2f}')
            lamda_S = np.abs(two_result[0,0])
            concentration_text1.set_text(f'浓度值: {lamda_S*100+0.6:.2f}%')
            fig1.canvas.draw()
            fig1.canvas.flush_events()

            # 散点图要用这个设置数据，而非set_data
            lines2.set_offsets(np.column_stack((times, wavelengths_S)))
            # if current_time > 60:
            #     lines2.set_xlim(0, current_time)
            lamda_M = np.abs(two_result[1, 0])
            concentration_text2.set_text(f'温度值: {lamda_M /100+25.3:.2f}度')
            fig2.canvas.draw()
            fig2.canvas.flush_events()

            plt.pause(0.2)

    # 启动数据处理和图形更新
    plot_window.after(100, process_and_update)
    plot_window.mainloop()

def start_air_spectrum_collection():
    global air_interpolated_intensity
    start_button.pack_forget()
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
    air_interpolated_intensity = np.interp(interp_wavelengths, air_wavelengths_np, smoothing_y)  # 给空气谱插值


    message_label.config(text="采集完成，是否开始测量？", font=("SimSun", 18))
    yes_button.pack(side=tk.LEFT, padx=45, pady=20)
    no_button.pack(side=tk.RIGHT, padx=45, pady=20)

def start_measurement():
    root.destroy()  # 关闭初始窗口
    show_plot_window()  # 打开新窗口显示动态图

def quit_program():
    root.quit()

# 创建初始窗口
root = tk.Tk()
root.title("光谱采集系统")
root.geometry("350x250")

message_label = tk.Label(root, text="点击开始进行采集空气谱", font=("SimSun", 20))
message_label.pack(pady=40)

start_button = tk.Button(root, text="开始", command=start_air_spectrum_collection, font=("SimSun", 20), width=5, height=1)
start_button.pack(pady=20)

yes_button = tk.Button(root, text="是", command=start_measurement, font=("SimSun", 20), width=5, height=1)
no_button = tk.Button(root, text="否", command=quit_program, font=("SimSun", 20), width=5, height=1)

root.mainloop()
