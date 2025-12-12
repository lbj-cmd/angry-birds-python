import os
import sys
import math
import time
import pygame
current_path = os.getcwd()
import pymunk as pm
from characters import Bird
from level import Level
from state_manager import StateManager

pygame.init()
screen = pygame.display.set_mode((1200, 650))
# 使用绝对路径加载图像资源
resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
redbird = pygame.image.load(
    os.path.join(resources_path, "red-bird3.png")).convert_alpha()
background2 = pygame.image.load(
    os.path.join(resources_path, "background3.png")).convert_alpha()
sling_image = pygame.image.load(
    os.path.join(resources_path, "sling-3.png")).convert_alpha()
full_sprite = pygame.image.load(
    os.path.join(resources_path, "full-sprite.png")).convert_alpha()
rect = pygame.Rect(181, 1050, 50, 50)
cropped = full_sprite.subsurface(rect).copy()
pig_image = pygame.transform.scale(cropped, (30, 30))
buttons = pygame.image.load(
    os.path.join(resources_path, "selected-buttons.png")).convert_alpha()
pig_happy = pygame.image.load(
    os.path.join(resources_path, "pig_failed.png")).convert_alpha()
stars = pygame.image.load(
    os.path.join(resources_path, "stars-edited.png")).convert_alpha()
rect = pygame.Rect(0, 0, 200, 200)
star1 = stars.subsurface(rect).copy()
rect = pygame.Rect(204, 0, 200, 200)
star2 = stars.subsurface(rect).copy()
rect = pygame.Rect(426, 0, 200, 200)
star3 = stars.subsurface(rect).copy()
rect = pygame.Rect(164, 10, 60, 60)
pause_button = buttons.subsurface(rect).copy()
rect = pygame.Rect(24, 4, 100, 100)
replay_button = buttons.subsurface(rect).copy()
rect = pygame.Rect(142, 365, 130, 100)
next_button = buttons.subsurface(rect).copy()
rect = pygame.Rect(18, 212, 100, 100)
play_button = buttons.subsurface(rect).copy()
clock = pygame.time.Clock()
running = True

# Load fonts
bold_font = pygame.font.SysFont("arial", 30, bold=True)
bold_font2 = pygame.font.SysFont("arial", 40, bold=True)
bold_font3 = pygame.font.SysFont("arial", 50, bold=True)

# Initialize state manager
state_manager = StateManager()

def load_music():
    # 使用绝对路径加载音频资源
    sounds_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "sounds")
    song1 = os.path.join(sounds_path, 'angry-birds.ogg')
    pygame.mixer.music.load(song1)
    pygame.mixer.music.play(-1)

load_music()

while running:
    # Input handling
    events = []
    for event in pygame.event.get():
        events.append(event)
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_w:
            # Toggle wall
            if state_manager.wall:
                for line in state_manager.static_lines1:
                    state_manager.space.remove(line)
                state_manager.wall = False
            else:
                for line in state_manager.static_lines1:
                    state_manager.space.add(line)
                state_manager.wall = True
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
            state_manager.space.gravity = (0.0, -10.0)
            state_manager.level.bool_space = True
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_n:
            state_manager.space.gravity = (0.0, -700.0)
            state_manager.level.bool_space = False
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            x_mouse, y_mouse = pygame.mouse.get_pos()
            if (x_mouse < 60 and y_mouse < 155 and y_mouse > 90):
                state_manager.set_state('paused')
    
    mouse_pos = pygame.mouse.get_pos()
    state_manager.handle_events(events, mouse_pos)
    state_manager.update()
    
    # Prepare images and fonts for drawing
    images = [redbird, background2, sling_image, full_sprite, pig_image, buttons, pig_happy, (star1, star2, star3), pause_button, replay_button, next_button, play_button]
    fonts = [bold_font, bold_font2, bold_font3]
    state_manager.draw(screen, images, fonts)
    
    pygame.display.flip()
    clock.tick(50)
    pygame.display.set_caption("fps: " + str(clock.get_fps()))