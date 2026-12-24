# 缩放函数放到这里
import numpy as np
from numpy.fft import ifft, fft, fftfreq
import matplotlib.pyplot as plt

def zoom(event, fig):
    ax = event.inaxes
    if ax is None:
        return

    base_scale = 1.1
    if event.button == 'up':
        scale_factor = 1 / base_scale
    elif event.button == 'down':
        scale_factor = base_scale

    cur_xlim = ax.get_xlim()
    cur_ylim = ax.get_ylim()

    new_xlim = (cur_xlim[0], cur_xlim[1] * scale_factor)
    new_ylim = (cur_ylim[0], cur_ylim[1] * scale_factor)

    ax.set_xlim(new_xlim)
    ax.set_ylim(new_ylim)

    fig.canvas.draw_idle()

def on_drag(event):
    if event.button != 1 or event.inaxes is None:
        return

    ax = event.inaxes

    current_x_data = event.xdata
    current_y_data = event.ydata

    previous_x_data = ax._start_xdata
    previous_y_data = ax._start_ydata

    delta_x = current_x_data - previous_x_data
    delta_y = current_y_data - previous_y_data

    ax.set_xlim(ax.get_xlim() - delta_x)
    ax.set_ylim(ax.get_ylim() - delta_y)

    fig.canvas.draw_idle()

def on_press(event):
    if event.button != 1:
        return
    ax = event.inaxes
    if ax is None:
        return
    ax._start_xdata, ax._start_ydata = event.xdata, event.ydata

def on_release(event):
    if event.button != 1:
        return
    ax = event.inaxes
    if ax is None:
        return
    ax._start_xdata, ax._start_ydata = None, None

def connect_interactive_functions(fig):
    # for ax in fig.axes:
    fig.canvas.mpl_connect('scroll_event', lambda event: zoom(event, fig))
        # fig.canvas.mpl_connect('button_press_event', on_press)
        # fig.canvas.mpl_connect('motion_notify_event', on_drag)
        # fig.canvas.mpl_connect('button_release_event', on_release)
