"""
Pendulum Simulator - Android APK via Kivy/Buildozer
Simulation de pendule multiple sans frottement avec tracé des articulations
"""

import math
import random
from math import cos, sin
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.slider import Slider
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.graphics import Color, Line, Ellipse, Rectangle, PushMatrix, PopMatrix, Translate, Rotate
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty, ListProperty, BooleanProperty
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout

# Configuration fenêtre
Window.clearcolor = (0.05, 0.05, 0.1, 1)

# Constantes physiques
GRAVITY = 9.81
DT = 1/60  # 60 FPS pour la simulation


class PendulumPhysics:
    """Moteur physique pour pendule multiple (équations de Lagrange)"""

    def __init__(self, num_joints=3, lengths=None, masses=None):
        self.num_joints = num_joints
        self.lengths = lengths or [1.0] * num_joints
        self.masses = masses or [1.0] * num_joints
        self.angles = [0.0] * num_joints
        self.velocities = [0.0] * num_joints
        self.trajectories = [[] for _ in range(num_joints)]
        self.max_trajectory_points = 500

    def set_initial_angles(self, angles):
        self.angles = angles[:]
        self.velocities = [0.0] * self.num_joints
        self.trajectories = [[] for _ in range(self.num_joints)]

    def get_positions(self, origin_x, origin_y, scale):
        """Retourne les positions (x, y) de chaque articulation en pixels"""
        positions = []
        x, y = origin_x, origin_y
        for i in range(self.num_joints):
            angle = self.angles[i]
            x += self.lengths[i] * scale * math.sin(angle)
            y += self.lengths[i] * scale * math.cos(angle)
            positions.append((x, y))
        return positions

    def step(self):
        """Intégration numérique (Runge-Kutta 4) pour le système de pendules couplés"""
        # Matrice de masse et forces pour RK4
        def compute_accelerations(angles, velocities):
            n = self.num_joints
            acc = [0.0] * n

            # Construction de la matrice de masse M et du vecteur de forces F
            M = [[0.0] * n for _ in range(n)]
            F = [0.0] * n

            for i in range(n):
                for j in range(n):
                    mij = 0.0
                    for k in range(max(i, j), n):
                        mij += self.masses[k] * self.lengths[i] * self.lengths[j] * \
                               math.cos(angles[i] - angles[j])
                    M[i][j] = mij

                # Forces : gravité + termes de Coriolis/centrifuges
                fi = 0.0
                for k in range(i, n):
                    fi -= self.masses[k] * GRAVITY * self.lengths[i] * math.sin(angles[i])

                # Termes de vitesse (Coriolis + centrifuge)
                for j in range(n):
                    for k in range(max(i, j), n):
                        fi -= self.masses[k] * self.lengths[i] * self.lengths[j] * \
                              velocities[j] * velocities[j] * math.sin(angles[i] - angles[j])
                        if i != j:
                            fi += self.masses[k] * self.lengths[i] * self.lengths[j] * \
                                  velocities[i] * velocities[j] * math.sin(angles[i] - angles[j])

                F[i] = fi

            # Résolution M * a = F par élimination de Gauss
            # Matrice augmentée
            aug = [row[:] + [F[i]] for i, row in enumerate(M)]

            # Élimination vers l'avant
            for col in range(n):
                # Pivot
                max_row = col
                for row in range(col + 1, n):
                    if abs(aug[row][col]) > abs(aug[max_row][col]):
                        max_row = row
                aug[col], aug[max_row] = aug[max_row], aug[col]

                pivot = aug[col][col]
                if abs(pivot) < 1e-10:
                    pivot = 1e-10
                for j in range(col, n + 1):
                    aug[col][j] /= pivot

                for row in range(n):
                    if row != col:
                        factor = aug[row][col]
                        for j in range(col, n + 1):
                            aug[row][j] -= factor * aug[col][j]

            for i in range(n):
                acc[i] = aug[i][n]

            return acc

        # RK4
        k1v = compute_accelerations(self.angles, self.velocities)
        k1a = self.velocities[:]

        angles2 = [self.angles[i] + 0.5 * DT * k1a[i] for i in range(self.num_joints)]
        vel2 = [self.velocities[i] + 0.5 * DT * k1v[i] for i in range(self.num_joints)]
        k2v = compute_accelerations(angles2, vel2)
        k2a = vel2[:]

        angles3 = [self.angles[i] + 0.5 * DT * k2a[i] for i in range(self.num_joints)]
        vel3 = [self.velocities[i] + 0.5 * DT * k2v[i] for i in range(self.num_joints)]
        k3v = compute_accelerations(angles3, vel3)
        k3a = vel3[:]

        angles4 = [self.angles[i] + DT * k3a[i] for i in range(self.num_joints)]
        vel4 = [self.velocities[i] + DT * k3v[i] for i in range(self.num_joints)]
        k4v = compute_accelerations(angles4, vel4)
        k4a = vel4[:]

        for i in range(self.num_joints):
            self.angles[i] += DT/6 * (k1a[i] + 2*k2a[i] + 2*k3a[i] + k4a[i])
            self.velocities[i] += DT/6 * (k1v[i] + 2*k2v[i] + 2*k3v[i] + k4v[i])

        # Enregistrer trajectoires
        positions = self.get_positions(0, 0, 1)
        for i, (px, py) in enumerate(positions):
            self.trajectories[i].append((px, py))
            if len(self.trajectories[i]) > self.max_trajectory_points:
                self.trajectories[i].pop(0)


