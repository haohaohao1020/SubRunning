import pygame
import random
from config.settings import *

class Cloud:
    def __init__(self):
        self.reset()
        self.y = random.randint(50, 200)
    
    def reset(self):
        self.x = SCREEN_WIDTH + random.randint(0, 100)
        self.y = random.randint(30, 180)
        self.width = random.randint(60, 120)
        self.height = random.randint(30, 50)
        self.speed = random.uniform(0.3, 0.8)
    
    def update(self, speed_factor):
        self.x -= self.speed * speed_factor
        if self.x + self.width < 0:
            self.reset()
    
    def draw(self, screen):
        color = (255, 255, 255)
        pygame.draw.ellipse(screen, color, (self.x, self.y, self.width, self.height))
        pygame.draw.ellipse(screen, color, (self.x + self.width//4, self.y - 10, self.width//2, self.height//2 + 15))
        pygame.draw.ellipse(screen, color, (self.x + self.width//2, self.y - 5, self.width//3, self.height//2 + 10))

class Building:
    def __init__(self, x_pos=None):
        self.width = random.randint(40, 80)
        self.height = random.randint(100, 250)
        self.x = x_pos if x_pos is not None else random.randint(0, SCREEN_WIDTH)
        self.y = GROUND_Y - self.height - 50
        self.color = random.choice([(100, 100, 120), (80, 90, 110), (120, 110, 100)])
        self.window_color = (200, 220, 255)
    
    def update(self, speed):
        self.x -= speed * 0.4
        if self.x + self.width < 0:
            self.x = SCREEN_WIDTH + random.randint(20, 50)
            self.width = random.randint(40, 80)
            self.height = random.randint(100, 250)
            self.y = GROUND_Y - self.height - 50
            self.color = random.choice([(100, 100, 120), (80, 90, 110), (120, 110, 100)])
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        for wy in range(10, self.height - 20, 30):
            for wx in range(8, self.width - 12, 18):
                if random.random() > 0.3:
                    pygame.draw.rect(screen, self.window_color, (self.x + wx, self.y + wy, 10, 15))

class StationElement:
    def __init__(self, element_type, x_pos):
        self.type = element_type
        self.x = x_pos
        self.y = GROUND_Y - 60
        
        if element_type == 'lamp':
            self.width = 10
            self.height = 80
        elif element_type == 'billboard':
            self.width = 60
            self.height = 40
            self.y = GROUND_Y - 100
        elif element_type == 'wall':
            self.width = 80
            self.height = 50
        else:
            self.width = 30
            self.height = 40
    
    def update(self, speed):
        self.x -= speed * 0.7
        return self.x + self.width > 0
    
    def draw(self, screen):
        if self.type == 'lamp':
            pygame.draw.rect(screen, (70, 70, 70), (self.x, self.y, self.width, self.height))
            pygame.draw.circle(screen, YELLOW, (self.x + self.width//2, self.y), 15)
        elif self.type == 'billboard':
            pygame.draw.rect(screen, (200, 200, 200), (self.x, self.y, self.width, self.height))
            pygame.draw.rect(screen, (50, 150, 255), (self.x + 5, self.y + 5, self.width - 10, self.height - 10))
        elif self.type == 'wall':
            pygame.draw.rect(screen, (150, 140, 130), (self.x, self.y, self.width, self.height))
            for i in range(5):
                pygame.draw.line(screen, (100, 90, 80), (self.x, self.y + i * 10), (self.x + self.width, self.y + i * 10 + 5), 2)

class Track:
    def __init__(self):
        self.offset = 0
        self.rail_pattern = []
        for i in range(0, SCREEN_HEIGHT + 100, 30):
            self.rail_pattern.append(i)
    
    def update(self, speed):
        self.offset = (self.offset + speed) % 30
    
    def draw(self, screen, is_tunnel):
        ground_color = (60, 60, 70) if is_tunnel else (100, 90, 80)
        pygame.draw.rect(screen, ground_color, (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y))
        
        rail_color = (150, 150, 160) if is_tunnel else (180, 180, 190)
        for track_x in TRACK_POSITIONS:
            pygame.draw.rect(screen, rail_color, (track_x - 3, GROUND_Y, 6, SCREEN_HEIGHT - GROUND_Y))
        
        tie_color = (80, 70, 60) if is_tunnel else (100, 80, 60)
        for y_pos in self.rail_pattern:
            actual_y = GROUND_Y + y_pos + self.offset
            if actual_y < SCREEN_HEIGHT:
                pygame.draw.rect(screen, tie_color, (20, actual_y, SCREEN_WIDTH - 40, 8))
        
        for i in range(TRACK_COUNT):
            x = i * TRACK_WIDTH + TRACK_WIDTH // 2
            pygame.draw.line(screen, WHITE, (x, GROUND_Y), (x, GROUND_Y + 30), 3)

class Background:
    def __init__(self):
        self.clouds = [Cloud() for _ in range(5)]
        for i, cloud in enumerate(self.clouds):
            cloud.x = random.randint(0, SCREEN_WIDTH)
        
        self.buildings = []
        for i in range(6):
            self.buildings.append(Building(i * 100))
        
        self.station_elements = []
        self._init_station_elements()
        
        self.track = Track()
        self.is_tunnel = False
        self.tunnel_timer = 0
        self.tunnel_duration = 0
    
    def _init_station_elements(self):
        types = ['lamp', 'billboard', 'wall']
        for i in range(4):
            self.station_elements.append(StationElement(random.choice(types), i * 150 + 50))
    
    def update(self, speed):
        speed_factor = speed / INITIAL_SPEED
        
        for cloud in self.clouds:
            cloud.update(speed_factor)
        
        for building in self.buildings:
            building.update(speed)
        
        new_elements = []
        for elem in self.station_elements:
            if elem.update(speed):
                new_elements.append(elem)
            else:
                types = ['lamp', 'billboard', 'wall']
                new_elements.append(StationElement(random.choice(types), SCREEN_WIDTH + 50))
        self.station_elements = new_elements
        
        self.track.update(speed)
        
        self.tunnel_timer += 1
        if self.tunnel_timer > 600:
            if not self.is_tunnel:
                if random.random() < 0.002:
                    self.is_tunnel = True
                    self.tunnel_duration = random.randint(300, 600)
            else:
                self.tunnel_duration -= 1
                if self.tunnel_duration <= 0:
                    self.is_tunnel = False
                    self.tunnel_timer = 0
    
    def draw(self, screen):
        if self.is_tunnel:
            sky_color = (30, 30, 50)
        else:
            sky_color = SKY_BLUE
        pygame.draw.rect(screen, sky_color, (0, 0, SCREEN_WIDTH, GROUND_Y))
        
        if not self.is_tunnel:
            for building in self.buildings:
                building.draw(screen)
            
            for cloud in self.clouds:
                cloud.draw(screen)
        
        midground_color = (70, 70, 90) if self.is_tunnel else (180, 180, 180)
        pygame.draw.rect(screen, midground_color, (0, GROUND_Y - 70, SCREEN_WIDTH, 70))
        
        for elem in self.station_elements:
            elem.draw(screen)
        
        self.track.draw(screen, self.is_tunnel)
        
        if self.is_tunnel:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            screen.blit(overlay, (0, 0))
