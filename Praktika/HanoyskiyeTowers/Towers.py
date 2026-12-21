import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSpinBox, QLabel, QListWidget, QSlider, QFrame
)
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont


class HanoiCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 350)
        self.num_disks = 4
        self.pegs = [[], [], []]
        
        self.is_animating = False
        self.anim_disk = None
        self.anim_pos = QPointF(0, 0)
        self.waypoints = []
        self.current_wp_idx = 0
        self.target_peg = 0
        self.speed = 15
        self.on_animation_finished = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_animation)

        self.colors = [
            QColor("#e74c3c"), QColor("#e67e22"), QColor("#f1c40f"),
            QColor("#2ecc71"), QColor("#1abc9c"), QColor("#3498db"),
            QColor("#9b59b6"), QColor("#34495e"), QColor("#fd79a8"),
            QColor("#00cec9")
        ]
        self.reset(self.num_disks)

    def reset(self, num_disks):
        """Сброс состояния башен."""
        self.timer.stop()
        self.is_animating = False
        self.anim_disk = None
        self.num_disks = num_disks
        self.pegs = [list(range(num_disks, 0, -1)), [], []]
        self.update()

    def _get_peg_x(self, peg_idx):
        return (self.width() / 4) * (peg_idx + 1)

    def _get_disk_y(self, stack_index):
      base_y = self.height() - 40
      step_y = min(22, (base_y - 110) / max(1, self.num_disks))
      return base_y - (stack_index + 1) * step_y


    def start_move_animation(self, src_peg, dst_peg, callback):
        if not self.pegs[src_peg]:
            return
        self.on_animation_finished = callback
        self.anim_disk = self.pegs[src_peg].pop()
        self.target_peg = dst_peg
        self.is_animating = True

        start_x = self._get_peg_x(src_peg)
        start_y = self._get_disk_y(len(self.pegs[src_peg]))
        
        end_x = self._get_peg_x(dst_peg)
        end_y = self._get_disk_y(len(self.pegs[dst_peg]))
        
        top_y = 60

        self.anim_pos = QPointF(start_x, start_y)
        self.waypoints = [
            QPointF(start_x, top_y),
            QPointF(end_x, top_y),
            QPointF(end_x, end_y)
        ]
        self.current_wp_idx = 0
        self.timer.start(16)

    def _update_animation(self):
        if not self.is_animating or self.current_wp_idx >= len(self.waypoints):
            return

        target = self.waypoints[self.current_wp_idx]
        dx = target.x() - self.anim_pos.x()
        dy = target.y() - self.anim_pos.y()
        dist = (dx**2 + dy**2)**0.5

        if dist <= self.speed:
            self.anim_pos = target
            self.current_wp_idx += 1
            if self.current_wp_idx >= len(self.waypoints):
                self.timer.stop()
                self.is_animating = False
                self.pegs[self.target_peg].append(self.anim_disk)
                self.anim_disk = None
                self.update()
                if self.on_animation_finished:
                    self.on_animation_finished()
                return
        else:
            self.anim_pos.setX(self.anim_pos.x() + (dx / dist) * self.speed)
            self.anim_pos.setY(self.anim_pos.y() + (dy / dist) * self.speed)

        self.update()

    def _draw_disk(self, painter, disk_size, center_x, top_y):
        max_width = (self.width() / 4) * 0.85
        min_width = 36
        if self.num_disks > 1:
            width = min_width + (max_width - min_width) * ((disk_size - 1) / (self.num_disks - 1))
        else:
            width = max_width * 0.6

        base_y = self.height() - 40
        step_y = min(22, (base_y - 110) / max(1, self.num_disks))
        height = max(10, step_y - 2)
        rect = QRectF(center_x - width / 2, top_y, width, height)

        color = self.colors[(disk_size - 1) % len(self.colors)]
        painter.setBrush(QBrush(color))
        painter.setPen(QPen(color.darker(130), 1.5))
        painter.drawRoundedRect(rect, 4, 4)

        font_size = 9 if self.num_disks <= 11 else 7
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Arial", font_size, QFont.Weight.Bold))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(disk_size))

    def paintEvent(self, event):
        """Главный метод отрисовки сцены."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.fillRect(self.rect(), QColor("#f8f9fa"))

        base_y = self.height() - 40
        peg_top_y = 95
        peg_width = 10

        painter.setBrush(QBrush(QColor("#7f8c8d")))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(30, int(base_y), self.width() - 60, 16, 5, 5)

        peg_names = ["Стержень 1", "Стержень 2", "Стержень 3"]
        for i in range(3):
            px = self._get_peg_x(i)
            painter.setBrush(QBrush(QColor("#95a5a6")))
            painter.drawRoundedRect(
                int(px - peg_width / 2), int(peg_top_y),
                peg_width, int(base_y - peg_top_y), 4, 4
            )
            
            painter.setPen(QColor("#2c3e50"))
            painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            painter.drawText(
                QRectF(px - 50, base_y + 18, 100, 20),
                Qt.AlignmentFlag.AlignCenter, peg_names[i]
            )
            painter.setPen(Qt.PenStyle.NoPen)

        for peg_idx, stack in enumerate(self.pegs):
            px = self._get_peg_x(peg_idx)
            for stack_idx, disk_size in enumerate(stack):
                py = self._get_disk_y(stack_idx)
                self._draw_disk(painter, disk_size, px, py)

        if self.is_animating and self.anim_disk is not None:
            self._draw_disk(painter, self.anim_disk, self.anim_pos.x(), self.anim_pos.y())


class HanoiMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Визуализация алгоритма Ханойских башен (PyQt6)")
        self.resize(920, 520)

        self.moves = []
        self.current_step = 0
        self.is_playing = False

        self._init_ui()
        self._prepare_simulation()

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        controls_frame = QFrame()
        controls_frame.setStyleSheet("background-color: #000000; border-radius: 6px; padding: 5px;")
        controls_layout = QHBoxLayout(controls_frame)

        controls_layout.addWidget(QLabel("<b>Количество дисков (N):</b>"))
        self.spin_disks = QSpinBox()
        self.spin_disks.setRange(1, 16)
        self.spin_disks.setValue(4)
        self.spin_disks.valueChanged.connect(self._prepare_simulation)
        controls_layout.addWidget(self.spin_disks)

        controls_layout.addSpacing(15)

        self.btn_start = QPushButton("▶ Старт")
        self.btn_start.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; padding: 6px 14px;")
        self.btn_start.clicked.connect(self._toggle_play)
        controls_layout.addWidget(self.btn_start)

        self.btn_step = QPushButton("⏭ Шаг")
        self.btn_step.setStyleSheet("padding: 6px 12px;")
        self.btn_step.clicked.connect(self._step_forward)
        controls_layout.addWidget(self.btn_step)

        self.btn_reset = QPushButton("↺ Сброс")
        self.btn_reset.setStyleSheet("padding: 6px 12px;")
        self.btn_reset.clicked.connect(self._prepare_simulation)
        controls_layout.addWidget(self.btn_reset)

        controls_layout.addSpacing(15)
        controls_layout.addWidget(QLabel("<b>Скорость:</b>"))
        self.slider_speed = QSlider(Qt.Orientation.Horizontal)
        self.slider_speed.setRange(5, 60)
        self.slider_speed.setValue(18)
        self.slider_speed.setFixedWidth(120)
        self.slider_speed.valueChanged.connect(self._change_speed)
        controls_layout.addWidget(self.slider_speed)

        controls_layout.addStretch()
        self.lbl_status = QLabel("Ходов: 0 / 0")
        self.lbl_status.setStyleSheet("font-weight: bold; color: #2c3e50;")
        controls_layout.addWidget(self.lbl_status)

        main_layout.addWidget(controls_frame)

        work_layout = QHBoxLayout()

        self.canvas = HanoiCanvas()
        work_layout.addWidget(self.canvas, stretch=3)

        log_layout = QVBoxLayout()
        log_layout.addWidget(QLabel("<b>Последовательность действий:</b>"))
        self.list_moves = QListWidget()
        self.list_moves.setStyleSheet("""QListWidget { font-family: Consolas, monospace; font-size: 12px; }QListWidget::item:selected { background-color: #3498db; color: white; font-weight: bold; }""")
        log_layout.addWidget(self.list_moves)
        work_layout.addLayout(log_layout, stretch=1)
        main_layout.addLayout(work_layout)
    def _generate_hanoi_moves(self, n, source, target, auxiliary):
        if n == 1:
            self.moves.append((1, source, target))
            return
        self._generate_hanoi_moves(n - 1, source, auxiliary, target)
        self.moves.append((n, source, target))
        self._generate_hanoi_moves(n - 1, auxiliary, target, source)

    def _prepare_simulation(self):
        self.is_playing = False
        self.btn_start.setText("▶ Старт")
        self.btn_start.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; padding: 6px 14px;")
        self.btn_step.setEnabled(True)

        n = self.spin_disks.value()
        self.canvas.reset(n)
        self.canvas.speed = self.slider_speed.value()

        self.moves.clear()
        self.list_moves.clear()
        self.current_step = 0

        self._generate_hanoi_moves(n, 0, 2, 1)

        peg_labels = ["1", "2", "3"]
        self.list_moves.setUpdatesEnabled(False)
        for idx, (disk, src, dst) in enumerate(self.moves, start=1):
            text = f"{idx}. Диск {disk}: {peg_labels[src]} ➔ {peg_labels[dst]}"
            self.list_moves.addItem(text)
        self.list_moves.setUpdatesEnabled(True)


        self._update_status_label()

    def _change_speed(self, value):
        self.canvas.speed = value

    def _toggle_play(self):
        if self.current_step >= len(self.moves):
            self._prepare_simulation()

        self.is_playing = not self.is_playing
        if self.is_playing:
            self.btn_start.setText("⏸ Пауза")
            self.btn_start.setStyleSheet("background-color: #e67e22; color: white; font-weight: bold; padding: 6px 14px;")
            self.btn_step.setEnabled(False)
            if not self.canvas.is_animating:
                self._execute_next_move()
        else:
            self.btn_start.setText("▶ Продолжить")
            self.btn_start.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; padding: 6px 14px;")
            if not self.canvas.is_animating:
                self.btn_step.setEnabled(True)

    def _step_forward(self):
        if not self.canvas.is_animating and self.current_step < len(self.moves):
            self.btn_step.setEnabled(False)
            self._execute_next_move()

    def _execute_next_move(self):
        if self.current_step >= len(self.moves):
            self.is_playing = False
            self.btn_start.setText("▶ Старт")
            self.btn_start.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; padding: 6px 14px;")
            self.btn_step.setEnabled(False)
            return

        self.list_moves.setCurrentRow(self.current_step)
        item = self.list_moves.item(self.current_step)
        self.list_moves.scrollToItem(item)

        disk, src, dst = self.moves[self.current_step]
        self.canvas.start_move_animation(src, dst, self._on_move_completed)

    def _on_move_completed(self):
        self.current_step += 1
        self._update_status_label()

        if self.current_step >= len(self.moves):
            self.is_playing = False
            self.btn_start.setText("▶ Заново")
            self.btn_start.setStyleSheet("background-color: #2980b9; color: white; font-weight: bold; padding: 6px 14px;")
            self.btn_step.setEnabled(False)
            return

        if self.is_playing:
            self._execute_next_move()
        else:
            self.btn_step.setEnabled(True)

    def _update_status_label(self):
        self.lbl_status.setText(f"Ходов: {self.current_step} / {len(self.moves)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HanoiMainWindow()
    window.show()
    sys.exit(app.exec())
