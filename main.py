import sys
import cv2
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel, 
                             QVBoxLayout, QHBoxLayout, QWidget, QFileDialog, 
                             QMessageBox, QLineEdit, QGroupBox)
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt

class ImageApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Практика: Обработка изображений")
        self.setGeometry(100, 100, 900, 700)

        # Переменные для хранения матриц изображений (в формате RGB)
        self.original_image = None 
        self.current_image = None 

        # Инициализация интерфейса
        self.init_ui()

    def init_ui(self):
        # Главный виджет и вертикальный слой
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()

        # --- БЛОК 1: Загрузка и веб-камера ---
        io_group = QGroupBox("Загрузка изображения")
        io_layout = QHBoxLayout()
        self.btn_load = QPushButton("📁 Выбрать и загрузить файл")
        self.btn_webcam = QPushButton("📷 Снимок с веб-камеры")
        io_layout.addWidget(self.btn_load)
        io_layout.addWidget(self.btn_webcam)
        io_group.setLayout(io_layout)
        main_layout.addWidget(io_group)

        # --- БЛОК 2: Отображение картинки ---
        self.image_label = QLabel("Изображение не загружено")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("border: 2px dashed #aaa; background-color: #f9f9f9; font-size: 14px;")
        self.image_label.setMinimumHeight(350)
        main_layout.addWidget(self.image_label)

        # --- БЛОК 3: Выбор цветовых каналов ---
        channel_group = QGroupBox("Цветовые каналы (RGB)")
        channel_layout = QHBoxLayout()
        self.btn_red = QPushButton("🔴 Красный")
        self.btn_green = QPushButton("🟢 Зеленый")
        self.btn_blue = QPushButton("🔵 Синий")
        self.btn_reset = QPushButton("🔄 Сбросить фильтры")
        channel_layout.addWidget(self.btn_red)
        channel_layout.addWidget(self.btn_green)
        channel_layout.addWidget(self.btn_blue)
        channel_layout.addWidget(self.btn_reset)
        channel_group.setLayout(channel_layout)
        main_layout.addWidget(channel_group)

        # --- БЛОК 4: Дополнительные задания ---
        extra_group = QGroupBox("Дополнительный функционал")
        extra_layout = QVBoxLayout()

        # Строка для ЧБ и вращения
        row1_layout = QHBoxLayout()
        self.btn_gray = QPushButton("⚪ Оттенки серого")
        self.input_angle = QLineEdit()
        self.input_angle.setPlaceholderText("Угол (напр. 45)")
        self.btn_rotate = QPushButton("↪️ Повернуть")
        row1_layout.addWidget(self.btn_gray)
        row1_layout.addWidget(self.input_angle)
        row1_layout.addWidget(self.btn_rotate)
        extra_layout.addLayout(row1_layout)

        # Строка для рисования прямоугольника
        row2_layout = QHBoxLayout()
        self.input_rect = QLineEdit()
        self.input_rect.setPlaceholderText("Координаты через пробел: X Y Width Height (напр. 50 50 150 100)")
        self.btn_draw_rect = QPushButton("🟦 Нарисовать прямоугольник")
        row2_layout.addWidget(self.input_rect)
        row2_layout.addWidget(self.btn_draw_rect)
        extra_layout.addLayout(row2_layout)

        extra_group.setLayout(extra_layout)
        main_layout.addWidget(extra_group)

        # --- БЛОК 5: Статус-бар (Отклик приложения) ---
        self.status_label = QLabel("Статус: Ожидание действий пользователя")
        self.status_label.setStyleSheet("color: #2c3e50; font-weight: bold; font-size: 12px; padding: 5px;")
        main_layout.addWidget(self.status_label)

        central_widget.setLayout(main_layout)

        # --- ПРИВЯЗКА КНОПОК К ФУНКЦИЯМ ---
        self.btn_load.clicked.connect(self.load_image)
        self.btn_webcam.clicked.connect(self.take_webcam_snapshot)
        self.btn_reset.clicked.connect(self.reset_image)
        
        self.btn_red.clicked.connect(lambda: self.show_channel('R'))
        self.btn_green.clicked.connect(lambda: self.show_channel('G'))
        self.btn_blue.clicked.connect(lambda: self.show_channel('B'))
        
        self.btn_gray.clicked.connect(self.make_grayscale)
        self.btn_rotate.clicked.connect(self.rotate_image)
        self.btn_draw_rect.clicked.connect(self.draw_blue_rectangle)

    # --- ЛОГИКА ПРИЛОЖЕНИЯ ---

    def display_image(self, img_array):
        """Конвертирует матрицу OpenCV в формат QPixmap и выводит на экран."""
        if img_array is None:
            return
        h, w, ch = img_array.shape
        bytes_per_line = ch * w
        q_img = QImage(img_array.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(q_img)
        
        # Масштабируем изображение под размер окна с сохранением пропорций
        scaled_pixmap = pixmap.scaled(self.image_label.width(), self.image_label.height(), 
                                      Qt.AspectRatioMode.KeepAspectRatio)
        self.image_label.setPixmap(scaled_pixmap)

    def load_image(self):
        """Загрузка изображения из файла."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Открыть изображение", "", "Images (*.png *.jpg *.jpeg)")
        
        if file_path:
            img = cv2.imread(file_path)
            if img is None:
                QMessageBox.critical(self, "Ошибка файла", "Формат не поддерживается или файл поврежден.")
                self.status_label.setText("Статус: Ошибка чтения файла.")
                return
            
            # Конвертируем BGR (OpenCV) -> RGB (PyQt)
            self.original_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            self.current_image = self.original_image.copy()
            
            self.display_image(self.current_image)
            self.status_label.setText("Статус: Изображение успешно загружено.")

    def take_webcam_snapshot(self):
        """Захват кадра с веб-камеры."""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Не удалось подключиться к веб-камере.")
            msg.setInformativeText("Возможные решения:\n"
                                   "1. Проверьте разрешения конфиденциальности ОС для камеры.\n"
                                   "2. Убедитесь, что камера не занята (Zoom, Discord, Skype).\n"
                                   "3. Попробуйте сменить индекс устройства в коде с 0 на 1.")
            msg.setWindowTitle("Ошибка веб-камеры")
            msg.exec()
            self.status_label.setText("Статус: Веб-камера недоступна.")
            return

        ret, frame = cap.read()
        cap.release()

        if ret:
            self.original_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.current_image = self.original_image.copy()
            self.display_image(self.current_image)
            self.status_label.setText("Статус: Снимок с веб-камеры успешно создан.")
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось считать кадр с устройства.")
            self.status_label.setText("Статус: Ошибка захвата кадра.")

    def reset_image(self):
        """Сброс всех изменений к оригиналу."""
        if self.original_image is not None:
            self.current_image = self.original_image.copy()
            self.display_image(self.current_image)
            self.status_label.setText("Статус: Все фильтры сброшены.")
        else:
            self.status_label.setText("Статус: Нет изображения для сброса.")

    def show_channel(self, channel_type):
        """Отображение только одного выбранного цветового канала."""
        if self.original_image is None:
            self.status_label.setText("Статус: Сначала загрузите изображение!")
            return

        r, g, b = cv2.split(self.original_image)
        zeros = np.zeros_like(r)

        if channel_type == 'R':
            self.current_image = cv2.merge([r, zeros, zeros])
            self.status_label.setText("Статус: Отображен КРАСНЫЙ канал.")
        elif channel_type == 'G':
            self.current_image = cv2.merge([zeros, g, zeros])
            self.status_label.setText("Статус: Отображен ЗЕЛЕНЫЙ канал.")
        elif channel_type == 'B':
            self.current_image = cv2.merge([zeros, zeros, b])
            self.status_label.setText("Статус: Отображен СИНИЙ канал.")

        self.display_image(self.current_image)

    def make_grayscale(self):
        """Перевод текущего изображения в оттенки серого."""
        if self.current_image is None:
            self.status_label.setText("Статус: Нет изображения для обработки!")
            return
        
        gray = cv2.cvtColor(self.current_image, cv2.COLOR_RGB2GRAY)
        self.current_image = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
        self.display_image(self.current_image)
        self.status_label.setText("Статус: Изображение переведено в оттенки серого.")

    def rotate_image(self):
        """Вращение изображения на угол, заданный пользователем."""
        if self.current_image is None:
            self.status_label.setText("Статус: Нет изображения для поворота!")
            return
        
        try:
            angle = float(self.input_angle.text())
        except ValueError:
            QMessageBox.warning(self, "Ошибка ввода", "Введите корректное числовое значение угла.")
            self.status_label.setText("Статус: Ошибка ввода угла.")
            return

        h, w = self.current_image.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        self.current_image = cv2.warpAffine(self.current_image, matrix, (w, h))
        self.display_image(self.current_image)
        self.status_label.setText(f"Статус: Изображение успешно повернуто на {angle}°.")

    def draw_blue_rectangle(self):
        """Рисование синего прямоугольника по координатам."""
        if self.current_image is None:
            self.status_label.setText("Статус: Нет изображения для рисования!")
            return
        
        try:
            coords = list(map(int, self.input_rect.text().split()))
            if len(coords) != 4:
                raise ValueError
            x, y, w, h = coords
        except ValueError:
            QMessageBox.warning(self, "Ошибка ввода", "Введите 4 целых числа через пробел: X Y Ширина Высота")
            self.status_label.setText("Статус: Ошибка ввода координат.")
            return

        img_h, img_w = self.current_image.shape[:2]
        if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
            QMessageBox.warning(self, "Выход за границы", "Геометрия прямоугольника выходит за рамки картинки!")
            self.status_label.setText("Статус: Прямоугольник вышел за границы.")
            return

        # Синий цвет в формате RGB: (0, 0, 255). 3 - толщина рамки
        cv2.rectangle(self.current_image, (x, y), (x + w, y + h), (0, 0, 255), 3)
        self.display_image(self.current_image)
        self.status_label.setText("Статус: Синий прямоугольник успешно нарисован.")

# Точка входа в программу
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageApp()
    window.show()
    sys.exit(app.exec())