class PendulumCanvas(Widget):
    """Zone de dessin du pendule"""
    num_joints = NumericProperty(3)
    show_trajectories = BooleanProperty(True)
    trail_duration = NumericProperty(3.0)  # secondes

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.physics = PendulumPhysics(num_joints=3)
        self.scale = 150  # pixels par mètre
        self.dragging_joint = -1
        self.drag_start_angle = 0
        self.touch_start_pos = None

        # Couleurs pour chaque articulation (HSV -> RGB)
        self.joint_colors = []
        for i in range(10):
            hue = (i * 0.618033988749895) % 1.0
            self.joint_colors.append(self.hsv_to_rgb(hue, 0.8, 1.0))

        # Angles initiaux aléatoires
        initial_angles = [random.uniform(-math.pi/2, math.pi/2) for _ in range(3)]
        self.physics.set_initial_angles(initial_angles)

        Clock.schedule_interval(self.update_physics, DT)

    def hsv_to_rgb(self, h, s, v):
        c = v * s
        x = c * (1 - abs((h * 6) % 2 - 1))
        m = v - c
        if h < 1/6:
            r, g, b = c, x, 0
        elif h < 2/6:
            r, g, b = x, c, 0
        elif h < 3/6:
            r, g, b = 0, c, x
        elif h < 4/6:
            r, g, b = 0, x, c
        elif h < 5/6:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
        return (r + m, g + m, b + m, 1)

    def update_physics(self, dt):
        self.physics.step()
        self.canvas.clear()
        self.draw()

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False

        # Vérifier si on touche une articulation
        positions = self.get_joint_positions()
        for i, (px, py) in enumerate(positions):
            dx = touch.x - px
            dy = touch.y - py
            if dx*dx + dy*dy < (dp(30))**2:
                self.dragging_joint = i
                self.touch_start_pos = touch.pos
                # Calculer l'angle par rapport au point d'ancrage précédent
                if i == 0:
                    anchor_x, anchor_y = self.center_x, self.top - dp(50)
                else:
                    anchor_x, anchor_y = positions[i-1]
                self.drag_start_angle = math.atan2(touch.x - anchor_x, touch.y - anchor_y)
                return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.dragging_joint >= 0 and self.touch_start_pos:
            if self.dragging_joint == 0:
                anchor_x, anchor_y = self.center_x, self.top - dp(50)
            else:
                positions = self.get_joint_positions()
                anchor_x, anchor_y = positions[self.dragging_joint - 1]

            new_angle = math.atan2(touch.x - anchor_x, touch.y - anchor_y)
            self.physics.angles[self.dragging_joint] = new_angle
            self.physics.velocities[self.dragging_joint] = 0
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        self.dragging_joint = -1
        self.touch_start_pos = None
        return super().on_touch_up(touch)

    def get_joint_positions(self):
        origin_x = self.center_x
        origin_y = self.top - dp(50)
        return self.physics.get_positions(origin_x, origin_y, self.scale)

    def set_num_joints(self, n):
        self.num_joints = max(1, min(10, n))
        self.physics = PendulumPhysics(num_joints=self.num_joints)
        initial_angles = [random.uniform(-math.pi/2, math.pi/2) for _ in range(self.num_joints)]
        self.physics.set_initial_angles(initial_angles)

    def draw(self):
        with self.canvas:
            # Point d'ancrage
            Color(0.5, 0.5, 0.6, 1)
            anchor_x = self.center_x
            anchor_y = self.top - dp(50)
            Ellipse(pos=(anchor_x - dp(8), anchor_y - dp(8)), size=(dp(16), dp(16)))

            # Support
            Color(0.4, 0.4, 0.5, 1)
            Rectangle(pos=(anchor_x - dp(40), anchor_y + dp(8)), size=(dp(80), dp(6)))

            positions = self.get_joint_positions()

            # Tracés (trajectoires)
            if self.show_trajectories:
                for i in range(self.num_joints):
                    traj = self.physics.trajectories[i]
                    if len(traj) > 1:
                        color = self.joint_colors[i % len(self.joint_colors)]
                        Color(*color[:3], 0.3)
                        points = []
                        for px, py in traj:
                            points.extend([anchor_x + px, anchor_y + py])
                        if len(points) >= 4:
                            Line(points=points, width=dp(1.5), cap='round')

            # Barres du pendule
            Color(0.7, 0.7, 0.8, 1)
            prev_x, prev_y = anchor_x, anchor_y
            for i, (px, py) in enumerate(positions):
                Line(points=[prev_x, prev_y, px, py], width=dp(3), cap='round')
                prev_x, prev_y = px, py

            # Articulations
            for i, (px, py) in enumerate(positions):
                color = self.joint_colors[i % len(self.joint_colors)]
                Color(*color)
                r = dp(16) if i == self.dragging_joint else dp(12)
                Ellipse(pos=(px - r, py - r), size=(2*r, 2*r))

                # Bordure blanche
                Color(1, 1, 1, 0.8)
                Line(circle=(px, py, r), width=dp(2))

            # Afficher les angles
            Color(1, 1, 1, 0.7)
            for i, angle in enumerate(self.physics.angles):
                deg = math.degrees(angle)
                if i < len(positions):
                    px, py = positions[i]
                    # (Le texte sera affiché par l'UI)


