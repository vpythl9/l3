from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from compare import Change, compare_files
from window_size import WindowSizeDialog


class TextCompareApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Сравнение текстовых файлов")
        self.geometry("900x560")
        self.minsize(560, 340)
        self.resizable(True, True)

        self.path_a = tk.StringVar()
        self.path_b = tk.StringVar()
        self.status = tk.StringVar(value="Выберите два текстовых файла.")

        self.create_menu()
        self.create_widgets()
        self.path_a.trace_add("write", self.clear_result)
        self.path_b.trace_add("write", self.clear_result)

    def create_menu(self) -> None:
        menu = tk.Menu(self)
        file_menu = tk.Menu(menu, tearoff=False)
        file_menu.add_command(label="Открыть файл A…", command=lambda: self.choose_file(self.path_a))
        file_menu.add_command(label="Открыть файл B…", command=lambda: self.choose_file(self.path_b))
        file_menu.add_separator()
        file_menu.add_command(label="Сравнить", command=self.compare)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.destroy)
        menu.add_cascade(label="Файл", menu=file_menu)

        settings_menu = tk.Menu(menu, tearoff=False)
        settings_menu.add_command(label="Размер окна…", command=self.change_window_size)
        menu.add_cascade(label="Настройки", menu=settings_menu)
        self.configure(menu=menu)

    def create_widgets(self) -> None:
        content = ttk.Frame(self, padding=16)
        content.pack(fill="both", expand=True)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(4, weight=1)

        for row, (label, field) in enumerate((("Файл A", self.path_a), ("Файл B", self.path_b))):
            ttk.Label(content, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
            ttk.Entry(content, textvariable=field).grid(row=row, column=1, sticky="ew", pady=4)
            ttk.Button(content, text="Обзор…", command=lambda field=field: self.choose_file(field)).grid(
                row=row, column=2, padx=(8, 0), pady=4
            )

        ttk.Button(content, text="Сравнить", command=self.compare).grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(8, 12)
        )
        ttk.Label(content, text="Различия").grid(row=3, column=0, columnspan=3, sticky="w", pady=(0, 4))

        result_frame = ttk.Frame(content)
        result_frame.grid(row=4, column=0, columnspan=3, sticky="nsew")
        result_frame.rowconfigure(0, weight=1)
        result_frame.columnconfigure(0, weight=1)

        self.result = tk.Text(result_frame, wrap="none", state="disabled", font="TkFixedFont", padx=8, pady=6)
        scroll_y = ttk.Scrollbar(result_frame, orient="vertical", command=self.result.yview)
        scroll_x = ttk.Scrollbar(result_frame, orient="horizontal", command=self.result.xview)
        self.result.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.result.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        self.result.tag_configure("removed", foreground="#842029", background="#FBE8E9")
        self.result.tag_configure("added", foreground="#14653C", background="#E3F3E8")

        ttk.Label(content, textvariable=self.status).grid(
            row=5, column=0, columnspan=3, sticky="w", pady=(8, 0)
        )

    def change_window_size(self) -> None:
        dialog = WindowSizeDialog(self)
        if dialog.result is None:
            return

        width, height = dialog.result
        try:
            if self.state() == "zoomed":
                self.state("normal")
            self.geometry(f"{width}x{height}")
        except tk.TclError as error:
            messagebox.showerror("Ошибка изменения размера", str(error), parent=self)

    def choose_file(self, field: tk.StringVar) -> None:
        try:
            selected = filedialog.askopenfilename(
                parent=self,
                title="Выберите текстовый файл",
                filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*")],
            )
        except (OSError, tk.TclError) as error:
            messagebox.showerror("Ошибка выбора файла", str(error), parent=self)
            return

        if selected:
            field.set(selected)

    def clear_result(self, *_args: str) -> None:
        self.show_changes([])
        if self.path_a.get().strip() and self.path_b.get().strip():
            self.status.set("Нажмите «Сравнить».")
        else:
            self.status.set("Выберите два текстовых файла.")

    def show_changes(self, changes: list[Change]) -> None:
        self.result.configure(state="normal")
        try:
            self.result.delete("1.0", "end")
            for change in changes:
                tag = "removed" if change.sign == "-" else "added"
                self.result.insert("end", f"{change}\n", tag)
        finally:
            self.result.configure(state="disabled")

    def compare(self) -> None:
        path_a = self.path_a.get().strip()
        path_b = self.path_b.get().strip()
        if not path_a or not path_b:
            messagebox.showwarning("Не выбраны файлы", "Укажите оба файла.", parent=self)
            return

        try:
            changes = compare_files(Path(path_a), Path(path_b))
        except (OSError, ValueError) as error:
            self.show_changes([])
            self.status.set("Не удалось сравнить файлы.")
            messagebox.showerror("Ошибка сравнения", str(error), parent=self)
            return

        self.show_changes(changes)
        if not changes:
            self.status.set("Файлы совпадают.")
            return

        removed = sum(change.sign == "-" for change in changes)
        added = len(changes) - removed
        self.status.set(f"Удалено из A: {removed}    Добавлено в B: {added}")


if __name__ == "__main__":
    TextCompareApp().mainloop()
