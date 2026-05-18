import pygame
import random
import os
from config.settings import *

class ResourceManager:
    def __init__(self):
        self.images = {}
        self.sounds = {}
        self._create_dummy_sounds()
    
    def _create_dummy_sounds(self):
        sample_rate = 44100
        duration = 0.1
        num_samples = int(sample_rate * duration)
        
        silent_sound = pygame.mixer.Sound(buffer=bytes([0] * (num_samples * 2)))
        self.sounds['jump'] = silent_sound
        self.sounds['coin'] = silent_sound
        self.sounds['powerup'] = silent_sound
        self.sounds['hit'] = silent_sound
        self.sounds['gameover'] = silent_sound
    
    def load_image(self, name, width, height, color):
        key = f"{name}_{width}_{height}"
        if key not in self.images:
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            self._draw_shape(surface, name, color, width, height)
            self.images[key] = surface
        return self.images[key]
    
    def _draw_shape(self, surface, name, color, width, height):
        if name == 'player':
            self._draw_player(surface, color, width, height)
        elif name == 'coin':
            self._draw_coin(surface, width, height)
        elif name == 'train':
            self._draw_train(surface, width, height)
        elif name == 'obstacle':
            self._draw_obstacle(surface, color, width, height)
        elif name == 'item':
            self._draw_item(surface, color, width, height)
    
    def _draw_player(self, surface, color, width, height):
        pygame.draw.ellipse(surface, (50, 100, 200), (5, height//4, width-10, height//2))
        pygame.draw.circle(surface, (255, 200, 150), (width//2, height//6), width//3)
        pygame.draw.rect(surface, (80, 60, 40), (width//4, 0, width//2, height//8))
        eye_y = height//6 - 5
        pygame.draw.circle(surface, BLACK, (width//2 - 6, eye_y), 3)
        pygame.draw.circle(surface, BLACK, (width//2 + 6, eye_y), 3)
        leg_width = width//4
        leg_height = height//3
        pygame.draw.rect(surface, (40, 40, 150), (width//4 - leg_width//2, height*3//4, leg_width, leg_height))
        pygame.draw.rect(surface, (40, 40, 150), (width*3//4 - leg_width//2, height*3//4, leg_width, leg_height))
    
    def _draw_coin(self, surface, width, height):
        center = (width//2, height//2)
        radius = min(width, height) // 2 - 2
        pygame.draw.circle(surface, YELLOW, center, radius)
        pygame.draw.circle(surface, (200, 180, 0), center, radius - 4)
        pygame.draw.circle(surface, (255, 255, 150), (center[0] - 3, center[1] - 3), radius//3)
    
    def _draw_train(self, surface, width, height):
        pygame.draw.rect(surface, (200, 50, 50), (0, 0, width, height), border_radius=10)
        pygame.draw.rect(surface, (180, 40, 40), (5, 5, width-10, height-10), border_radius=8)
        window_width = width // 5
        window_height = height // 3
        for i in range(4):
            wx = 10 + i * (window_width + 5)
            pygame.draw.rect(surface, (100, 200, 255), (wx, height//4, window_width, window_height), border_radius=3)
        pygame.draw.rect(surface, (255, 255, 0), (width//2 - 15, 10, 30, 15))
        pygame.draw.rect(surface, (100, 100, 100), (0, height - 15, width, 15))
    
    def _draw_obstacle(self, surface, color, width, height):
        pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=5)
        pygame.draw.rect(surface, tuple(max(0, c-30) for c in color), (3, 3, width-6, height-6), border_radius=3)
        if 'barrier' in str(color):
            for i in range(0, width, 20):
                pygame.draw.rect(surface, RED if i%40 == 0 else WHITE, (i, 0, 10, height))
    
    def _draw_item(self, surface, color, width, height):
        pygame.draw.rect(surface, color, (5, 5, width-10, height-10), border_radius=10)
        pygame.draw.rect(surface, tuple(min(255, c+50) for c in color), (8, 8, width-16, height-16), border_radius=7)
        pygame.draw.rect(surface, WHITE, (width//2 - 8, height//2 - 8, 16, 16), border_radius=4)

resource_manager = ResourceManager()

class SaveManager:
    @staticmethod
    def save(high_score, total_coins):
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                f.write(f"{high_score}\n{total_coins}")
        except:
            pass
    
    @staticmethod
    def load():
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if len(lines) >= 2:
                        return int(lines[0].strip()), int(lines[1].strip())
            except:
                pass
        return 0, 0

class Particle:
    def __init__(self, x, y, color, speed_x, speed_y, size, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.speed_x = speed_x
        self.speed_y = speed_y
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
    
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += 0.1
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, screen):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        if alpha > 0:
            s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), self.size)
            screen.blit(s, (self.x - self.size, self.y - self.size))

class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def emit(self, x, y, color, count=10, spread=5):
        for _ in range(count):
            speed_x = random.uniform(-spread, spread)
            speed_y = random.uniform(-spread, spread)
            size = random.randint(2, 6)
            lifetime = random.randint(20, 40)
            self.particles.append(Particle(x, y, color, speed_x, speed_y, size, lifetime))
    
    def update(self):
        self.particles = [p for p in self.particles if p.update()]
    
    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)

particle_system = ParticleSystem()

class Button:
    def __init__(self, x, y, width, height, text, color=BLUE, hover_color=CYAN, text_color=WHITE, font_size=FONT_MEDIUM):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = get_font(font_size)
        self.hovered = False
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered and event.button == 1:
                return True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return True
        return False
    
    def draw(self, screen):
        current_color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=15)
        pygame.draw.rect(screen, WHITE, self.rect, 3, border_radius=15)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
