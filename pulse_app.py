from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color, Line
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.properties import NumericProperty
import math

PULSE_REST_AVG = 72
PULSE_NORMAL_MIN = 60
PULSE_NORMAL_MAX = 100
SCAN_TIME = 6.5


class FingerprintButton(Widget):
    progress = NumericProperty(0.0)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.size_hint = (None, None)
        self.size = (dp(180), dp(180))
        self._scan = 0
        self.bind(pos=self._draw, size=self._draw, progress=self._draw)

    def _ridge(self, R, waves, amp, phase):
        pts = []
        cx, cy = self.center_x, self.center_y
        # лёгкая вытянутость по вертикали + волнистость гребня
        for i in range(73):
            t = i / 72 * 2 * math.pi
            r = R + amp * math.sin(waves * t + phase)
            x = cx + r * math.cos(t)
            y = cy + r * 1.15 * math.sin(t)
            pts.extend([x, y])
        return pts

    def _draw(self, *a):
        self.canvas.clear()
        with self.canvas:
            Color(0.2, 0.6, 1, 1)
            Line(ellipse=(self.x, self.y, self.width, self.height,
                         0, 360 * self.progress), width=dp(5))
            Color(0.2, 0.6, 1, 0.25)
            Line(ellipse=(self.x, self.y, self.width, self.height), width=dp(2))
            for i, R in enumerate([26, 40, 54, 68, 82]):
                a = 6 - i * 0.6
                col = 0.9 if not self._scan else 0.4
                Color(0.2, 0.6, 1, col)
                Line(points=self._ridge(R, 3, a, i * 0.7), width=dp(2.5))
            # ядро отпечатка
            Color(0.2, 0.6, 1, 0.9 if not self._scan else 0.4)
            Line(circle=(self.center_x, self.center_y, 10), width=dp(2.5))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._scan = 1
            if self.parent:
                self.parent.on_press()
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._scan:
            self._scan = 0
            if self.parent:
                self.parent.on_release()
        return super().on_touch_up(touch)


class PulseApp(App):
    def build(self):
        self.info = Label(
            text="Приложи палец",
            font_size=22, halign="center",
        )
        self.fp = FingerprintButton()
        self.fp.pos_hint = {"center_x": 0.5}
        layout = BoxLayout(orientation="vertical", padding=30, spacing=30)
        layout.add_widget(self.info)
        layout.add_widget(self.fp)
        return layout

    def on_press(self):
        self.fp.progress = 0.0
        self._t = 0.0
        self._event = Clock.schedule_interval(self._update, 0.05)

    def on_release(self):
        if hasattr(self, "_event"):
            self._event.cancel()
        self.fp.progress = 0.0
        self.info.text = "Приложи палец"

    def _update(self, dt):
        self._t += dt
        self.fp.progress = min(self._t / SCAN_TIME, 1.0)
        self.info.text = f"СКАНИРОВАНИЕ...\n{int(self.fp.progress*100)}%"
        if self._t >= SCAN_TIME:
            self._event.cancel()
            self.fp.progress = 0.0
            self.info.text = (
                f"Пульс покоя: {PULSE_REST_AVG} уд/мин\n"
                f"Норма: {PULSE_NORMAL_MIN}-{PULSE_NORMAL_MAX} уд/мин\n"
                f"Замер: {PULSE_REST_AVG} уд/мин"
            )


if __name__ == "__main__":
    PulseApp().run()
