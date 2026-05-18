import pygame
from config.settings import *
from utils.helpers import resource_manager, particle_system

class Player:
    def __init__(self):
        self.track = 1
        self.target_track = 1
        self.x = TRACK_POSITIONS[self.track]
        self.y = GROUND_Y - PLAYER_HEIGHT
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        
        self.velocity_y = 0
        self.is_jumping = False
        self.is_double_jumping = False
        self.can_double_jump = True
        self.is_crouching = False
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.state = 'running'
        
        self.has_magnet = False
        self.magnet_timer = 0
        self.has_shield = False
        self.shield_timer = 0
        self.has_shoes = False
        self.shoes_timer = 0
        self.has_jetpack = False
        self.jetpack_timer = 0
        self.has_double_score = False
        self.double_score_timer = 0
        self.has_hoverboard = False
        self.hoverboard_timer = 0
        
        self.hoverboard_active = False
        
        self.run_animation_offset = 0
        self.change_track_speed = 15
        
        self.image = resource_manager.load_image('player', PLAYER_WIDTH, PLAYER_HEIGHT, BLUE)
    
    def jump(self):
        if self.is_crouching:
            self.is_crouching = False
            self.height = PLAYER_HEIGHT
        
        jump_force = PLAYER_JUMP_FORCE
        if self.has_shoes:
            jump_force *= SHOES_JUMP_MULTIPLIER
        
        if not self.is_jumping:
            self.velocity_y = jump_force
            self.is_jumping = True
            self.state = 'jumping'
            self.can_double_jump = True
        elif self.can_double_jump:
            self.velocity_y = jump_force * 0.85
            self.is_double_jumping = True
            self.state = 'double_jump'
            self.can_double_jump = False
            particle_system.emit(self.x, self.y + self.height//2, CYAN, 15, 8)
    
    def crouch(self):
        if not self.is_jumping and not self.is_crouching:
            self.is_crouching = True
            self.height = CROUCH_HEIGHT
            self.y = GROUND_Y - CROUCH_HEIGHT
            self.state = 'crouching'
    
    def stand_up(self):
        if self.is_crouching:
            self.is_crouching = False
            self.height = PLAYER_HEIGHT
            self.y = GROUND_Y - PLAYER_HEIGHT
            self.state = 'running'
    
    def move_left(self):
        if self.target_track > 0:
            self.target_track -= 1
    
    def move_right(self):
        if self.target_track < TRACK_COUNT - 1:
            self.target_track += 1
    
    def activate_hoverboard(self):
        if not self.hoverboard_active and self.has_hoverboard:
            self.hoverboard_active = True
            self.has_hoverboard = False
    
    def update(self, speed):
        target_x = TRACK_POSITIONS[self.target_track]
        if self.x < target_x:
            self.x = min(self.x + self.change_track_speed, target_x)
        elif self.x > target_x:
            self.x = max(self.x - self.change_track_speed, target_x)
        
        if self.x == target_x:
            self.track = self.target_track
        
        if self.is_jumping:
            self.velocity_y += GRAVITY
            self.y += self.velocity_y
            
            if self.has_jetpack:
                self.y = min(self.y, GROUND_Y - JETPACK_HEIGHT)
            
            if self.y >= GROUND_Y - self.height:
                self.y = GROUND_Y - self.height
                self.velocity_y = 0
                self.is_jumping = False
                self.is_double_jumping = False
                if not self.is_crouching:
                    self.state = 'running'
        elif self.has_jetpack:
            self.y = GROUND_Y - JETPACK_HEIGHT
        
        self.animation_timer += 1
        if self.animation_timer > 5:
            self.animation_timer = 0
            self.animation_frame = (self.animation_frame + 1) % 4
            self.run_animation_offset = (self.run_animation_offset + 1) % 2
        
        self._update_powerups()
        
        if self.has_jetpack:
            particle_system.emit(self.x, self.y + self.height, ORANGE, 3, 3)
        if self.hoverboard_active:
            particle_system.emit(self.x - 20, self.y + self.height, BLUE, 2, 4)
    
    def _update_powerups(self):
        current_time = pygame.time.get_ticks()
        
        if self.has_magnet and current_time > self.magnet_timer:
            self.has_magnet = False
        if self.has_shield and current_time > self.shield_timer:
            self.has_shield = False
        if self.has_shoes and current_time > self.shoes_timer:
            self.has_shoes = False
        if self.has_jetpack and current_time > self.jetpack_timer:
            self.has_jetpack = False
            if not self.is_crouching:
                self.y = GROUND_Y - self.height
        if self.has_double_score and current_time > self.double_score_timer:
            self.has_double_score = False
        if self.hoverboard_active and current_time > self.hoverboard_timer:
            self.hoverboard_active = False
    
    def activate_magnet(self, duration):
        self.has_magnet = True
        self.magnet_timer = pygame.time.get_ticks() + duration
    
    def activate_shield(self, duration):
        self.has_shield = True
        self.shield_timer = pygame.time.get_ticks() + duration
    
    def activate_shoes(self, duration):
        self.has_shoes = True
        self.shoes_timer = pygame.time.get_ticks() + duration
    
    def activate_jetpack(self, duration):
        self.has_jetpack = True
        self.jetpack_timer = pygame.time.get_ticks() + duration
    
    def activate_double_score(self, duration):
        self.has_double_score = True
        self.double_score_timer = pygame.time.get_ticks() + duration
    
    def activate_hoverboard_item(self, duration):
        self.has_hoverboard = True
        self.hoverboard_timer = pygame.time.get_ticks() + duration
    
    def use_shield(self):
        if self.has_shield:
            self.has_shield = False
            particle_system.emit(self.x, self.y + self.height//2, CYAN, 30, 10)
            return True
        return False
    
    def is_invincible(self):
        return self.has_jetpack or self.hoverboard_active
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def draw(self, screen):
        current_height = CROUCH_HEIGHT if self.is_crouching else self.height
        draw_y = self.y
        
        if self.is_crouching:
            draw_y = GROUND_Y - CROUCH_HEIGHT
        
        if self.hoverboard_active:
            board_rect = pygame.Rect(self.x - 30, draw_y + current_height - 5, 60, 15)
            pygame.draw.rect(screen, (100, 50, 150), board_rect, border_radius=5)
            pygame.draw.rect(screen, (150, 100, 200), (self.x - 25, draw_y + current_height - 3, 50, 10), border_radius=3)
        
        body_rect = pygame.Rect(self.x - self.width//2 + 5, draw_y + current_height//4, 
                               self.width - 10, current_height//2)
        pygame.draw.ellipse(screen, (50, 100, 200), body_rect)
        
        head_y = draw_y + current_height//6
        pygame.draw.circle(screen, (255, 200, 150), (self.x, head_y), self.width//3)
        pygame.draw.rect(screen, (80, 60, 40), (self.x - self.width//4, draw_y, self.width//2, current_height//8))
        
        eye_y = head_y - 5
        pygame.draw.circle(screen, BLACK, (self.x - 6, eye_y), 3)
        pygame.draw.circle(screen, BLACK, (self.x + 6, eye_y), 3)
        
        leg_width = self.width//4
        leg_height = current_height//3
        leg_offset = 5 if self.run_animation_offset == 0 else -5
        
        if not self.is_crouching:
            left_leg_x = self.x - self.width//4 - leg_width//2
            right_leg_x = self.x + self.width//4 - leg_width//2
            
            if self.state in ['running', 'jumping', 'double_jump']:
                left_leg_x += leg_offset
                right_leg_x -= leg_offset
            
            pygame.draw.rect(screen, (40, 40, 150), (left_leg_x, draw_y + current_height*3//4, leg_width, leg_height))
            pygame.draw.rect(screen, (40, 40, 150), (right_leg_x, draw_y + current_height*3//4, leg_width, leg_height))
        
        if self.has_shield:
            shield_surface = pygame.Surface((self.width + 20, current_height + 20), pygame.SRCALPHA)
            pygame.draw.circle(shield_surface, (0, 200, 255, 100), 
                             ((self.width + 20)//2, (current_height + 20)//2), 
                             max(self.width, current_height)//2 + 10)
            screen.blit(shield_surface, (self.x - (self.width + 20)//2, draw_y - 10))
        
        if self.has_shoes:
            pygame.draw.rect(screen, GREEN, (self.x - 20, draw_y + current_height - 8, 15, 10), border_radius=3)
            pygame.draw.rect(screen, GREEN, (self.x + 5, draw_y + current_height - 8, 15, 10), border_radius=3)
        
        if self.has_jetpack:
            jetpack_rect = pygame.Rect(self.x - 15, draw_y + 10, 30, 40)
            pygame.draw.rect(screen, (200, 100, 50), jetpack_rect, border_radius=5)
            pygame.draw.rect(screen, (255, 150, 50), (self.x - 12, draw_y + 13, 24, 34), border_radius=3)
        
        if self.has_double_score:
            font = get_font(FONT_SMALL)
            text = font.render("2X", True, YELLOW)
            screen.blit(text, (self.x - text.get_width()//2, draw_y - 30))
