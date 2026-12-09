"""
Методы для внесения искажений в фотографию
"""

import random
from typing import Union

class GlitchClass:
    """
    Класс содержит статические методы для искажения изображений
    """
    @staticmethod
    def get_safe_bounds(data: Union[bytearray,bytes],
                        replace_len: int) -> tuple[int, int]:
        """
        Функция для определение безопасных границ для вставки данных
        в байтовый массив изображения

        Args:
            data: Байтовый массив изображения
            replace_len: Длина вставляемого элемента (текста или блока)
        Returns:
            start_idx: Начальный индекс для вставки
            end_idx: Конечный индекс для вставки
        """
        if isinstance(data, bytes):
            data = bytearray(data)
        sos_idx = data.find(b'\xff\xda')
        start_idx = (sos_idx + 2) if sos_idx != -1 else int(len(data) * 0.2)
        end_idx = len(data) - 2

        if start_idx >= end_idx - replace_len:
            raise ValueError("Файл слишком мал для обработки с такими параметрами.")

        return start_idx, end_idx

    @staticmethod
    def process_jpeg_text(image_bytes: bytes,
                          replace_str: str,
                          count: int) -> bytes:
        """
        Вставить текст в байтовый массив изображения
        в случайные позиции несколько раз

        Args:
            image_bytes: Байтовый массив изображения
            replace_str: Текст для вставки
            count: Количество вставок
        Returns:
            bytes: Новый байтовый массив изображения
        """
        data = bytearray(image_bytes)
        replace_bytes = replace_str.encode('utf-8')
        replace_len = len(replace_bytes)
        start_idx, end_idx = GlitchClass.get_safe_bounds(data, replace_len)

        for _ in range(count):
            idx = random.randint(start_idx, end_idx - replace_len)
            data[idx : idx + replace_len] = replace_bytes

        return bytes(data)

    @staticmethod
    def process_jpeg_chunk(image_bytes: bytes,
                           replace_len: int,
                           count: int) -> bytes:
        """
        Дублирует случайный блок из байтового массива изображения
        в случайные позиции несколько раз
        Args:
            image_bytes: Байтовый массив изображения
            replace_len: Длина случайного блока
            count: Количество вставок
        Returns:
            bytes: Новый байтовый массив изображения
        """
        data = bytearray(image_bytes)      
        start_idx, end_idx = GlitchClass.get_safe_bounds(data, replace_len)

        src_idx = random.randint(start_idx, end_idx - replace_len)
        replace_bytes = data[src_idx : src_idx + replace_len]

        for _ in range(count):
            idx = random.randint(start_idx, end_idx - replace_len)
            data[idx : idx + replace_len] = replace_bytes

        return bytes(data)
