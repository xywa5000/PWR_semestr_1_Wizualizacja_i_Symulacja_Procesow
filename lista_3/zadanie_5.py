import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button


def robot_derivatives(state, w1, w2_curr):
    theta = state[2]
    dx = np.cos(theta) * w1
    dy = np.sin(theta) * w1
    dtheta = w2_curr
    return np.array([dx, dy, dtheta])


def get_w2(t, mode, w2_base):
    if mode == "straight":
        return 0
    elif mode == "circle":
        return w2_base
    elif mode == "alternate":
        return 0 if int(t // 5) % 2 == 0 else w2_base
    return 0


def simulate_all(w1, w2, T, dt, mode):
    t_vals = np.arange(0, T, dt)
    n = len(t_vals)
    
    x_euler = np.zeros((n, 3))
    x_rk2 = np.zeros((n, 3))
    x_rk4 = np.zeros((n, 3))

    for i in range(1, n):
        t = t_vals[i-1]
        w2_curr = get_w2(t, mode, w2)
        h = dt

        # Metoda Eulera
        k1_e = robot_derivatives(x_euler[i-1], w1, w2_curr)
        x_euler[i] = x_euler[i-1] + h * k1_e

        # Metoda RK-2
        k1_rk2 = robot_derivatives(x_rk2[i-1], w1, w2_curr)
        k2_rk2 = robot_derivatives(x_rk2[i-1] + 0.5 * h * k1_rk2, w1, w2_curr)
        x_rk2[i] = x_rk2[i-1] + h * k2_rk2

        # Metoda RK-4
        k1 = robot_derivatives(x_rk4[i-1], w1, w2_curr)
        k2 = robot_derivatives(x_rk4[i-1] + 0.5 * h * k1, w1, w2_curr)
        k3 = robot_derivatives(x_rk4[i-1] + 0.5 * h * k2, w1, w2_curr)
        k4 = robot_derivatives(x_rk4[i-1] + h * k3, w1, w2_curr)
        x_rk4[i] = x_rk4[i-1] + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    return x_euler, x_rk2, x_rk4


w1_0, w2_0, dt_0, T_0 = 1.0, 0.5, 0.4, 20  # dt ustawione na większe, by widzieć różnice
mode = "circle"


fig, ax = plt.subplots(figsize=(10, 7))
plt.subplots_adjust(bottom=0.35)

line_euler, = ax.plot([], [], 'ro', label='Euler', markersize=4)
line_rk2,   = ax.plot([], [], 'go', label='RK-2', markersize=3)
line_rk4,   = ax.plot([], [], 'bo', label='RK-4', markersize=2)

ax.set_title("Euler vs RK-2 vs RK-4")
ax.legend()
ax.grid(True)

def update(val=None):
    w1, w2, dt, T = s_w1.val, s_w2.val, s_dt.val, s_T.val
    res_e, res_rk2, res_rk4 = simulate_all(w1, w2, T, dt, mode)

    line_euler.set_data(res_e[:,0], res_e[:,1])
    line_rk2.set_data(res_rk2[:,0], res_rk2[:,1])
    line_rk4.set_data(res_rk4[:,0], res_rk4[:,1])

    ax.relim()
    ax.autoscale_view()
    fig.canvas.draw_idle()


ax_w1 = plt.axes([0.2, 0.25, 0.6, 0.03])
ax_w2 = plt.axes([0.2, 0.20, 0.6, 0.03])
ax_dt = plt.axes([0.2, 0.15, 0.6, 0.03])
ax_T  = plt.axes([0.2, 0.10, 0.6, 0.03])

s_w1 = Slider(ax_w1, 'v (w1)', 0.1, 3.0, valinit=w1_0)
s_w2 = Slider(ax_w2, 'ω (w2)', 0.0, 2.0, valinit=w2_0)
s_dt = Slider(ax_dt, 'dt', 0.01, 1.0, valinit=dt_0)
s_T  = Slider(ax_T,  'T', 5, 100, valinit=T_0)

for s in [s_w1, s_w2, s_dt, s_T]: s.on_changed(update)


ax_b1, ax_b2, ax_b3 = plt.axes([0.1, 0.02, 0.2, 0.05]), plt.axes([0.4, 0.02, 0.2, 0.05]), plt.axes([0.7, 0.02, 0.2, 0.05])
b1, b2, b3 = Button(ax_b1, "Prosta"), Button(ax_b2, "Okrąg"), Button(ax_b3, "Naprzemienny")

def set_mode(m):
    global mode
    mode = m
    update()

b1.on_clicked(lambda e: set_mode("straight"))
b2.on_clicked(lambda e: set_mode("circle"))
b3.on_clicked(lambda e: set_mode("alternate"))

update()
plt.show()
