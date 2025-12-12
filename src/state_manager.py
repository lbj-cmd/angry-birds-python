import pygame
import json
import os
import math
import time

class StateManager:
    def __init__(self):
        self.current_state = None
        self.states = {}
        self.game_data = {}
        
    def add_state(self, state_name, state):
        self.states[state_name] = state
        
    def set_state(self, state_name):
        if self.current_state:
            self.current_state.exit()
        self.current_state = self.states[state_name]
        self.current_state.enter()
        
    def update(self, dt):
        if self.current_state:
            self.current_state.update(dt)
            
    def draw(self, screen):
        if self.current_state:
            self.current_state.draw(screen)
            
    def handle_event(self, event):
        if self.current_state:
            self.current_state.handle_event(event)

class BaseState:
    def __init__(self, state_manager):
        self.state_manager = state_manager
        
    def enter(self):
        pass
        
    def exit(self):
        pass
        
    def update(self, dt):
        pass
        
    def draw(self, screen):
        pass
        
    def handle_event(self, event):
        pass

class MenuState(BaseState):
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.font = pygame.font.SysFont("arial", 50, bold=True)
        
    def draw(self, screen):
        # 绘制背景
        resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
        background_image = pygame.image.load(os.path.join(resources_path, "background.png")).convert()
        screen.blit(background_image, (0, 0))
        title = self.font.render("Angry Birds", 1, (255, 255, 255))
        play_text = self.font.render("Press SPACE to Play", 1, (255, 255, 255))
        screen.blit(title, (450, 200))
        screen.blit(play_text, (350, 300))
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.state_manager.set_state("playing")

