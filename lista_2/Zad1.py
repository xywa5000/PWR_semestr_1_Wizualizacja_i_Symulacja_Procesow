import matplotlib.pyplot as plt
import numpy as np

from matplotlib.widgets import Button, Slider


def f(t, r, ul, up, x_0=0):
    return (1/r)*(up-ul)*t + x_0


t = np.linspace(0, 1, 1000)

init_r = 0.5
init_ul = -10
init_up = 10

fig, ax = plt.subplots()
line, = ax.plot(t, f(t, init_r, init_ul, init_up), lw=2)
ax.set_xlabel('Time [s]')
ax.set_ylabel('x3')

fig.subplots_adjust(left=0.1, bottom=0.44)

axr = fig.add_axes([0.2, 0.3, 0.65, 0.03])
axul = fig.add_axes([0.2, 0.2, 0.65, 0.03])
axur = fig.add_axes([0.2, 0.1, 0.65, 0.03])

r_slider = Slider(
    ax=axr,
    label='Rozstaw',
    valmin=0.01,
    valmax=10,
    valinit=init_r,
    # orientation="vertical"
)

ul_slider = Slider(
    ax=axul,
    label='Prędkość lewego koła',
    valmin=-10,
    valmax=10,
    valinit=init_ul,
    # orientation="vertical"
)

up_slider = Slider(
    ax=axur,
    label='Prędkość prawego koła',
    valmin=-10,
    valmax=10,
    valinit=init_up,
    # orientation="vertical"
)


def update(val):
    line.set_ydata(f(t, r_slider.val, ul_slider.val, up_slider.val))
    # ax.set_ylim(np.min(line.get_ydata()), np.max(line.get_ydata()))
    fig.canvas.draw_idle()


r_slider.on_changed(update)
ul_slider.on_changed(update)
up_slider.on_changed(update)

resetax = fig.add_axes([0.8, 0.025, 0.1, 0.04])
button = Button(resetax, 'Reset', hovercolor='0.975')


def reset(event):
    r_slider.reset()
    ul_slider.reset()
    up_slider.reset()


button.on_clicked(reset)

plt.show()
