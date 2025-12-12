import pygame
import pymunk as pm
import os
import math
import time
from characters import Bird
from level import Level

class StateManager:
    def __init__(self):
        self.states = {
            'menu': self.menu_state,
            'playing': self.playing_state,
            'paused': self.paused_state,
            'cleared': self.cleared_state,
            'failed': self.failed_state
        }
        self.current_state = 'playing'
        self.score = 0
        self.bonus_score_once = True
        self.bird_path = []
        self.birds = []
        self.pigs = []
        self.columns = []
        self.beams = []
        self.space = None
        self.level = None
        self.level_number = 0
        self.init_physics_space()
        self.init_level()
        self.t1 = 0
        self.t2 = 0
        self.mouse_pressed = False
        self.mouse_distance = 0
        self.rope_length = 90
        self.angle = 0
        self.x_mouse = 0
        self.y_mouse = 0
        self.counter = 0
        self.restart_counter = False
        self.wall = False
        self.sling_x, self.sling_y = 135, 450
        self.sling2_x, self.sling2_y = 160, 450
        # Collision handlers
        self.setup_collision_handlers()
    
    def init_physics_space(self):
        self.space = pm.Space()
        self.space.gravity = (0.0, -700.0)
        static_body = pm.Body(body_type=pm.Body.STATIC)
        self.static_lines = [pm.Segment(static_body, (0.0, 60.0), (1200.0, 60.0), 0.0)]
        self.static_lines1 = [pm.Segment(static_body, (1200.0, 60.0), (1200.0, 800.0), 0.0)]
        for line in self.static_lines:
            line.elasticity = 0.95
            line.friction = 1
            line.collision_type = 3
        for line in self.static_lines1:
            line.elasticity = 0.95
            line.friction = 1
            line.collision_type = 3
        self.space.add(static_body)
        for line in self.static_lines:
            self.space.add(line)
    
    def init_level(self):
        self.level = Level(self.pigs, self.columns, self.beams, self.space)
        self.level.number = self.level_number
        self.level.load_level()
    
    def reset_game(self):
        self.score = 0
        self.bonus_score_once = True
        self.bird_path = []
        self.birds = []
        self.pigs = []
        self.columns = []
        self.beams = []
        self.space = None
        self.level = None
        self.init_physics_space()
        self.init_level()
    
    def next_level(self):
        self.level_number += 1
        self.reset_game()
    
    def setup_collision_handlers(self):
        # bird and pigs
        self.space.add_collision_handler(0, 1).post_solve = self.post_solve_bird_pig
        # bird and wood
        self.space.add_collision_handler(0, 2).post_solve = self.post_solve_bird_wood
        # pig and wood
        self.space.add_collision_handler(1, 2).post_solve = self.post_solve_pig_wood
    
    def post_solve_bird_pig(self, arbiter, space, _):
        a, b = arbiter.shapes
        bird_body = a.body
        pig_body = b.body
        pigs_to_remove = []
        # 检查两个形状，确保不会漏掉
        for body in [a.body, b.body]:
            for pig in self.pigs:
                if body == pig.body:
                    pig.life -= 20
                    pigs_to_remove.append(pig)
                    self.score += 10000
        for pig in pigs_to_remove:
            space.remove(pig.shape, pig.shape.body)
            self.pigs.remove(pig)
    
    def post_solve_bird_wood(self, arbiter, space, _):
        poly_to_remove = []
        if arbiter.total_impulse.length > 1100:
            a, b = arbiter.shapes
            for column in self.columns:
                if b == column.shape or a == column.shape:
                    poly_to_remove.append(column)
            for beam in self.beams:
                if b == beam.shape or a == beam.shape:
                    poly_to_remove.append(beam)
            for poly in poly_to_remove:
                if poly in self.columns:
                    self.columns.remove(poly)
                if poly in self.beams:
                    self.beams.remove(poly)
            if a in [col.shape for col in self.columns] or a in [beam.shape for beam in self.beams]:
                space.remove(a, a.body)
                self.score += 5000
            if b in [col.shape for col in self.columns] or b in [beam.shape for beam in self.beams]:
                space.remove(b, b.body)
                self.score += 5000
    
    def post_solve_pig_wood(self, arbiter, space, _):
        pigs_to_remove = []
        if arbiter.total_impulse.length > 700:
            pig_shape, wood_shape = arbiter.shapes
            # 检查两个形状，确保不会漏掉
            for shape in arbiter.shapes:
                for pig in self.pigs:
                    if shape == pig.shape:
                        pig.life -= 20
                        self.score += 10000
                        if pig.life <= 0:
                            pigs_to_remove.append(pig)
        for pig in pigs_to_remove:
            space.remove(pig.shape, pig.shape.body)
            self.pigs.remove(pig)
    
    def to_pygame(self, p):
        return int(p.x), int(-p.y+600)
    
    def vector(self, p0, p1):
        a = p1[0] - p0[0]
        b = p1[1] - p0[1]
        return (a, b)
    
    def unit_vector(self, v):
        h = ((v[0]**2)+(v[1]**2))**0.5
        if h == 0:
            h = 0.000000000000001
        ua = v[0] / h
        ub = v[1] / h
        return (ua, ub)
    
    def distance(self, xo, yo, x, y):
        dx = x - xo
        dy = y - yo
        d = ((dx ** 2) + (dy ** 2)) ** 0.5
        return d
    
    def sling_action(self, screen, redbird):
        v = self.vector((self.sling_x, self.sling_y), (self.x_mouse, self.y_mouse))
        uv = self.unit_vector(v)
        uv1 = uv[0]
        uv2 = uv[1]
        self.mouse_distance = self.distance(self.sling_x, self.sling_y, self.x_mouse, self.y_mouse)
        pu = (uv1*self.rope_length+self.sling_x, uv2*self.rope_length+self.sling_y)
        bigger_rope = 102
        x_redbird = self.x_mouse - 20
        y_redbird = self.y_mouse - 20
        if self.mouse_distance > self.rope_length:
            pux, puy = pu
            pux -= 20
            puy -= 20
            pul = pux, puy
            screen.blit(redbird, pul)
            pu2 = (uv1*bigger_rope+self.sling_x, uv2*bigger_rope+self.sling_y)
            pygame.draw.line(screen, (0, 0, 0), (self.sling2_x, self.sling2_y), pu2, 5)
            screen.blit(redbird, pul)
            pygame.draw.line(screen, (0, 0, 0), (self.sling_x, self.sling_y), pu2, 5)
        else:
            self.mouse_distance += 10
            pu3 = (uv1*self.mouse_distance+self.sling_x, uv2*self.mouse_distance+self.sling_y)
            pygame.draw.line(screen, (0, 0, 0), (self.sling2_x, self.sling2_y), pu3, 5)
            screen.blit(redbird, (x_redbird, y_redbird))
            pygame.draw.line(screen, (0, 0, 0), (self.sling_x, self.sling_y), pu3, 5)
        dy = self.y_mouse - self.sling_y
        dx = self.x_mouse - self.sling_x
        if dx == 0:
            dx = 0.00000000000001
        self.angle = math.atan((float(dy))/dx)
    
    def draw_level_cleared(self, screen, bold_font2, bold_font3, replay_button, next_button, star1, star2, star3):
        level_cleared = bold_font3.render("Level Cleared!", 1, (255, 255, 255))
        score_level_cleared = bold_font2.render(str(self.score), 1, (255, 255, 255))
        if self.level.number_of_birds >= 0 and len(self.pigs) == 0:
            if self.bonus_score_once:
                self.score += (self.level.number_of_birds-1) * 10000
            self.bonus_score_once = False
            self.set_state('cleared')
            rect = pygame.Rect(300, 0, 600, 800)
            pygame.draw.rect(screen, (0, 0, 0), rect)
            screen.blit(level_cleared, (450, 90))
            if self.score >= self.level.one_star and self.score <= self.level.two_star:
                screen.blit(star1, (310, 190))
            if self.score >= self.level.two_star and self.score <= self.level.three_star:
                screen.blit(star1, (310, 190))
                screen.blit(star2, (500, 170))
            if self.score >= self.level.three_star:
                screen.blit(star1, (310, 190))
                screen.blit(star2, (500, 170))
                screen.blit(star3, (700, 200))
            screen.blit(score_level_cleared, (550, 400))
            screen.blit(replay_button, (510, 480))
            screen.blit(next_button, (620, 480))
    
    def draw_level_failed(self, screen, bold_font3, replay_button, pig_happy):
        failed = bold_font3.render("Level Failed", 1, (255, 255, 255))
        if self.level.number_of_birds <= 0 and time.time() - self.t2 > 5 and len(self.pigs) > 0:
            self.set_state('failed')
            rect = pygame.Rect(300, 0, 600, 800)
            pygame.draw.rect(screen, (0, 0, 0), rect)
            screen.blit(failed, (450, 90))
            screen.blit(pig_happy, (380, 120))
            screen.blit(replay_button, (520, 460))
    
    def menu_state(self, screen, events, mouse_pos):
        pass
    
    def playing_state(self, screen, events, mouse_pos):
        self.x_mouse, self.y_mouse = mouse_pos
        # Handle mouse events
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if (self.x_mouse > 100 and self.x_mouse < 250 and 
                    self.y_mouse > 370 and self.y_mouse < 550 and
                    self.level.number_of_birds > 0):
                    self.mouse_pressed = True
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.mouse_pressed:
                    self.mouse_pressed = False
                    if self.level.number_of_birds > 0:
                        self.level.number_of_birds -= 1
                        self.t1 = time.time()*1000
                        xo = 154
                        yo = 156
                        if self.mouse_distance > self.rope_length:
                            self.mouse_distance = self.rope_length
                        if self.x_mouse < self.sling_x+5:
                            bird = Bird(self.mouse_distance, self.angle, xo, yo, self.space)
                            self.birds.append(bird)
                        else:
                            bird = Bird(-self.mouse_distance, self.angle, xo, yo, self.space)
                            self.birds.append(bird)
                        if self.level.number_of_birds == 0:
                            self.t2 = time.time()
    
    def paused_state(self, screen, events, mouse_pos):
        self.x_mouse, self.y_mouse = mouse_pos
        for event in events:
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.x_mouse > 500 and self.x_mouse < 600 and self.y_mouse > 200 and self.y_mouse < 300:
                    # Resume
                    self.set_state('playing')
                elif self.x_mouse > 500 and self.x_mouse < 600 and self.y_mouse > 300 and self.y_mouse < 400:
                    # Restart
                    self.reset_game()
                    self.set_state('playing')
    
    def cleared_state(self, screen, events, mouse_pos):
        self.x_mouse, self.y_mouse = mouse_pos
        for event in events:
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.x_mouse > 610 and self.x_mouse < 710 and self.y_mouse > 450:
                    # Next level
                    self.next_level()
                    self.set_state('playing')
                elif self.x_mouse > 500 and self.x_mouse < 610 and self.y_mouse > 450:
                    # Restart
                    self.reset_game()
                    self.set_state('playing')
    
    def failed_state(self, screen, events, mouse_pos):
        self.x_mouse, self.y_mouse = mouse_pos
        for event in events:
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.x_mouse > 500 and self.x_mouse < 620 and self.y_mouse > 450:
                    # Restart
                    self.reset_game()
                    self.set_state('playing')
    
    def handle_events(self, events, mouse_pos):
        if self.current_state in self.states:
            self.states[self.current_state](None, events, mouse_pos)
    
    def update(self):
        if self.current_state == 'playing':
            dt = 1.0 / 50.0 / 2.
            for x in range(2):
                self.space.step(dt)
            # Remove birds that go off-screen
            birds_to_remove = []
            for bird in self.birds:
                if bird.shape.body.position.y < 0:
                    birds_to_remove.append(bird)
            for bird in birds_to_remove:
                self.space.remove(bird.shape, bird.shape.body)
                self.birds.remove(bird)
            # Update bird trail
            self.counter += 1
            if self.restart_counter:
                self.counter = 0
                self.restart_counter = False
    
    def draw(self, screen, images, fonts):
        redbird, background2, sling_image, full_sprite, pig_image, buttons, pig_happy, stars, pause_button, replay_button, next_button, play_button = images
        bold_font, bold_font2, bold_font3 = fonts
        # Draw background
        screen.fill((130, 200, 100))
        screen.blit(background2, (0, -50))
        # Draw first part of the sling
        rect = pygame.Rect(50, 0, 70, 220)
        screen.blit(sling_image, (138, 420), rect)
        # Draw bird trail
        for point in self.bird_path:
            pygame.draw.circle(screen, (255, 255, 255), point, 5, 0)
        # Draw birds in wait line
        if self.level.number_of_birds > 0:
            for i in range(self.level.number_of_birds-1):
                x = 100 - (i*35)
                screen.blit(redbird, (x, 508))
        # Draw sling behavior
        if self.mouse_pressed and self.level.number_of_birds > 0:
            self.sling_action(screen, redbird)
        else:
            if time.time()*1000 - self.t1 > 300 and self.level.number_of_birds > 0:
                screen.blit(redbird, (130, 426))
            else:
                pygame.draw.line(screen, (0, 0, 0), (self.sling_x, self.sling_y-8),
                                 (self.sling2_x, self.sling2_y-7), 5)
        # Draw birds
        for bird in self.birds:
            p = self.to_pygame(bird.shape.body.position)
            x, y = p
            x -= 22
            y -= 20
            screen.blit(redbird, (x, y))
            pygame.draw.circle(screen, (0, 0, 255),
                               p, int(bird.shape.radius), 2)
            if self.counter >= 3 and time.time() - self.t1 < 5:
                self.bird_path.append(p)
                self.restart_counter = True
        # Draw static lines
        for line in self.static_lines:
            body = line.body
            pv1 = body.position + line.a.rotated(body.angle)
            pv2 = body.position + line.b.rotated(body.angle)
            p1 = self.to_pygame(pv1)
            p2 = self.to_pygame(pv2)
            pygame.draw.lines(screen, (150, 150, 150), False, [p1, p2])
        # Draw pigs
        for pig in self.pigs:
            pig_shape = pig.shape
            p = self.to_pygame(pig_shape.body.position)
            x, y = p
            angle_degrees = math.degrees(pig_shape.body.angle)
            img = pygame.transform.rotate(pig_image, angle_degrees)
            w,h = img.get_size()
            x -= w*0.5
            y -= h*0.5
            screen.blit(img, (x, y))
            pygame.draw.circle(screen, (0, 0, 255), p, int(pig_shape.radius), 2)
        # Draw columns and Beams
        for column in self.columns:
            column.draw_poly('columns', screen)
        for beam in self.beams:
            beam.draw_poly('beams', screen)
        # Drawing second part of the sling
        rect = pygame.Rect(0, 0, 60, 200)
        screen.blit(sling_image, (120, 420), rect)
        # Draw score
        score_font = bold_font.render("SCORE", 1, (255, 255, 255))
        number_font = bold_font.render(str(self.score), 1, (255, 255, 255))
        screen.blit(score_font, (1060, 90))
        if self.score == 0:
            screen.blit(number_font, (1100, 130))
        else:
            screen.blit(number_font, (1060, 130))
        screen.blit(pause_button, (10, 90))
        # Pause option
        if self.current_state == 'paused':
            screen.blit(play_button, (500, 200))
            screen.blit(replay_button, (500, 300))
        # Draw level cleared/failed screens
        if self.current_state == 'playing':
            self.draw_level_cleared(screen, bold_font2, bold_font3, replay_button, next_button, stars[0], stars[1], stars[2])
            self.draw_level_failed(screen, bold_font3, replay_button, pig_happy)
        elif self.current_state == 'cleared':
            self.draw_level_cleared(screen, bold_font2, bold_font3, replay_button, next_button, stars[0], stars[1], stars[2])
        elif self.current_state == 'failed':
            self.draw_level_failed(screen, bold_font3, replay_button, pig_happy)
    
    def set_state(self, state):
        if state in self.states:
            self.current_state = state