import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import *
from game.game import Game, GameState
from ui.screens import ScreenManager

def main():
    pygame.init()
    pygame.font.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("地铁跑酷 - Subway Surfers")
    
    icon_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(icon_surface, YELLOW, (8, 8, 16, 16))
    pygame.draw.circle(icon_surface, BLUE, (16, 16), 8)
    pygame.display.set_icon(icon_surface)
    
    clock = pygame.time.Clock()
    
    game = Game()
    screen_manager = ScreenManager(game)
    
    print("地铁跑酷游戏启动成功!")
    print("操作说明:")
    print("  ↑/W - 跳跃 (可二段跳)")
    print("  ↓/S - 下蹲")
    print("  ←/A 或 →/D - 切换轨道")
    print("  空格 - 使用滑板道具")
    print("  ESC - 暂停游戏")
    
    while game.is_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.is_running = False
            
            game.handle_input(event)
            screen_manager.handle_event(event)
        
        game.update()
        
        if game.state == GameState.PLAYING:
            game.draw(screen)
        else:
            screen_manager.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    print("游戏已退出")

if __name__ == "__main__":
    main()
