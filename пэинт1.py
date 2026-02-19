import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
import json
import os

class Sketchpad:
    def __init__(self, root):
        self.root = root
        self.root.title("Sketchpad - Интерактивная доска для набросков")
        self.root.geometry("1000x700")
        
        # Настройки рисования по умолчанию
        self.current_tool = "brush"
        self.brush_color = "black"
        self.brush_size = 3
        self.eraser_size = 10
        
        # Переменные для отслеживания рисования
        self.drawing = False
        self.last_x = None
        self.last_y = None
        self.start_x = None
        self.start_y = None
        self.temp_line = None
        self.temp_rect = None
        self.temp_oval = None
        
        # История команд для сохранения/загрузки
        self.command_history = []
        self.redo_history = []
        
        # Создаем интерфейс
        self.setup_ui()
        
        # Биндим события мыши
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_draw)
        
        # Предотвращаем мерцание
        self.canvas.bind("<Enter>", lambda e: self.canvas.config(cursor="cross"))
        self.canvas.bind("<Leave>", lambda e: self.canvas.config(cursor=""))
    
    def setup_ui(self):
        """Создание интерфейса"""
        # Основной фрейм
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Панель инструментов (слева)
        tool_frame = tk.Frame(main_frame, width=150, bg="#f0f0f0")
        tool_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        tool_frame.pack_propagate(False)
        
        # Холст для рисования
        canvas_frame = tk.Frame(main_frame, bg="white")
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Создаем холст
        self.canvas = tk.Canvas(canvas_frame, bg="white", width=800, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Панель статуса
        self.status_bar = tk.Label(self.root, text="Инструмент: Кисть | Цвет: Черный | Размер: 3", 
                                  bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Заголовок инструментов
        tk.Label(tool_frame, text="Инструменты", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(pady=(10, 5))
        
        # Кнопки инструментов
        tools = [
            ("Кисть", "brush"),
            ("Линия", "line"),
            ("Прямоугольник", "rectangle"),
            ("Овал", "oval"),
            ("Ластик", "eraser"),
            ("Очистить", "clear")
        ]
        
        for tool_name, tool_id in tools:
            btn = tk.Button(tool_frame, text=tool_name, width=15,
                           command=lambda t=tool_id: self.select_tool(t))
            btn.pack(pady=2)
            if tool_id == "brush":
                btn.config(bg="#d0d0ff")  # Выделяем выбранный инструмент
        
        # Разделитель
        tk.Frame(tool_frame, height=2, bg="#c0c0c0").pack(fill=tk.X, pady=10)
        
        # Выбор цвета
        tk.Label(tool_frame, text="Цвета", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(pady=(5, 5))
        
        colors_frame = tk.Frame(tool_frame, bg="#f0f0f0")
        colors_frame.pack()
        
        colors = ["black", "red", "green", "blue", "yellow", 
                 "purple", "orange", "pink", "brown", "gray"]
        
        for i, color in enumerate(colors):
            btn = tk.Button(colors_frame, bg=color, width=2, height=1,
                           command=lambda c=color: self.select_color(c))
            btn.grid(row=i//5, column=i%5, padx=2, pady=2)
        
        # Кнопка выбора произвольного цвета
        tk.Button(tool_frame, text="Другой цвет...", width=15,
                 command=self.choose_color).pack(pady=5)
        
        # Текущий цвет
        self.color_preview = tk.Label(tool_frame, text="Текущий", 
                                     bg=self.brush_color, fg="white",
                                     width=15, height=2)
        self.color_preview.pack(pady=5)
        
        # Разделитель
        tk.Frame(tool_frame, height=2, bg="#c0c0c0").pack(fill=tk.X, pady=10)
        
        # Размер кисти/ластика
        tk.Label(tool_frame, text="Размер кисти", font=("Arial", 10), 
                bg="#f0f0f0").pack()
        
        self.size_slider = tk.Scale(tool_frame, from_=1, to=50, 
                                   orient=tk.HORIZONTAL, length=130,
                                   command=self.change_brush_size)
        self.size_slider.set(self.brush_size)
        self.size_slider.pack(pady=5)
        
        tk.Label(tool_frame, text="Размер ластика", font=("Arial", 10), 
                bg="#f0f0f0").pack()
        
        self.eraser_slider = tk.Scale(tool_frame, from_=1, to=50, 
                                     orient=tk.HORIZONTAL, length=130,
                                     command=self.change_eraser_size)
        self.eraser_slider.set(self.eraser_size)
        self.eraser_slider.pack(pady=5)
        
        # Разделитель
        tk.Frame(tool_frame, height=2, bg="#c0c0c0").pack(fill=tk.X, pady=10)
        
        # Кнопки управления
        tk.Label(tool_frame, text="Управление", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(pady=(5, 5))
        
        control_frame = tk.Frame(tool_frame, bg="#f0f0f0")
        control_frame.pack()
        
        # Сохранение/Загрузка
        tk.Button(control_frame, text="Сохранить", width=10,
                 command=self.save_drawing).grid(row=0, column=0, padx=2, pady=2)
        tk.Button(control_frame, text="Загрузить", width=10,
                 command=self.load_drawing).grid(row=0, column=1, padx=2, pady=2)
        
        # Отмена/Повтор
        tk.Button(control_frame, text="Отменить", width=10,
                 command=self.undo).grid(row=1, column=0, padx=2, pady=2)
        tk.Button(control_frame, text="Повторить", width=10,
                 command=self.redo).grid(row=1, column=1, padx=2, pady=2)
        
        # Сохранение как изображение (упрощенное)
        tk.Button(tool_frame, text="Экспорт в PS", width=15,
                 command=self.export_to_ps).pack(pady=5)
        
        # Информация
        tk.Label(tool_frame, text="\nУправление:\n• ЛКМ - рисовать\n• Ctrl+Z - отмена\n• Ctrl+Y - повтор\n• Ctrl+S - сохранить\n• Ctrl+O - загрузить\n• Delete - очистить",
                bg="#f0f0f0", justify=tk.LEFT).pack(pady=10)
    
    def select_tool(self, tool):
        """Выбор инструмента"""
        self.current_tool = tool
        
        # Сброс временных фигур
        if self.temp_line:
            self.canvas.delete(self.temp_line)
            self.temp_line = None
        if self.temp_rect:
            self.canvas.delete(self.temp_rect)
            self.temp_rect = None
        if self.temp_oval:
            self.canvas.delete(self.temp_oval)
            self.temp_oval = None
        
        # Обновляем статус
        tool_names = {
            "brush": "Кисть",
            "line": "Линия",
            "rectangle": "Прямоугольник",
            "oval": "Овал",
            "eraser": "Ластик",
            "clear": "Очистить"
        }
        
        if tool == "clear":
            self.clear_canvas()
            return
        
        # Визуальное выделение кнопок (можно добавить позже)
        self.update_status(f"Инструмент: {tool_names[tool]}")
    
    def select_color(self, color):
        """Выбор цвета из палитры"""
        self.brush_color = color
        self.color_preview.config(bg=color)
        self.update_status(f"Цвет: {color}")
    
    def choose_color(self):
        """Выбор произвольного цвета"""
        color = colorchooser.askcolor(title="Выберите цвет")[1]
        if color:
            self.select_color(color)
    
    def change_brush_size(self, value):
        """Изменение размера кисти"""
        self.brush_size = int(value)
        self.update_status(f"Размер кисти: {self.brush_size}")
    
    def change_eraser_size(self, value):
        """Изменение размера ластика"""
        self.eraser_size = int(value)
    
    def start_draw(self, event):
        """Начало рисования"""
        self.drawing = True
        self.start_x = event.x
        self.start_y = event.y
        self.last_x = event.x
        self.last_y = event.y
    
    def draw(self, event):
        """Процесс рисования"""
        if not self.drawing:
            return
            
        x, y = event.x, event.y
        
        # Временное отображение для линий и фигур
        if self.current_tool == "line":
            if self.temp_line:
                self.canvas.delete(self.temp_line)
            self.temp_line = self.canvas.create_line(
                self.start_x, self.start_y, x, y,
                fill=self.brush_color, width=self.brush_size
            )
        elif self.current_tool == "rectangle":
            if self.temp_rect:
                self.canvas.delete(self.temp_rect)
            self.temp_rect = self.canvas.create_rectangle(
                self.start_x, self.start_y, x, y,
                outline=self.brush_color, width=self.brush_size,
                fill=""
            )
        elif self.current_tool == "oval":
            if self.temp_oval:
                self.canvas.delete(self.temp_oval)
            self.temp_oval = self.canvas.create_oval(
                self.start_x, self.start_y, x, y,
                outline=self.brush_color, width=self.brush_size,
                fill=""
            )
        elif self.current_tool == "brush":
            # Рисуем линию от последней точки к текущей
            line_id = self.canvas.create_line(
                self.last_x, self.last_y, x, y,
                fill=self.brush_color, width=self.brush_size,
                capstyle=tk.ROUND, smooth=True
            )
            self.record_command("brush", {
                "x1": self.last_x, "y1": self.last_y,
                "x2": x, "y2": y,
                "color": self.brush_color,
                "width": self.brush_size
            })
            self.last_x = x
            self.last_y = y
        elif self.current_tool == "eraser":
            # Создаем белый круг для стирания
            self.canvas.create_oval(
                x - self.eraser_size/2, y - self.eraser_size/2,
                x + self.eraser_size/2, y + self.eraser_size/2,
                fill="white", outline="white"
            )
            self.record_command("eraser", {
                "x": x, "y": y,
                "size": self.eraser_size
            })
    
    def stop_draw(self, event):
        """Завершение рисования"""
        if not self.drawing:
            return
            
        self.drawing = False
        
        # Финализируем фигуры
        if self.current_tool == "line" and self.temp_line:
            self.canvas.delete(self.temp_line)
            line_id = self.canvas.create_line(
                self.start_x, self.start_y, event.x, event.y,
                fill=self.brush_color, width=self.brush_size
            )
            self.record_command("line", {
                "x1": self.start_x, "y1": self.start_y,
                "x2": event.x, "y2": event.y,
                "color": self.brush_color,
                "width": self.brush_size
            })
            self.temp_line = None
            
        elif self.current_tool == "rectangle" and self.temp_rect:
            self.canvas.delete(self.temp_rect)
            rect_id = self.canvas.create_rectangle(
                self.start_x, self.start_y, event.x, event.y,
                outline=self.brush_color, width=self.brush_size,
                fill=""
            )
            self.record_command("rectangle", {
                "x1": self.start_x, "y1": self.start_y,
                "x2": event.x, "y2": event.y,
                "color": self.brush_color,
                "width": self.brush_size
            })
            self.temp_rect = None
            
        elif self.current_tool == "oval" and self.temp_oval:
            self.canvas.delete(self.temp_oval)
            oval_id = self.canvas.create_oval(
                self.start_x, self.start_y, event.x, event.y,
                outline=self.brush_color, width=self.brush_size,
                fill=""
            )
            self.record_command("oval", {
                "x1": self.start_x, "y1": self.start_y,
                "x2": event.x, "y2": event.y,
                "color": self.brush_color,
                "width": self.brush_size
            })
            self.temp_oval = None
    
    def clear_canvas(self):
        """Очистка холста"""
        if messagebox.askyesno("Очистка", "Очистить весь холст?"):
            self.canvas.delete("all")
            self.command_history.clear()
            self.redo_history.clear()
            self.update_status("Холст очищен")
    
    def record_command(self, tool, params):
        """Запись команды в историю"""
        self.command_history.append({
            "tool": tool,
            "params": params,
            "canvas_items": list(self.canvas.find_all())[-10:]  # Последние созданные элементы
        })
        self.redo_history.clear()  # Очищаем историю повтора
    
    def undo(self):
        """Отмена последнего действия"""
        if self.command_history:
            last_cmd = self.command_history.pop()
            self.redo_history.append(last_cmd)
            
            # Удаляем элементы, созданные последней командой
            for item in last_cmd.get("canvas_items", []):
                if self.canvas.find_withtag(item):
                    self.canvas.delete(item)
    
    def redo(self):
        """Повтор последнего отмененного действия"""
        if self.redo_history:
            cmd = self.redo_history.pop()
            self.command_history.append(cmd)
            
            # Восстанавливаем команду (упрощенно)
            # В реальном приложении нужно было бы перерисовать фигуру
            self.update_status("Повтор: доступно только для новых действий")
    
    def save_drawing(self):
        """Сохранение рисунка в формате JSON"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            # Собираем все элементы с холста
            items = []
            for item_id in self.canvas.find_all():
                item_type = self.canvas.type(item_id)
                coords = self.canvas.coords(item_id)
                color = self.canvas.itemcget(item_id, "fill")
                if color == "":
                    color = self.canvas.itemcget(item_id, "outline")
                width = self.canvas.itemcget(item_id, "width")
                
                items.append({
                    "type": item_type,
                    "coords": coords,
                    "color": color,
                    "width": width
                })
            
            data = {
                "items": items,
                "commands": self.command_history[-100:]  # Последние 100 команд
            }
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            self.update_status(f"Сохранено в {os.path.basename(filename)}")
    
    def load_drawing(self):
        """Загрузка рисунка из JSON"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename and messagebox.askyesno("Загрузка", "Загрузить рисунок? Текущий будет потерян."):
            try:
                with open(filename, 'r') as f:
                    data = json.load(f)
                
                # Очищаем холст
                self.canvas.delete("all")
                
                # Восстанавливаем элементы
                for item_data in data.get("items", []):
                    item_type = item_data["type"]
                    coords = item_data["coords"]
                    color = item_data.get("color", "black")
                    width = item_data.get("width", 1)
                    
                    if item_type == "line":
                        self.canvas.create_line(coords, fill=color, width=width)
                    elif item_type == "rectangle":
                        self.canvas.create_rectangle(coords, outline=color, width=width)
                    elif item_type == "oval":
                        self.canvas.create_oval(coords, outline=color, width=width)
                
                self.command_history = data.get("commands", [])
                self.redo_history.clear()
                
                self.update_status(f"Загружено из {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")
    
    def export_to_ps(self):
        """Экспорт в упрощенный PostScript-подобный формат"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".ps",
            filetypes=[("PS files", "*.ps"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write("%!PS-Adobe-3.0\n")
                    f.write("%%Creator: Sketchpad\n")
                    f.write("%%Pages: 1\n")
                    f.write("%%Page: 1 1\n")
                    f.write("\n")
                    
                    # Экспортируем линии
                    for item_id in self.canvas.find_all():
                        item_type = self.canvas.type(item_id)
                        coords = self.canvas.coords(item_id)
                        color = self.canvas.itemcget(item_id, "fill")
                        if color == "":
                            color = self.canvas.itemcget(item_id, "outline")
                        width = self.canvas.itemcget(item_id, "width") or 1
                        
                        if item_type == "line" and len(coords) >= 4:
                            # Конвертируем цвет (упрощенно)
                            if color == "black":
                                ps_color = "0 0 0"
                            elif color == "red":
                                ps_color = "1 0 0"
                            elif color == "green":
                                ps_color = "0 1 0"
                            elif color == "blue":
                                ps_color = "0 0 1"
                            else:
                                ps_color = "0 0 0"  # По умолчанию черный
                            
                            f.write(f"{ps_color} setrgbcolor\n")
                            f.write(f"{width} setlinewidth\n")
                            f.write(f"newpath\n")
                            f.write(f"{coords[0]} {600-coords[1]} moveto\n")  # Инвертируем Y
                            f.write(f"{coords[2]} {600-coords[3]} lineto\n")
                            f.write(f"stroke\n\n")
                
                f.write("showpage\n")
                self.update_status(f"Экспортировано в PS: {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать: {e}")
    
    def update_status(self, message):
        """Обновление строки статуса"""
        tool_names = {
            "brush": "Кисть",
            "line": "Линия",
            "rectangle": "Прямоугольник",
            "oval": "Овал",
            "eraser": "Ластик"
        }
        
        tool_text = tool_names.get(self.current_tool, "Инструмент")
        status_text = f"{message} | {tool_text} | Цвет: {self.brush_color} | Размер: {self.brush_size}"
        self.status_bar.config(text=status_text)


def main():
    root = tk.Tk()
    app = Sketchpad(root)
    
    # Горячие клавиши
    root.bind("<Control-z>", lambda e: app.undo())
    root.bind("<Control-y>", lambda e: app.redo())
    root.bind("<Control-s>", lambda e: app.save_drawing())
    root.bind("<Control-o>", lambda e: app.load_drawing())
    root.bind("<Control-e>", lambda e: app.export_to_ps())
    root.bind("<Delete>", lambda e: app.clear_canvas())
    
    root.mainloop()


if __name__ == "__main__":
    main()