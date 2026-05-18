import pygame
import random
import math
from config.settings import *
from utils.helpers import resource_manager, particle_system

class Coin:
    def __init__(self, track, y_pos=None):
        self.track = track
        self.x = TRACK_POSITIONS[track]
        self.y = y_pos if y_pos is not None else -50
        self.size = COIN_SIZE
        self.collected = False
        self.rotation_angle = 0
        self.float_offset = 0
        self.float_timer = 0
    
    def update(self, speed):
        self.y += speed
        self.rotation_angle += 5
        self.float_timer += 0.1
        self.float_offset = math.sin(self.float_timer) * 5
        return self.y < SCREEN_HEIGHT + 100 and not self.collected
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size//2, self.y + self.float_offset, self.size, self.size)
    
    def collect(self):
        self.collected = True
        particle_system.emit(self.x, self.y, YELLOW, 20, 8)
    
    def draw(self, screen):
        draw_y = self.y + self.float_offset
        center = (self.x, draw_y + self.size//2)
        radius = self.size // 2
        
        scale = abs(math.cos(math.radians(self.rotation_angle)))
        width = int(radius * 2 * scale)
        
        if width > 2:
            rect = pygame.Rect(self.x - width//2, draw_y, width, self.size)
            pygame.draw.ellipse(screen, YELLOW, rect)
            inner_rect = pygame.Rect(self.x - max(1, width//2 - 3), draw_y + 3, max(2, width - 6), self.size - 6)
            pygame.draw.ellipse(screen, (220, 190, 0), inner_rect)
        
        pygame.draw.circle(screen, (255, 255, 200), (self.x - 5, draw_y + self.size//2 - 5), 4)

class PowerUp:
    def __init__(self, track, powerup_type=None):
        self.track = track
        self.x = TRACK_POSITIONS[track]
        self.y = -50
        self.width = 50
        self.height = 50
        self.collected = False
        self.bob_timer = 0
        
        if powerup_type is None:
            powerup_type = random.choice(['magnet', 'shield', 'shoes', 'jetpack', 'double_score', 'hoverboard'])
        self.type = powerup_type
        self._set_color()
    
    def _set_color(self):
        if self.type == 'magnet':
            self.color = PURPLE
        elif self.type == 'shield':
            self.color = CYAN
        elif self.type == 'shoes':
            self.color = GREEN
        elif self.type == 'jetpack':
            self.color = ORANGE
        elif self.type == 'double_score':
            self.color = YELLOW
        elif self.type == 'hoverboard':
            self.color = PINK
        else:
            self.color = WHITE
    
    def update(self, speed):
        self.y += speed
        self.bob_timer += 0.1
        return self.y < SCREEN_HEIGHT + 100 and not self.collected
    
    def get_rect(self):
        bob_offset = math.sin(self.bob_timer) * 5
        return pygame.Rect(self.x - self.width//2, self.y + bob_offset, self.width, self.height)
    
    def collect(self):
        self.collected = True
        particle_system.emit(self.x, self.y, self.color, 25, 10)
    
    def apply(self, player):
        if self.type == 'magnet':
            player.activate_magnet(MAGNET_DURATION)
        elif self.type == 'shield':
            player.activate_shield(SHIELD_DURATION)
        elif self.type == 'shoes':
            player.activate_shoes(SHOES_DURATION)
        elif self.type == 'jetpack':
            player.activate_jetpack(JETPACK_DURATION)
        elif self.type == 'double_score':
            player.activate_double_score(DOUBLE_SCORE_DURATION)
        elif self.type == 'hoverboard':
            player.activate_hoverboard_item(HOVERBOARD_DURATION)
    
    def draw(self, screen):
        rect = self.get_rect()
        
        pygame.draw.rect(screen, self.color, rect, border_radius=10)
        pygame.draw.rect(screen, tuple(min(255, c + 50) for c in self.color), 
                        (rect.x + 5, rect.y + 5, self.width - 10, self.height - 10), border_radius=7)
        
        font = get_font(FONT_SMALL)
        symbol = ""
        if self.type == 'magnet':
            symbol = "M"
        elif self.type == 'shield':
            symbol = "S"
        elif self.type == 'shoes':
            symbol = "J"
        elif self.type == 'jetpack':
            symbol = "F"
        elif self.type == 'double_score':
            symbol = "2X"
        elif self.type == 'hoverboard':
            symbol = "H"
        
        text = font.render(symbol, True, BLACK)
        screen.blit(text, (self.x - text.get_width()//2, self.y + self.height//2 - text.get_height()//2))

class ItemManager:
    def __init__(self):
        self.coins = []
        self.powerups = []
        self.coin_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.last_coin_track = -1
    
    def update(self, speed, player):
        self.coin_spawn_timer += 1
        self.powerup_spawn_timer += 1
        
        if self.coin_spawn_timer >= 20:
            self.coin_spawn_timer = 0
            self._spawn_coins(speed)
        
        if self.powerup_spawn_timer >= 300:
            self.powerup_spawn_timer = 0
            self._spawn_powerup()
        
        self.coins = [coin for coin in self.coins if coin.update(speed)]
        self.powerups = [pu for pu in self.powerups if pu.update(speed)]
        
        if player.has_magnet:
            for coin in self.coins:
                dx = player.x - coin.x
                dy = (player.y + player.height//2) - coin.y
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < MAGNET_RANGE:
                    force = 0.15 * (1 - dist / MAGNET_RANGE)
                    coin.x += dx * force
                    coin.y += dy * force
    
    def _spawn_coins(self, speed):
        track = random.randint(0, TRACK_COUNT - 1)
        
        pattern = random.choice(['single', 'line', 'stair'])
        
        if pattern == 'single':
            self.coins.append(Coin(track))
        elif pattern == 'line':
            for i in range(5):
                self.coins.append(Coin(track, -50 - i * 40))
        elif pattern == 'stair':
            for i in range(3):
                t = (track + i) % TRACK_COUNT
                self.coins.append(Coin(t, -50 - i * 50))
    
    def _spawn_powerup(self):
        track = random.randint(0, TRACK_COUNT - 1)
        self.powerups.append(PowerUp(track))
    
    def check_collections(self, player):
        score = 0
        coins_collected = 0
        player_rect = player.get_rect()
        
        for coin in self.coins:
            if not coin.collected:
                coin_rect = coin.get_rect()
                if player_rect.colliderect(coin_rect):
                    coin.collect()
                    coin_value = COIN_VALUE * (2 if player.has_double_score else 1)
                    score += coin_value
                    coins_collected += 1
        
        for pu in self.powerups:
            if not pu.collected:
                pu_rect = pu.get_rect()
                if player_rect.colliderect(pu_rect):
                    pu.collect()
                    pu.apply(player)
        
        return score, coins_collected
    
    def draw(self, screen):
        for coin in self.coins:
            coin.draw(screen)
        for pu in self.powerups:
            pu.draw(screen)
    
    def clear(self):
        self.coins = []
        self.powerups = []
        self.coin_spawn_timer = 0
        self.powerup_spawn_timer = 0
