import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

# --- symulacja ---
def simulate(w1, w2, T, dt, mode):
    t_vals = np.arange(0, T, dt)
    x = np.zeros((len(t_vals), 3))

    for i in range(1, len(t_vals)):
        t = t_vals[i]

        if mode == "straight":
            w2_curr = 0
        elif mode == "circle":
            w2_curr = w2
        elif mode == "alternate":
            w2_curr = 0 if int(t // 5) % 2 == 0 else w2

        dx1 = np.cos(x[i-1,2]) * w1
        dx2 = np.sin(x[i-1,2]) * w1
        dx3 = w2_curr

        x[i] = x[i-1] + dt * np.array([dx1, dx2, dx3])

    return x

# --- początkowe parametry ---
w1_0 = 1.0
w2_0 = 0.5
dt_0 = 0.1
T_0 = 20
mode = "straight"

# --- wykres ---
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.35)

(line,) = ax.plot([], [], 'o')
ax.set_title("Symulacja robota")

# --- funkcja update ---
def update(val=None):
    w1 = s_w1.val
    w2 = s_w2.val
    dt = s_dt.val
    T = s_T.val

    x = simulate(w1, w2, T, dt, mode)

    line.set_xdata(x[:,0])
    line.set_ydata(x[:,1])

    ax.relim()
    ax.autoscale_view()
    fig.canvas.draw_idle()

# --- slidery ---
ax_w1 = plt.axes([0.2, 0.25, 0.6, 0.03])
ax_w2 = plt.axes([0.2, 0.20, 0.6, 0.03])
ax_dt = plt.axes([0.2, 0.15, 0.6, 0.03])
ax_T  = plt.axes([0.2, 0.10, 0.6, 0.03])

s_w1 = Slider(ax_w1, 'w1', 0.1, 3.0, valinit=w1_0)
s_w2 = Slider(ax_w2, 'w2', 0.0, 2.0, valinit=w2_0)
s_dt = Slider(ax_dt, 'dt', 0.01, 0.5, valinit=dt_0)
s_T  = Slider(ax_T,  'T',  5, 50, valinit=T_0)

for s in [s_w1, s_w2, s_dt, s_T]:
    s.on_changed(update)

# --- przyciski ---
ax_b1 = plt.axes([0.1, 0.02, 0.2, 0.05])
ax_b2 = plt.axes([0.4, 0.02, 0.2, 0.05])
ax_b3 = plt.axes([0.7, 0.02, 0.2, 0.05])

b1 = Button(ax_b1, "Prosta")
b2 = Button(ax_b2, "Okrąg")
b3 = Button(ax_b3, "Naprzemienny")

def set_straight(event):
    global mode
    mode = "straight"
    update()

def set_circle(event):
    global mode
    mode = "circle"
    update()

def set_alt(event):
    global mode
    mode = "alternate"
    update()

b1.on_clicked(set_straight)
b2.on_clicked(set_circle)
b3.on_clicked(set_alt)

update()
plt.show()
