import tkinter as tk
from tkinter import messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys
from datetime import datetime


class ChartGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("GraphApp")
        self.root.geometry("900x600")

        # Close window protocol
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

        # --- Sidebar ---
        self.sidebar = tk.Frame(root, width=250, bg="#f0f0f0", padx=10, pady=10)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(
            self.sidebar,
            text="X range (from - to):",
            bg="#f0f0f0",
            font=("Arial", 10, "bold"),
        ).pack(pady=5)
        self.entry_start = tk.Entry(self.sidebar)
        self.entry_start.insert(0, "0")
        self.entry_start.pack()
        self.entry_stop = tk.Entry(self.sidebar)
        self.entry_stop.insert(0, "20")
        self.entry_stop.pack(pady=5)

        tk.Label(
            self.sidebar,
            text="Choose functions and colors:",
            bg="#f0f0f0",
            font=("Arial", 10, "bold"),
        ).pack(pady=10)

        self.func_vars = {}
        self.colors_entries = {}
        opcje = [
            ("y = x", "black"),
            ("y = sin(x)", "blue"),
            ("y = cos(x)", "red"),
            ("y = x^3", "green"),
        ]

        for name, def_color in opcje:
            frame = tk.Frame(self.sidebar, bg="#f0f0f0")
            frame.pack(fill=tk.X, pady=2)
            var = tk.BooleanVar()
            chk = tk.Checkbutton(frame, text=name, variable=var, bg="#f0f0f0")
            chk.pack(side=tk.LEFT)
            ent = tk.Entry(frame, width=10)
            ent.insert(0, def_color)
            ent.pack(side=tk.RIGHT)
            self.func_vars[name] = var
            self.colors_entries[name] = ent

        self.btn_draw = tk.Button(
            self.sidebar,
            text="GENERATE CHART",
            command=self.update_chart,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=10,
        )
        self.btn_draw.pack(side=tk.BOTTOM, fill=tk.X, pady=20)

        # --- Chart area ---
        self.fig, self.ax = plt.subplots(figsize=(6, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def log(self, msg):
        """Helper function for printing timestamped logs."""
        time = datetime.now().strftime("%H:%M:%S")
        print(f"[{time}] {msg}")

    def update_chart(self):
        self.log("Attempting to generate chart...")
        try:
            start_val = self.entry_start.get()
            stop_val = self.entry_stop.get()

            start = float(start_val)
            stop = float(stop_val)

            self.log(f"Set X range: from {start} to {stop}")

            x = np.linspace(start, stop, 500)
            self.ax.clear()

            is_done = False
            func_data = {
                "y = x": x,
                "y = sin(x)": np.sin(x),
                "y = cos(x)": np.cos(x),
                "y = x^3": x**3,
            }

            for name, var in self.func_vars.items():
                if var.get():
                    kolor = self.colors_entries[name].get()
                    y = func_data[name]
                    self.ax.plot(x, y, label=name, color=kolor)
                    self.log(f"-> Added function: {name} (color: {kolor})")
                    is_done = True

            if is_done:
                self.ax.set_xlabel("x")
                self.ax.set_ylabel("y")
                self.ax.set_title("GUI Chart")
                self.ax.legend()
                self.ax.grid(True, alpha=0.3)
                self.canvas.draw()
                self.log("Success: Chart has been refreshed.\n")
            else:
                self.log("Error: No function selected.\n")
                messagebox.showwarning("Warning", "Select at least one function!")

        except ValueError:
            self.log("Error: Invalid input data (range or color).\n")
            messagebox.showerror("Error", "Enter valid numeric values.")

    def close_application(self):
        self.log("Closing application...")
        plt.close("all")
        self.root.quit()
        self.root.destroy()
        sys.exit()


if __name__ == "__main__":
    root = tk.Tk()
    app = ChartGenerator(root)
    root.mainloop()