class ControlPanel(BoxLayout):
    """Panneau de contrôle latéral"""

    def __init__(self, canvas, **kwargs):
        super().__init__(**kwargs)
        self.canvas = canvas
        self.orientation = 'vertical'
        self.size_hint_x = None
        self.width = dp(280)
        self.padding = dp(15)
        self.spacing = dp(15)

        with self.canvas.before:
            Color(0.08, 0.08, 0.15, 0.95)
            self.bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_bg, size=self.update_bg)

        self.build_ui()

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size

    def build_ui(self):
        # Titre
        title = Label(
            text='PENDULE MULTIPLE',
            font_size=sp(18),
            bold=True,
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(40),
            halign='center'
        )
        title.bind(size=title.setter('text_size'))
        self.add_widget(title)

        # Nombre d'articulations
        self.add_widget(Label(
            text='Nombre d\'articulations',
            font_size=sp(14),
            color=(0.9, 0.9, 0.9, 1),
            size_hint_y=None,
            height=dp(25),
            halign='left'
        ))

        joints_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))
        self.joint_slider = Slider(min=1, max=10, value=3, step=1, size_hint_x=0.7)
        self.joint_label = Label(text='3', font_size=sp(24), bold=True, color=(1, 1, 1, 1), size_hint_x=0.3)
        self.joint_slider.bind(value=self.on_joints_change)
        joints_layout.add_widget(self.joint_slider)
        joints_layout.add_widget(self.joint_label)
        self.add_widget(joints_layout)

        # Afficher trajectoires
        self.trail_btn = ToggleButton(
            text='Tracés: ON',
            state='down',
            size_hint_y=None,
            height=dp(50),
            background_normal='',
            background_color=(0.2, 0.6, 0.3, 1)
        )
        self.trail_btn.bind(on_press=self.toggle_trails)
        self.add_widget(self.trail_btn)

        # Durée des tracés
        self.add_widget(Label(
            text='Durée des tracés (secondes)',
            font_size=sp(14),
            color=(0.9, 0.9, 0.9, 1),
            size_hint_y=None,
            height=dp(25),
            halign='left'
        ))

        trail_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))
        self.trail_slider = Slider(min=1, max=10, value=3, step=0.5, size_hint_x=0.7)
        self.trail_label = Label(text='3.0s', font_size=sp(24), bold=True, color=(1, 1, 1, 1), size_hint_x=0.3)
        self.trail_slider.bind(value=self.on_trail_change)
        trail_layout.add_widget(self.trail_slider)
        trail_layout.add_widget(self.trail_label)
        self.add_widget(trail_layout)

        # Bouton réinitialiser
        reset_btn = Button(
            text='Réinitialiser positions',
            size_hint_y=None,
            height=dp(50),
            background_normal='',
            background_color=(0.6, 0.2, 0.2, 1)
        )
        reset_btn.bind(on_press=self.reset_positions)
        self.add_widget(reset_btn)

        # Bouton aléatoire
        random_btn = Button(
            text='Positions aléatoires',
            size_hint_y=None,
            height=dp(50),
            background_normal='',
            background_color=(0.2, 0.4, 0.6, 1)
        )
        random_btn.bind(on_press=self.random_positions)
        self.add_widget(random_btn)

        # Info énergie
        self.energy_label = Label(
            text='Énergie totale: --',
            font_size=sp(13),
            color=(0.7, 0.9, 0.7, 1),
            size_hint_y=None,
            height=dp(30),
            halign='left'
        )
        self.energy_label.bind(size=self.energy_label.setter('text_size'))
        self.add_widget(self.energy_label)

        # Instructions
        info = Label(
            text='• Touchez une boule pour la déplacer\n• Pas de frottement = énergie constante\n• Tracés montrent l\'histoire du mouvement',
            font_size=sp(12),
            color=(0.6, 0.6, 0.7, 1),
            size_hint_y=None,
            height=dp(80),
            halign='left',
            valign='top'
        )
        info.bind(size=info.setter('text_size'))
        self.add_widget(info)

    def on_joints_change(self, slider, value):
        n = int(value)
        self.joint_label.text = str(n)
        self.canvas.set_num_joints(n)

    def on_trail_change(self, slider, value):
        self.trail_label.text = f'{value:.1f}s'
        self.canvas.trail_duration = value
        self.canvas.physics.max_trajectory_points = int(value * 60)

    def toggle_trails(self, btn):
        self.canvas.show_trajectories = not self.canvas.show_trajectories
        btn.text = f'Tracés: {"ON" if self.canvas.show_trajectories else "OFF"}'
        btn.background_color = (0.2, 0.6, 0.3, 1) if self.canvas.show_trajectories else (0.5, 0.5, 0.5, 1)

    def reset_positions(self, btn):
        self.canvas.physics.velocities = [0.0] * self.canvas.num_joints
        for i in range(self.canvas.num_joints):
            self.canvas.physics.trajectories[i].clear()

    def random_positions(self, btn):
        import random, math
        angles = [random.uniform(-math.pi/2, math.pi/2) for _ in range(self.canvas.num_joints)]
        self.canvas.physics.set_initial_angles(angles)


