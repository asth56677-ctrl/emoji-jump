from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.properties import NumericProperty, BooleanProperty
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Rectangle, Line, Triangle
import random
import math


class GameWidget(Widget):
    score = NumericProperty(0)
    game_over = BooleanProperty(False)
    fps = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.high_score = 0
        self.particles = []
        self.bg_offset = 0.0
        self._frame_count = 0
        self._fps_timer = 0.0
        self.reset()
        Clock.schedule_interval(self.update, 1 / 60)
        self.bind(size=self.redraw, pos=self.redraw)

    def reset(self):
        self.score = 0
        self.game_over = False
        self.player_x = 70
        self.player_y = 50
        self.player_vy = 0
        self.player_on_ground = True
        self.player_size = 115
        self.ground_y = 50
        self.obstacles = []
        self.particles = []
        self.spawn_timer = 0
        self.speed = 350
        self.bg_offset = 0.0
        self.redraw()

    def jump(self):
        if self.game_over:
            self.reset()
            return
        # Allow re-jump whenever not rising fast (double-jump feel)
        if self.player_vy < 300:
            self.player_vy = 1300
            self.player_on_ground = False

    def spawn_obstacle(self):
        self.obstacles.append({
            'x': self.width + 20,
            'w': random.randint(60, 105),
            'h': random.randint(90, 180),
        })

    def spawn_particles(self, x, y, count=12, color=(0.6, 0.6, 0.65, 1)):
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(80, 280)
            self.particles.append({
                'x': x, 'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': 0.6,
                'size': random.uniform(4, 10),
                'color': color,
            })

    def update(self, dt):
        self._frame_count += 1
        self._fps_timer += dt
        if self._fps_timer >= 0.5:
            self.fps = int(self._frame_count / self._fps_timer)
            self._frame_count = 0
            self._fps_timer = 0.0

        if self.game_over:
            self.particles = [
                {**p, 'life': p['life'] - dt,
                 'x': p['x'] + p['vx'] * dt,
                 'y': p['y'] + p['vy'] * dt,
                 'vy': p['vy'] - 600 * dt}
                for p in self.particles if p['life'] > dt
            ]
            self.redraw()
            return

        self.score += dt * 10
        self.speed = 350 + self.score * 4
        self.bg_offset = (self.bg_offset + self.speed * 0.15 * dt) % self.width

        self.player_vy -= 1800 * dt
        self.player_y += self.player_vy * dt
        if self.player_y <= self.ground_y:
            self.player_y = self.ground_y
            self.player_vy = 0
            self.player_on_ground = True

        for obs in self.obstacles:
            obs['x'] -= self.speed * dt
        self.obstacles = [o for o in self.obstacles if o['x'] + o['w'] > -20]

        self.spawn_timer += dt
        interval = max(0.7, 1.9 - self.score * 0.014)
        if self.spawn_timer > interval:
            self.spawn_timer = 0
            self.spawn_obstacle()

        self.particles = [
            {**p, 'life': p['life'] - dt,
             'x': p['x'] + p['vx'] * dt,
             'y': p['y'] + p['vy'] * dt,
             'vy': p['vy'] - 600 * dt}
            for p in self.particles if p['life'] > dt
        ]

        px, py, ps = self.player_x, self.player_y, self.player_size
        for obs in self.obstacles:
            ox, oy, ow, oh = obs['x'], self.ground_y, obs['w'], obs['h']
            if px < ox + ow and px + ps > ox and py < oy + oh and py + ps > oy:
                self.game_over = True
                if self.score > self.high_score:
                    self.high_score = self.score
                self.spawn_particles(px + ps / 2, py + ps / 2, 25,
                                     (0.7, 0.5, 0.4, 1))
                break

        self.redraw()

    def draw_laughing_face(self, cx, cy, size):
        # Face
        Color(1, 0.85, 0.15, 1)
        Ellipse(pos=(cx - size / 2, cy - size / 2), size=(size, size))
        Color(0.75, 0.6, 0.05, 1)
        Line(ellipse=(cx - size / 2, cy - size / 2, size, size), width=3)

        # Laughing eyes (inverted V arcs)
        Color(0.15, 0.08, 0.05, 1)
        Line(points=[
            cx - size * 0.32, cy + size * 0.08,
            cx - size * 0.22, cy + size * 0.24,
            cx - size * 0.12, cy + size * 0.08,
        ], width=5)
        Line(points=[
            cx + size * 0.12, cy + size * 0.08,
            cx + size * 0.22, cy + size * 0.24,
            cx + size * 0.32, cy + size * 0.08,
        ], width=5)

        # Big open mouth
        Color(0.25, 0.05, 0.05, 1)
        Ellipse(pos=(cx - size * 0.34, cy - size * 0.44),
                size=(size * 0.68, size * 0.44))
        # Tongue
        Color(1, 0.35, 0.4, 1)
        Ellipse(pos=(cx - size * 0.24, cy - size * 0.40),
                size=(size * 0.48, size * 0.24))
        # Teeth
        Color(1, 1, 1, 1)
        Rectangle(pos=(cx - size * 0.30, cy - size * 0.12),
                  size=(size * 0.60, size * 0.11))

    def redraw(self, *args):
        self.canvas.clear()
        w, h = self.width, self.height
        with self.canvas:
            # === Sunny sky ===
            Color(0.48, 0.78, 0.98, 1)
            Rectangle(pos=(0, 0), size=(w, h))
            Color(0.82, 0.94, 1, 1)
            Rectangle(pos=(0, h * 0.6), size=(w, h * 0.4))
            Color(1, 0.98, 0.85, 0.6)
            Rectangle(pos=(0, h * 0.72), size=(w, h * 0.28))

            # === Sun with rays ===
            sun_size = 110
            sun_x = w - 170
            sun_y = h - 170
            cx = sun_x + sun_size / 2
            cy = sun_y + sun_size / 2
            Color(1, 0.9, 0.4, 0.35)
            Ellipse(pos=(sun_x - 40, sun_y - 40),
                    size=(sun_size + 80, sun_size + 80))
            Color(1, 0.85, 0.3, 0.55)
            Ellipse(pos=(sun_x - 15, sun_y - 15),
                    size=(sun_size + 30, sun_size + 30))
            Color(1, 0.95, 0.55, 1)
            Ellipse(pos=(sun_x, sun_y), size=(sun_size, sun_size))
            Color(1, 0.9, 0.3, 0.8)
            for i in range(12):
                angle = i * (math.pi * 2 / 12) + math.pi / 12
                x1 = cx + math.cos(angle) * (sun_size * 0.75)
                y1 = cy + math.sin(angle) * (sun_size * 0.75)
                x2 = cx + math.cos(angle) * (sun_size * 1.15)
                y2 = cy + math.sin(angle) * (sun_size * 1.15)
                Line(points=[x1, y1, x2, y2], width=5)

            # === Clouds ===
            Color(1, 1, 1, 0.95)
            cloud_positions = [
                (100, h - 130, 110, 42),
                (380, h - 200, 130, 48),
                (650, h - 110, 90, 34),
                (900, h - 180, 115, 44),
                (1150, h - 140, 100, 38),
            ]
            for ccx, ccy, cw, ch in cloud_positions:
                cpx = (ccx - self.bg_offset) % (w + 220) - 110
                Ellipse(pos=(cpx, ccy), size=(cw, ch))
                Ellipse(pos=(cpx + cw * 0.3, ccy + ch * 0.5),
                        size=(cw * 0.72, ch * 1.25))
                Ellipse(pos=(cpx + cw * 0.55, ccy + ch * 0.4),
                        size=(cw * 0.55, ch * 1.05))

            # === Distant hills ===
            Color(0.6, 0.78, 0.55, 1)
            for i in range(-1, int(w / 220) + 2):
                mx = i * 220 - (self.bg_offset * 0.3) % 220
                Triangle(points=[mx, 100, mx + 110, 240, mx + 220, 100])
            Color(0.5, 0.7, 0.45, 1)
            for i in range(-1, int(w / 180) + 2):
                mx = i * 180 - (self.bg_offset * 0.5) % 180 + 90
                Triangle(points=[mx, 100, mx + 90, 190, mx + 180, 100])

            # === Ground ===
            Color(0.32, 0.7, 0.28, 1)
            Rectangle(pos=(0, 0), size=(w, self.ground_y))
            Color(0.22, 0.5, 0.18, 1)
            Rectangle(pos=(0, self.ground_y - 4), size=(w, 4))
            Color(0.28, 0.6, 0.22, 1)
            for i in range(int(w / 40) + 2):
                gx = (i * 40 - self.bg_offset) % (w + 40) - 20
                Rectangle(pos=(gx, 6), size=(22, 4))
                Rectangle(pos=(gx + 10, 18), size=(14, 3))

            # === Ground obstacles (bigger) ===
            for obs in self.obstacles:
                ox, ow, oh = obs['x'], obs['w'], obs['h']
                Color(0.45, 0.3, 0.2, 1)
                Rectangle(pos=(ox, self.ground_y), size=(ow, oh))
                Color(0.25, 0.15, 0.1, 1)
                Line(rectangle=(ox, self.ground_y, ow, oh), width=3)
                Color(0.58, 0.4, 0.26, 1)
                Rectangle(pos=(ox + 6, self.ground_y + oh * 0.65),
                          size=(ow - 12, 6))
                Rectangle(pos=(ox + 6, self.ground_y + oh * 0.38),
                          size=(ow - 12, 5))
                Color(0.35, 0.22, 0.15, 1)
                Rectangle(pos=(ox + 10, self.ground_y + oh * 0.82),
                          size=(ow - 20, 5))

            # === Particles ===
            for p in self.particles:
                a = max(0, min(1, p['life'] / 0.6))
                c = p['color']
                Color(c[0], c[1], c[2], a)
                Ellipse(pos=(p['x'], p['y']),
                        size=(p['size'], p['size']))

            # === Kaka Sangi character (bigger, proportional) ===
            s = self.player_size
            px, py = self.player_x, self.player_y
            # Shadow
            Color(0, 0, 0, 0.28)
            Ellipse(pos=(px + 8, self.ground_y - 12), size=(s - 16, 16))
            # Body
            Color(0.62, 0.62, 0.68, 1)
            Ellipse(pos=(px, py), size=(s, s))
            Color(0.35, 0.35, 0.4, 1)
            Line(ellipse=(px, py, s, s), width=3.5)
            # Stone texture
            Color(0.52, 0.52, 0.58, 1)
            Ellipse(pos=(px + s * 0.13, py + s * 0.15),
                    size=(s * 0.21, s * 0.17))
            Ellipse(pos=(px + s * 0.64, py + s * 0.24),
                    size=(s * 0.17, s * 0.13))
            Ellipse(pos=(px + s * 0.31, py + s * 0.75),
                    size=(s * 0.20, s * 0.16))
            # Eyebrows (mischievous)
            Color(0.12, 0.12, 0.12, 1)
            Line(points=[px + s * 0.16, py + s * 0.82,
                         px + s * 0.42, py + s * 0.76], width=4)
            Line(points=[px + s * 0.58, py + s * 0.76,
                         px + s * 0.84, py + s * 0.82], width=4)
            # Eyes white
            Color(1, 1, 1, 1)
            Ellipse(pos=(px + s * 0.19, py + s * 0.53),
                    size=(s * 0.26, s * 0.26))
            Ellipse(pos=(px + s * 0.55, py + s * 0.53),
                    size=(s * 0.26, s * 0.26))
            # Pupils
            Color(0, 0, 0, 1)
            Ellipse(pos=(px + s * 0.28, py + s * 0.60),
                    size=(s * 0.11, s * 0.11))
            Ellipse(pos=(px + s * 0.64, py + s * 0.60),
                    size=(s * 0.11, s * 0.11))
            # Eye shine
            Color(1, 1, 1, 1)
            Ellipse(pos=(px + s * 0.30, py + s * 0.62),
                    size=(s * 0.045, s * 0.045))
            Ellipse(pos=(px + s * 0.66, py + s * 0.62),
                    size=(s * 0.045, s * 0.045))
            # Smirk
            Line(points=[
                px + s * 0.22, py + s * 0.31,
                px + s * 0.36, py + s * 0.21,
                px + s * 0.50, py + s * 0.24,
                px + s * 0.64, py + s * 0.21,
                px + s * 0.78, py + s * 0.31,
            ], width=4)
            # Ears
            Color(0.55, 0.55, 0.6, 1)
            Ellipse(pos=(px - s * 0.08, py + s * 0.33),
                    size=(s * 0.18, s * 0.25))
            Ellipse(pos=(px + s - s * 0.10, py + s * 0.33),
                    size=(s * 0.18, s * 0.25))

            # === Two laughing faces on game over ===
            if self.game_over:
                self.draw_laughing_face(w * 0.30, h * 0.78, 120)
                self.draw_laughing_face(w * 0.70, h * 0.78, 120)

    def on_touch_down(self, touch):
        self.jump()
        return True


