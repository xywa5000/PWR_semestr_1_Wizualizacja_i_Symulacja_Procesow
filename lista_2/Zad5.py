import matplotlib.pyplot as plt
import numpy as np

from matplotlib.widgets import Button, Slider


def f(t, m, b, k, F):
    delta = b**2 - 4 * m * k + 0j
    s1 = (-b + np.sqrt(delta)) / (2 * m)
    s2 = (-b - np.sqrt(delta)) / (2 * m)
    return np.real(F / (m * s1 * s2) + F / (m * s1 * (s1 - s2)) * np.exp(s1 * t) + F / (m * s2 * (s2 - s1)) * np.exp(s2 * t))


t = np.linspace(0, 10, 1000)


init_m = 2
init_b = 5
init_k = 10
init_F = 10

fig, ax = plt.subplots()
line, = ax.plot(t, f(t, init_m, init_b, init_k, init_F), lw=2)
ax.set_xlabel('Time [s]')
ax.set_ylabel('x(t)')

fig.subplots_adjust(left=0.1, bottom=0.54)

axm = fig.add_axes([0.2, 0.4, 0.65, 0.03])
axb = fig.add_axes([0.2, 0.3, 0.65, 0.03])
axk = fig.add_axes([0.2, 0.2, 0.65, 0.03])
axF = fig.add_axes([0.2, 0.1, 0.65, 0.03])

m_slider = Slider(
    ax=axm,
    label='m',
    valmin=1,
    valmax=10,
    valinit=init_m,
    # orientation="vertical"
)

b_slider = Slider(
    ax=axb,
    label='b',
    valmin=1,
    valmax=10,
    valinit=init_b,
    # orientation="vertical"
)

k_slider = Slider(
    ax=axk,
    label='k',
    valmin=1,
    valmax=10,
    valinit=init_k,
    # orientation="vertical"
)

F_slider = Slider(
    ax=axF,
    label='F',
    valmin=0.01,
    valmax=10,
    valinit=init_F,
    # orientation="vertical"
)


def update(val):
    line.set_ydata(f(t, m_slider.val, b_slider.val, k_slider.val, F_slider.val))
    ax.set_ylim(np.min(line.get_ydata()), np.max(line.get_ydata()))
    fig.canvas.draw_idle()


m_slider.on_changed(update)
b_slider.on_changed(update)
k_slider.on_changed(update)
F_slider.on_changed(update)

resetax = fig.add_axes([0.8, 0.025, 0.1, 0.04])
button = Button(resetax, 'Reset', hovercolor='0.975')


def reset(event):
    m_slider.reset()
    b_slider.reset()
    k_slider.reset()
    F_slider.reset()


button.on_clicked(reset)
plt.show()
