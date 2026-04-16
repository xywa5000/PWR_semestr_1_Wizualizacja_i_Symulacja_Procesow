import matplotlib.pyplot as plt
import numpy as np

from matplotlib.widgets import Button, Slider


def f(t, k, m_0):
    return np.exp(k*t) * m_0


t = np.linspace(0, 35000, 1000)


init_k = -0.000121
init_m_0 = 1000

fig, ax = plt.subplots()
line, = ax.plot(t, f(t, init_k, init_m_0), lw=2)
ax.set_xlabel('Time ')
ax.set_ylabel('Weight ')

fig.subplots_adjust(left=0.1, bottom=0.44)

axk = fig.add_axes([0.2, 0.2, 0.65, 0.03])
axm_0 = fig.add_axes([0.2, 0.1, 0.65, 0.03])

k_slider = Slider(
    ax=axk,
    label='k',
    valmin=-0.001,
    valmax=-0.000001,
    valinit=init_k,
    # orientation="vertical"
)

m_0_slider = Slider(
    ax=axm_0,
    label='Masa początkowa',
    valmin=1,
    valmax=5000,
    valinit=init_m_0,
    # orientation="vertical"
)


def update(val):
    line.set_ydata(f(t, k_slider.val, m_0_slider.val))
    # ax.set_ylim(np.min(line.get_ydata()), np.max(line.get_ydata()))
    fig.canvas.draw_idle()


k_slider.on_changed(update)
m_0_slider.on_changed(update)

resetax = fig.add_axes([0.8, 0.025, 0.1, 0.04])
button = Button(resetax, 'Reset', hovercolor='0.975')


def reset(event):
    k_slider.reset()
    m_0_slider.reset()


button.on_clicked(reset)
plt.show()
