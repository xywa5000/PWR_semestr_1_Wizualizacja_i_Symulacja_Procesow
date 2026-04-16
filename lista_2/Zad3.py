import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import RadioButtons

from matplotlib.widgets import Button, Slider


def step(t, T, k):
    return k * (t - T + T * (np.exp(-t/T)))


def dirac(t, T, k):
    return k - k * (np.exp(-t/T))


t = np.linspace(0, 25, 1000)
init_T = 5
init_k = 1
init_type = "Skok jednostkowy"

fig, ax = plt.subplots()
line, = ax.plot(t, step(t, init_T, init_k), lw=2)
ax.set_xlabel('Time [s]')
ax.set_ylabel('y(t)')

fig.subplots_adjust(left=0.2, bottom=0.34)

axT = fig.add_axes([0.2, 0.2, 0.65, 0.03])
axk = fig.add_axes([0.2, 0.1, 0.65, 0.03])
rax = fig.add_axes([0.02, 0.7, 0.15, 0.15], facecolor='#f0f0f0')

T_slider = Slider(
    ax=axT,
    label='Parametr T',
    valmin=0.01,
    valmax=10,
    valinit=init_T,
    # orientation="vertical"
)

k_slider = Slider(
    ax=axk,
    label='Parametr k',
    valmin=-10,
    valmax=10,
    valinit=init_k,
    # orientation="vertical"
)

radio = RadioButtons(
        rax,
        ('Skok jednostkowy', 'Delta Diraca')
)


def update(val):
    if radio.value_selected == "Skok jednostkowy":
        line.set_ydata(step(t, T_slider.val, k_slider.val))
    else:
        line.set_ydata(dirac(t, T_slider.val, k_slider.val))
    ax.set_ylim(np.min(line.get_ydata()), np.max(line.get_ydata()))
    fig.canvas.draw_idle()


T_slider.on_changed(update)
k_slider.on_changed(update)
radio.on_clicked(update)

resetax = fig.add_axes([0.8, 0.025, 0.1, 0.04])
button = Button(resetax, 'Reset', hovercolor='0.975')


def reset(event):
    T_slider.reset()
    k_slider.reset()
    radio.set_active(0)


button.on_clicked(reset)
plt.show()
