from kivymd.app import MDApp 
from kivy.lang import Builder
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock, mainthread
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.toast import toast
from kivy.core.window import Window
from threading import Thread
import psutil
import os
import subprocess
import sys

Window.size = (400, 500)

kv = """
MDScreen:
    md_bg_color: 0.0, 0.1, 0.1, 1

    HomeScreen:
        id: home
        size: self.size


<HomeScreen>:
    MDLabel:
        id: move_text
        text: "Insert your USB drive to start the Deleted Files Recovery Process"
        theme_text_color: "Custom"
        text_color: 1, 1, 1, 1
        font_style: "H6"
        size_hint: None, None
        size: self.texture_size
        y: root.height * 0.70
        text_size: None, None

    MDTextField:
        id: drive_input
        hint_text: "Detected Drive"
        readonly: True
        size_hint_x: 0.8
        pos_hint: {"center_x": 0.5, "center_y": 0.55}

    MDRaisedButton:
        id: recover_btn
        text: "Start"
        size_hint: 0.35, 0.1
        pos_hint: {"center_x": 0.3, "center_y": 0.25}
        on_release: root.start_recovery()

    MDRaisedButton:
        text: "Refresh"
        size_hint: 0.35, 0.1
        pos_hint: {"center_x": 0.7, "center_y": 0.25}
        on_release: root.detect_usb()

    MDProgressBar:
        id: progress
        value: 0
        size_hint_x: 0.8
        pos_hint: {"center_x": 0.5, "y": 0.85}
        y: root.height * 0.70

    MDFlatButton:
        id: about_dev
        text: "About Developer"
        on_release: root.about_dev()
"""

class HomeScreen(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(self.start_animation, 1)
        Clock.schedule_interval(self.auto_check_usb, 3)
        self.dialog = None

    def start_animation(self, dt):
        self.label = self.ids.move_text
        self.label.x = self.width
        Clock.schedule_interval(self.move_text, 1 / 60)

    def move_text(self, dt):
        speed = 100
        self.label.x -= speed * dt
        if self.label.right < 0:
            self.label.x = self.width

    def detect_usb(self):
        drives = []
        for part in psutil.disk_partitions(all=False):
            if "removable" in part.opts or "/media" in part.mountpoint or "usb" in part.device.lower():
                drives.append(part.device if os.name != 'nt' else part.mountpoint)
        self.ids.drive_input.text = drives[0] if drives else "No USB drive detected"

    def auto_check_usb(self, dt):
        self.detect_usb()

    @mainthread
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            size_hint=(0.9, None),
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

    def get_resource_path(self, relative_path):
        """
        Returns correct path to a bundled file, both when running from source
        and when compiled with PyInstaller.
        """
        try:
            # When compiled with PyInstaller
            base_path = sys._MEIPASS
        except Exception:
            # When running from source
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def start_recovery(self):
        detected = self.ids.drive_input.text.strip()
        if not detected or detected == "No USB drive detected":
            self.show_dialog("No drive", "No USB drive detected. Connect a drive and press Refresh.")
            return

        self.ids.recover_btn.disabled = True
        Thread(target=self.recover_drive, args=(detected,), daemon=True).start()

    def recover_drive(self, device):
        self.show_toast_safe("Starting Recovery Process")

        try:
            # ✅ Correct path handling for compiled and uncompiled mode
            photorec_path = self.get_resource_path(os.path.join("tools", "photorec_win.exe"))

            if not os.path.exists(photorec_path):
                raise FileNotFoundError("PhotoRec executable not found in 'tools' folder.")

            # ✅ Use absolute path and suppress shell window
            subprocess.Popen(
                [photorec_path],
                shell=True,
                cwd=os.path.dirname(photorec_path)
            )

            self.show_dialog(
                "Here we go!",
                "Recovery Process has Started.\nPlease Accept Admin Permission and follow the on-screen steps to select your drive and start recovery manually."
            )

        except Exception as e:
            self.show_dialog("Error", f"Could not start PhotoRec:\n{str(e)}")

        finally:
            self.ids.recover_btn.disabled = False

    @mainthread
    def show_toast_safe(self, message):
        toast(message)

    def about_dev(self):
        self.show_dialog(
            "About Developer", 
            "This application was developed by Joseph Aiah Gbonia, a passionate software developer\n"
            "dedicated to creating smart, reliable, and user-friendly digital solutions. With a strong\n"
            "focus on innovation and efficiency, Joseph strives to build applications that make everyday "
            "tasks simpler and more impactful.\n\n"
            "Email: josephgbonia123@gmail.com\n\n"
            "Phone: +232-17-47-63"
        )

class MyApp(MDApp):
    def build(self):
        self.title = "Deleted Files Recovery Tool"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Dark"
        return Builder.load_string(kv)

MyApp().run()
