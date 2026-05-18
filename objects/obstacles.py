import pygame
import random
from config.settings import *
from utils.helpers import resource_manager

class Obstacle:
    def __init__(self, track, obstacle_type=None):
        self.track = track
        self.x = TRACK_POSITIONS[track]
        self.y = -100
        
        if obstacle_type is None:
            obstacle_type = random.choice(['barrier', 'box', 'hydrant', 'pillar'])
        self.type = obstacle_type
        
        self._set_dimensions()
        self.image = resource_manager.load_image('obstacle', self.width, self.height, self.color)
    
    def _set_dimensions(self):
        if self.type == 'barrier':
            self.width = 80
            self.height = 40
            self.color = (200, 100, 100)
        elif self.type == 'box':
            self.width = 50
            self.height = 50
            self.color = (150, 100, 50)
        elif self.type == 'hydrant':
            self.width = 35
            self.height = 55
            self.color = (255, 50, 50)
        elif self.type == 'pillar':
            self.width = 40
            self.height = 60
            self.color = (120, 120, 120)
        else:
            self.width = 50
            self.height = 50
            self.color = GRAY
    
    def update(self, speed):
        self.y += speed
        return self.y < SCREEN_HEIGHT + 100
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def is_jumpable(self):
        return True
    
    def is_crouchable(self):
        return False
    
    def draw(self, screen):
        rect = self.get_rect()
        
        if self.type == 'barrier':
            pygame.draw.rect(screen, (200, 200, 200), rect, border_radius=3)
            for i in range(0, self.width, 20):
                color = RED if i % 40 == 0 else WHITE
                pygame.draw.rect(screen, color, (rect.x + i, rect.y, 10, self.height))
        elif self.type == 'box':
            pygame.draw.rect(screen, self.color, rect, border_radius=5)
            pygame.draw.rect(screen, (180, 130, 80), (rect.x + 5, rect.y + 5, self.width - 10, self.height - 10), border_radius=3)
            pygame.draw.line(screen, (100, 70, 30), (rect.x + 10, rect.y + self.height//2), 
                            (rect.x + self.width - 10, rect.y + self.height//2), 3)
        elif self.type == 'hydrant':
            pygame.draw.rect(screen, RED, (rect.x + 10, rect.y + 15, self.width - 20, self.height - 15), border_radius=5)
            pygame.draw.rect(screen, (200, 0, 0), (rect.x + 5, rect.y, self.width - 10, 20), border_radius=5)
            pygame.draw.rect(screen, (150, 0, 0), (rect.x, rect.y + 20, self.width, 10))
        elif self.type == 'pillar':
            pygame.draw.rect(screen, (100, 100, 100), rect, border_radius=3)
            pygame.draw.rect(screen, (130, 130, 130), (rect.x + 5, rect.y + 5, self.width - 10, self.height - 10), border_radius=2)

class Train:
    def __init__(self, track):
        self.track = track
        self.x = TRACK_POSITIONS[track]
        self.y = -200
        self.width = TRACK_WIDTH - 20
        self.height = 150
        self.color = (200, 50, 50)
    
    def update(self, speed):
        self.y += speed * 1.2
        return self.y < SCREEN_HEIGHT + 200
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def is_jumpable(self):
        return False
    
    def is_crouchable(self):
        return False
    
    def draw(self, screen):
        rect = self.get_rect()
        
        pygame.draw.rect(screen, (200, 50, 50), rect, border_radius=10)
        pygame.draw.rect(screen, (180, 40, 40), (rect.x + 5, rect.y + 5, self.width - 10, self.height - 10), border_radius=8)
        
        window_width = self.width // 5
        window_height = self.height // 3
        for i in range(4):
            wx = rect.x + 10 + i * (window_width + 5)
            pygame.draw.rect(screen, (100, 200, 255), (wx, rect.y + self.height//4, window_width, window_height), border_radius=3)
        
        pygame.draw.rect(screen, YELLOW, (self.x - 15, rect.y + 10, 30, 15))
        pygame.draw.rect(screen, (80, 80, 80), (rect.x, rect.y + self.height - 15, self.width, 15))
        
        for i in range(2):
            wheel_x = rect.x + 20 + i * (self.width - 40)
            pygame.draw.circle(screen, (50, 50, 50), (wheel_x, rect.y + self.height - 10), 12)
            pygame.draw.circle(screen, (70, 70, 70), (wheel_x, rect.y + self.height - 10), 8)

class Beam:
    def __init__(self, track):
        self.track = track
        self.x = TRACK_POSITIONS[track]
        self.y = -100
        self.width = TRACK_WIDTH - 30
        self.height = 30
        self.ground_height = 50
    
    def update(self, speed):
        self.y += speed
        return self.y < SCREEN_HEIGHT + 100
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def get_ground_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y + self.height, self.width, self.ground_height)
    
    def is_jumpable(self):
        return False
    
    def is_crouchable(self):
        return True
    
    def draw(self, screen):
        rect = self.get_rect()
        ground_rect = self.get_ground_rect()
        
        pygame.draw.rect(screen, (100, 100, 100), ground_rect)
        pygame.draw.rect(screen, (150, 150, 150), rect, border_radius=5)
        
        for i in range(0, self.width, 30):
            pygame.draw.line(screen, (120, 120, 120), (rect.x + i, rect.y), (rect.x + i, rect.y + self.height), 2)
        
        sign_x = self.x
        sign_y = self.y - 20
        pygame.draw.rect(screen, (255, 200, 0), (sign_x - 20, sign_y - 10, 40, 20))
        font = get_font(FONT_SMALL)
        text = font.render("!", True, BLACK)
        screen.blit(text, (sign_x - text.get_width()//2, sign_y - text.get_height()//2))

class ObstacleManager:
    def __init__(self):
        self.obstacles = []
        self.spawn_timer = 0
        self.last_obstacle_track = -1
    
    def update(self, speed):
        self.spawn_timer += 1
        
        spawn_rate = max(30, 60 - speed * 2)
        if self.spawn_timer >= spawn_rate:
            self.spawn_timer = 0
            self._spawn_obstacle(speed)
        
        self.obstacles = [obs for obs in self.obstacles if obs.update(speed)]
    
    def _spawn_obstacle(self, speed):
        available_tracks = [t for t in range(TRACK_COUNT) if t != self.last_obstacle_track]
        if not available_tracks:
            available_tracks = list(range(TRACK_COUNT))
        
        track = random.choice(available_tracks)
        self.last_obstacle_track = track
        
        obstacle_type = random.choices(
            ['obstacle', 'train', 'beam'],
            weights=[0.5, 0.3, 0.2]
        )[0]
        
        if obstacle_type == 'train':
            self.obstacles.append(Train(track))
        elif obstacle_type == 'beam':
            self.obstacles.append(Beam(track))
        else:
            self.obstacles.append(Obstacle(track))
    
    def check_collision(self, player):
        player_rect = player.get_rect()
        
        for obs in self.obstacles:
            if obs.track != player.track:
                continue
            
            if player.is_invincible():
                continue
            
            obs_rect = obs.get_rect()
            
            if isinstance(obs, Beam):
                if not player.is_crouching:
                    if player_rect.colliderect(obs_rect):
                        return True, obs
                ground_rect = obs.get_ground_rect()
                if player_rect.colliderect(ground_rect):
                    return True, obs
            else:
                if player_rect.colliderect(obs_rect):
                    if obs.is_jumpable() and player.is_jumping and player.velocity_y > 0:
                        continue
                    return True, obs
        
        return False, None
    
    def draw(self, screen):
        for obs in self.obstacles:
            obs.draw(screen)
    
    def clear(self):
        self.obstacles = []
        self.spawn_timer = 0
