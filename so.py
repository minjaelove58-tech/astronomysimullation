import asyncio
import pygame
import sys
import numpy as np
import math
import random

# ==============================================
# Async entry for pygbag (필수)
# ==============================================
async def main():
    pygame.init()
    await asyncio.sleep(0)
    main_menu()

import pygame
import sys
import numpy as np
import math
import random

# ---------------------------------------------------
# Main menu to choose which simulation to run
# ---------------------------------------------------
def main_menu():
    pygame.init()
    WIDTH, HEIGHT = 900, 560
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Select Simulation Mode")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 36)
    small = pygame.font.SysFont(None, 24)

    WHITE = (255,255,255)
    GRAY = (100,100,100)
    LTBLUE = (80,180,255)
    BLACK = (0,0,0)

    class MenuButton:
        def __init__(self, rect, text):
            self.rect = pygame.Rect(rect)
            self.text = text
            self.hover = False
        def draw(self, surf):
            col = LTBLUE if self.hover else GRAY
            pygame.draw.rect(surf, col, self.rect, border_radius=8)
            txt = font.render(self.text, True, WHITE)
            surf.blit(txt, (self.rect.centerx - txt.get_width()//2, self.rect.centery - txt.get_height()//2))
        def update(self, mousepos):
            self.hover = self.rect.collidepoint(mousepos)
        def clicked(self, ev):
            return ev.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(ev.pos)

    btn_w, btn_h = 500, 80
    btn_x = (WIDTH - btn_w)//2
    btn1 = MenuButton((btn_x, 140, btn_w, btn_h), "Binary Star Simulation")
    btn2 = MenuButton((btn_x, 260, btn_w, btn_h), "Exoplanet Simulation")
    btn_quit = MenuButton((btn_x, 380, btn_w, btn_h), "Quit")

    while True:
        mousepos = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if btn1.clicked(ev):
                # call binary simulation; it returns when user presses ESC
                run_binary_pn_sim_menu_wrapper()
                # after return re-create screen (some sims quit display) - safe to reset
                screen = pygame.display.set_mode((WIDTH, HEIGHT))
            if btn2.clicked(ev):
                run_planet_star_sim_menu_wrapper()
                screen = pygame.display.set_mode((WIDTH, HEIGHT))
            if btn_quit.clicked(ev):
                pygame.quit()
                sys.exit()

        btn1.update(mousepos)
        btn2.update(mousepos)
        btn_quit.update(mousepos)

        screen.fill(BLACK)
        title = font.render("Select Simulation Mode", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 40))
        desc = small.render("Press ESC inside a simulation to return to this menu.", True, (200,200,200))
        screen.blit(desc, (WIDTH//2 - desc.get_width()//2, 100))

        btn1.draw(screen)
        btn2.draw(screen)
        btn_quit.draw(screen)

        pygame.display.flip()
        clock.tick(60)

# ---------------------------------------------------
# Wrapper that runs the original planet-star sim code
# (modified so ESC returns to menu instead of quitting)
# ---------------------------------------------------
def run_planet_star_sim_menu_wrapper():
    # Put the original 'planet + single star' code nearly intact inside this function.
    import pygame, math, random
    # -----------------------
    # settings (taken from your original exoplanet code)
    # -----------------------
    WIDTH, HEIGHT = 1600, 900
    FPS = 60

    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    ORBIT_COLOR = (150, 150, 150)
    SLIDER_TRACK = (80, 80, 80)
    SLIDER_KNOB = (220, 220, 220)
    SLIDER_FILL = (180, 120, 250)

    G = 6.674e-11
    METERS_PER_PIXEL = 1.0e9
    MSUN = 1.98847e30
    MEARTH = 5.972e24
    TIME_SCALE = 5.0e6
    HUD_LINE_HEIGHT = 28
    UI_PANEL_HEIGHT = 160

    # -----------------------
    # Planet class
    # -----------------------
    class Planet:
        def __init__(self, mass=5.97e24, radius=30, color=(100, 200, 255), rotation_speed=0.01):
            self.mass = mass
            self.radius = radius
            self.color = color
            self.rotation_speed = rotation_speed
            self.angle = 0
            self.orbit_angle = 0

        def update(self):
            self.angle += self.rotation_speed

        def draw(self, surface, pos, light_dir):
            cx, cy = pos
            for y in range(-self.radius, self.radius):
                for x in range(-self.radius, self.radius):
                    if x*x + y*y <= self.radius*self.radius:
                        nx, ny = x / self.radius, y / self.radius
                        dot = max(0, nx*light_dir[0] + ny*light_dir[1])
                        shade = 0.3 + 0.7*dot
                        r = min(255, int(self.color[0]*shade))
                        g = min(255, int(self.color[1]*shade))
                        b = min(255, int(self.color[2]*shade))
                        # boundary check
                        sx = cx + x
                        sy = cy + y
                        if 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                            surface.set_at((sx, sy), (r, g, b))

    # -----------------------
    # Star class
    # -----------------------
    class Star:
        def __init__(self, x, y, radius=80, mass=1.99e30, temperature=5800):
            self.x = x
            self.y = y
            self.radius = radius
            self.mass = mass
            self.temperature = temperature

    # -----------------------
    # util
    # -----------------------
    def clamp(v, lo, hi):
        return max(lo, min(hi, v))

    def temperature_to_rgb(temp):
        t = clamp(temp, 3000, 30000) /1000.0
        if t <= 10:
            r = 255
        else:
            r = 255 - (t - 10) * (255 - 180) / (30 - 10)
        if t <= 10:
            g = 150 + (t - 3) * (255 - 150) / (10 - 3)
        else:
            g = 255 - (t - 10) * (255 - 210) / (30 - 10)
        if t <= 10:
            b = 150 + (t - 3) * (255 - 150) / (10 - 3)
        else:
            b = 255
        return (int(clamp(r,0,255)), int(clamp(g,0,255)), int(clamp(b,0,255)))

    # -----------------------
    # UI classes (Slider/Button/InputBox) - simplified but kept same APIs
    # -----------------------
    class Slider:
        def __init__(self, rect, min_value, max_value, value, label="", value_format=None):
            self.rect = pygame.Rect(rect)
            self.min_value = min_value
            self.max_value = max_value
            self.value = value
            self.label = label
            self.value_format = value_format
            self.dragging = False

        def set_value(self, value):
            self.value = max(self.min_value, min(self.max_value, value))

        def _pos_to_value(self, x):
            t = (x - self.rect.x) / max(1, self.rect.w)
            return self.min_value + (self.max_value - self.min_value) * max(0.0, min(1.0, t))

        def _value_to_pos(self):
            t = (self.value - self.min_value) / (self.max_value - self.min_value)
            return int(self.rect.x + t * self.rect.w)

        def handle_event(self, ev):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.rect.collidepoint(ev.pos):
                    self.dragging = True
                    self.set_value(self._pos_to_value(ev.pos[0]))
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.dragging = False
            elif ev.type == pygame.MOUSEMOTION and self.dragging:
                self.set_value(self._pos_to_value(ev.pos[0]))

        def draw(self, surface, font):
            pygame.draw.rect(surface, SLIDER_TRACK, self.rect, border_radius=4)
            filled_rect = self.rect.copy()
            knob_x = self._value_to_pos()
            filled_rect.w = max(0, knob_x - self.rect.x)
            pygame.draw.rect(surface, SLIDER_FILL, filled_rect, border_radius=4)
            knob_rect = pygame.Rect(0, 0, 12, self.rect.h + 6)
            knob_rect.center = (knob_x, self.rect.centery)
            pygame.draw.rect(surface, SLIDER_KNOB, knob_rect, border_radius=3)
            pygame.draw.rect(surface, (40, 40, 40), knob_rect, 1, border_radius=3)
            label_txt = font.render(self.label, True, WHITE)
            surface.blit(label_txt, (self.rect.x - 18 - label_txt.get_width(), self.rect.centery - label_txt.get_height()//2))
            val_str = self.value_format(self.value) if self.value_format else f"{self.value:.2f}"
            val_txt = font.render(val_str, True, WHITE)
            surface.blit(val_txt, (self.rect.right + 18, self.rect.centery - val_txt.get_height()//2))

    class Button:
        def __init__(self, rect, label):
            self.rect = pygame.Rect(rect)
            self.label = label
            self.active = False

        def handle_event(self, ev, on_click):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.rect.collidepoint(ev.pos):
                    on_click()

        def draw(self, surface, font):
            bg = (70,110,70) if self.active else (110,70,70)
            pygame.draw.rect(surface, bg, self.rect, border_radius=6)
            pygame.draw.rect(surface, (30,30,30), self.rect,1,border_radius=6)
            txt = font.render(self.label, True, WHITE)
            surface.blit(txt,(self.rect.centerx - txt.get_width()//2, self.rect.centery - txt.get_height()//2))

    class InputBox:
        def __init__(self, rect, value="1.0", label="", placeholder=""):
            self.rect = pygame.Rect(rect)
            self.text = value
            self.label = label
            self.placeholder = placeholder
            self.active = False

        def get_value(self):
            try:
                return float(self.text)
            except:
                return 0.0

        def handle_event(self, ev):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.active = self.rect.collidepoint(ev.pos)
            elif ev.type == pygame.KEYDOWN and self.active:
                if ev.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.active = False
                else:
                    ch = ev.unicode
                    if ch.isdigit() or ch in ".-+eE":
                        self.text += ch

        def draw(self, surface, font):
            pygame.draw.rect(surface, (50,50,50), self.rect, border_radius=4)
            pygame.draw.rect(surface, (200,200,200) if self.active else (100,100,100), self.rect,1,border_radius=4)
            shown = self.text if self.text else self.placeholder
            txt = font.render(shown, True, WHITE)
            surface.blit(txt,(self.rect.x + 8, self.rect.y + self.rect.h//2 - txt.get_height()//2))
            if self.label:
                lbl = font.render(self.label, True, WHITE)
                surface.blit(lbl, (self.rect.x - 18 - lbl.get_width(), self.rect.y + self.rect.h//2 - lbl.get_height()//2))

    # -----------------------
    # Main routine for planet-star sim
    # -----------------------
    pygame.display.set_caption("Planetary Orbit Simulator with Inclination")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None,24)

    # initialize
    planet = Planet()
    star_distance = 300
    star = Star(WIDTH//2, HEIGHT//2, radius=80)
    stars_bg = [(random.randint(0,WIDTH), random.randint(0,HEIGHT)) for _ in range(150)]

    # UI
    slider_font = pygame.font.SysFont(None,22)
    ui_font = pygame.font.SysFont(None,26)
    ui_margin = 20
    slider_height = 12
    base_y_top = HEIGHT - UI_PANEL_HEIGHT - 20
    row_gap = 40

    start_button = Button(rect=(ui_margin, base_y_top-35, 120,32), label="Start")

    distance_slider = Slider(rect=(ui_margin+140, base_y_top,300,slider_height),
                             min_value=50,max_value=520,value=star_distance,
                             label="Semi-major axis", value_format=lambda v: f"{int(v)} px")
    star_mass_input = InputBox(rect=(ui_margin+140, base_y_top+row_gap,120,32),value="1.0",label="Star Msun")
    planet_mass_input = InputBox(rect=(ui_margin+140, base_y_top+row_gap*2,120,32),value="1.0",label="Planet Mearth")
    ecc_input = InputBox(rect=(ui_margin+140, base_y_top+row_gap*3,100,32),value="0.0",label="e")

    i_input = InputBox(rect=(500, base_y_top + row_gap*1, 80, 32), value="0", label="i°")
    Omega_input = InputBox(rect=(500, base_y_top + row_gap*2, 80, 32), value="0", label="Ω°")
    omega_input = InputBox(rect=(500, base_y_top + row_gap*3, 80, 32), value="0", label="ω°")

    temp_slider = Slider(rect=(WIDTH-400, base_y_top,200,slider_height),
                         min_value=3000,max_value=30000,value=star.temperature,
                         label="Temp",value_format=lambda v:f"{int(v)} K")
    speed_slider = Slider(rect=(ui_margin+700, base_y_top+row_gap*1,300,slider_height),
                          min_value=1e6,max_value=2e7,value=5e6,label="Sim Speed",value_format=lambda v:f"{v:.2e}x")

    def solve_kepler(M,ecc):
        M = M%(2*math.pi)
        E = M if ecc<0.8 else math.pi
        for _ in range(20):
            f = E - ecc*math.sin(E) - M
            fp = 1 - ecc*math.cos(E)
            dE = -f/fp
            E += dE
            if abs(dE)<1e-8: break
        return E

    running = True
    while running:
        dt = clock.tick(FPS)/1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                # return to menu
                running = False
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                running = False

            distance_slider.handle_event(ev)
            temp_slider.handle_event(ev)
            speed_slider.handle_event(ev)
            start_button.handle_event(ev,on_click=lambda:(setattr(start_button,'active', not start_button.active),
                                                          setattr(start_button,'label','Pause' if start_button.active else 'Start')))
            star_mass_input.handle_event(ev)
            planet_mass_input.handle_event(ev)
            ecc_input.handle_event(ev)
            i_input.handle_event(ev)
            Omega_input.handle_event(ev)
            omega_input.handle_event(ev)

        TIME_SCALE = speed_slider.value

        # parameters
        a_pixels = int(distance_slider.value)
        star.mass = max(1e-6, star_mass_input.get_value()) * MSUN
        planet.mass = max(1e-6, planet_mass_input.get_value()) * MEARTH
        e = max(0.0, min(0.95, ecc_input.get_value()))
        star.temperature = int(temp_slider.value)

        a_meters = max(1.0, a_pixels*METERS_PER_PIXEL)
        mean_motion = math.sqrt(G*(star.mass+planet.mass)/(a_meters**3))

        if start_button.active:
            planet.angle += planet.rotation_speed
            planet.orbit_angle += mean_motion * dt * TIME_SCALE

        # kepler
        M = planet.orbit_angle
        E = solve_kepler(M,e)
        cosE, sinE = math.cos(E), math.sin(E)
        r_pixels = a_pixels * (1 - e*cosE)
        cosf = (cosE - e)/(1 - e*cosE)
        sinf = (math.sqrt(1-e*e)*sinE)/(1 - e*cosE)
        f = math.atan2(sinf, cosf)
        x_orb, y_orb = r_pixels*math.cos(f), r_pixels*math.sin(f)

        # orbital element rotations
        i_rad = math.radians(i_input.get_value())
        Omega_rad = math.radians(Omega_input.get_value())
        omega_rad = math.radians(omega_input.get_value())

        x1 = x_orb * math.cos(omega_rad) - y_orb * math.sin(omega_rad)
        y1 = x_orb * math.sin(omega_rad) + y_orb * math.cos(omega_rad)
        y2 = y1 * math.cos(i_rad)
        x_final = x1 * math.cos(Omega_rad) - y2 * math.sin(Omega_rad)
        y_final = x1 * math.sin(Omega_rad) + y2 * math.cos(Omega_rad)

        total_mass = star.mass + planet.mass
        com_x, com_y = WIDTH//2, HEIGHT//2

        star_draw_pos = (int(com_x - (planet.mass/total_mass)*x_final),
                         int(com_y - (planet.mass/total_mass)*y_final))
        planet_draw_pos = (int(com_x + (star.mass/total_mass)*x_final),
                           int(com_y + (star.mass/total_mass)*y_final))

        dx = star_draw_pos[0]-planet_draw_pos[0]
        dy = star_draw_pos[1]-planet_draw_pos[1]
        dist = math.hypot(dx,dy)
        if dist != 0:
            light_dir = (dx/dist, dy/dist)
        else:
            light_dir = (1.0, 0.0)

        # draw
        screen.fill(BLACK)
        for sx,sy in stars_bg:
            screen.set_at((sx,sy),WHITE)

        pts=[]
        for k in range(0,181):
            f_k = (k/180.0)*2*math.pi
            r_k = a_pixels*(1 - e*e)/(1 + e*math.cos(f_k))
            xk, yk = r_k*math.cos(f_k), r_k*math.sin(f_k)

            x1k = xk * math.cos(omega_rad) - yk * math.sin(omega_rad)
            y1k = xk * math.sin(omega_rad) + yk * math.cos(omega_rad)
            y2k = y1k * math.cos(i_rad)
            xk_final = x1k * math.cos(Omega_rad) - y2k * math.sin(Omega_rad)
            yk_final = x1k * math.sin(Omega_rad) + y2k * math.cos(Omega_rad)

            px = int(com_x + (star.mass/total_mass)*xk_final)
            py = int(com_y + (star.mass/total_mass)*yk_final)
            pts.append((px,py))
        if len(pts)>1: pygame.draw.lines(screen,ORBIT_COLOR,True,pts,1)

        pygame.draw.circle(screen, temperature_to_rgb(star.temperature), star_draw_pos, max(4,int(star.radius)))
        planet.draw(screen, planet_draw_pos, light_dir)

        x_size = 8
        pygame.draw.line(screen, RED, (com_x-x_size, com_y-x_size), (com_x+x_size, com_y+x_size),2)
        pygame.draw.line(screen, RED, (com_x-x_size, com_y+x_size), (com_x+x_size, com_y-x_size),2)

        hud_lines = [
            f"Star Mass: {star_mass_input.get_value():.3f} Msun ({star.mass:.2e} kg)",
            f"Planet Mass: {planet_mass_input.get_value():.3f} Mearth ({planet.mass:.2e} kg)",
            f"Eccentricity e: {e:.3f}",
            f"Semi-major axis a: {a_pixels}px, r: {int(r_pixels)}px",
            f"Star Temp: {star.temperature} K",
            f"Sim Speed: {TIME_SCALE:.2e}x",
            f"i: {i_input.get_value():.1f}°, Ω: {Omega_input.get_value():.1f}°, ω: {omega_input.get_value():.1f}°"
        ]
        hud_x, hud_y = 10,10
        for idx,line in enumerate(hud_lines):
            txt = font.render(line,True,WHITE)
            screen.blit(txt,(hud_x+10, hud_y+5+idx*HUD_LINE_HEIGHT))

        # UI draw
        distance_slider.draw(screen, slider_font)
        temp_slider.draw(screen, slider_font)
        speed_slider.draw(screen, slider_font)
        start_button.draw(screen, ui_font)
        star_mass_input.draw(screen, ui_font)
        planet_mass_input.draw(screen, ui_font)
        ecc_input.draw(screen, ui_font)
        i_input.draw(screen, ui_font)
        Omega_input.draw(screen, ui_font)
        omega_input.draw(screen, ui_font)

        pygame.display.flip()

    # return to menu (do not quit pygame here)
    return

# ---------------------------------------------------
# Wrapper that runs the original binary PN sim code
# (modified so ESC returns to menu instead of quitting)
# ---------------------------------------------------
def run_binary_pn_sim_menu_wrapper():
    import pygame, numpy as np, random, sys, math
    # -----------------------
    # settings (taken from your binary PN code)
    # -----------------------
    WIDTH, HEIGHT = 1600, 900
    FPS = 60
    CENTER_X, CENTER_Y = WIDTH // 2, (HEIGHT - 200) // 2 

    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    SLIDER_TRACK = (80, 80, 80)
    SLIDER_KNOB = (220, 220, 220)
    SLIDER_FILL = (180, 120, 250)
    GRAPH_BG = (10, 10, 30)
    UI_BG = (30, 30, 50, 220) 

    G = 6.67408e-11
    C_LIGHT = 299792458.0
    MSUN = 1.98847e30

    METERS_PER_PIXEL = 5.0e9
    PIXELS_PER_METER = 1.0 / METERS_PER_PIXEL

    HUD_LINE_HEIGHT = 28
    UI_PANEL_HEIGHT = 200
    GRAPH_WIDTH, GRAPH_HEIGHT = 450, 180
    GRAPH_X, GRAPH_Y = WIDTH - GRAPH_WIDTH - 20, 20
    UI_ROW_HEIGHT = 45
    UI_COL_GAP = 220
    MAX_TRAIL_POINTS = 500 

    def clamp(v, lo, hi):
        return max(lo, min(hi, v))

    def temperature_to_rgb(temp):
        t = clamp(temp, 3000, 30000) / 1000.0
        if t <= 10: r = 255
        else: r = 255 - (t - 10) * (255 - 180) / (30 - 10)
        if t <= 3: g = 150 
        elif t <= 10: g = 150 + (t - 3) * (255 - 150) / (10 - 3)
        else: g = 255 - (t - 10) * (255 - 210) / (30 - 10)
        if t <= 3: b = 150 
        elif t <= 10: b = 150 + (t - 3) * (255 - 150) / (10 - 3)
        else: b = 255
        return (int(clamp(r,0,255)), int(clamp(g,0,255)), int(clamp(b,0,255)))

    class Star:
        def __init__(self, mass_ratio=1.0, temp=5800):
            self.mass = mass_ratio * MSUN
            self.temperature = temp
            self.color = temperature_to_rgb(temp)
            self.pos = np.array([0.0, 0.0, 0.0])
            self.vel = np.array([0.0, 0.0, 0.0])
            self.base_radius_pixels = 30.0 * (self.mass / MSUN)**(1/3)
            self.trail = [] 

        def update_properties(self, mass_ratio, temp):
            self.mass = mass_ratio * MSUN
            self.temperature = temp
            self.color = temperature_to_rgb(temp)
            self.base_radius_pixels = 30.0 * (self.mass / MSUN)**(1/3)

        def get_draw_radius(self):
            return max(4, int(self.base_radius_pixels))

        def get_luminosity(self):
            R = self.base_radius_pixels * METERS_PER_PIXEL 
            T = self.temperature
            return (R**2) * (T/5800.0)**4

    class Slider:
        def __init__(self, rect, min_value, max_value, value, label="", value_format=None):
            self.rect = pygame.Rect(rect)
            self.min_value = min_value
            self.max_value = max_value
            self.value = value
            self.label = label
            self.value_format = value_format
            self.dragging = False

        def set_value(self, value):
            self.value = np.clip(value, self.min_value, self.max_value)

        def _pos_to_value(self, x):
            t = (x - self.rect.x) / max(1, self.rect.w)
            return self.min_value + (self.max_value - self.min_value) * np.clip(t, 0.0, 1.0)

        def _value_to_pos(self):
            t = (self.value - self.min_value) / (self.max_value - self.min_value)
            return int(self.rect.x + t * self.rect.w)

        def handle_event(self, ev):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.rect.collidepoint(ev.pos):
                    self.dragging = True
                    self.set_value(self._pos_to_value(ev.pos[0]))
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.dragging = False
            elif ev.type == pygame.MOUSEMOTION and self.dragging:
                self.set_value(self._pos_to_value(ev.pos[0]))

        def draw(self, surface, font):
            pygame.draw.rect(surface, SLIDER_TRACK, self.rect, border_radius=4)
            filled_rect = self.rect.copy()
            knob_x = self._value_to_pos()
            filled_rect.w = max(0, knob_x - self.rect.x)
            pygame.draw.rect(surface, SLIDER_FILL, filled_rect, border_radius=4)
            
            knob_rect = pygame.Rect(0, 0, 12, self.rect.h + 6)
            knob_rect.center = (knob_x, self.rect.centery)
            pygame.draw.rect(surface, SLIDER_KNOB, knob_rect, border_radius=3)
            pygame.draw.rect(surface, (40, 40, 40), knob_rect, 1, border_radius=3)
            
            label_txt = font.render(self.label, True, WHITE)
            surface.blit(label_txt, (self.rect.x, self.rect.y - label_txt.get_height() - 2)) 
            
            if self.value_format:
                val_str = self.value_format(self.value)
            else:
                val_str = f"{self.value:.2f}"
            val_txt = font.render(val_str, True, WHITE)
            surface.blit(val_txt, (self.rect.right + 5, self.rect.centery - val_txt.get_height()//2))

    class Button:
        def __init__(self, rect, label):
            self.rect = pygame.Rect(rect)
            self.label = label
            self.active = False

        def handle_event(self, ev, on_click):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.rect.collidepoint(ev.pos):
                    on_click()

        def draw(self, surface, font):
            bg = (70, 110, 70) if self.active else (110, 70, 70)
            pygame.draw.rect(surface, bg, self.rect, border_radius=6)
            pygame.draw.rect(surface, (30, 30, 30), self.rect, 1, border_radius=6)
            txt = font.render(self.label, True, WHITE)
            surface.blit(txt, (self.rect.centerx - txt.get_width()//2, self.rect.centery - txt.get_height()//2))

    class InputBox:
        def __init__(self, rect, value="1.0", label="", placeholder=""):
            self.rect = pygame.Rect(rect)
            self.text = value
            self.label = label
            self.placeholder = placeholder
            self.active = False

        def get_value(self):
            try:
                return float(self.text)
            except Exception:
                return 0.0

        def handle_event(self, ev):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.active = self.rect.collidepoint(ev.pos)
            elif ev.type == pygame.KEYDOWN and self.active:
                if ev.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.active = False
                else:
                    ch = ev.unicode
                    if ch.isdigit() or ch in ".-+eE":
                        if ch == '.' and '.' in self.text and ch == '.': return
                        self.text += ch

        def draw(self, surface, font):
            pygame.draw.rect(surface, (50, 50, 50), self.rect, border_radius=4)
            pygame.draw.rect(surface, (200, 200, 200) if self.active else (100, 100, 100), self.rect, 1, border_radius=4)
            
            if self.label:
                lbl = font.render(self.label, True, WHITE)
                surface.blit(lbl, (self.rect.x, self.rect.y - lbl.get_height() - 2)) 
            
            shown = self.text if self.text else self.placeholder
            txt = font.render(shown, True, WHITE)
            surface.blit(txt, (self.rect.x + 8, self.rect.y + self.rect.h//2 - txt.get_height()//2))


    def calculate_post_newtonian_force(r1_vec, v1_vec, r2_vec, v2_vec, m1, m2):
        r_vec = r2_vec - r1_vec
        r = np.linalg.norm(r_vec) * METERS_PER_PIXEL 
        if r < 1e-12: return np.array([0.0, 0.0, 0.0])
        F_newton = G * m1 * m2 / r**2 
        r_hat = r_vec / np.linalg.norm(r_vec) 
        r_m_vec = r_vec * METERS_PER_PIXEL
        v_rel_vec = v2_vec - v1_vec 
        L_vec = np.cross(r_m_vec, v_rel_vec) 
        L_sq = np.linalg.norm(L_vec)**2
        pn_correction = 3.0 * L_sq / (r**2 * C_LIGHT**2)
        F_total = F_newton * (1.0 + pn_correction)
        F = F_total * r_hat
        return F

    def get_acceleration(pos, vel, mass, star1, star2):
        a = np.array([0.0, 0.0, 0.0])
        other_star = star2 if np.array_equal(pos, star1.pos) else star1
        self_star = star1 if np.array_equal(pos, star1.pos) else star2
        F = calculate_post_newtonian_force(self_star.pos, self_star.vel, other_star.pos, other_star.vel, self_star.mass, other_star.mass)
        a = F / mass
        return a

    def calculate_occultation(r1_screen, r2_screen, R1_scr, R2_scr, L1, L2, z1, z2):
        d_scr = np.linalg.norm(r1_screen - r2_screen)
        total_luminosity = L1 + L2
        if d_scr >= R1_scr + R2_scr:
            return total_luminosity
        intersection_area = 0.0
        try:
            term1_arg = np.clip((d_scr**2 + R1_scr**2 - R2_scr**2) / (2 * d_scr * R1_scr), -1.0, 1.0)
            term2_arg = np.clip((d_scr**2 + R2_scr**2 - R1_scr**2) / (2 * d_scr * R2_scr), -1.0, 1.0)
            a1 = R1_scr**2 * np.arccos(term1_arg)
            a2 = R2_scr**2 * np.arccos(term2_arg)
            s = (R1_scr + R2_scr + d_scr) / 2
            term3 = 2 * np.sqrt( np.clip(s * (s - R1_scr) * (s - R2_scr) * (s - d_scr), 0, np.inf) )
            intersection_area = a1 + a2 - term3
        except Exception:
            return total_luminosity
        if intersection_area <= 0: return total_luminosity
        L_loss = 0.0
        if z1 > z2:
            if R2_scr > 0:
                L_loss = L2 * (intersection_area / (np.pi * R2_scr**2))
        elif z2 > z1:
            if R1_scr > 0:
                L_loss = L1 * (intersection_area / (np.pi * R1_scr**2))
        if d_scr <= np.abs(R1_scr - R2_scr):
            if z1 > z2 and R1_scr > R2_scr:
                L_loss = L2
            elif z2 > z1 and R2_scr > R1_scr:
                L_loss = L1
        return total_luminosity - L_loss

    # -----------------------
    # main binary PN sim
    # -----------------------
    pygame.display.set_caption("Binary Star System Simulator (PN Approximation)")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font_small = pygame.font.SysFont(None, 22)
    font_large = pygame.font.SysFont(None, 26)

    stars_bg = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(180)]

    star1 = Star(mass_ratio=1.0, temp=6200)
    star2 = Star(mass_ratio=0.8, temp=5200)

    separation_pixels = 400
    r_total = separation_pixels * METERS_PER_PIXEL
    M_stars = star1.mass + star2.mass
    v_orb_newton = np.sqrt(G * M_stars / r_total)

    r1_px = separation_pixels * (star2.mass / M_stars)
    r2_px = separation_pixels * (star1.mass / M_stars)
    star1.pos = np.array([r1_px, 0.0, 0.0])
    star2.pos = np.array([-r2_px, 0.0, 0.0])

    v1_init = v_orb_newton * (star2.mass / M_stars)
    v2_init = v_orb_newton * (star1.mass / M_stars)
    star1.vel = np.array([0.0, v1_init, 0.0])
    star2.vel = np.array([0.0, -v2_init, 0.0])

    ui_margin_x = 30
    ui_start_y = HEIGHT - UI_PANEL_HEIGHT + 10

    def get_ui_rect(col, row, w, h=30):
        x = ui_margin_x + col * UI_COL_GAP
        y = ui_start_y + row * UI_ROW_HEIGHT
        return (x, y, w, h)

    start_button = Button(rect=get_ui_rect(0, 0, 100), label="Start")
    time_scale_slider_rect = (ui_margin_x + 150, ui_start_y + 18, 250, 12)
    time_scale_slider = Slider(rect=time_scale_slider_rect, min_value=1.0e5, max_value=1.0e8, value=5.0e6, label="Time Scale (x)", value_format=lambda v: f"{v:.1e}")

    star1_mass_input = InputBox(rect=get_ui_rect(0, 1, 100), value="1.0", label="M1 (Msun)")
    star1_temp_slider_rect = (ui_margin_x + 150, ui_start_y + 1 * UI_ROW_HEIGHT + 18, 250, 12)
    star1_temp_slider = Slider(rect=star1_temp_slider_rect, min_value=3000, max_value=30000, value=star1.temperature, label="T1 (K)", value_format=lambda v: f"{int(v)} K")

    star2_mass_input = InputBox(rect=get_ui_rect(0, 2, 100), value="0.8", label="M2 (Msun)")
    star2_temp_slider_rect = (ui_margin_x + 150, ui_start_y + 2 * UI_ROW_HEIGHT + 18, 250, 12)
    star2_temp_slider = Slider(rect=star2_temp_slider_rect, min_value=3000, max_value=30000, value=star2.temperature, label="T2 (K)", value_format=lambda v: f"{int(v)} K")

    inc_input = InputBox(rect=get_ui_rect(0, 3, 80), value="90.0", label="i (deg)")
    Omega_input = InputBox(rect=get_ui_rect(1, 3, 80), value="0.0", label="Ω (deg)")
    omega_input = InputBox(rect=get_ui_rect(2, 3, 80), value="0.0", label="ω (deg)")
    sep_slider_rect = (ui_margin_x + 3 * UI_COL_GAP, ui_start_y + 0 * UI_ROW_HEIGHT + 18, 250, 12)
    sep_slider = Slider(rect=sep_slider_rect, min_value=100, max_value=700, value=separation_pixels, label="Separation (px)", value_format=lambda v: f"{int(v)} px")

    light_curve = []
    MAX_CURVE_POINTS = 500
    L_max_recorded = star1.get_luminosity() + star2.get_luminosity()
    camera_distance = 1500.0

    running = True
    while running:
        time_scale = time_scale_slider.value
        dt_sim = clock.tick(FPS) / 1000.0 * time_scale

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                running = False

            on_start_stop = lambda: (
                setattr(start_button, 'active', not start_button.active),
                setattr(start_button, 'label', 'Pause' if start_button.active else 'Start'),
                star1.trail.clear(), star2.trail.clear(), light_curve.clear()
            )
            start_button.handle_event(ev, on_click=on_start_stop)
            time_scale_slider.handle_event(ev)
            star1_mass_input.handle_event(ev)
            star2_mass_input.handle_event(ev)
            star1_temp_slider.handle_event(ev)
            star2_temp_slider.handle_event(ev)
            inc_input.handle_event(ev)
            Omega_input.handle_event(ev)
            omega_input.handle_event(ev)
            sep_slider.handle_event(ev)

        m1_ratio = np.clip(star1_mass_input.get_value(), 0.01, np.inf)
        m2_ratio = np.clip(star2_mass_input.get_value(), 0.01, np.inf)

        star1.update_properties(m1_ratio, int(star1_temp_slider.value))
        star2.update_properties(m2_ratio, int(star2_temp_slider.value))

        inc = np.radians(np.clip(inc_input.get_value(), 0, 90))
        Omega = np.radians(Omega_input.get_value())
        omega = np.radians(omega_input.get_value())

        separation_pixels = sep_slider.value

        if start_button.active:
            a1 = get_acceleration(star1.pos, star1.vel, star1.mass, star1, star2)
            a2 = get_acceleration(star2.pos, star2.vel, star2.mass, star1, star2)

            star1.vel += a1 * dt_sim
            star2.vel += a2 * dt_sim

            star1.pos += star1.vel * dt_sim / METERS_PER_PIXEL
            star2.pos += star2.vel * dt_sim / METERS_PER_PIXEL

            M_total = star1.mass + star2.mass
            com_pos = (star1.pos * star1.mass + star2.pos * star2.mass) / M_total
            star1.pos -= com_pos
            star2.pos -= com_pos

            total_momentum = (star1.vel * star1.mass + star2.vel * star2.mass)
            v_com = total_momentum / M_total
            star1.vel -= v_com
            star2.vel -= v_com

            if not np.isfinite(star1.pos).all() or not np.isfinite(star2.pos).all():
                on_start_stop()
        else:
            r_total = separation_pixels * METERS_PER_PIXEL
            M_stars = star1.mass + star2.mass
            v_orb_newton = np.sqrt(G * M_stars / r_total)

            r1_px = separation_pixels * (star2.mass / M_stars)
            r2_px = separation_pixels * (star1.mass / M_stars)
            star1.pos = np.array([r1_px, 0.0, 0.0])
            star2.pos = np.array([-r2_px, 0.0, 0.0])

            v1_init = v_orb_newton * (star2.mass / M_stars)
            v2_init = v_orb_newton * (star1.mass / M_stars)
            star1.vel = np.array([0.0, v1_init, 0.0])
            star2.vel = np.array([0.0, -v2_init, 0.0])

        cosw, sinw = np.cos(omega), np.sin(omega)
        cosi, sini = np.cos(inc), np.sin(inc)
        cosO, sinO = np.cos(Omega), np.sin(Omega)

        def project_pos(pos, current_camera_distance):
            x1, y1, z1 = pos[0], pos[1], pos[2]

            x_rot = cosw * x1 - sinw * y1
            y_rot = sinw * x1 + cosw * y1
            y_inc = cosi * y_rot - sini * z1
            z_inc = sini * y_rot + cosi * z1
            x3 = cosO * x_rot - sinO * y_inc
            y3 = sinO * x_rot + cosO * y_inc
            z3 = z_inc

            perspective = current_camera_distance / (current_camera_distance + z3)
            proj_x = CENTER_X + x3 * perspective
            proj_y = CENTER_Y + y3 * perspective

            return np.array([proj_x, proj_y, z3])

        s1_proj_no_zoom = project_pos(star1.pos, 1500.0)
        s2_proj_no_zoom = project_pos(star2.pos, 1500.0)

        max_dist_from_center = max(
            np.linalg.norm(s1_proj_no_zoom[:2] - np.array([CENTER_X, CENTER_Y])),
            np.linalg.norm(s2_proj_no_zoom[:2] - np.array([CENTER_X, CENTER_Y]))
        )
        screen_half_size = min(CENTER_X, CENTER_Y)

        if max_dist_from_center > screen_half_size * 0.9:
            ratio = max_dist_from_center / (screen_half_size * 0.8)
            camera_distance = max(100.0, camera_distance * 1.01 * ratio)
        else:
            camera_distance = max(100.0, camera_distance * 0.999)
        camera_distance = clamp(camera_distance, 100.0, 10000.0)

        s1_proj = project_pos(star1.pos, camera_distance)
        s2_proj = project_pos(star2.pos, camera_distance)

        if start_button.active:
            if np.isfinite(s1_proj).all(): star1.trail.append((int(s1_proj[0]), int(s1_proj[1])))
            if np.isfinite(s2_proj).all(): star2.trail.append((int(s2_proj[0]), int(s2_proj[1])))

            for obj in [star1, star2]:
                if len(obj.trail) > MAX_TRAIL_POINTS:
                    obj.trail.pop(0)

        r1_scr = s1_proj[:2]
        r2_scr = s2_proj[:2]
        R1_scr = star1.get_draw_radius()
        R2_scr = star2.get_draw_radius()
        L1, L2 = star1.get_luminosity(), star2.get_luminosity()
        current_L = calculate_occultation(r1_scr, r2_scr, R1_scr, R2_scr, L1, L2, s1_proj[2], s2_proj[2])

        if start_button.active:
            light_curve.append(current_L)
            if len(light_curve) > MAX_CURVE_POINTS:
                light_curve.pop(0)

        screen.fill(BLACK)
        for sx, sy in stars_bg:
            screen.set_at((sx, sy), WHITE)

        for obj in [star1, star2]:
            if len(obj.trail) > 1:
                valid_trail = [(x, y) for x, y in obj.trail if np.isfinite(x) and np.isfinite(y)]
                if len(valid_trail) > 1:
                    pygame.draw.lines(screen, obj.color, False, valid_trail, 1)

        draw_list = [(s1_proj, star1), (s2_proj, star2)]
        draw_list.sort(key=lambda x: x[0][2])

        for proj_pos, obj in draw_list:
            radius = obj.get_draw_radius()
            color = obj.color
            if np.isfinite(proj_pos).all():
                pygame.draw.circle(screen, color, (int(proj_pos[0]), int(proj_pos[1])), radius)
                pygame.draw.circle(screen, WHITE, (int(proj_pos[0]), int(proj_pos[1])), radius, 1)

        pygame.draw.line(screen, RED, (CENTER_X - 8, CENTER_Y), (CENTER_X + 8, CENTER_Y), 2)
        pygame.draw.line(screen, RED, (CENTER_X, CENTER_Y - 8), (CENTER_X, CENTER_Y + 8), 2)

        pygame.draw.rect(screen, GRAPH_BG, (GRAPH_X, GRAPH_Y, GRAPH_WIDTH, GRAPH_HEIGHT), border_radius=5)
        title_txt = font_large.render("Observed Luminosity (Light Curve)", True, WHITE)
        screen.blit(title_txt, (GRAPH_X + 10, GRAPH_Y + 5))

        if light_curve:
            current_max_L = np.max(light_curve)
            if current_max_L > L_max_recorded: L_max_recorded = current_max_L
            L_min = np.min(light_curve)
            L_range = max(1.0, L_max_recorded - L_min)
            pts = []
            for i, L in enumerate(light_curve):
                x = GRAPH_X + 10 + i * (GRAPH_WIDTH - 20) / MAX_CURVE_POINTS
                norm_L = (L - L_min) / L_range
                y = GRAPH_Y + GRAPH_HEIGHT - 10 - np.clip(norm_L, 0.0, 1.0) * (GRAPH_HEIGHT - 20)
                pts.append((int(x), int(y)))

            if len(pts) > 1:
                pygame.draw.lines(screen, (100, 255, 100), False, pts, 2)

            curr_ratio = current_L / L_max_recorded
            curr_txt = font_small.render(f"L/Lmax: {curr_ratio:.4f}", True, (100, 255, 100))
            screen.blit(curr_txt, (GRAPH_X + GRAPH_WIDTH - curr_txt.get_width() - 10, GRAPH_Y + 5))

        r_current = np.linalg.norm(star1.pos - star2.pos) * METERS_PER_PIXEL

        hud_lines = [
            f"Mode: Post-Newtonian Binary System",
            f"M1: {star1.mass/MSUN:.2f} Msun, T1: {star1.temperature} K",
            f"M2: {star2.mass/MSUN:.2f} Msun, T2: {star2.temperature} K",
            f"Separation (Stars): {r_current:.2e} m ({r_current/METERS_PER_PIXEL:.1f} px)",
            f"Camera Dist: {camera_distance:.1f}x (Auto-Zoom)",
            f"Time Scale: x {time_scale:.1e}",
        ]
        hud_x, hud_y = 10, 10
        hud_w = 600
        hud_h = 15 + len(hud_lines) * HUD_LINE_HEIGHT
        hud_surface = pygame.Surface((hud_w, hud_h), pygame.SRCALPHA)
        hud_surface.fill((20, 20, 20, 180))
        screen.blit(hud_surface, (hud_x, hud_y))
        for idx, line in enumerate(hud_lines):
            txt = font_small.render(line, True, WHITE)
            screen.blit(txt, (hud_x + 10, hud_y + 5 + idx * HUD_LINE_HEIGHT))

        ui_panel_rect = pygame.Rect(0, HEIGHT - UI_PANEL_HEIGHT, WIDTH, UI_PANEL_HEIGHT)
        pygame.draw.rect(screen, UI_BG, ui_panel_rect)

        start_button.draw(screen, font_large)
        star1_mass_input.draw(screen, font_small)
        star2_mass_input.draw(screen, font_small)
        inc_input.draw(screen, font_small)

        time_scale_slider.draw(screen, font_small)
        star1_temp_slider.draw(screen, font_small)
        star2_temp_slider.draw(screen, font_small)
        Omega_input.draw(screen, font_small)

        sep_slider.draw(screen, font_small)
        omega_input.draw(screen, font_small)

        pygame.display.flip()

    return

# ---------------------------------------------------
# Run menu
# ---------------------------------------------------
if __name__ == "__main__":
    main_menu()

if __name__ == "__main__":
    asyncio.run(main())
