import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageGrab
import math

class FullPaint:
    def __init__(self, root):
        self.root = root
        self.root.title("Full Paint - Professional Edition")
        self.root.geometry("1200x800")
        
        # Переменные состояния
        self.current_tool = "pencil"
        self.current_color = "#000000"
        self.fill_color = "#000000"
        self.brush_size = 3
        self.eraser_size = 20
        self.start_x = None
        self.start_y = None
        self.drawing = False
        self.temp_item = None
        self.objects = []
        self.undo_stack = []
        self.redo_stack = []
        self.zoom_factor = 1.0
        
        # Настройки темы
        self.dark_mode = False
        self.colors = self.get_light_theme()
        
        # Настройки
        self.setup_ui()
        self.setup_bindings()
        self.new_file()
    
    def get_light_theme(self):
        """Светлая тема"""
        return {
            'bg': '#f0f0f0',
            'fg': '#000000',
            'canvas_bg': 'white',
            'toolbar_bg': '#e0e0e0',
            'button_bg': '#d0d0d0',
            'button_fg': '#000000',
            'status_bg': '#e0e0e0',
            'status_fg': '#000000',
            'select_bg': '#0078d7',
            'select_fg': 'white',
            'grid': '#e0e0e0'
        }
    
    def get_dark_theme(self):
        """Темная тема"""
        return {
            'bg': '#2d2d2d',
            'fg': '#ffffff',
            'canvas_bg': '#1e1e1e',
            'toolbar_bg': '#3d3d3d',
            'button_bg': '#4d4d4d',
            'button_fg': '#ffffff',
            'status_bg': '#3d3d3d',
            'status_fg': '#ffffff',
            'select_bg': '#0078d7',
            'select_fg': 'white',
            'grid': '#404040'
        }
    
    def toggle_theme(self):
        """Переключение темы"""
        self.dark_mode = not self.dark_mode
        self.colors = self.get_dark_theme() if self.dark_mode else self.get_light_theme()
        self.apply_theme()
    
    def apply_theme(self):
        """Применение темы"""
        # Корневое окно
        self.root.configure(bg=self.colors['bg'])
        
        # Панель инструментов
        for widget in self.toolbar.winfo_children():
            if isinstance(widget, ttk.LabelFrame):
                widget.configure(style='Theme.TLabelframe')
            elif isinstance(widget, ttk.Frame):
                widget.configure(style='Theme.TFrame')
        
        # Холст
        self.canvas.configure(bg=self.colors['canvas_bg'])
        
        # Строка состояния
        self.status_bar.configure(style='Theme.TFrame')
        self.status_label.configure(style='Theme.TLabel')
        self.coord_label.configure(style='Theme.TLabel')
        self.size_indicator.configure(style='Theme.TLabel')
        
        # Обновление сетки если включена
        if hasattr(self, 'show_grid_var') and self.show_grid_var.get():
            self.toggle_grid()
        
        # Обновление кнопок
        for tool, btn in self.tool_buttons.items():
            btn.configure(style='Theme.TButton')
        
        # Кнопки цветов
        self.color_btn.configure(bg=self.current_color)
        self.fill_color_btn.configure(bg=self.fill_color)
    
    def setup_ui(self):
        """Создание интерфейса"""
        # Настройка стилей для темы
        self.setup_styles()
        
        # Главное меню
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Новый", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Открыть", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Сохранить", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Сохранить как...", accelerator="Ctrl+Shift+S", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Экспорт в PNG", command=self.export_png)
        file_menu.add_command(label="Печать", command=self.print_image)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", accelerator="Alt+F4", command=self.root.quit)
        
        # Меню Правка
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Правка", menu=edit_menu)
        edit_menu.add_command(label="Отменить", accelerator="Ctrl+Z", command=self.undo)
        edit_menu.add_command(label="Повторить", accelerator="Ctrl+Y", command=self.redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Вырезать", accelerator="Ctrl+X", command=self.cut)
        edit_menu.add_command(label="Копировать", accelerator="Ctrl+C", command=self.copy)
        edit_menu.add_command(label="Вставить", accelerator="Ctrl+V", command=self.paste)
        edit_menu.add_separator()
        edit_menu.add_command(label="Очистить всё", command=self.clear_canvas)
        
        # Меню Вид
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Вид", menu=view_menu)
        view_menu.add_command(label="Увеличить", accelerator="Ctrl++", command=self.zoom_in)
        view_menu.add_command(label="Уменьшить", accelerator="Ctrl+-", command=self.zoom_out)
        view_menu.add_command(label="Сбросить масштаб", accelerator="Ctrl+0", command=self.zoom_reset)
        view_menu.add_separator()
        self.show_grid_var = tk.BooleanVar(value=False)
        view_menu.add_checkbutton(label="Показать сетку", variable=self.show_grid_var, command=self.toggle_grid)
        view_menu.add_separator()
        view_menu.add_command(label="Темная тема", command=self.toggle_theme)
        
        # Меню Инструменты
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Инструменты", menu=tools_menu)
        tools_menu.add_command(label="Настройки", command=self.settings_dialog)
        
        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="Справка", command=self.show_help)
        help_menu.add_command(label="О программе", command=self.show_about)
        
        # Панель инструментов
        self.toolbar = ttk.Frame(self.root, style='Theme.TFrame')
        self.toolbar.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        
        # Группа инструментов рисования
        tools_frame = ttk.LabelFrame(self.toolbar, text="Инструменты", padding=5, style='Theme.TLabelframe')
        tools_frame.pack(side=tk.LEFT, padx=5)
        
        # Словарь с инструментами
        self.tools = {
            "pencil": ("✏️", "Карандаш (P)"),
            "brush": ("🖌️", "Кисть (B)"),
            "eraser": ("🧽", "Ластик (E)"),
            "line": ("📏", "Линия (L)"),
            "rectangle": ("⬜", "Прямоугольник (R)"),
            "oval": ("⚪", "Овал (O)"),
            "triangle": ("🔺", "Треугольник (T)"),
            "fill": ("🪣", "Заливка (F)"),
            "text": ("📝", "Текст (X)"),
            "picker": ("🎨", "Пипетка (I)"),
            "select": ("🔲", "Выделение (S)")
        }
        
        self.tool_buttons = {}
        for tool, (icon, tooltip) in self.tools.items():
            btn = ttk.Button(tools_frame, text=icon, width=3,
                           command=lambda t=tool: self.select_tool(t),
                           style='Theme.TButton')
            btn.pack(side=tk.LEFT, padx=1)
            self.create_tooltip(btn, tooltip)
            self.tool_buttons[tool] = btn
        
        # Размер кисти
        size_frame = ttk.LabelFrame(self.toolbar, text="Размер", padding=5, style='Theme.TLabelframe')
        size_frame.pack(side=tk.LEFT, padx=5)
        
        self.size_var = tk.IntVar(value=3)
        self.size_scale = ttk.Scale(size_frame, from_=1, to=50, orient=tk.HORIZONTAL,
                                   variable=self.size_var, command=self.change_size)
        self.size_scale.pack(side=tk.LEFT)
        self.size_label = ttk.Label(size_frame, text="3 px", width=6, style='Theme.TLabel')
        self.size_label.pack(side=tk.LEFT, padx=5)
        
        # Цвета
        color_frame = ttk.LabelFrame(self.toolbar, text="Цвет", padding=5, style='Theme.TLabelframe')
        color_frame.pack(side=tk.LEFT, padx=5)
        
        self.color_btn = tk.Button(color_frame, bg=self.current_color, width=3, height=1,
                                  command=self.choose_color)
        self.color_btn.pack(side=tk.LEFT)
        
        ttk.Label(color_frame, text="→", style='Theme.TLabel').pack(side=tk.LEFT, padx=2)
        
        self.fill_color_btn = tk.Button(color_frame, bg=self.fill_color, width=3, height=1,
                                       command=self.choose_fill_color)
        self.fill_color_btn.pack(side=tk.LEFT)
        
        # Кнопка смены цветов
        ttk.Button(color_frame, text="↔", width=2,
                  command=self.swap_colors, style='Theme.TButton').pack(side=tk.LEFT, padx=2)
        
        # Палитра
        palette_frame = ttk.Frame(self.toolbar, style='Theme.TFrame')
        palette_frame.pack(side=tk.LEFT, padx=5)
        
        colors = ["#000000", "#FFFFFF", "#FF0000", "#00FF00", "#0000FF",
                  "#FFFF00", "#FF00FF", "#00FFFF", "#808080", "#800000",
                  "#808000", "#008000", "#800080", "#008080", "#000080"]
        
        for color in colors:
            btn = tk.Button(palette_frame, bg=color, width=2, height=1,
                          command=lambda c=color: self.select_palette_color(c))
            btn.pack(side=tk.LEFT, padx=1)
        
        # Кнопки действий
        actions_frame = ttk.LabelFrame(self.toolbar, text="Действия", padding=5, style='Theme.TLabelframe')
        actions_frame.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(actions_frame, text="↩ Отменить", command=self.undo, style='Theme.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(actions_frame, text="↪ Повторить", command=self.redo, style='Theme.TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(actions_frame, text="🗑️ Очистить", command=self.clear_canvas, style='Theme.TButton').pack(side=tk.LEFT, padx=2)
        
        # Холст с прокруткой
        canvas_frame = ttk.Frame(self.root, style='Theme.TFrame')
        canvas_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        
        # Горизонтальный и вертикальный скролл
        h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['canvas_bg'], cursor="cross",
                               xscrollcommand=h_scroll.set,
                               yscrollcommand=v_scroll.set,
                               scrollregion=(0, 0, 2000, 2000))
        
        h_scroll.config(command=self.canvas.xview)
        v_scroll.config(command=self.canvas.yview)
        
        # Размещение
        self.canvas.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Строка состояния
        self.status_bar = ttk.Frame(self.root, style='Theme.TFrame')
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = ttk.Label(self.status_bar, text="Инструмент: Карандаш", style='Theme.TLabel')
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.coord_label = ttk.Label(self.status_bar, text="X: 0, Y: 0", style='Theme.TLabel')
        self.coord_label.pack(side=tk.RIGHT, padx=5)
        
        self.size_indicator = ttk.Label(self.status_bar, text="Размер: 3 px", style='Theme.TLabel')
        self.size_indicator.pack(side=tk.RIGHT, padx=20)
        
        # Применяем начальную тему
        self.apply_theme()
    
    def setup_styles(self):
        """Настройка стилей для ttk виджетов"""
        style = ttk.Style()
        
        # Стили для темной темы
        style.configure('Theme.TFrame', background=self.colors['bg'])
        style.configure('Theme.TLabelframe', background=self.colors['toolbar_bg'], foreground=self.colors['fg'])
        style.configure('Theme.TLabelframe.Label', background=self.colors['toolbar_bg'], foreground=self.colors['fg'])
        style.configure('Theme.TButton', background=self.colors['button_bg'], foreground=self.colors['button_fg'])
        style.configure('Theme.TLabel', background=self.colors['status_bg'], foreground=self.colors['status_fg'])
    
    def create_tooltip(self, widget, text):
        """Создание подсказки"""
        def enter(event):
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x}+{y}")
            
            bg = "#ffffe0" if not self.dark_mode else "#404040"
            fg = "#000000" if not self.dark_mode else "#ffffff"
            
            label = tk.Label(self.tooltip, text=text, background=bg,
                           foreground=fg, relief="solid", borderwidth=1)
            label.pack()
        
        def leave(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
        
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)
    
    def setup_bindings(self):
        """Настройка событий"""
        # События мыши
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.drag_draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_draw)
        self.canvas.bind("<Motion>", self.update_coords)
        
        # Горячие клавиши
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-Shift-S>", lambda e: self.save_as_file())
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
        self.root.bind("<Control-plus>", lambda e: self.zoom_in())
        self.root.bind("<Control-minus>", lambda e: self.zoom_out())
        self.root.bind("<Control-0>", lambda e: self.zoom_reset())
        
        # Инструменты
        self.root.bind("<p>", lambda e: self.select_tool("pencil"))
        self.root.bind("<P>", lambda e: self.select_tool("pencil"))
        self.root.bind("<b>", lambda e: self.select_tool("brush"))
        self.root.bind("<B>", lambda e: self.select_tool("brush"))
        self.root.bind("<e>", lambda e: self.select_tool("eraser"))
        self.root.bind("<E>", lambda e: self.select_tool("eraser"))
        self.root.bind("<l>", lambda e: self.select_tool("line"))
        self.root.bind("<L>", lambda e: self.select_tool("line"))
        self.root.bind("<r>", lambda e: self.select_tool("rectangle"))
        self.root.bind("<R>", lambda e: self.select_tool("rectangle"))
        self.root.bind("<o>", lambda e: self.select_tool("oval"))
        self.root.bind("<O>", lambda e: self.select_tool("oval"))
        self.root.bind("<t>", lambda e: self.select_tool("triangle"))
        self.root.bind("<T>", lambda e: self.select_tool("triangle"))
        self.root.bind("<f>", lambda e: self.select_tool("fill"))
        self.root.bind("<F>", lambda e: self.select_tool("fill"))
        self.root.bind("<x>", lambda e: self.select_tool("text"))
        self.root.bind("<X>", lambda e: self.select_tool("text"))
        self.root.bind("<i>", lambda e: self.select_tool("picker"))
        self.root.bind("<I>", lambda e: self.select_tool("picker"))
        self.root.bind("<s>", lambda e: self.select_tool("select"))
        self.root.bind("<S>", lambda e: self.select_tool("select"))
    
    def fill_area(self, event):
        """Улучшенная заливка области - заливает любой объект"""
        x = int(self.canvas.canvasx(event.x))
        y = int(self.canvas.canvasy(event.y))
        
        # Сохраняем состояние для undo
        self.save_state()
        
        # Находим все объекты под курсором
        items = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
        
        if items:
            # Берем самый верхний объект
            item = items[-1]
            item_type = self.canvas.type(item)
            
            # Определяем, что заливать в зависимости от типа объекта
            if item_type in ["rectangle", "oval", "polygon"]:
                # Для фигур с fill - заливаем fill
                self.canvas.itemconfig(item, fill=self.current_color)
                self.update_status(f"Фигура залита цветом {self.current_color}")
                
            elif item_type == "line":
                # Для линий - меняем цвет линии
                self.canvas.itemconfig(item, fill=self.current_color)
                self.update_status(f"Линия перекрашена в {self.current_color}")
                
            elif item_type == "text":
                # Для текста - меняем цвет текста
                self.canvas.itemconfig(item, fill=self.current_color)
                self.update_status(f"Текст перекрашен в {self.current_color}")
                
            else:
                # Для остальных объектов (например, нарисованных карандашом)
                # Это могут быть отдельные точки или фрагменты
                self.canvas.itemconfig(item, fill=self.current_color, outline=self.current_color)
                self.update_status(f"Объект залит цветом {self.current_color}")
        else:
            # Если кликнули на пустое место - заливаем фон
            self.fill_background(x, y)
            self.update_status(f"Фон залит цветом {self.current_color}")
        
        self.drawing = False
    
    def fill_background(self, x, y):
        """Заливка фона (создает прямоугольник на заднем плане)"""
        # Получаем размеры видимой области
        bbox = self.canvas.bbox("all")
        if bbox:
            x1, y1, x2, y2 = bbox
        else:
            x1, y1, x2, y2 = 0, 0, 2000, 2000
        
        # Создаем прямоугольник фона на самом нижнем уровне
        bg_rect = self.canvas.create_rectangle(
            x1-10, y1-10, x2+10, y2+10,
            fill=self.current_color, outline=""
        )
        
        # Перемещаем его на задний план
        self.canvas.tag_lower(bg_rect)
        
        self.update_status("Фон залит")
    
    def new_file(self):
        """Создание нового файла"""
        self.canvas.delete("all")
        self.canvas.config(bg=self.colors['canvas_bg'])
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.current_file = None
        self.update_status("Новый файл создан")
    
    def open_file(self):
        """Открытие файла"""
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                      ("All files", "*.*")]
        )
        if file_path:
            try:
                from PIL import ImageTk
                image = Image.open(file_path)
                photo = ImageTk.PhotoImage(image)
                self.canvas.create_image(0, 0, image=photo, anchor="nw")
                self.canvas.image = photo
                self.current_file = file_path
                self.update_status(f"Открыт файл: {file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть файл:\n{str(e)}")
    
    def save_file(self):
        """Сохранение файла"""
        if self.current_file:
            self.export_png(self.current_file)
        else:
            self.save_as_file()
    
    def save_as_file(self):
        """Сохранение как"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"),
                      ("BMP files", "*.bmp"), ("All files", "*.*")]
        )
        if file_path:
            self.export_png(file_path)
            self.current_file = file_path
            self.update_status(f"Сохранено: {file_path}")
    
    def export_png(self, filepath=None):
        """Экспорт в PNG"""
        if not filepath:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png")]
            )
        
        if filepath:
            try:
                # Получаем координаты холста
                x = self.canvas.winfo_rootx()
                y = self.canvas.winfo_rooty()
                x1 = x + self.canvas.winfo_width()
                y1 = y + self.canvas.winfo_height()
                
                # Захватываем изображение
                ImageGrab.grab().crop((x, y, x1, y1)).save(filepath)
                self.update_status(f"Экспортировано: {filepath}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать:\n{str(e)}")
    
    def print_image(self):
        """Печать изображения"""
        messagebox.showinfo("Печать", "Функция печати будет доступна в следующей версии")
    
    def select_tool(self, tool):
        """Выбор инструмента"""
        self.current_tool = tool
        
        # Сброс выделения кнопок
        for btn in self.tool_buttons.values():
            btn.state(["!pressed"])
        
        # Выделение текущей кнопки
        self.tool_buttons[tool].state(["pressed"])
        
        # Изменение курсора
        cursors = {
            "pencil": "pencil",
            "brush": "dotbox",
            "eraser": "circle",
            "line": "crosshair",
            "fill": "target",
            "picker": "dot",
            "text": "xterm",
            "select": "cross"
        }
        self.canvas.config(cursor=cursors.get(tool, "cross"))
        
        # Обновление статуса
        tool_names = {
            "pencil": "Карандаш", "brush": "Кисть", "eraser": "Ластик",
            "line": "Линия", "rectangle": "Прямоугольник", "oval": "Овал",
            "triangle": "Треугольник", "fill": "Заливка", "text": "Текст",
            "picker": "Пипетка", "select": "Выделение"
        }
        self.update_status(f"Инструмент: {tool_names.get(tool, tool)}")
    
    def choose_color(self):
        """Выбор основного цвета"""
        color = colorchooser.askcolor(color=self.current_color, title="Выберите основной цвет")
        if color[1]:
            self.current_color = color[1]
            self.color_btn.config(bg=self.current_color)
    
    def choose_fill_color(self):
        """Выбор цвета заливки"""
        color = colorchooser.askcolor(color=self.fill_color, title="Выберите цвет заливки")
        if color[1]:
            self.fill_color = color[1]
            self.fill_color_btn.config(bg=self.fill_color)
    
    def swap_colors(self):
        """Обмен цветов"""
        self.current_color, self.fill_color = self.fill_color, self.current_color
        self.color_btn.config(bg=self.current_color)
        self.fill_color_btn.config(bg=self.fill_color)
    
    def select_palette_color(self, color):
        """Выбор цвета из палитры"""
        self.current_color = color
        self.color_btn.config(bg=color)
    
    def change_size(self, value):
        """Изменение размера кисти"""
        size = int(float(value))
        self.size_var.set(size)
        self.size_label.config(text=f"{size} px")
        self.size_indicator.config(text=f"Размер: {size} px")
    
    def start_draw(self, event):
        """Начало рисования"""
        self.drawing = True
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        
        # Сохраняем состояние для undo
        self.save_state()
        
        if self.current_tool in ["pencil", "brush", "eraser"]:
            color = "white" if self.current_tool == "eraser" else self.current_color
            size = self.eraser_size if self.current_tool == "eraser" else self.size_var.get()
            
            # Для карандаша создаем точки с учетом фона
            if self.current_tool == "pencil":
                self.temp_item = self.canvas.create_oval(
                    self.start_x - size/2, self.start_y - size/2,
                    self.start_x + size/2, self.start_y + size/2,
                    fill=color, outline=color, tags=("pencil_dot",)
                )
            else:
                self.temp_item = self.canvas.create_oval(
                    self.start_x - size/2, self.start_y - size/2,
                    self.start_x + size/2, self.start_y + size/2,
                    fill=color, outline=color
                )
        
        elif self.current_tool == "picker":
            self.pick_color(event)
        
        elif self.current_tool == "text":
            self.add_text(event)
        
        elif self.current_tool == "fill":
            self.fill_area(event)
    
    def drag_draw(self, event):
        """Процесс рисования"""
        if not self.drawing:
            return
        
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        if self.current_tool in ["pencil", "brush", "eraser"]:
            color = "white" if self.current_tool == "eraser" else self.current_color
            size = self.eraser_size if self.current_tool == "eraser" else self.size_var.get()
            
            # Создаем точку
            if self.current_tool == "pencil":
                self.canvas.create_oval(
                    x - size/2, y - size/2,
                    x + size/2, y + size/2,
                    fill=color, outline=color, tags=("pencil_dot",)
                )
            else:
                self.canvas.create_oval(
                    x - size/2, y - size/2,
                    x + size/2, y + size/2,
                    fill=color, outline=color
                )
            
            # Добавляем линию для плавности
            if hasattr(self, 'last_x') and hasattr(self, 'last_y'):
                if self.current_tool == "pencil":
                    self.canvas.create_line(
                        self.last_x, self.last_y, x, y,
                        fill=color, width=size, capstyle=tk.ROUND, 
                        joinstyle=tk.ROUND, tags=("pencil_line",)
                    )
                else:
                    self.canvas.create_line(
                        self.last_x, self.last_y, x, y,
                        fill=color, width=size, capstyle=tk.ROUND, joinstyle=tk.ROUND
                    )
            
            self.last_x = x
            self.last_y = y
        
        elif self.current_tool in ["line", "rectangle", "oval", "triangle"]:
            # Удаляем временную фигуру
            if self.temp_item:
                self.canvas.delete(self.temp_item)
            
            # Рисуем временную фигуру
            if self.current_tool == "line":
                self.temp_item = self.canvas.create_line(
                    self.start_x, self.start_y, x, y,
                    fill=self.current_color, width=self.size_var.get(),
                    capstyle=tk.ROUND, joinstyle=tk.ROUND
                )
            
            elif self.current_tool == "rectangle":
                self.temp_item = self.canvas.create_rectangle(
                    self.start_x, self.start_y, x, y,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
            
            elif self.current_tool == "oval":
                self.temp_item = self.canvas.create_oval(
                    self.start_x, self.start_y, x, y,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
            
            elif self.current_tool == "triangle":
                # Создаем треугольник
                x1, y1 = self.start_x, self.start_y
                x2, y2 = x, y
                x3 = x1 + (x2 - x1) / 2
                y3 = y1 - (y2 - y1) * 0.866
                
                self.temp_item = self.canvas.create_polygon(
                    x1, y1, x2, y2, x3, y3,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
    
    def stop_draw(self, event):
        """Завершение рисования"""
        if not self.drawing:
            return
        
        self.drawing = False
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        # Удаляем временную фигуру
        if self.temp_item:
            self.canvas.delete(self.temp_item)
            self.temp_item = None
        
        # Создаем окончательную фигуру
        if self.current_tool in ["line", "rectangle", "oval", "triangle"]:
            if self.current_tool == "line":
                self.canvas.create_line(
                    self.start_x, self.start_y, x, y,
                    fill=self.current_color, width=self.size_var.get(),
                    capstyle=tk.ROUND, joinstyle=tk.ROUND
                )
            
            elif self.current_tool == "rectangle":
                self.canvas.create_rectangle(
                    self.start_x, self.start_y, x, y,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
            
            elif self.current_tool == "oval":
                self.canvas.create_oval(
                    self.start_x, self.start_y, x, y,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
            
            elif self.current_tool == "triangle":
                x1, y1 = self.start_x, self.start_y
                x2, y2 = x, y
                x3 = x1 + (x2 - x1) / 2
                y3 = y1 - (y2 - y1) * 0.866
                
                self.canvas.create_polygon(
                    x1, y1, x2, y2, x3, y3,
                    outline=self.current_color, fill=self.fill_color,
                    width=self.size_var.get()
                )
        
        # Сбрасываем последние координаты
        if hasattr(self, 'last_x'):
            delattr(self, 'last_x')
        if hasattr(self, 'last_y'):
            delattr(self, 'last_y')
    
    def pick_color(self, event):
        """Пипетка - выбор цвета"""
        x = int(self.canvas.canvasx(event.x))
        y = int(self.canvas.canvasy(event.y))
        
        # Получаем цвет пикселя
        items = self.canvas.find_overlapping(x-1, y-1, x+1, y+1)
        if items:
            # Берем цвет последнего объекта (верхнего)
            item = items[-1]
            
            # Проверяем fill цвет
            fill = self.canvas.itemcget(item, "fill")
            if fill and fill != "":
                self.current_color = fill
                self.color_btn.config(bg=fill)
                self.update_status(f"Цвет выбран: {fill}")
            else:
                # Если нет fill, проверяем outline
                outline = self.canvas.itemcget(item, "outline")
                if outline and outline != "":
                    self.current_color = outline
                    self.color_btn.config(bg=outline)
                    self.update_status(f"Цвет выбран: {outline}")
        
        self.drawing = False
    
    def add_text(self, event):
        """Добавление текста"""
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        # Диалог ввода текста
        dialog = tk.Toplevel(self.root)
        dialog.title("Ввод текста")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Применяем тему к диалогу
        if self.dark_mode:
            dialog.configure(bg='#2d2d2d')
            fg_color = 'white'
            bg_color = '#3d3d3d'
        else:
            fg_color = 'black'
            bg_color = 'white'
        
        ttk.Label(dialog, text="Введите текст:", background=bg_color, foreground=fg_color).pack(pady=5)
        text_entry = ttk.Entry(dialog, width=40)
        text_entry.pack(pady=5)
        text_entry.focus()
        
        ttk.Label(dialog, text="Размер шрифта:", background=bg_color, foreground=fg_color).pack()
        size_spin = ttk.Spinbox(dialog, from_=8, to=72, width=10)
        size_spin.set(12)
        size_spin.pack(pady=5)
        
        def ok():
            text = text_entry.get()
            size = int(size_spin.get())
            if text:
                self.canvas.create_text(x, y, text=text, fill=self.current_color,
                                       font=("Arial", size), anchor="nw")
            dialog.destroy()
        
        ttk.Button(dialog, text="OK", command=ok).pack(pady=5)
        
        self.drawing = False
    
    def update_coords(self, event):
        """Обновление координат в статусе"""
        x = int(self.canvas.canvasx(event.x))
        y = int(self.canvas.canvasy(event.y))
        self.coord_label.config(text=f"X: {x}, Y: {y}")
    
    def update_status(self, message):
        """Обновление строки состояния"""
        self.status_label.config(text=message)
    
    def save_state(self):
        """Сохранение состояния для undo"""
        # Сохраняем все объекты
        items = self.canvas.find_all()
        state = []
        for item in items:
            item_type = self.canvas.type(item)
            coords = self.canvas.coords(item)
            attrs = {}
            for attr in ["fill", "outline", "width", "text", "font", "tags"]:
                try:
                    attrs[attr] = self.canvas.itemcget(item, attr)
                except:
                    pass
            state.append((item_type, coords, attrs))
        
        self.undo_stack.append(state)
        self.redo_stack.clear()
    
    def undo(self):
        """Отмена действия"""
        if self.undo_stack:
            # Сохраняем текущее состояние для redo
            current = []
            for item in self.canvas.find_all():
                item_type = self.canvas.type(item)
                coords = self.canvas.coords(item)
                attrs = {}
                for attr in ["fill", "outline", "width", "text", "font", "tags"]:
                    try:
                        attrs[attr] = self.canvas.itemcget(item, attr)
                    except:
                        pass
                current.append((item_type, coords, attrs))
            self.redo_stack.append(current)
            
            # Восстанавливаем предыдущее состояние
            self.canvas.delete("all")
            state = self.undo_stack.pop()
            for item_type, coords, attrs in state:
                if item_type == "line":
                    self.canvas.create_line(coords, **attrs)
                elif item_type == "oval":
                    self.canvas.create_oval(coords, **attrs)
                elif item_type == "rectangle":
                    self.canvas.create_rectangle(coords, **attrs)
                elif item_type == "polygon":
                    self.canvas.create_polygon(coords, **attrs)
                elif item_type == "text":
                    self.canvas.create_text(coords, **attrs)
            
            self.update_status("Отменено")
    
    def redo(self):
        """Повтор действия"""
        if self.redo_stack:
            # Сохраняем текущее состояние для undo
            current = []
            for item in self.canvas.find_all():
                item_type = self.canvas.type(item)
                coords = self.canvas.coords(item)
                attrs = {}
                for attr in ["fill", "outline", "width", "text", "font", "tags"]:
                    try:
                        attrs[attr] = self.canvas.itemcget(item, attr)
                    except:
                        pass
                current.append((item_type, coords, attrs))
            self.undo_stack.append(current)
            
            # Восстанавливаем состояние
            self.canvas.delete("all")
            state = self.redo_stack.pop()
            for item_type, coords, attrs in state:
                if item_type == "line":
                    self.canvas.create_line(coords, **attrs)
                elif item_type == "oval":
                    self.canvas.create_oval(coords, **attrs)
                elif item_type == "rectangle":
                    self.canvas.create_rectangle(coords, **attrs)
                elif item_type == "polygon":
                    self.canvas.create_polygon(coords, **attrs)
                elif item_type == "text":
                    self.canvas.create_text(coords, **attrs)
            
            self.update_status("Повторено")
    
    def cut(self):
        """Вырезать"""
        # Упрощенная реализация
        self.copy()
        self.canvas.delete("all")
    
    def copy(self):
        """Копировать"""
        # Упрощенная реализация
        items = self.canvas.find_all()
        if items:
            self.clipboard = []
            for item in items:
                item_type = self.canvas.type(item)
                coords = self.canvas.coords(item)
                attrs = {}
                for attr in ["fill", "outline", "width", "text", "font", "tags"]:
                    try:
                        attrs[attr] = self.canvas.itemcget(item, attr)
                    except:
                        pass
                self.clipboard.append((item_type, coords, attrs))
    
    def paste(self):
        """Вставить"""
        if hasattr(self, 'clipboard') and self.clipboard:
            for item_type, coords, attrs in self.clipboard:
                # Смещаем при вставке
                new_coords = [c + 50 for c in coords]
                if item_type == "line":
                    self.canvas.create_line(new_coords, **attrs)
                elif item_type == "oval":
                    self.canvas.create_oval(new_coords, **attrs)
                elif item_type == "rectangle":
                    self.canvas.create_rectangle(new_coords, **attrs)
                elif item_type == "polygon":
                    self.canvas.create_polygon(new_coords, **attrs)
                elif item_type == "text":
                    self.canvas.create_text(new_coords, **attrs)
    
    def clear_canvas(self):
        """Очистка холста"""
        if messagebox.askyesno("Очистка", "Очистить холст?"):
            self.save_state()
            self.canvas.delete("all")
            self.canvas.config(bg=self.colors['canvas_bg'])
            self.update_status("Холст очищен")
    
    def zoom_in(self):
        """Увеличение масштаба"""
        self.zoom_factor *= 1.2
        self.canvas.scale("all", 0, 0, 1.2, 1.2)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def zoom_out(self):
        """Уменьшение масштаба"""
        self.zoom_factor /= 1.2
        self.canvas.scale("all", 0, 0, 1/1.2, 1/1.2)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def zoom_reset(self):
        """Сброс масштаба"""
        if self.zoom_factor != 1.0:
            scale = 1.0 / self.zoom_factor
            self.canvas.scale("all", 0, 0, scale, scale)
            self.zoom_factor = 1.0
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def toggle_grid(self):
        """Включение/выключение сетки"""
        self.canvas.delete("grid")
        if self.show_grid_var.get():
            # Рисуем сетку
            bbox = self.canvas.bbox("all")
            if bbox:
                x1, y1, x2, y2 = bbox
            else:
                x1, y1, x2, y2 = 0, 0, 2000, 2000
            
            for x in range(int(x1), int(x2), 50):
                self.canvas.create_line(x, y1, x, y2, fill=self.colors['grid'], tags="grid")
            for y in range(int(y1), int(y2), 50):
                self.canvas.create_line(x1, y, x2, y, fill=self.colors['grid'], tags="grid")
    
    def settings_dialog(self):
        """Диалог настроек"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Настройки")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        
        if self.dark_mode:
            dialog.configure(bg='#2d2d2d')
            fg_color = 'white'
        else:
            fg_color = 'black'
        
        ttk.Label(dialog, text="Настройки будут доступны в следующей версии",
                 foreground=fg_color).pack(pady=50)
    
    def show_help(self):
        """Показать справку"""
        help_text = """
        Paint - Программа для рисования
        
        Инструменты:
        ✏️ Карандаш - свободное рисование
        🖌️ Кисть - рисование с плавными линиями
        🧽 Ластик - стирание
        📏 Линия - рисование прямых линий
        ⬜ Прямоугольник - рисование прямоугольников
        ⚪ Овал - рисование овалов и кругов
        🔺 Треугольник - рисование треугольников
        🪣 Заливка - заливка области (кликните на объект или фон)
        📝 Текст - добавление текста
        🎨 Пипетка - выбор цвета
        🔲 Выделение - выделение области
        
        Горячие клавиши:
        Ctrl+N - Новый файл
        Ctrl+O - Открыть
        Ctrl+S - Сохранить
        Ctrl+Z - Отменить
        Ctrl+Y - Повторить
        P - Карандаш
        B - Кисть
        E - Ластик
        L - Линия
        R - Прямоугольник
        O - Овал
        T - Треугольник
        F - Заливка
        X - Текст
        I - Пипетка
        S - Выделение
        
        Особенности:
        • Заливка работает для любых объектов (фигуры, линии, текст, точки)
        • Можно залить фон, кликнув на пустое место
        • Темная тема включается через меню Вид
        """
        
        messagebox.showinfo("Справка", help_text)
    
    def show_about(self):
        """О программе"""
        about_text = """
        Full Paint v2.0
        
        Полноценная программа для рисования
        с расширенным функционалом.
        
        Новые возможности:
        • Темная тема
        • Улучшенная заливка любых объектов
        • Заливка фона
        • Поддержка карандашных линий в заливке
        
        Создано на Python с использованием Tkinter
        
        © 2024 Все права защищены
        """
        
        messagebox.showinfo("О программе", about_text)


def main():
    root = tk.Tk()
    app = FullPaint(root)
    root.mainloop()


if __name__ == "__main__":
    main()