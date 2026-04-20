import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import RadioButtons, Button, Slider


def euler_second_order(T, k, h, t_max, input_type, system_type):
    t = np.arange(0, t_max, h)
    y = np.zeros_like(t)
    v = np.zeros_like(t)

    omega = 1
    period = 2
    period_steps = int(period / h)

    for i in range(len(t) - 1):

        # --- pobudzenie ---
        if input_type == "Sinus":
            u = np.sin(omega * t[i])
        else:  # impulsowe okresowe
            u = 1/h if (i % period_steps) == 0 else 0

        # --- układy ---
        if system_type == "Inercyjny II rzędu":
            dv = (k * u - 2*T*v[i] - y[i]) / (T**2)
        else:  # całkujący z inercją
            dv = (k * u - v[i]) / T

        # Euler
        y[i+1] = y[i] + h * v[i]
        v[i+1] = v[i] + h * dv

    return t, y


# --- GUI ---
t_max = 25
init_T = 2
init_k = 1
init_h = 0.01

fig, ax = plt.subplots()
t, y = euler_second_order(init_T, init_k, init_h, t_max, "Sinus", "Inercyjny II rzędu")
line, = ax.plot(t, y)

ax.set_xlabel("Time")
ax.set_ylabel("y(t)")

fig.subplots_adjust(left=0.3, bottom=0.4)

# slidery
axT = fig.add_axes([0.3, 0.25, 0.6, 0.03])
axk = fig.add_axes([0.3, 0.18, 0.6, 0.03])
axh = fig.add_axes([0.3, 0.11, 0.6, 0.03])

T_slider = Slider(axT, 'T', 0.1, 10, valinit=init_T)
k_slider = Slider(axk, 'k', -10, 10, valinit=init_k)
h_slider = Slider(axh, 'h', 0.001, 0.1, valinit=init_h)

# radio
rax1 = fig.add_axes([0.02, 0.7, 0.22, 0.15])
radio_input = RadioButtons(rax1, ('Sinus', 'Impuls okresowy'))

rax2 = fig.add_axes([0.02, 0.5, 0.22, 0.15])
radio_system = RadioButtons(rax2, ('Inercyjny II rzędu', 'Całkujący z inercją'))


def update(val):
    t, y = euler_second_order(
        T_slider.val,
        k_slider.val,
        h_slider.val,
        t_max,
        radio_input.value_selected,
        radio_system.value_selected
    )

    line.set_data(t, y)
    ax.relim()
    ax.autoscale_view()
    fig.canvas.draw_idle()


T_slider.on_changed(update)
k_slider.on_changed(update)
h_slider.on_changed(update)
radio_input.on_clicked(update)
radio_system.on_clicked(update)

# reset
resetax = fig.add_axes([0.8, 0.02, 0.1, 0.04])
button = Button(resetax, 'Reset')


def reset(event):
    T_slider.reset()
    k_slider.reset()
    h_slider.reset()


button.on_clicked(reset)

plt.show()