class RockGameApp(App):
    def build(self):
        self.title = 'Kaka Sangi'
        root = FloatLayout()
        self.game = GameWidget()
        root.add_widget(self.game)

        self.score_label = Label(
            text='Score: 0', font_size='26sp', bold=True,
            pos_hint={'x': 0.02, 'top': 0.98}, size_hint=(0.4, 0.09),
            color=(0.1, 0.1, 0.2, 1),
        )
        root.add_widget(self.score_label)

        self.high_label = Label(
            text='Best: 0', font_size='22sp', bold=True,
            pos_hint={'right': 0.98, 'top': 0.98}, size_hint=(0.4, 0.09),
            color=(0.3, 0.1, 0.15, 1),
        )
        root.add_widget(self.high_label)

        self.fps_label = Label(
            text='FPS: 60', font_size='18sp', bold=True,
            pos_hint={'center_x': 0.5, 'top': 0.98}, size_hint=(0.3, 0.08),
            color=(0.05, 0.35, 0.1, 1),
        )
        root.add_widget(self.fps_label)

        self.gameover_label = Label(
            text='', font_size='28sp', bold=True,
            pos_hint={'center_x': 0.5, 'center_y': 0.48},
            size_hint=(0.9, 0.26),
            color=(0.9, 0.1, 0.1, 1), opacity=0,
            halign='center', valign='middle',
        )
        root.add_widget(self.gameover_label)

        self.jump_button = Button(
            text='JUMP',
            font_size='30sp',
            bold=True,
            size_hint=(0.22, 0.17),
            pos_hint={'right': 0.96, 'y': 0.06},
            background_normal='',
            background_color=(0.2, 0.75, 0.35, 0.9),
            color=(1, 1, 1, 1),
        )
        self.jump_button.bind(on_press=self.on_jump_pressed)
        root.add_widget(self.jump_button)

        Clock.schedule_interval(self.update_labels, 0.08)
        return root

    def on_jump_pressed(self, instance):
        self.game.jump()

    def update_labels(self, dt):
        self.score_label.text = f'Score: {int(self.game.score)}'
        self.high_label.text = f'Best: {int(self.game.high_score)}'
        self.fps_label.text = f'FPS: {self.game.fps}'
        if self.game.game_over:
            self.gameover_label.text = (
                f'GAME OVER\nScore: {int(self.game.score)}   '
                f'Best: {int(self.game.high_score)}\n'
                f'Tap anywhere to restart'
            )
            self.gameover_label.opacity = 1
        else:
            self.gameover_label.opacity = 0


if __name__ == '__main__':
    RockGameApp().run()
