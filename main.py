import sys
from pathlib import Path

import qtawesome as qta
import vlc
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (QShortcut, QKeySequence)
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QListWidget, QPushButton, QHBoxLayout, QLabel,
                             QSlider, QFileDialog, QStackedWidget,
                             QListWidgetItem)

from menu_bar import MenuBar


class MainWindow(QMainWindow):
    """Create the main window."""
    song_ended = pyqtSignal()
    def __init__(self):
        """Import attributes from parent class."""
        super().__init__()
        self.setWindowTitle("CODA")
        self.player = vlc.MediaPlayer()
        self.default_style = app.style().objectName()
        self.current_playing_item = None

        self.song_ended.connect(lambda: self.change_track(1))

        self.construct_window()

    def construct_window(self):
        """Call methods."""
        self.create_central_widget()
        self.create_main_layout()
        self.create_top_layout()
        self.create_controls_layout()
        self.create_navigation_area()
        self.create_content_area()

        self.menu_bar = MenuBar(self)
        self.setup_vlc_events()
        self.connect_playback_signals()

    def create_central_widget(self):
        """A function to manage central widget."""
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

    def create_main_layout(self):
        """A function to manage main layout"""
        # central_widget > main_layout
        self.main_layout = QVBoxLayout()
        self.central_widget.setLayout(self.main_layout)

    def create_top_layout(self):
        """A function to manage upper layout in main layout"""
        # central_widget > main_layout > top_layout
        self.top_layout = QHBoxLayout()
        self.main_layout.addLayout(self.top_layout)

    def create_controls_layout(self):
        """
        A function to manage playback controls (lower layout in
        main_layout
        """
        # central_widget > main_layout > controls_layout
        self.controls_layout = QHBoxLayout()

        # Create buttons for controls' layout
        self.previous_button = QPushButton()
        self.previous_button.setIcon(qta.icon("fa5s.step-backward"))
        self.play_button = QPushButton()
        self.play_button.setIcon(qta.icon("fa5s.play"))
        self.next_button = QPushButton()
        self.next_button.setIcon(qta.icon("fa5s.step-forward"))

        self.current_time_label = QLabel("00:00")
        self.progress_bar = QSlider(Qt.Orientation.Horizontal)
        self.total_time_label = QLabel("00:00")

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)

        # Add buttons to controls' layout
        buttons_bars = QVBoxLayout()
        buttons_layout = QHBoxLayout()
        bars_layout = QHBoxLayout()

        buttons_layout.addStretch(25)
        buttons_layout.addWidget(self.previous_button, 2)
        buttons_layout.addWidget(self.play_button, 2)
        buttons_layout.addWidget(self.next_button, 2)
        buttons_layout.addStretch(18)
        buttons_layout.addWidget(self.volume_slider, 7)

        bars_layout.addWidget(self.current_time_label)
        bars_layout.addWidget(self.progress_bar)
        bars_layout.addWidget(self.total_time_label)

        buttons_bars.addLayout(bars_layout)
        buttons_bars.addLayout(buttons_layout)

        self.controls_layout.addLayout(buttons_bars)

        # Add controls layout to the main layout
        self.main_layout.addLayout(self.controls_layout)

        # Manage inputs and outputs for playback controls
        self.play_button.clicked.connect(self.toggle_playback)
        self.previous_button.clicked.connect(lambda: self.change_track(-1))
        self.next_button.clicked.connect(lambda: self.change_track(1))

        # Add shortcuts for playback controls
        self.play_pause_shortcut = QShortcut(QKeySequence("Space"), self)
        self.play_pause_shortcut.activated.connect(self.toggle_playback)

    def create_navigation_area(self):
        """A function to manage navigation area."""
        # central_widget > main_layout > top_layout > navigation_area
        self.navigation_area = QListWidget()

        self.navigation_area.addItems([
            "Songs",
            "Moods",
            "Artists",
            "Albums"
        ])

        # Add navigation to top layout
        self.top_layout.addWidget(self.navigation_area, 1)

        # Manage inputs and outputs for navigation area
        self.navigation_area.currentItemChanged.connect(self.change_view)

    def create_content_area(self):
        """A class to manage content area."""
        # central_widget > main_layout > top_layout > content_area
        self.content_area = QStackedWidget()

        # Create widgets for stacked content area
        self.songs_page = QListWidget()
        self.artists_page = QLabel("Artists View")
        self.moods_page = QLabel("Moods View")
        self.albums_page = QLabel("Albums View")

        # Add widgets to content area
        self.content_area.addWidget(self.songs_page)
        self.content_area.addWidget(self.artists_page)
        self.content_area.addWidget(self.moods_page)
        self.content_area.addWidget(self.albums_page)

        # Add content area to top layout
        self.top_layout.addWidget(self.content_area, 4)

        # Manage inputs and outputs for songs_page
        self.songs_page.itemDoubleClicked.connect(self.play_selected_item)

    def toggle_playback(self):
        """Play/Pause a song."""
        state = self.player.get_state()
        if state == vlc.State.Playing:
            self.player.pause()
            self.progress_timer.stop()
            self.play_button.setIcon(qta.icon("fa5s.play"))
        elif state == vlc.State.Paused:
            self.player.play()
            self.progress_timer.start(1000)
            self.play_button.setIcon(qta.icon("fa5s.pause"))
        else:
            pass

    def change_track(self, direction):
        """Change the current track."""
        if self.songs_page:
            row = self.songs_page.currentRow()
            row += direction

            if row >= self.songs_page.count():
                row = 0
            if row < 0:
                row = self.songs_page.count() - 1

            item = self.songs_page.item(row)
            self.songs_page.setCurrentItem(item)
            self.play_selected_item(item)
        else:
            pass

    def play_selected_item(self, item):
        """Play desired song."""
        self.current_song_path = item.data(Qt.ItemDataRole.UserRole)
        if self.current_playing_item:
            font = self.current_playing_item.font()
            font.setBold(False)
            self.current_playing_item.setFont(font)

        font = item.font()
        font.setBold(True)
        item.setFont(font)
        self.current_playing_item = item

        media = vlc.Media(self.current_song_path)
        self.player.set_media(media)
        self.player.play()
        # Start the timer
        self.progress_timer.start(1000)

        self.play_button.setIcon(qta.icon("fa5s.pause"))

    def change_view(self, current, previous):
        """Change content area according to user input."""
        if current.text().lower() == "songs":
            self.content_area.setCurrentWidget(self.songs_page)
        elif current.text().lower() == "moods":
            self.content_area.setCurrentWidget(self.moods_page)
        elif current.text().lower() == "artists":
            self.content_area.setCurrentWidget(self.artists_page)
        elif current.text().lower() == "albums":
            self.content_area.setCurrentWidget(self.albums_page)

    def load_folder(self):
        """A function to load folder in app."""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if not folder:
            return
        self.player.stop()
        self.play_button.setIcon(qta.icon("fa5s.play"))
        self.songs_page.clear()
        for file in Path(folder).iterdir():
            if file.suffix.lower() in [".mp3", ".wav", ".flac"]:
                item = QListWidgetItem(file.stem)
                item.setData(Qt.ItemDataRole.UserRole, file)
                self.songs_page.addItem(item)

        # Play the first time in list when the folder loaded
        if self.songs_page.count() == 0:
            return
        row = 0
        item = self.songs_page.item(row)
        self.songs_page.setCurrentItem(item)
        self.play_selected_item(item)

    def handle_song_end(self, event):
        """A function to manage Loop/Shuffle."""
        self.song_ended.emit()

    def setup_vlc_events(self):
        """A function with all the vlc events."""
        event_manager = self.player.event_manager()
        event_manager.event_attach(vlc.EventType.MediaPlayerEndReached,
                                   self.handle_song_end)

    def connect_playback_signals(self):
        """A function that creates progress timer."""
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self.update_progress_bar)
        self.progress_bar.sliderReleased.connect(self.seek_song)

        # Set default volume
        default_volume = 37
        self.volume_slider.setValue(default_volume)
        self.player.audio_set_volume(default_volume)
        # Connect volume changed signal
        self.volume_slider.valueChanged.connect(self.change_volume)

    def update_progress_bar(self):
        if self.progress_bar.isSliderDown():
            return
        self.current_time = self.player.get_time()
        self.duration = self.player.get_length()
        if self.duration <= 0:
            return

        self.progress_bar.setValue(self.current_time)
        self.progress_bar.setMaximum(self.duration)

        current_seconds = self.current_time // 1000
        current_minutes = current_seconds // 60
        current_seconds = current_seconds % 60

        duration_seconds = self.duration // 1000
        duration_minutes = duration_seconds // 60
        duration_seconds = duration_seconds % 60

        self.current_time_label.setText(f"{current_minutes:02}:"
                                        f"{current_seconds:02}")
        self.total_time_label.setText(f"{duration_minutes:02}:"
                                        f"{duration_seconds:02}")

    def seek_song(self):
        position = self.progress_bar.value()
        self.player.set_time(position)

    def change_volume(self, volume):
        self.player.audio_set_volume(volume)

app = QApplication(sys.argv)
window = MainWindow()
window.showMaximized()
app.exec()
