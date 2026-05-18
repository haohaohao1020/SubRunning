import pygame
from config.settings import *
from utils.helpers import Button
from game.game import GameState

class ScreenManager:
    def __init__(self, game):
        self.game = game
        self.buttons = []
    
    def handle_event(self, event):
        if self.game.state == GameState.MENU:
            self._handle_menu_event(event)
        elif self.game.state == GameState.PAUSED:
            self._handle_pause_event(event)
        elif self.game.state == GameState.GAME_OVER:
            self._handle_game_over_event(event)
        elif self.game.state == GameState.LEADERBOARD:
            self._handle_leaderboard_event(event)
        elif self.game.state == GameState.INSTRUCTIONS:
            self._handle_instructions_event(event)
    
    def _handle_menu_event(self, event):
        for btn in self.buttons:
            if btn.handle_event(event):
                if btn.text == "开始游戏":
                    self.game.init_game()
                elif btn.text == "游戏说明":
                    self.game.state = GameState.INSTRUCTIONS
                elif btn.text == "排行榜":
                    self.game.state = GameState.LEADERBOARD
                elif btn.text == "退出游戏":
                    self.game.is_running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.game.init_game()
    
    def _handle_pause_event(self, event):
        for btn in self.buttons:
            if btn.handle_event(event):
                if btn.text == "继续游戏":
                    self.game.state = GameState.PLAYING
                elif btn.text == "重新开始":
                    self.game.restart()
                elif btn.text == "返回主菜单":
                    self.game.return_to_menu()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.state = GameState.PLAYING
    
    def _handle_game_over_event(self, event):
        for btn in self.buttons:
            if btn.handle_event(event):
                if btn.text == "再来一局":
                    self.game.restart()
                elif btn.text == "返回主菜单":
                    self.game.return_to_menu()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.game.restart()
            elif event.key == pygame.K_ESCAPE:
                self.game.return_to_menu()
    
    def _handle_leaderboard_event(self, event):
        for btn in self.buttons:
            if btn.handle_event(event):
                if btn.text == "返回":
                    self.game.state = GameState.MENU
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.state = GameState.MENU
    
    def _handle_instructions_event(self, event):
        for btn in self.buttons:
            if btn.handle_event(event):
                if btn.text == "返回":
                    self.game.state = GameState.MENU
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.state = GameState.MENU
    
    def update_buttons(self):
        self.buttons = []
        center_x = SCREEN_WIDTH // 2
        
        if self.game.state == GameState.MENU:
            self.buttons.append(Button(center_x - 100, 300, 200, 50, "开始游戏", GREEN, CYAN))
            self.buttons.append(Button(center_x - 100, 370, 200, 50, "游戏说明", BLUE, CYAN))
            self.buttons.append(Button(center_x - 100, 440, 200, 50, "排行榜", ORANGE, YELLOW))
            self.buttons.append(Button(center_x - 100, 510, 200, 50, "退出游戏", RED, PINK))
        
        elif self.game.state == GameState.PAUSED:
            self.buttons.append(Button(center_x - 100, 300, 200, 50, "继续游戏", GREEN, CYAN))
            self.buttons.append(Button(center_x - 100, 370, 200, 50, "重新开始", ORANGE, YELLOW))
            self.buttons.append(Button(center_x - 100, 440, 200, 50, "返回主菜单", RED, PINK))
        
        elif self.game.state == GameState.GAME_OVER:
            self.buttons.append(Button(center_x - 100, 480, 200, 50, "再来一局", GREEN, CYAN))
            self.buttons.append(Button(center_x - 100, 550, 200, 50, "返回主菜单", BLUE, CYAN))
        
        elif self.game.state == GameState.LEADERBOARD:
            self.buttons.append(Button(center_x - 100, 500, 200, 50, "返回", BLUE, CYAN))
        
        elif self.game.state == GameState.INSTRUCTIONS:
            self.buttons.append(Button(center_x - 100, 550, 200, 50, "返回", BLUE, CYAN))
    
    def draw(self, screen):
        self.update_buttons()
        
        if self.game.state == GameState.MENU:
            self._draw_menu(screen)
        elif self.game.state == GameState.PAUSED:
            self._draw_pause(screen)
        elif self.game.state == GameState.GAME_OVER:
            self._draw_game_over(screen)
        elif self.game.state == GameState.LEADERBOARD:
            self._draw_leaderboard(screen)
        elif self.game.state == GameState.INSTRUCTIONS:
            self._draw_instructions(screen)
        
        for btn in self.buttons:
            btn.draw(screen)
    
    def _draw_menu(self, screen):
        screen.fill((30, 30, 60))
        
        self._draw_background_decorations(screen)
        
        title_font = get_font(FONT_TITLE)
        title_text = title_font.render("地铁跑酷", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        pygame.draw.rect(screen, (50, 50, 100), (title_rect.x - 20, title_rect.y - 10, 
                                                 title_rect.width + 40, title_rect.height + 20), border_radius=15)
        screen.blit(title_text, title_rect)
        
        subtitle_font = get_font(FONT_SMALL)
        subtitle_text = subtitle_font.render(f"最高分: {self.game.high_score}  总金币: {self.game.total_coins}", True, LIGHT_GRAY)
        screen.blit(subtitle_text, (SCREEN_WIDTH // 2 - subtitle_text.get_width() // 2, 220))
        
        info_font = get_font(FONT_SMALL)
        info_text = info_font.render("按 Enter 开始游戏", True, (150, 150, 150))
        screen.blit(info_text, (SCREEN_WIDTH // 2 - info_text.get_width() // 2, SCREEN_HEIGHT - 80))
    
    def _draw_background_decorations(self, screen):
        import random
        for _ in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(2, 5)
            pygame.draw.circle(screen, (100, 100, 150), (x, y), size)
        
        pygame.draw.rect(screen, (50, 50, 80), (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 100))
        for i in range(0, SCREEN_WIDTH, 80):
            pygame.draw.rect(screen, (80, 80, 120), (i, SCREEN_HEIGHT - 90, 60, 80))
    
    def _draw_pause(self, screen):
        overlay = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        title_font = get_font(FONT_LARGE)
        title_text = title_font.render("游戏暂停", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 200))
        
        hint_font = get_font(FONT_SMALL)
        hint_text = hint_font.render("按 ESC 继续游戏", True, LIGHT_GRAY)
        screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, 260))
    
    def _draw_game_over(self, screen):
        overlay = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        title_font = get_font(FONT_LARGE)
        title_text = title_font.render("游戏结束", True, RED)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        score_font = get_font(FONT_MEDIUM)
        
        score_text = score_font.render(f"本局分数: {self.game.score}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 200))
        
        dist_text = score_font.render(f"奔跑距离: {int(self.game.distance)}m", True, WHITE)
        screen.blit(dist_text, (SCREEN_WIDTH // 2 - dist_text.get_width() // 2, 250))
        
        coins_text = score_font.render(f"收集金币: {self.game.coins}", True, YELLOW)
        screen.blit(coins_text, (SCREEN_WIDTH // 2 - coins_text.get_width() // 2, 300))
        
        pygame.draw.line(screen, (100, 100, 100), (SCREEN_WIDTH // 2 - 150, 350), 
                        (SCREEN_WIDTH // 2 + 150, 350), 2)
        
        high_text = score_font.render(f"最高纪录: {self.game.high_score}", True, ORANGE)
        screen.blit(high_text, (SCREEN_WIDTH // 2 - high_text.get_width() // 2, 370))
        
        if self.game.score >= self.game.high_score and self.game.score > 0:
            new_record_font = get_font(FONT_LARGE)
            new_record_text = new_record_font.render("新纪录!", True, GREEN)
            screen.blit(new_record_text, (SCREEN_WIDTH // 2 - new_record_text.get_width() // 2, 420))
        
        hint_font = get_font(FONT_SMALL)
        hint_text = hint_font.render("按 Enter 重新开始, ESC 返回主菜单", True, LIGHT_GRAY)
        screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT - 50))
    
    def _draw_leaderboard(self, screen):
        screen.fill((30, 30, 60))
        
        title_font = get_font(FONT_LARGE)
        title_text = title_font.render("排行榜", True, YELLOW)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 80))
        
        pygame.draw.rect(screen, (50, 50, 100), (50, 150, SCREEN_WIDTH - 100, 300), border_radius=15)
        
        score_font = get_font(FONT_MEDIUM)
        
        high_label = score_font.render("最高分", True, WHITE)
        screen.blit(high_label, (100, 180))
        high_value = score_font.render(str(self.game.high_score), True, YELLOW)
        screen.blit(high_value, (SCREEN_WIDTH - 150, 180))
        
        coins_label = score_font.render("总金币", True, WHITE)
        screen.blit(coins_label, (100, 240))
        coins_value = score_font.render(str(self.game.total_coins), True, YELLOW)
        screen.blit(coins_value, (SCREEN_WIDTH - 150, 240))
        
        pygame.draw.line(screen, (80, 80, 120), (80, 300), (SCREEN_WIDTH - 80, 300), 2)
        
        info_font = get_font(FONT_SMALL)
        info_text = info_font.render("继续奔跑创造新纪录!", True, LIGHT_GRAY)
        screen.blit(info_text, (SCREEN_WIDTH // 2 - info_text.get_width() // 2, 350))
    
    def _draw_instructions(self, screen):
        screen.fill((30, 30, 60))
        
        title_font = get_font(FONT_LARGE)
        title_text = title_font.render("游戏说明", True, YELLOW)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 60))
        
        pygame.draw.rect(screen, (50, 50, 100), (30, 120, SCREEN_WIDTH - 60, 400), border_radius=15)
        
        header_font = get_font(FONT_MEDIUM)
        text_font = get_font(FONT_SMALL)
        
        y_pos = 140
        
        control_header = header_font.render("操作方式", True, ORANGE)
        screen.blit(control_header, (60, y_pos))
        y_pos += 45
        
        controls = [
            ("↑ / W", "跳跃 (可二段跳)"),
            ("↓ / S", "下蹲滑行"),
            ("← → / A D", "切换轨道"),
            ("空格", "使用滑板道具"),
            ("ESC", "暂停游戏")
        ]
        
        for key, desc in controls:
            key_text = text_font.render(key, True, CYAN)
            screen.blit(key_text, (80, y_pos))
            desc_text = text_font.render(desc, True, WHITE)
            screen.blit(desc_text, (200, y_pos))
            y_pos += 35
        
        y_pos += 15
        item_header = header_font.render("道具效果", True, ORANGE)
        screen.blit(item_header, (60, y_pos))
        y_pos += 45
        
        items = [
            ("M 磁铁", "自动吸引金币"),
            ("S 护盾", "抵挡一次碰撞"),
            ("J 跑鞋", "大幅提升跳跃高度"),
            ("F 飞行器", "飞行并无敌"),
            ("2X 双倍", "双倍积分结算"),
            ("H 滑板", "无敌滑行一段时间")
        ]
        
        for key, desc in items:
            key_text = text_font.render(key, True, PINK)
            screen.blit(key_text, (80, y_pos))
            desc_text = text_font.render(desc, True, WHITE)
            screen.blit(desc_text, (200, y_pos))
            y_pos += 35
