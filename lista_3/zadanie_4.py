import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class EulerModel:
    def __init__(self, x0, y0, r, h):
        self.x = [x0]
        self.y = [y0]
        self.v = []
        self.p = []
        self.r = r / 365
        self.h = h / 365

    def step(self, v_t, p_t):
        x_t = self.x[-1]
        y_t = self.y[-1]

        dx = self.r * x_t - self.h * y_t - p_t * v_t
        dy = v_t

        self.x.append(x_t + dx)
        self.y.append(y_t + dy)
        self.v.append(v_t)
        self.p.append(p_t)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Symulator handlu pszenicą")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.model = None

        self.create_input_frame()
        self.create_plot()
        self.create_controls()

    def on_close(self):
        plt.close('all')
        self.root.destroy()

    def create_input_frame(self):
        frame = ttk.LabelFrame(self.root, text="Parametry początkowe")
        frame.pack(fill="x", padx=10, pady=5)

        self.x0_entry = self.create_labeled_entry(frame, "x0 (saldo):", 0)
        self.y0_entry = self.create_labeled_entry(frame, "y0 (pszenica):", 1)
        self.r_entry = self.create_labeled_entry(frame, "r (roczny zysk):", 2)
        self.h_entry = self.create_labeled_entry(frame, "h (roczny koszt magazynu):", 3)

        ttk.Button(frame, text="Start", command=self.start_simulation).grid(row=4, column=0, columnspan=2, pady=5)

    def create_controls(self):
        frame = ttk.LabelFrame(self.root, text="Dane dzienne")
        frame.pack(fill="x", padx=10, pady=5)

        self.v_entry = self.create_labeled_entry(frame, "v(t):", 0)
        self.p_entry = self.create_labeled_entry(frame, "p(t):", 1)

        ttk.Button(frame, text="Dodaj dzień", command=self.add_day).grid(row=2, column=0, columnspan=2, pady=5)

        self.plot_var = tk.StringVar(value="x")
        ttk.Label(frame, text="Wykres:").grid(row=3, column=0)

        combo = ttk.Combobox(frame, textvariable=self.plot_var,
                             values=["x", "y", "v", "p"], state="readonly")
        combo.grid(row=3, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.update_plot())

    def create_labeled_entry(self, parent, text, row):
        ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w")
        entry = ttk.Entry(parent)
        entry.grid(row=row, column=1)
        return entry

    def create_plot(self):
        self.fig, self.ax = plt.subplots()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def start_simulation(self):
        try:
            x0 = float(self.x0_entry.get())
            y0 = float(self.y0_entry.get())
            r = float(self.r_entry.get())
            h = float(self.h_entry.get())

            self.model = EulerModel(x0, y0, r, h)
            self.update_plot()
        except ValueError:
            messagebox.showerror("Błąd", "Podaj poprawne liczby!")

    def add_day(self):
        if self.model is None:
            messagebox.showerror("Błąd", "Najpierw kliknij Start")
            return

        try:
            v = float(self.v_entry.get())
            p = float(self.p_entry.get())

            self.model.step(v, p)
            self.update_plot()
        except ValueError:
            messagebox.showerror("Błąd", "Podaj poprawne liczby!")

    def update_plot(self):
        if self.model is None:
            return

        self.ax.clear()
        choice = self.plot_var.get()

        if choice == "x":
            self.ax.plot(range(len(self.model.x)), self.model.x)
            self.ax.set_title("Saldo [PLN] x(t)")

        elif choice == "y":
            self.ax.plot(range(len(self.model.y)), self.model.y)
            self.ax.set_title("Pszenica [T] y(t)")

        elif choice == "v":
            self.ax.plot(range(len(self.model.v)), self.model.v)
            self.ax.set_title("Skup [T] v(t)")

        elif choice == "p":
            self.ax.plot(range(len(self.model.p)), self.model.p)
            self.ax.set_title("Cena [PLN/T] p(t)")

        self.ax.set_xlabel("Dni")
        self.ax.relim()          # przelicz zakresy
        self.ax.autoscale_view() # dopasuj widok
        self.ax.grid()

        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
