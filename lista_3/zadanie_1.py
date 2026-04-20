import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import RadioButtons, Button, Slider


# --- Analityczne ---
def step(t, T, k):
    return k - k * np.exp(-t / T)


def dirac(t, T, k):
    return k / T * np.exp(-t / T)


# --- Euler ---
def euler(T, k, h, t_max, input_type):
    t = np.arange(0, t_max, h)
    y = np.zeros_like(t)

    for i in range(len(t) - 1):
        if input_type == "Skok jednostkowy":
            u = 1
        else:
            # przybliżenie delty Diraca
            u = 1/h if i == 0 else 0

        y[i + 1] = y[i] + h * (1 / T) * (k * u - y[i])

    return t, y


# --- Początkowe ---
t_dense = np.linspace(0, 25, 1000)

init_T = 5
init_k = 1
init_h = 0.1

fig, ax = plt.subplots()

# linie: analityczna i numeryczna
line_analytical, = ax.plot(t_dense, step(t_dense, init_T, init_k), label="Analityczne", lw=2)
t_euler, y_euler = euler(init_T, init_k, init_h, 25, "Skok jednostkowy")
line_euler, = ax.plot(t_euler, y_euler, 'o-', label="Euler", markersize=3)

ax.set_xlabel('Time [s]')
ax.set_ylabel('y(t)')
ax.legend()

fig.subplots_adjust(left=0.25, bottom=0.4)

# --- Slidery ---
axT = fig.add_axes([0.25, 0.25, 0.65, 0.03])
axk = fig.add_axes([0.25, 0.18, 0.65, 0.03])
axh = fig.add_axes([0.25, 0.11, 0.65, 0.03])

T_slider = Slider(axT, 'T', 0.01, 10, valinit=init_T)
k_slider = Slider(axk, 'k', -10, 10, valinit=init_k)
h_slider = Slider(axh, 'krok h', 0.001, 1, valinit=init_h)

# --- Radio ---
rax = fig.add_axes([0.02, 0.7, 0.18, 0.15])
radio = RadioButtons(rax, ('Skok jednostkowy', 'Delta Diraca'))


# --- Update ---
def update(val):
    T = T_slider.val
    k = k_slider.val
    h = h_slider.val
    typ = radio.value_selected

    # analityczne
    if typ == "Skok jednostkowy":
        y_analytical = step(t_dense, T, k)
    else:
        y_analytical = dirac(t_dense, T, k)

    line_analytical.set_ydata(y_analytical)

    # Euler
    t_euler, y_euler = euler(T, k, h, 25, typ)
    line_euler.set_data(t_euler, y_euler)

    ax.relim()
    ax.autoscale_view()

    fig.canvas.draw_idle()


T_slider.on_changed(update)
k_slider.on_changed(update)
h_slider.on_changed(update)
radio.on_clicked(update)

# --- Reset ---
resetax = fig.add_axes([0.8, 0.02, 0.1, 0.04])
button = Button(resetax, 'Reset')


def reset(event):
    T_slider.reset()
    k_slider.reset()
    h_slider.reset()
    radio.set_active(0)


button.on_clicked(reset)

plt.show()