class PlayingState(BaseState):
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.space = None
        self.pigs = []
        self.birds = []
        self.columns = []
        self.beams = []
        self.score = 0
        self.level_number = 0
        self.number_of_birds = 4
        self.bonus_score_once = True
        self.t1 = 0
        self.t2 = 0
        self.mouse_pressed = False
        self.mouse_distance = 0
        self.angle = 0
        self.x_mouse = 0
        self.y_mouse = 0
        self.rope_lenght = 90
        self.bird_path = []
        self.counter = 0
        self.restart_counter = False
        self.game_state = 0
        
        # 加载关卡配置
        self.levels = self.load_levels()
        
    def enter(self):
        self.init_physics()
        self.load_level()
        
    def exit(self):
        self.cleanup_level()
        
    def init_physics(self):
        import pymunk as pm
        self.space = pm.Space()
        self.space.gravity = (0.0, -700.0)
        
        # Static floor
        static_body = pm.Body(body_type=pm.Body.STATIC)
        static_lines = [pm.Segment(static_body, (0.0, 060.0), (1200.0, 060.0), 0.0)]
        for line in static_lines:
            line.elasticity = 0.95
            line.friction = 1
            line.collision_type = 3
        self.space.add(static_body)
        for line in static_lines:
            self.space.add(line)
            
        # 注册碰撞处理
        self.space.add_collision_handler(0, 1).post_solve = self.post_solve_bird_pig
        self.space.add_collision_handler(0, 2).post_solve = self.post_solve_bird_wood
        self.space.add_collision_handler(1, 2).post_solve = self.post_solve_pig_wood
        
    def load_levels(self):
        try:
            config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "levels.json")
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print("Level config file not found. Creating default levels.")
            return self.create_default_levels()
            
    def create_default_levels(self):
        levels = []
        # 创建一些默认关卡
        levels.append({
            "number": 0,
            "number_of_birds": 4,
            "one_star": 30000,
            "two_star": 40000,
            "three_star": 60000,
            "objects": [
                {"type": "pig", "x": 980, "y": 100, "radius": 20, "life": 20},
                {"type": "pig", "x": 985, "y": 182, "radius": 20, "life": 20},
                {"type": "column", "x": 950, "y": 80, "width": 20, "height": 85},
                {"type": "column", "x": 1010, "y": 80, "width": 20, "height": 85},
                {"type": "column", "x": 950, "y": 200, "width": 20, "height": 85},
                {"type": "column", "x": 1010, "y": 200, "width": 20, "height": 85},
                {"type": "beam", "x": 980, "y": 150, "width": 85, "height": 20},
                {"type": "beam", "x": 980, "y": 240, "width": 85, "height": 20}
            ]
        })
        # 可以添加更多默认关卡
        return levels
        
    def load_level(self):
        level_data = self.levels[self.level_number]
        self.number_of_birds = level_data["number_of_birds"]
        self.one_star = level_data["one_star"]
        self.two_star = level_data["two_star"]
        self.three_star = level_data["three_star"]
        
        # 创建物体
        from characters import Pig
        from polygon import Polygon
        for obj in level_data["objects"]:
            obj_type = obj.get('type')
            if obj_type == 'pig':
                pig = Pig(obj["x"], obj["y"], self.space)
                pig.life = obj["life"]
                self.pigs.append(pig)
            elif obj_type == 'column':
                column = Polygon((obj["x"], obj["y"]), obj["width"], obj["height"], self.space)
                self.columns.append(column)
            elif obj_type == 'beam':
                beam = Polygon((obj["x"], obj["y"]), obj["width"], obj["height"], self.space)
                self.beams.append(beam)
            
    def cleanup_level(self):
        # 移除所有物理对象
        if self.space:
            pigs_to_remove = []
            birds_to_remove = []
            columns_to_remove = []
            beams_to_remove = []
            
            for pig in self.pigs:
                pigs_to_remove.append(pig)
            for pig in pigs_to_remove:
                self.space.remove(pig.shape, pig.shape.body)
                self.pigs.remove(pig)
                
            for bird in self.birds:
                birds_to_remove.append(bird)
            for bird in birds_to_remove:
                self.space.remove(bird.shape, bird.shape.body)
                self.birds.remove(bird)
                
            for column in self.columns:
                columns_to_remove.append(column)
            for column in columns_to_remove:
                self.space.remove(column.shape, column.shape.body)
                self.columns.remove(column)
                
            for beam in self.beams:
                beams_to_remove.append(beam)
            for beam in beams_to_remove:
                self.space.remove(beam.shape, beam.shape.body)
                self.beams.remove(beam)
                
    def update(self, dt):
        if self.space:
            # 更新物理
            dt = 1.0/50.0/2.
            for x in range(2):
                self.space.step(dt) # make two updates per frame for better stability
                
            # 移除超出屏幕的鸟
            birds_to_remove = []
            for bird in self.birds:
                if bird.shape.body.position.y < 0:
                    birds_to_remove.append(bird)
            for bird in birds_to_remove:
                self.space.remove(bird.shape, bird.shape.body)
                self.birds.remove(bird)
                
            # 检查关卡是否完成
            self.check_level_status()
            
    def check_level_status(self):
        import time
        # 关卡通关
        if self.number_of_birds >= 0 and len(self.pigs) == 0:
            if self.bonus_score_once:
                self.score += (self.number_of_birds-1) * 10000
            self.bonus_score_once = False
            self.game_state = 4
            
        # 关卡失败
        if self.number_of_birds <= 0 and time.time() - self.t2 > 5 and len(self.pigs) > 0:
            self.game_state = 3
            
    def draw(self, screen):
        # 绘制背景
        resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
        background2 = pygame.image.load(os.path.join(resources_path, "background3.png")).convert_alpha()
        screen.blit(background2, (0, 0))
        
        # 绘制弹弓
        sling_image = pygame.image.load(os.path.join(resources_path, "sling-3.png")).convert_alpha()
        rect = pygame.Rect(50, 0, 70, 220)
        screen.blit(sling_image, (138, 420), rect)
        
        # 绘制鸟的轨迹
        for point in self.bird_path:
            pygame.draw.circle(screen, (255, 255, 255), point, 5, 0)
            
        # 绘制等待发射的鸟
        redbird = pygame.image.load(os.path.join(resources_path, "red-bird3.png")).convert_alpha()
        if self.number_of_birds > 0:
            for i in range(self.number_of_birds-1):
                x = 100 - (i*35)
                screen.blit(redbird, (x, 508))
                
        # 绘制弹弓行为
        if self.mouse_pressed and self.number_of_birds > 0:
            self.sling_action(screen)
        else:
            if time.time()*1000 - self.t1 > 300 and self.number_of_birds > 0:
                screen.blit(redbird, (130, 426))
            else:
                pygame.draw.line(screen, (0, 0, 0), (135, 450-8), (160, 450-7), 5)
                
        # 绘制鸟
        self.counter += 1
        for bird in self.birds:
            p = self.to_pygame(bird.shape.body.position)
            x, y = p
            x -= 22
            y -= 20
            screen.blit(redbird, (x, y))
            pygame.draw.circle(screen, (0, 0, 255), p, int(bird.shape.radius), 2)
            if self.counter >= 3 and time.time() - self.t1 < 5:
                self.bird_path.append(p)
                self.restart_counter = True
                
        if self.restart_counter:
            self.counter = 0
            self.restart_counter = False
            
        # 绘制静态线
        for line in self.space.static_body.shapes:
            body = line.body
            pv1 = body.position + line.a.rotated(body.angle)
            pv2 = body.position + line.b.rotated(body.angle)
            p1 = self.to_pygame(pv1)
            p2 = self.to_pygame(pv2)
            pygame.draw.lines(screen, (150, 150, 150), False, [p1, p2])
            
        # 绘制猪
        pig_image = self.load_pig_image()
        for pig in self.pigs:
            pig_shape = pig.shape
            if pig_shape.body.position.y < 0:
                self.pigs.remove(pig)
                self.space.remove(pig_shape, pig_shape.body)
                continue
                
            p = self.to_pygame(pig_shape.body.position)
            x, y = p
            angle_degrees = math.degrees(pig_shape.body.angle)
            img = pygame.transform.rotate(pig_image, angle_degrees)
            w,h = img.get_size()
            x -= w*0.5
            y -= h*0.5
            screen.blit(img, (x, y))
            pygame.draw.circle(screen, (0, 0, 255), p, int(pig_shape.radius), 2)
            
        # 绘制柱子和横梁
        for column in self.columns:
            column.draw_poly('columns', screen)
        for beam in self.beams:
            beam.draw_poly('beams', screen)
            
        # 绘制弹弓的另一部分
        rect = pygame.Rect(0, 0, 60, 200)
        screen.blit(sling_image, (120, 420), rect)
        
        # 绘制得分
        bold_font = pygame.font.SysFont("arial", 30, bold=True)
        score_font = bold_font.render("SCORE", 1, (255, 255, 255))
        number_font = bold_font.render(str(self.score), 1, (255, 255, 255))
        screen.blit(score_font, (1060, 90))
        if self.score == 0:
            screen.blit(number_font, (1100, 130))
        else:
            screen.blit(number_font, (1060, 130))
            
        # 绘制暂停按钮
        buttons = pygame.image.load(os.path.join(resources_path, "selected-buttons.png")).convert_alpha()
        rect = pygame.Rect(164, 10, 60, 60)
        pause_button = buttons.subsurface(rect).copy()
        screen.blit(pause_button, (10, 90))
        
        # 绘制暂停菜单
        if self.game_state == 1:
            rect = pygame.Rect(18, 212, 100, 100)
            play_button = buttons.subsurface(rect).copy()
            rect = pygame.Rect(24, 4, 100, 100)
            replay_button = buttons.subsurface(rect).copy()
            screen.blit(play_button, (500, 200))
            screen.blit(replay_button, (500, 300))
            
        # 绘制关卡通关界面
        self.draw_level_cleared(screen)
        
        # 绘制关卡失败界面
        self.draw_level_failed(screen)
        
    def draw_level_cleared(self, screen):
        if self.game_state == 4:
            bold_font3 = pygame.font.SysFont("arial", 50, bold=True)
            bold_font2 = pygame.font.SysFont("arial", 40, bold=True)
            level_cleared = bold_font3.render("Level Cleared!", 1, (255, 255, 255))
            score_level_cleared = bold_font2.render(str(self.score), 1, (255, 255, 255))
            
            rect = pygame.Rect(300, 0, 600, 800)
            pygame.draw.rect(screen, (0, 0, 0), rect)
            screen.blit(level_cleared, (450, 90))
            
            resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
            stars = pygame.image.load(os.path.join(resources_path, "stars-edited.png")).convert_alpha()
            rect = pygame.Rect(0, 0, 200, 200)
            star1 = stars.subsurface(rect).copy()
            rect = pygame.Rect(204, 0, 200, 200)
            star2 = stars.subsurface(rect).copy()
            rect = pygame.Rect(426, 0, 200, 200)
            star3 = stars.subsurface(rect).copy()
            
            if self.score >= self.one_star and self.score <= self.two_star:
                screen.blit(star1, (310, 190))
            if self.score >= self.two_star and self.score <= self.three_star:
                screen.blit(star1, (310, 190))
                screen.blit(star2, (500, 170))
            if self.score >= self.three_star:
                screen.blit(star1, (310, 190))
                screen.blit(star2, (500, 170))
                screen.blit(star3, (700, 200))
                
            screen.blit(score_level_cleared, (550, 400))
            buttons = pygame.image.load(os.path.join(resources_path, "selected-buttons.png")).convert_alpha()
            rect = pygame.Rect(24, 4, 100, 100)
            replay_button = buttons.subsurface(rect).copy()
            rect = pygame.Rect(142, 365, 130, 100)
            next_button = buttons.subsurface(rect).copy()
            screen.blit(replay_button, (510, 480))
            screen.blit(next_button, (620, 480))
            
    def draw_level_failed(self, screen):
        if self.game_state == 3:
            bold_font3 = pygame.font.SysFont("arial", 50, bold=True)
            failed = bold_font3.render("Level Failed", 1, (255, 255, 255))
            
            rect = pygame.Rect(300, 0, 600, 800)
            pygame.draw.rect(screen, (0, 0, 0), rect)
            screen.blit(failed, (450, 90))
            
            resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
            pig_happy = pygame.image.load(os.path.join(resources_path, "pig_failed.png")).convert_alpha()
            screen.blit(pig_happy, (380, 120))
            
            buttons = pygame.image.load(os.path.join(resources_path, "selected-buttons.png")).convert_alpha()
            rect = pygame.Rect(24, 4, 100, 100)
            replay_button = buttons.subsurface(rect).copy()
            screen.blit(replay_button, (520, 460))
            
    def sling_action(self, screen):
        # 弹弓行为
        v = self.vector((135, 450), (self.x_mouse, self.y_mouse))
        uv = self.unit_vector(v)
        uv1 = uv[0]
        uv2 = uv[1]
        self.mouse_distance = self.distance(135, 450, self.x_mouse, self.y_mouse)
        pu = (uv1*self.rope_lenght+135, uv2*self.rope_lenght+450)
        bigger_rope = 102
        x_redbird = self.x_mouse - 20
        y_redbird = self.y_mouse - 20
        
        resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
        redbird = pygame.image.load(os.path.join(resources_path, "red-bird3.png")).convert_alpha()
        
        if self.mouse_distance > self.rope_lenght:
            pux, puy = pu
            pux -= 20
            puy -= 20
            pul = pux, puy
            screen.blit(redbird, pul)
            pu2 = (uv1*self.rope_lenght+135, uv2*self.rope_lenght+450)
            pygame.draw.line(screen, (0, 0, 0), (160, 450), pu2, 5)
            pygame.draw.line(screen, (0, 0, 0), (135, 450), pu2, 5)
        else:
            pu3 = (uv1*self.mouse_distance+135, uv2*self.mouse_distance+450)
            pygame.draw.line(screen, (0, 0, 0), (160, 450), pu3, 5)
            screen.blit(redbird, (x_redbird, y_redbird))
            pygame.draw.line(screen, (0, 0, 0), (135, 450), pu3, 5)
            
        # 计算发射角度
        dy = self.y_mouse - 450
        dx = self.x_mouse - 135
        if dx == 0:
            dx = 0.00000000000001
        self.angle = math.atan((float(dy))/dx)
        
    def handle_event(self, event):
        import time
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.x_mouse, self.y_mouse = pygame.mouse.get_pos()
            if self.x_mouse > 100 and self.x_mouse < 250 and self.y_mouse > 370 and self.y_mouse < 550:
                self.mouse_pressed = True
                
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.x_mouse, self.y_mouse = pygame.mouse.get_pos()
            if self.mouse_pressed:
                self.mouse_pressed = False
                if self.number_of_birds > 0:
                    self.number_of_birds -= 1
                    self.t1 = time.time()*1000
                    xo = 154
                    yo = 156
                    if self.mouse_distance > self.rope_lenght:
                        self.mouse_distance = self.rope_lenght
                    
                    from characters import Bird
                    if self.x_mouse < 135+5:
                        bird = Bird(self.mouse_distance, self.angle, xo, yo, self.space)
                        self.birds.append(bird)
                    else:
                        bird = Bird(-self.mouse_distance, self.angle, xo, yo, self.space)
                        self.birds.append(bird)
                        
                    if self.number_of_birds == 0:
                        self.t2 = time.time()
                        
            # 处理菜单按钮
            if self.x_mouse < 60 and self.y_mouse < 155 and self.y_mouse > 90:
                self.game_state = 1
                
            if self.game_state == 1:
                if self.x_mouse > 500 and self.y_mouse > 200 and self.y_mouse < 300:
                    # 继续游戏
                    self.game_state = 0
                if self.x_mouse > 500 and self.y_mouse > 300:
                    # 重新开始
                    self.cleanup_level()
                    self.load_level()
                    self.game_state = 0
                    self.bird_path = []
                    self.score = 0
                    self.bonus_score_once = True
                    self.t1 = 0
                    self.counter = 0
                    
            if self.game_state == 3:
                # 重新开始失败的关卡
                if self.x_mouse > 500 and self.x_mouse < 620 and self.y_mouse > 450:
                    self.cleanup_level()
                    self.load_level()
                    self.game_state = 0
                    self.bird_path = []
                    self.score = 0
                    self.bonus_score_once = True
                    
            if self.game_state == 4:
                # 下一关
                if self.x_mouse > 610 and self.y_mouse > 450:
                    self.cleanup_level()
                    self.level_number += 1
                    if self.level_number >= len(self.levels):
                        self.level_number = 0
                    self.load_level()
                    self.game_state = 0
                    self.bird_path = []
                    self.score = 0
                    self.bonus_score_once = True
                # 重新开始当前关卡
                if self.x_mouse < 610 and self.x_mouse > 500 and self.y_mouse > 450:
                    self.cleanup_level()
                    self.load_level()
                    self.game_state = 0
                    self.bird_path = []
                    self.score = 0
                    self.bonus_score_once = True
                    
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            # 重新开始关卡
            self.cleanup_level()
            self.load_level()
            self.game_state = 0
            self.bird_path = []
            self.score = 0
            self.bonus_score_once = True
            
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            # 退出游戏
            pygame.quit()
            sys.exit()
            
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_w:
            # 切换墙
            import pymunk as pm
            for line in self.space.static_shapes:
                if line.b == (1200.0, 800.0):
                    self.space.remove(line)
                    break
            else:
                static_body = pm.Body(body_type=pm.Body.STATIC)
                static_lines1 = [pm.Segment(static_body, (1200.0, 060.0), (1200.0, 800.0), 0.0)]
                for line in static_lines1:
                    line.elasticity = 0.95
                    line.friction = 1
                    line.collision_type = 3
                self.space.add(static_body)
                for line in static_lines1:
                    self.space.add(line)
                    
    def to_pygame(self, p):
        """Convert pymunk to pygame coordinates"""
        return int(p.x), int(-p.y+600)
        
    def vector(self, p0, p1):
        """Return the vector of the points
        p0 = (xo,yo), p1 = (x1,y1)"""
        a = p1[0] - p0[0]
        b = p1[1] - p0[1]
        return (a, b)
        
    def unit_vector(self, v):
        """Return the unit vector of the points
        v = (a,b)"""
        h = ((v[0]**2)+(v[1]**2))**0.5
        if h == 0:
            h = 0.000000000000001
        ua = v[0] / h
        ub = v[1] / h
        return (ua, ub)
        
    def distance(self, xo, yo, x, y):
        """distance between points"""
        dx = x - xo
        dy = y - yo
        d = ((dx ** 2) + (dy ** 2)) ** 0.5
        return d
        
    def load_pig_image(self):
        resources_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "images")
        full_sprite = pygame.image.load(os.path.join(resources_path, "full-sprite.png")).convert_alpha()
        rect = pygame.Rect(181, 1050, 50, 50)
        cropped = full_sprite.subsurface(rect).copy()
        pig_image = pygame.transform.scale(cropped, (30, 30))
        return pig_image
        
    def post_solve_bird_pig(self, arbiter, space, _):
        """Collision between bird and pig"""
        surface=pygame.display.get_surface()
        a, b = arbiter.shapes
        bird_body = a.body
        pig_body = b.body
        p = self.to_pygame(bird_body.position)
        p2 = self.to_pygame(pig_body.position)
        r = 30
        pygame.draw.circle(surface, (0, 0, 0), p, r, 4)
        pygame.draw.circle(surface, (255, 0, 0), p2, r, 4)
        pigs_to_remove = []
        for pig in self.pigs:
            if pig_body == pig.body:
                pig.life -= 20
                pigs_to_remove.append(pig)
                self.score += 10000
        for pig in pigs_to_remove:
            space.remove(pig.shape, pig.shape.body)
            self.pigs.remove(pig)
            
    def post_solve_bird_wood(self, arbiter, space, _):
        """Collision between bird and wood"""
        poly_to_remove = []
        if arbiter.total_impulse.length > 1100:
            a, b = arbiter.shapes
            for column in self.columns:
                if b == column.shape:
                    poly_to_remove.append(column)
            for beam in self.beams:
                if b == beam.shape:
                    poly_to_remove.append(beam)
            for poly in poly_to_remove:
                if poly in self.columns:
                    self.columns.remove(poly)
                if poly in self.beams:
                    self.beams.remove(poly)
            space.remove(b, b.body)
            self.score += 5000
            
    def post_solve_pig_wood(self, arbiter, space, _):
        """Collision between pig and wood"""
        pigs_to_remove = []
        if arbiter.total_impulse.length > 700:
            pig_shape, wood_shape = arbiter.shapes
            for pig in self.pigs:
                if pig_shape == pig.shape:
                    pig.life -= 20
                    self.score += 10000
                    if pig.life <= 0:
                        pigs_to_remove.append(pig)
        for pig in pigs_to_remove:
            space.remove(pig.shape, pig.shape.body)
            self.pigs.remove(pig)
