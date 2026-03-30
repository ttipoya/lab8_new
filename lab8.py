import csv
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


class Arc:
    """
    Объект: дуга окружности
    Минимум 3 атрибута + 4 метода по заданию:
    - visualize
    - colorize
    - move
    - rotate
    """
    def __init__(self, x, y, radius, start_angle, end_angle, color="#1f77b4"):
        self.x = float(x)
        self.y = float(y)
        self.radius = float(radius)
        self.start_angle = float(start_angle)
        self.end_angle = float(end_angle)
        self.color = color
        self.canvas_item_id = None

    def visualize(self, canvas: tk.Canvas):
        """Визуализация дуги на canvas"""
        x0 = self.x - self.radius
        y0 = self.y - self.radius
        x1 = self.x + self.radius
        y1 = self.y + self.radius
        extent = self.end_angle - self.start_angle

        if self.canvas_item_id is None:
            self.canvas_item_id = canvas.create_arc(
                x0, y0, x1, y1,
                start=self.start_angle,
                extent=extent,
                style=tk.ARC,
                width=3,
                outline=self.color
            )
        else:
            canvas.coords(self.canvas_item_id, x0, y0, x1, y1)
            canvas.itemconfig(self.canvas_item_id, start=self.start_angle, extent=extent, outline=self.color)

    def colorize(self, new_color: str):
        """Раскраска дуги"""
        self.color = new_color

    def move(self, dx: float, dy: float):
        """Перемещение на плоскости"""
        self.x += float(dx)
        self.y += float(dy)

    def rotate(self, angle_deg: float):
        """
        Поворот вокруг центра:
        для дуги это сдвиг начального/конечного угла
        """
        a = float(angle_deg)
        self.start_angle = (self.start_angle + a) % 360
        self.end_angle = (self.end_angle + a) % 360


class ArcApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Лаба 8 — Дуги окружности (tkinter)")
        self.geometry("1000x650")
        self.minsize(900, 580)

        self.arcs = []

        self._build_ui()

    def _build_ui(self):
        root = ttk.Frame(self, padding=10)
        root.pack(fill=tk.BOTH, expand=True)

        # Левая панель управления
        left = ttk.Frame(root)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # Правая часть — canvas
        right = ttk.Frame(root)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        ttk.Label(left, text="Параметры дуги", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.e_x = self._add_entry(left, "X центра:", "250")
        self.e_y = self._add_entry(left, "Y центра:", "200")
        self.e_r = self._add_entry(left, "Радиус:", "120")
        self.e_a1 = self._add_entry(left, "Начальный угол:", "20")
        self.e_a2 = self._add_entry(left, "Конечный угол:", "200")
        self.e_color = self._add_entry(left, "Цвет (hex):", "#1f77b4")

        ttk.Button(left, text="Добавить дугу", command=self.add_arc).pack(fill=tk.X, pady=(8, 4))
        ttk.Button(left, text="Загрузить из CSV", command=self.load_csv).pack(fill=tk.X, pady=4)
        ttk.Separator(left).pack(fill=tk.X, pady=8)

        ttk.Label(left, text="Выбор дуги:").pack(anchor="w")
        self.arc_list = tk.Listbox(left, height=8)
        self.arc_list.pack(fill=tk.X, pady=(2, 8))

        self.e_dx = self._add_entry(left, "dx:", "20")
        self.e_dy = self._add_entry(left, "dy:", "10")
        ttk.Button(left, text="Переместить", command=self.move_selected).pack(fill=tk.X, pady=(2, 6))

        self.e_rot = self._add_entry(left, "Поворот (градусы):", "30")
        ttk.Button(left, text="Повернуть", command=self.rotate_selected).pack(fill=tk.X, pady=(2, 6))

        self.e_new_color = self._add_entry(left, "Новый цвет:", "#d62728")
        ttk.Button(left, text="Раскрасить", command=self.colorize_selected).pack(fill=tk.X, pady=(2, 6))

        ttk.Button(left, text="Перерисовать всё", command=self.redraw_all).pack(fill=tk.X, pady=(10, 0))

        self.canvas = tk.Canvas(right, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def _add_entry(self, parent, label, default=""):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=2)
        ttk.Label(row, text=label, width=18).pack(side=tk.LEFT)
        e = ttk.Entry(row)
        e.pack(side=tk.LEFT, fill=tk.X, expand=True)
        e.insert(0, default)
        return e

    # ---------- Валидация ----------
    def _get_float(self, entry: ttk.Entry, field_name: str) -> float:
        val = entry.get().strip().replace(",", ".")
        if not val:
            raise ValueError(f"Поле '{field_name}' пустое.")
        try:
            return float(val)
        except ValueError:
            raise ValueError(f"Поле '{field_name}' должно быть числом.")

    def _read_arc_from_inputs(self) -> Arc:
        x = self._get_float(self.e_x, "X центра")
        y = self._get_float(self.e_y, "Y центра")
        r = self._get_float(self.e_r, "Радиус")
        a1 = self._get_float(self.e_a1, "Начальный угол")
        a2 = self._get_float(self.e_a2, "Конечный угол")
        color = self.e_color.get().strip() or "#1f77b4"

        if r <= 0:
            raise ValueError("Радиус должен быть > 0.")

        return Arc(x, y, r, a1, a2, color)

    # ---------- Действия ----------
    def add_arc(self):
        try:
            arc = self._read_arc_from_inputs()
            self.arcs.append(arc)
            self.arc_list.insert(tk.END, f"Дуга #{len(self.arcs)}: ({arc.x:.1f}, {arc.y:.1f}), R={arc.radius:.1f}")
            arc.visualize(self.canvas)
        except Exception as e:
            messagebox.showerror("Ошибка ввода", str(e))

    def _selected_arc(self):
        sel = self.arc_list.curselection()
        if not sel:
            raise ValueError("Выберите дугу в списке.")
        idx = sel[0]
        return idx, self.arcs[idx]

    def move_selected(self):
        try:
            _, arc = self._selected_arc()
            dx = self._get_float(self.e_dx, "dx")
            dy = self._get_float(self.e_dy, "dy")
            arc.move(dx, dy)
            arc.visualize(self.canvas)
            self._refresh_list_titles()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def rotate_selected(self):
        try:
            _, arc = self._selected_arc()
            angle = self._get_float(self.e_rot, "Поворот")
            arc.rotate(angle)
            arc.visualize(self.canvas)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def colorize_selected(self):
        try:
            _, arc = self._selected_arc()
            new_color = self.e_new_color.get().strip()
            if not new_color:
                raise ValueError("Введите цвет.")
            arc.colorize(new_color)
            arc.visualize(self.canvas)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def redraw_all(self):
        self.canvas.delete("all")
        for arc in self.arcs:
            arc.canvas_item_id = None
            arc.visualize(self.canvas)

    def _refresh_list_titles(self):
        self.arc_list.delete(0, tk.END)
        for i, arc in enumerate(self.arcs, 1):
            self.arc_list.insert(tk.END, f"Дуга #{i}: ({arc.x:.1f}, {arc.y:.1f}), R={arc.radius:.1f}")

    # ---------- CSV ----------
    def load_csv(self):
        """
        Формат CSV:
        x;y;radius;start_angle;end_angle;color
        250;200;120;20;200;#1f77b4
        400;250;90;0;140;red
        """
        path = filedialog.askopenfilename(
            title="Выберите CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return

        added = 0
        errors = []

        try:
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.reader(f, delimiter=';')
                for i, row in enumerate(reader, start=1):
                    if not row:
                        continue
                    if len(row) < 6:
                        errors.append(f"Строка {i}: мало столбцов (нужно 6).")
                        continue
                    try:
                        x, y, r, a1, a2, color = row[:6]
                        arc = Arc(
                            float(x.replace(",", ".")),
                            float(y.replace(",", ".")),
                            float(r.replace(",", ".")),
                            float(a1.replace(",", ".")),
                            float(a2.replace(",", ".")),
                            color.strip() or "#1f77b4"
                        )
                        if arc.radius <= 0:
                            raise ValueError("Радиус <= 0")
                        self.arcs.append(arc)
                        added += 1
                    except Exception as e:
                        errors.append(f"Строка {i}: {e}")

            self.redraw_all()
            self._refresh_list_titles()

            msg = f"Загружено дуг: {added}"
            if errors:
                msg += "\n\nОшибки:\n" + "\n".join(errors[:8])
                if len(errors) > 8:
                    msg += f"\n... ещё {len(errors)-8}"
            messagebox.showinfo("CSV", msg)

        except Exception as e:
            messagebox.showerror("Ошибка загрузки CSV", str(e))


if __name__ == "__main__":
    app = ArcApp()
    app.mainloop()
