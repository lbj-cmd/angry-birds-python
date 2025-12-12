import os
import sys
import pygame
import pymunk
import math
import time
from state_manager import StateManager, MenuState, PlayingState
from level import Level

# 初始化游戏
pygame.init()
screen = pygame.display.set_mode((1200, 650))
clock = pygame.time.Clock()

# 创建状态管理器
state_manager = StateManager()

# 添加状态
state_manager.add_state("menu", MenuState(state_manager))
state_manager.add_state("playing", PlayingState(state_manager))

# 设置初始状态
state_manager.set_state("playing")

# 加载音乐
def load_music():
    """Load the music"""
    # 使用绝对路径加载音频资源
    sounds_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "sounds")
    song1 = os.path.join(sounds_path, 'angry-birds.ogg')
    pygame.mixer.music.load(song1)
    pygame.mixer.music.play(-1)

load_music()

running = True
while running:
    # Input handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        else:
            state_manager.handle_event(event)
    
    # Update game state
    dt = clock.tick(50) / 1000.0
    state_manager.update(dt)
    
    # Draw current state
    state_manager.draw(screen)
    
    pygame.display.flip()
    pygame.display.set_caption("fps: " + str(clock.get_fps()))
