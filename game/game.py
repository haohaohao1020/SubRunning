import pygame
from config.settings import *
from background.background import Background
from objects.player import Player
from objects.obstacles import ObstacleManager
from objects.items import ItemManager
from utils.helpers import particle_system, SaveManager

class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    PAUSED = 'paused'
    GAME_OVER = 'game_over'
    LEADERBOARD = 'leaderboard'
    INSTRUCTIONS = 'instructions'

class Game:
    def __init__(self):
        self.state = GameState.MENU
        self.speed = INITIAL_SPEED
        self.score = 0
        self.distance = 0
        self.coins = 0
        self.combo = 0
        self.combo_timer = 0
        
        self.high_score, self.total_coins = SaveManager.load()
        
        self.pursuit_distance = PURSUIT_INITIAL_DISTANCE
        self.pursuit_warning = False
        
        self.background = None
        self.player = None
        self.obstacle_manager = None
        self.item_manager = None
        
        self.screen_shake = 0
        self.shake_intensity = 5
        
        self.last_speed_increase = 0
        
        self.is_running = True
    
    def init_game(self):
        self.background = Background()
        self.player = Player()
        self.obstacle_manager = ObstacleManager()
        self.item_manager = ItemManager()
        
        self.speed = INITIAL_SPEED
        self.score = 0
        self.distance = 0
        self.coins = 0
        self.combo = 0
        self.combo_timer = 0
        self.pursuit_distance = PURSUIT_INITIAL_DISTANCE
        self.pursuit_warning = False
        self.last_speed_increase = 0
        self.screen_shake = 0
        
        self.state = GameState.PLAYING
    
    def handle_input(self, event):
        if self.state == GameState.PLAYING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.player.jump()
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.player.crouch()
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.player.move_left()
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.player.move_right()
                elif event.key == pygame.K_SPACE:
                    self.player.activate_hoverboard()
                elif event.key == pygame.K_ESCAPE:
                    self.state = GameState.PAUSED
            
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.player.stand_up()
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        self.background.update(self.speed)
        self.player.update(self.speed)
        self.obstacle_manager.update(self.speed)
        self.item_manager.update(self.speed, self.player)
        particle_system.update()
        
        self.distance += self.speed / 10
        self.score += int(self.speed / 2)
        
        if self.distance - self.last_speed_increase >= SPEED_INCREMENT_DISTANCE:
            self.speed = min(self.speed + SPEED_INCREMENT, MAX_SPEED)
            self.last_speed_increase = self.distance
        
        score_add, coins_add = self.item_manager.check_collections(self.player)
        if coins_add > 0:
            self.combo += coins_add
            self.combo_timer = COMBO_TIMEOUT
            score_add += self.combo * COMBO_BONUS
        self.score += score_add
        self.coins += coins_add
        
        if self.combo_timer > 0:
            self.combo_timer -= 16
            if self.combo_timer <= 0:
                self.combo = 0
        
        collision, obs = self.obstacle_manager.check_collision(self.player)
        if collision:
            if self.player.use_shield():
                self.screen_shake = 10
            else:
                self.game_over()
        
        pursuit_speed = self.speed * 0.05 * (1 + self.distance / 5000)
        self.pursuit_distance -= pursuit_speed
        if self.pursuit_distance < PURSUIT_MIN_DISTANCE:
            self.game_over()
        elif self.pursuit_distance < 200:
            self.pursuit_warning = True
        else:
            self.pursuit_warning = False
        
        if self.screen_shake > 0:
            self.screen_shake -= 1
    
    def game_over(self):
        self.state = GameState.GAME_OVER
        self.screen_shake = 20
        
        if self.score > self.high_score:
            self.high_score = self.score
        
        self.total_coins += self.coins
        SaveManager.save(self.high_score, self.total_coins)
    
    def restart(self):
        self.init_game()
    
    def return_to_menu(self):
        self.state = GameState.MENU
        self.obstacle_manager = None
        self.item_manager = None
        self.player = None
        self.background = None
    
    def draw(self, screen):
        if self.screen_shake > 0:
            import random
            shake_x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_y = random.randint(-self.shake_intensity, self.shake_intensity)
            temp_surface = pygame.Surface(SCREEN_SIZE)
            temp_surface.fill((0, 0, 0))
            
            if self.background:
                self.background.draw(temp_surface)
            
            if self.item_manager:
                self.item_manager.draw(temp_surface)
            
            if self.obstacle_manager:
                self.obstacle_manager.draw(temp_surface)
            
            if self.player:
                self.player.draw(temp_surface)
            
            particle_system.draw(temp_surface)
            self._draw_hud(temp_surface)
            
            screen.blit(temp_surface, (shake_x, shake_y))
        else:
            if self.background:
                self.background.draw(screen)
            
            if self.item_manager:
                self.item_manager.draw(screen)
            
            if self.obstacle_manager:
                self.obstacle_manager.draw(screen)
            
            if self.player:
                self.player.draw(screen)
            
            particle_system.draw(screen)
            self._draw_hud(screen)
    
    def _draw_hud(self, screen):
        font = get_font(FONT_MEDIUM)
        small_font = get_font(FONT_SMALL)
        
        score_text = font.render(f"分数: {self.score}", True, WHITE)
        screen.blit(score_text, (20, 20))
        
        dist_text = small_font.render(f"距离: {int(self.distance)}m", True, WHITE)
        screen.blit(dist_text, (20, 60))
        
        coin_surface = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(coin_surface, YELLOW, (15, 15), 12)
        pygame.draw.circle(coin_surface, (200, 180, 0), (15, 15), 8)
        screen.blit(coin_surface, (SCREEN_WIDTH - 120, 20))
        
        coins_text = font.render(f"x{self.coins}", True, WHITE)
        screen.blit(coins_text, (SCREEN_WIDTH - 80, 20))
        
        if self.combo > 1:
            combo_text = font.render(f"连击 x{self.combo}!", True, ORANGE)
            screen.blit(combo_text, (SCREEN_WIDTH // 2 - combo_text.get_width() // 2, 20))
        
        if self.pursuit_warning:
            warning_text = font.render("警卫接近中!", True, RED)
            screen.blit(warning_text, (SCREEN_WIDTH // 2 - warning_text.get_width() // 2, SCREEN_HEIGHT - 60))
        
        pursuit_bar_width = 200
        pursuit_bar_height = 10
        pursuit_x = (SCREEN_WIDTH - pursuit_bar_width) // 2
        pursuit_y = SCREEN_HEIGHT - 35
        
        pygame.draw.rect(screen, (100, 0, 0), (pursuit_x, pursuit_y, pursuit_bar_width, pursuit_bar_height))
        pursuit_fill = min(pursuit_bar_width, int(pursuit_bar_width * (1 - self.pursuit_distance / PURSUIT_INITIAL_DISTANCE)))
        pygame.draw.rect(screen, RED, (pursuit_x, pursuit_y, pursuit_fill, pursuit_bar_height))
        
        powerup_y = 80
        if self.player.has_magnet:
            pygame.draw.rect(screen, PURPLE, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            m_text = small_font.render("M", True, WHITE)
            screen.blit(m_text, (SCREEN_WIDTH - 50, powerup_y + 2))
            powerup_y += 25
        
        if self.player.has_shield:
            pygame.draw.rect(screen, CYAN, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            s_text = small_font.render("S", True, WHITE)
            screen.blit(s_text, (SCREEN_WIDTH - 50, powerup_y + 2))
            powerup_y += 25
        
        if self.player.has_shoes:
            pygame.draw.rect(screen, GREEN, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            j_text = small_font.render("J", True, WHITE)
            screen.blit(j_text, (SCREEN_WIDTH - 50, powerup_y + 2))
            powerup_y += 25
        
        if self.player.has_jetpack:
            pygame.draw.rect(screen, ORANGE, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            f_text = small_font.render("F", True, WHITE)
            screen.blit(f_text, (SCREEN_WIDTH - 50, powerup_y + 2))
            powerup_y += 25
        
        if self.player.has_double_score:
            pygame.draw.rect(screen, YELLOW, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            d_text = small_font.render("2X", True, BLACK)
            screen.blit(d_text, (SCREEN_WIDTH - 55, powerup_y + 2))
            powerup_y += 25
        
        if self.player.has_hoverboard:
            pygame.draw.rect(screen, PINK, (SCREEN_WIDTH - 60, powerup_y, 40, 20), border_radius=5)
            h_text = small_font.render("H", True, WHITE)
            screen.blit(h_text, (SCREEN_WIDTH - 50, powerup_y + 2))
        
        speed_text = small_font.render(f"速度: {int(self.speed)}", True, LIGHT_GRAY)
        screen.blit(speed_text, (20, 85))
