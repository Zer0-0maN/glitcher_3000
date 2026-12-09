"""
Интерфейс для работы с пользователем
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import io
from glitcher import GlitchClass

class GlitchApp(tk.Tk):
    """
    Класс содержит интерфейс для работы с пользователем
    """
    def __init__(self):
        """
        Инициализация интерфейса

        Note:
            title: Название интерфейса       
            image_path: Пусть к изображению
            original_photo: оригинальное изображение
            original_image_bytes: оригинальное байтовое
                представление изображения 
            glitched_photo: итоговое изображение
            glitched_image_bytes: итоговое байтовое
                представление изображения
            mode_var: Установленный тип вставки данных
                в байтовый массив изображения
            last_mode: последний использованный мод
            saved_word: Строка на вставки в байтовый
                массив изображения
            saved_chunk: Колличеств вставок данных
                в байтовый массив изображения

        """
        super().__init__()
        self.title("Искажатель 3000")
        
        self.image_path = None
        self.original_image_bytes = None
        self.glitched_image_bytes = None
        
        self.original_photo = None
        self.glitched_photo = None

        self.mode_var = tk.IntVar(value=1)
        
        self.last_mode = 1
        self.saved_word = "test"
        self.saved_chunk = "1"

        self.create_ui()

    def create_ui(self):
        """
        Метод собирает интерфейс.
        """
        control_frame = tk.Frame(self,
                                 pady=10,
                                 padx=10)
        control_frame.pack(fill=tk.X)

        top_control = tk.Frame(control_frame)
        top_control.pack(fill=tk.X,
                         pady=(0, 10))

        btn_load = tk.Button(
            top_control,
            text="Выбрать Изображение",
            command=self.load_image)
        btn_load.pack(side=tk.LEFT, padx=5)

        tk.Radiobutton(
            top_control,
            text="Вставить строку",
            variable=self.mode_var,
            value=1,
            command=self.toggle_mode
        ).pack(
            side=tk.LEFT,
            padx=(20, 5))
        tk.Radiobutton(
            top_control,
            text="Скопировать строку",
            variable=self.mode_var,
            value=2,
            command=self.toggle_mode
        ).pack(
            side=tk.LEFT,
            padx=5)

        bottom_control = tk.Frame(control_frame)
        bottom_control.pack(fill=tk.X)

        self.lbl_param1 = tk.Label(bottom_control,
                                   text="Слово:",
                                   width=12,
                                   anchor="w")
        self.lbl_param1.pack(side=tk.LEFT,
                             padx=(5, 2))
        
        self.entry_param = tk.Entry(bottom_control,
                                    width=15)
        self.entry_param.insert(0,
                                self.saved_word)
        self.entry_param.pack(side=tk.LEFT,
                              padx=5)

        tk.Label(
            bottom_control,
            text="Кол-во:"
        ).pack(
            side=tk.LEFT,
            padx=(15, 2))
        self.entry_count = tk.Entry(
            bottom_control,
            width=8)
        self.entry_count.insert(0, "1")
        self.entry_count.pack(
            side=tk.LEFT,
            padx=5)

        btn_glitch = tk.Button(
            bottom_control,
            text="Создать глитч",
            command=self.apply_glitch)
        btn_glitch.pack(
            side=tk.LEFT,
            padx=(25, 5))

        self.btn_save = tk.Button(
            bottom_control,
            text="Сохранить",
            command=self.save_image,
            state=tk.DISABLED)
        self.btn_save.pack(
            side=tk.LEFT,
            padx=5)

        # Панель с изображениями
        images_frame = tk.Frame(self)
        images_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10)

        frame_orig = tk.Frame(images_frame)
        frame_orig.pack(
            side=tk.LEFT,
            expand=True,
            fill=tk.BOTH,
            padx=5)
        tk.Label(
            frame_orig,
            text="Оригинал",
            font=("Arial", 10, "bold")).pack()
        self.lbl_orig = tk.Label(frame_orig, bg="#e0e0e0")
        self.lbl_orig.pack(expand=True, fill=tk.BOTH)

        frame_glitch = tk.Frame(images_frame)
        frame_glitch.pack(
            side=tk.RIGHT,
            expand=True,
            fill=tk.BOTH,
            padx=5)
        tk.Label(
            frame_glitch,
            text="Результат",
            font=("Arial", 10, "bold")).pack()
        self.lbl_glitch = tk.Label(
            frame_glitch,
            bg="#e0e0e0")
        self.lbl_glitch.pack(
            expand=True,
            fill=tk.BOTH)

    def toggle_mode(self):
        """
        Метод переключения режима работы и смены подписей полей
        Сохраняет значения при переключении режима
        Если картинка загружена, пересчитываем динамические параметры
        """
        current_val = self.entry_param.get()
        if self.last_mode == 1:
            self.saved_word = current_val
        else:
            self.saved_chunk = current_val

        mode = self.mode_var.get()
        self.last_mode = mode

        self.entry_param.delete(0, tk.END)
        if mode == 1:
            self.lbl_param1.config(text="Слово:")
            self.entry_param.insert(0, self.saved_word)
        else:
            self.lbl_param1.config(text="Длина блока:")
            self.entry_param.insert(0, self.saved_chunk)
            
        if self.original_image_bytes:
            self.calculate_params()

    def calculate_params(self):
        """
        Подстройка значений в зависимости от размера файла
        """
        file_size = len(self.original_image_bytes)
        mode = self.mode_var.get()
        
        count = max(1, file_size // 100000)
        count = min(count, 30)
        
        self.entry_count.delete(0, tk.END)
        self.entry_count.insert(0, str(count))
        
        if mode == 2 and self.entry_param.get() == "1":
            chunk_len = max(1, file_size // 10000)
            chunk_len = min(chunk_len, 200)
            self.entry_param.delete(0, tk.END)
            self.entry_param.insert(0, str(chunk_len))
            self.saved_chunk = str(chunk_len)

    def load_image(self):
        """
        Метод загрузки изображения
        """
        file_path = filedialog.askopenfilename(
            filetypes=[("JPEG files", "*.jpg;*.jpeg")]
        )
        if not file_path:
            return

        self.image_path = file_path
        with open(file_path, "rb") as f:
            self.original_image_bytes = f.read()
            
        self.calculate_params()

        try:
            img = Image.open(io.BytesIO(self.original_image_bytes))
            self.display_image(img,
                               self.lbl_orig,
                               is_original=True)
            
            self.lbl_glitch.config(image='') 
            self.glitched_image_bytes = None
            self.btn_save.config(state=tk.DISABLED)
        except Exception as e:
            messagebox.showerror('Ошибка',
                                 ('Не удалось открыть изображение.'
                                  f'Подробнее: {e}'))

    def apply_glitch(self):
        """
        Метод генерации нового изображения
        """
        if not self.original_image_bytes:
            messagebox.showwarning('Внимание',
                                   'Сначала выберите изображение!')
            return

        mode = self.mode_var.get()
        param1 = self.entry_param.get()
        
        if mode == 1:
            self.saved_word = param1
        else:
            self.saved_chunk = param1
        
        try:
            count = int(self.entry_count.get())
        except ValueError:
            messagebox.showwarning('Внимание',
                                   'Количество должно быть числом!')
            return

        try:
            if mode == 1:
                self.glitched_image_bytes = GlitchClass.process_jpeg_text(
                    self.original_image_bytes, param1, count
                )
            else:
                try:
                    chunk_length = int(param1)
                except ValueError:
                    messagebox.showwarning('Внимание',
                                           'Длина блока должна быть числом!')
                    return
                
                self.glitched_image_bytes = GlitchClass.process_jpeg_chunk(
                    self.original_image_bytes, chunk_length, count
                )
            
            glitched_img = Image.open(io.BytesIO(self.glitched_image_bytes))
            self.display_image(glitched_img,
                               self.lbl_glitch,
                               is_original=False)
            self.btn_save.config(state=tk.NORMAL)
            
        except ValueError as ve:
            messagebox.showerror('Ошибка',
                                ('Ошибка.'
                                f'Подробнее: {ve}'))
        except Exception:
            messagebox.showerror(
                'Файл сломан', 
                ('JPEG поврежден. '
                'Уменьшите количество/длину или попробуйте еще раз.'))
            self.btn_save.config(state=tk.DISABLED)

    def save_image(self):
        """
        Метод сохраняет изображение
        """
        if not self.glitched_image_bytes or not self.image_path:
            return
            
        dir_name = os.path.dirname(self.image_path)
        base_name = os.path.basename(self.image_path)
        name, ext = os.path.splitext(base_name)
        
        new_filename = f'{name}_glitch{ext}'
        save_path = os.path.join(dir_name, new_filename)
        
        try:
            with open(save_path, 'wb') as f:
                f.write(self.glitched_image_bytes)
            messagebox.showinfo('Сохранено', 
                                f'Файл успешно сохранен как:\n{new_filename}')
        except Exception as e:
            messagebox.showerror('Ошибка сохранения', 
                                 ('Не удалось сохранить файл: '
                                 f'Подробнее: {e}'))

    def display_image(self,
                      img,
                      label_widget,
                      is_original):
        """
        Метод выводи изображение на экран
        """
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        
        max_w = int(screen_w * 0.40)
        max_h = int(screen_h * 0.70)
        
        img.thumbnail((max_w, max_h))
        photo = ImageTk.PhotoImage(img)
        
        label_widget.config(image=photo)
        label_widget.image = photo
