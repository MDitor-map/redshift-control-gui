#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redshift Controller - Interface graphique avancée pour Redshift
Licence: GPL-3.0
"""

import sys
import os
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QSlider, QPushButton,
                             QGroupBox, QSystemTrayIcon, QMenu, QAction,
                             QCheckBox, QSpinBox, QFormLayout, QScrollArea)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QColor, QPalette


class RedshiftProcess:
    """Gestionnaire du processus Redshift"""

    def __init__(self):
        self.config_file = Path(os.environ.get(
            'XDG_CONFIG_HOME', os.path.expanduser('~/.config')
        )) / 'redshift' / 'redshift.conf'

    def is_redshift_running(self):
        try:
            result = subprocess.run(
                ['pgrep', '-f', 'redshift'],
                capture_output=True, text=True
            )
            return bool(result.stdout.strip())
        except Exception:
            return False

    def is_redshift_gtk_running(self):
        try:
            result = subprocess.run(
                ['pgrep', '-f', 'redshift-gtk'],
                capture_output=True, text=True
            )
            return bool(result.stdout.strip())
        except Exception:
            return False

    def stop_redshift_gtk(self):
        try:
            subprocess.run(['pkill', 'redshift-gtk'])
            return True
        except Exception:
            return False

    def start(self, auto_mode=True):
        if self.is_redshift_running():
            return False
        try:
            cmd = ['redshift', '-v'] if auto_mode else ['redshift', '-x']
            subprocess.Popen(cmd)
            return True
        except Exception as e:
            print(f"Erreur démarrage: {e}")
            return False

    def stop(self):
        try:
            subprocess.run(['pkill', 'redshift'])
            return True
        except Exception:
            return False

    def set_temperature(self, temp, brightness=1.0):
        try:
            cmd = ['redshift', '-P', '-O', str(temp)]
            if brightness != 1.0:
                cmd.extend(['-b', str(brightness)])
            subprocess.run(cmd, check=True)
            return True
        except Exception as e:
            print(f"Erreur température: {e}")
            return False


class TemperatureSlider(QSlider):
    """Slider vertical pour la température"""

    def __init__(self, orientation, min_temp=1000, max_temp=10000):
        super().__init__(orientation)
        self.setRange(min_temp, max_temp)
        self.setValue(6500)
        self.setTickPosition(QSlider.TicksRight)
        self.setTickInterval(500)


class RedshiftController(QMainWindow):
    """Fenêtre principale du contrôleur Redshift"""

    def __init__(self):
        super().__init__()
        self.redshift = RedshiftProcess()
        self.auto_mode = True
        self.current_temp = 6500
        self.current_brightness = 1.0

        self._init_ui()
        self._load_config()
        self._start_monitoring()

    def _init_ui(self):
        self.setWindowTitle("Redshift Controller")
        self.setFixedSize(550, 900)

        # Palette sombre
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.Window, QColor("#1e1e2e"))
        dark_palette.setColor(QPalette.WindowText, QColor("#cdd6f4"))
        dark_palette.setColor(QPalette.Base, QColor("#2a2a3e"))
        dark_palette.setColor(QPalette.AlternateBase, QColor("#1e1e2e"))
        dark_palette.setColor(QPalette.ToolTipBase, QColor("#cdd6f4"))
        dark_palette.setColor(QPalette.ToolTipText, QColor("#cdd6f4"))
        dark_palette.setColor(QPalette.Text, QColor("#cdd6f4"))
        dark_palette.setColor(QPalette.Button, QColor("#2a2a3e"))
        dark_palette.setColor(QPalette.ButtonText, QColor("#cdd6f4"))
        dark_palette.setColor(QPalette.BrightText, QColor("#89b4fa"))
        dark_palette.setColor(QPalette.Link, QColor("#89b4fa"))
        dark_palette.setColor(QPalette.Highlight, QColor("#89b4fa"))
        dark_palette.setColor(QPalette.HighlightedText, QColor("#1e1e2e"))
        self.setPalette(dark_palette)

        # Icône personnalisée
        icon_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'redshift-control-gui-icon.png'
        )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        else:
            self.setWindowIcon(QIcon.fromTheme("preferences-desktop-display"))

        # Styles CSS
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            QWidget {
                background-color: #1e1e2e;
                color: #cdd6f4;
            }
            QScrollArea {
                background-color: #1e1e2e;
                border: none;
            }
            QGroupBox {
                background-color: #2a2a3e;
                border: 2px solid #4a4a6a;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: #cdd6f4;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #89b4fa;
            }
            QLabel {
                color: #cdd6f4;
                font-size: 14px;
                background-color: transparent;
            }
            QCheckBox {
                color: #cdd6f4;
                spacing: 10px;
                background-color: transparent;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #4a4a6a;
                border-radius: 4px;
                background-color: #313244;
            }
            QCheckBox::indicator:checked {
                background-color: #89b4fa;
                border-color: #89b4fa;
            }
            QSlider::groove:vertical {
                border: 1px solid #4a4a6a;
                width: 8px;
                background: #313244;
                border-radius: 4px;
            }
            QSlider::handle:vertical {
                background: #89b4fa;
                border: 1px solid #4a4a6a;
                height: 20px;
                margin: 0 -4px;
                border-radius: 4px;
            }
            QSlider::tick:vertical {
                background: #4a4a6a;
                min-height: 2px;
                max-height: 2px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #4a4a6a;
                height: 8px;
                background: #313244;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #89b4fa;
                border: 1px solid #4a4a6a;
                width: 20px;
                margin: -4px 0;
                border-radius: 4px;
            }
        """)

        # Widget central avec scroll area
        central_widget = QWidget()
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(central_widget)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("background-color: #1e1e2e; border: none;")
        self.setCentralWidget(scroll_area)

        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        self._create_main_controls(layout)
        self._create_temperature_slider(layout)
        self._create_brightness_slider(layout)
        self._create_auto_settings(layout)
        layout.addStretch()

        self._create_system_tray(icon_path if os.path.exists(icon_path) else None)

    def _create_main_controls(self, layout):
        group = QGroupBox("Contrôle Principal")
        group_layout = QVBoxLayout()

        # Checkbox Activation
        self.enable_check = QCheckBox("Activer Redshift")
        self.enable_check.setChecked(False)
        self.enable_check.stateChanged.connect(self._on_enable_changed)
        group_layout.addWidget(self.enable_check)

        # Bouton Toggle Auto/Manuel - STYLES RENFORCÉS
        self.toggle_btn = QPushButton("Mode: Automatique")
        self.toggle_btn.setMinimumHeight(50)
        self.toggle_btn.setMinimumWidth(250)
        self.toggle_btn.setMaximumHeight(50)
        self.toggle_btn.setStyleSheet("""
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: 3px solid #74c0fc;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #b4befe;
                border: 3px solid #89b4fa;
            }
            QPushButton:pressed {
                background-color: #74c0fc;
                border: 3px solid #5b9bd5;
            }
        """)
        self.toggle_btn.clicked.connect(self._on_toggle_mode)
        group_layout.addWidget(self.toggle_btn, alignment=Qt.AlignCenter)

        # Température actuelle
        self.temp_label = QLabel("Température: 6500K")
        self.temp_label.setAlignment(Qt.AlignCenter)
        self.temp_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; "
            "color: #f9e2af; background-color: transparent; padding: 15px;"
        )
        group_layout.addWidget(self.temp_label)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_temperature_slider(self, layout):
        group = QGroupBox("Température de Couleur")
        group_layout = QHBoxLayout()

        # Labels à gauche
        left_layout = QVBoxLayout()
        left_layout.setSpacing(80)
        left_layout.addWidget(QLabel("1000K"), alignment=Qt.AlignTop)
        left_layout.addWidget(QLabel("3500K"))
        left_layout.addWidget(QLabel("6500K"))
        left_layout.addWidget(QLabel("10000K"), alignment=Qt.AlignBottom)

        # Slider vertical
        self.temp_slider = TemperatureSlider(Qt.Vertical)
        self.temp_slider.setMinimumHeight(400)
        self.temp_slider.setMaximumHeight(500)
        self.temp_slider.setFixedWidth(50)
        self.temp_slider.setValue(6500)
        self.temp_slider.valueChanged.connect(self._on_temp_changed)

        # Valeur actuelle à droite
        right_layout = QVBoxLayout()
        self.current_temp_label = QLabel("6500K")
        self.current_temp_label.setAlignment(Qt.AlignCenter)
        self.current_temp_label.setStyleSheet(
            "font-size: 28px; font-weight: bold; color: #f5c2e7; "
            "padding: 15px; background-color: #313244; "
            "border-radius: 10px; min-width: 120px;"
        )
        right_layout.addWidget(
            self.current_temp_label, alignment=Qt.AlignCenter
        )
        right_layout.addStretch()

        group_layout.addLayout(left_layout)
        group_layout.addWidget(self.temp_slider, alignment=Qt.AlignCenter)
        group_layout.addLayout(right_layout)
        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_brightness_slider(self, layout):
        group = QGroupBox("Luminosité")
        group_layout = QVBoxLayout()

        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(10, 100)
        self.brightness_slider.setValue(100)
        self.brightness_slider.setTickPosition(QSlider.TicksBelow)
        self.brightness_slider.setTickInterval(10)
        self.brightness_slider.valueChanged.connect(self._on_brightness_changed)

        self.brightness_label = QLabel("100%")
        self.brightness_label.setAlignment(Qt.AlignCenter)

        group_layout.addWidget(self.brightness_slider)
        group_layout.addWidget(self.brightness_label)
        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_auto_settings(self, layout):
        group = QGroupBox("Paramètres Automatiques")
        group_layout = QFormLayout()

        self.day_temp_spin = QSpinBox()
        self.day_temp_spin.setRange(1000, 10000)
        self.day_temp_spin.setValue(6500)
        self.day_temp_spin.setSuffix("K")
        # STYLES RENFORCÉS pour visibilité
        self.day_temp_spin.setStyleSheet("""
            QSpinBox {
                background-color: #313244;
                color: #cdd6f4;
                border: 2px solid #89b4fa;
                border-radius: 5px;
                padding: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QSpinBox:hover {
                border: 2px solid #b4befe;
            }
            QSpinBox:focus {
                border: 2px solid #f5c2e7;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #4a4a6a;
                border: 1px solid #89b4fa;
                width: 20px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #89b4fa;
            }
        """)

        self.night_temp_spin = QSpinBox()
        self.night_temp_spin.setRange(1000, 10000)
        self.night_temp_spin.setValue(3500)
        self.night_temp_spin.setSuffix("K")
        self.night_temp_spin.setStyleSheet(self.day_temp_spin.styleSheet())

        self.lat_spin = QSpinBox()
        self.lat_spin.setRange(-90, 90)
        self.lat_spin.setValue(48)
        self.lat_spin.setStyleSheet(self.day_temp_spin.styleSheet())

        self.lon_spin = QSpinBox()
        self.lon_spin.setRange(-180, 180)
        self.lon_spin.setValue(2)
        self.lon_spin.setStyleSheet(self.day_temp_spin.styleSheet())

        group_layout.addRow("Temp. Jour:", self.day_temp_spin)
        group_layout.addRow("Temp. Nuit:", self.night_temp_spin)
        group_layout.addRow("Latitude:", self.lat_spin)
        group_layout.addRow("Longitude:", self.lon_spin)

        self.save_config_btn = QPushButton("Sauvegarder Configuration")
        self.save_config_btn.setMinimumHeight(45)
        self.save_config_btn.setStyleSheet("""
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: 3px solid #74c0fc;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #b4befe;
                border: 3px solid #89b4fa;
            }
            QPushButton:pressed {
                background-color: #74c0fc;
                border: 3px solid #5b9bd5;
            }
        """)
        self.save_config_btn.clicked.connect(self._save_config)
        group_layout.addRow(self.save_config_btn)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_system_tray(self, icon_path=None):
        self.tray_icon = QSystemTrayIcon(self)

        if icon_path and os.path.exists(icon_path):
            self.tray_icon.setIcon(QIcon(icon_path))
        else:
            self.tray_icon.setIcon(
                QIcon.fromTheme("preferences-desktop-display")
            )

        tray_menu = QMenu()
        show_action = QAction("Afficher l'interface", self)
        show_action.triggered.connect(self.show_window)
        tray_menu.addAction(show_action)

        tray_menu.addAction("Activer/Désactiver", self._on_enable_changed)
        tray_menu.addAction("Quitter", self._on_quit)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def show_window(self):
        """Affiche la fenêtre et l'amène au premier plan"""
        self.show()
        self.raise_()
        self.activateWindow()

    def _on_tray_activated(self, reason):
        """Clic simple ou double sur l'icône ouvre la fenêtre"""
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.show_window()

    def _start_monitoring(self):
        # Arrête redshift-gtk s'il est en cours
        if self.redshift.is_redshift_gtk_running():
            self.redshift.stop_redshift_gtk()

        # Démarre redshift en mode automatique par défaut
        if not self.redshift.is_redshift_running():
            self.redshift.start(auto_mode=True)
            self.enable_check.setChecked(True)

        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._update_status)
        self.monitor_timer.start(2000)

    def _on_enable_changed(self, state=None):
        """Gère l'activation/désactivation de Redshift"""
        if state is not None and isinstance(state, int):
            enabled = (state == Qt.Checked)
        else:
            enabled = self.enable_check.isChecked()

        if enabled:
            if self.auto_mode:
                success = self.redshift.start(auto_mode=True)
                if success:
                    print("Redshift démarré en mode automatique")
            else:
                success = self.redshift.set_temperature(
                    self.current_temp, self.current_brightness
                )
                if success:
                    print(
                        f"Redshift activé en mode manuel - "
                        f"Temp: {self.current_temp}K"
                    )
        else:
            self.redshift.stop()
            print("Redshift arrêté")

    def _on_toggle_mode(self):
        self.auto_mode = not self.auto_mode
        self.toggle_btn.setText(
            "Mode: Automatique" if self.auto_mode else "Mode: Manuel"
        )
        self.temp_slider.setEnabled(not self.auto_mode)
        if self.auto_mode:
            self.redshift.stop()
            self.redshift.start(auto_mode=True)
        else:
            self.redshift.stop()
            self.redshift.set_temperature(
                self.current_temp, self.current_brightness
            )

    def _on_temp_changed(self, value):
        self.current_temp = value
        self.current_temp_label.setText(f"{value}K")
        self.temp_label.setText(f"Température: {value}K")
        if not self.auto_mode and self.enable_check.isChecked():
            self.redshift.set_temperature(value, self.current_brightness)

    def _on_brightness_changed(self, value):
        self.current_brightness = value / 100.0
        self.brightness_label.setText(f"{value}%")
        if not self.auto_mode and self.enable_check.isChecked():
            self.redshift.set_temperature(
                self.current_temp, self.current_brightness
            )

    def _on_quit(self):
        self.redshift.stop()
        QApplication.quit()

    def _load_config(self):
        if self.redshift.config_file.exists():
            try:
                with open(self.redshift.config_file, 'r') as f:
                    for line in f:
                        if line.startswith('temp-day='):
                            self.day_temp_spin.setValue(
                                int(line.split('=')[1])
                            )
                        elif line.startswith('temp-night='):
                            self.night_temp_spin.setValue(
                                int(line.split('=')[1])
                            )
                        elif line.startswith('lat='):
                            self.lat_spin.setValue(
                                int(float(line.split('=')[1]))
                            )
                        elif line.startswith('lon='):
                            self.lon_spin.setValue(
                                int(float(line.split('=')[1]))
                            )
            except Exception as e:
                print(f"Erreur lecture config: {e}")

    def _save_config(self):
        self.redshift.config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.redshift.config_file, 'w') as f:
            f.write(
                f"[redshift]\n"
                f"temp-day={self.day_temp_spin.value()}\n"
                f"temp-night={self.night_temp_spin.value()}\n"
                f"lat={self.lat_spin.value()}\n"
                f"lon={self.lon_spin.value()}\n"
            )
        if self.auto_mode and self.enable_check.isChecked():
            self.redshift.stop()
            QTimer.singleShot(
                500, lambda: self.redshift.start(auto_mode=True)
            )

    def _update_status(self):
        """Met à jour l'état de la checkbox en fonction du processus"""
        is_running = self.redshift.is_redshift_running()
        if self.enable_check.isChecked() != is_running:
            self.enable_check.blockSignals(True)
            self.enable_check.setChecked(is_running)
            self.enable_check.blockSignals(False)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")

    try:
        subprocess.run(
            ['redshift', '-V'], capture_output=True, check=True
        )
    except Exception:
        print("Erreur: Redshift n'est pas installé.")
        print("Installez-le avec: sudo apt install redshift")
        sys.exit(1)

    window = RedshiftController()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