class PendulumApp(App):
    def build(self):
        root = BoxLayout(orientation='horizontal')

        self.canvas = PendulumCanvas()
        root.add_widget(self.canvas)

        self.control_panel = ControlPanel(self.canvas)
        root.add_widget(self.control_panel)

        # Mise à jour de l'énergie
        Clock.schedule_interval(self.update_energy, 0.5)

        return root

    def update_energy(self, dt):
        # Calculer l'énergie totale (cinétique + potentielle)
        total_energy = 0
        ph = self.canvas.physics
        positions = ph.get_positions(0, 0, 1)

        for i in range(ph.num_joints):
            # Énergie cinétique
            v = ph.velocities[i]
            # Vitesse effective du point (somme vectorielle)
            vx = 0
            vy = 0
            for j in range(i + 1):
                vx += ph.lengths[j] * ph.velocities[j] * math.cos(ph.angles[j])
                vy += ph.lengths[j] * ph.velocities[j] * math.sin(ph.angles[j])
            ke = 0.5 * ph.masses[i] * (vx*vx + vy*vy)

            # Énergie potentielle
            y = positions[i][1]
            pe = ph.masses[i] * GRAVITY * y

            total_energy += ke + pe

        self.control_panel.energy_label.text = f'Énergie totale: {total_energy:.3f} J'


if __name__ == '__main__':
    PendulumApp().run()