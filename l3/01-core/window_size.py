import tkinter as tk
from tkinter import messagebox, simpledialog, ttk


class WindowSizeDialog(simpledialog.Dialog):
    def __init__(self, parent: tk.Tk) -> None:
        self.current_size = (parent.winfo_width(), parent.winfo_height())
        self.min_width, self.min_height = parent.minsize()
        self.max_width, self.max_height = parent.maxsize()
        super().__init__(parent, title="Размер окна")

    def body(self, frame: tk.Frame) -> ttk.Entry:
        ttk.Label(frame, text="Ширина (пиксели)").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.width_entry = ttk.Entry(frame, width=10)
        self.width_entry.grid(row=0, column=1, padx=8, pady=4)
        self.width_entry.insert(0, str(self.current_size[0]))

        ttk.Label(frame, text="Высота (пиксели)").grid(row=1, column=0, sticky="w", padx=8, pady=4)
        self.height_entry = ttk.Entry(frame, width=10)
        self.height_entry.grid(row=1, column=1, padx=8, pady=4)
        self.height_entry.insert(0, str(self.current_size[1]))
        return self.width_entry

    def buttonbox(self) -> None:
        buttons = ttk.Frame(self)
        buttons.pack(padx=8, pady=(0, 8))
        ttk.Button(buttons, text="Применить", command=self.ok).pack(side="left", padx=4)
        ttk.Button(buttons, text="Отмена", command=self.cancel).pack(side="left", padx=4)
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)

    def validate(self) -> bool:
        try:
            width = int(self.width_entry.get())
            height = int(self.height_entry.get())
        except ValueError:
            messagebox.showerror(
                "Некорректный размер", "Введите ширину и высоту целыми числами.", parent=self
            )
            return False

        if not (self.min_width <= width <= self.max_width and self.min_height <= height <= self.max_height):
            messagebox.showerror(
                "Некорректный размер",
                f"Ширина: от {self.min_width} до {self.max_width} пикселей.\n"
                f"Высота: от {self.min_height} до {self.max_height} пикселей.",
                parent=self,
            )
            return False

        self.result = (width, height)
        return True
