"""
Основной файл запуска программы
"""

from tkinter import messagebox

from interface import GlitchApp

if __name__ == "__main__":
    try:
        app = GlitchApp()
        app.mainloop()
    except Exception as e:
        try:
            messagebox.showerror("Критическая ошибка", f"Произошел сбой:\n{e}")
        except Exception:
            pass