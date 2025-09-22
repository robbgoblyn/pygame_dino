import pgzrun
import random
import math
from pygame import Rect, transform

WIDTH = 800
HEIGHT = 600
TITLE = "Dino Adventure"

game_started = False
game_over = False
music_on = True
sounds_on = True
moving_left = False
moving_right = False

def setup_game():
    global clouds
    clouds = []
    for i in range(3):
        clouds.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(80, 150),
            'speed': random.uniform(0.3, 1.0)
        })
    
    global mountain_img
    try:
        original_img = images.mountain
        new_width = int(original_img.get_width() * 1.5)
        new_height = int(original_img.get_height() * 1.5)
        mountain_img = transform.scale(original_img, (new_width, new_height))
    except:
        mountain_img = None

setup_game()

class Player:
    def __init__(self):
        self.x = 100
        self.y = 300
        self.velocity_y = 0
        self.velocity_x = 0
        self.jumping = False
        self.direction = 1
        self.actor = Actor('hero', (self.x, self.y))
        self.width = 40
        self.height = 60
        self.last_y = self.y
        
    def move(self):
        global moving_left, moving_right
        
        if moving_left:
            self.velocity_x = max(self.velocity_x - 0.5, -5)
            self.direction = -1
        elif moving_right:
            self.velocity_x = min(self.velocity_x + 0.5, 5)
            self.direction = 1
        else:
            if self.velocity_x > 0:
                self.velocity_x = max(self.velocity_x - 0.5, 0)
            elif self.velocity_x < 0:
                self.velocity_x = min(self.velocity_x + 0.5, 0)
        
        self.x += self.velocity_x
        
        self.velocity_y += 0.5
        self.last_y = self.y
        self.y += self.velocity_y
        
        player_rect = Rect(self.x - self.width/2, self.y - self.height/2, self.width, self.height)
        on_ground = False
        
        for platform in platforms:
            platform_rect = platform['rect']
            if (player_rect.colliderect(platform_rect) and 
                self.velocity_y > 0 and 
                self.last_y + self.height/2 <= platform_rect.top + 10):
                self.y = platform_rect.top - self.height/2
                self.velocity_y = 0
                self.jumping = False
                on_ground = True
                break
        
        if not on_ground and self.velocity_y == 0:
            self.velocity_y = 0.5
        
        if self.x < self.width/2:
            self.x = self.width/2
            self.velocity_x = 0
        elif self.x > WIDTH - self.width/2:
            self.x = WIDTH - self.width/2
            self.velocity_x = 0
            
        if self.y > HEIGHT + 100:
            global game_over
            game_over = True
            if sounds_on:
                sounds.game_over_sound.play()
            
        self.actor.x = int(self.x)
        self.actor.y = int(self.y)
            
    def draw_player(self):
        if self.velocity_x < 0:
            self.actor.flip_x = True
        elif self.velocity_x > 0:
            self.actor.flip_x = False
        self.actor.draw()
            
    def perform_jump(self):
        if not self.jumping:
            self.velocity_y = -12
            self.jumping = True
            if sounds_on:
                sounds.jump_sound.play()

class Foe:
    def __init__(self, x, y, patrol_range=100):
        self.x = x
        self.y = y
        self.start_x = x
        self.patrol_range = patrol_range
        self.direction = 1
        self.speed = random.uniform(1.5, 2.5)
        self.width = 40
        self.height = 40
        self.image_type = random.choice(['enemy', 'enemy2'])
        
    def patrol(self):
        self.x += self.speed * self.direction
        if abs(self.x - self.start_x) > self.patrol_range:
            self.direction *= -1
            
    def draw_foe(self):
        foe_actor = Actor(self.image_type, (int(self.x), int(self.y)))
        foe_actor.flip_x = (self.direction == -1)
        foe_actor.draw()

platforms = [
    {'rect': Rect(0, 550, 800, 50), 'image': 'ground'},
    {'rect': Rect(150, 450, 180, 20), 'image': 'ground2'},
    {'rect': Rect(450, 380, 180, 20), 'image': 'ground3'},
    {'rect': Rect(100, 300, 150, 20), 'image': 'ground'},
    {'rect': Rect(550, 250, 150, 20), 'image': 'ground2'},
]

player = Player()
foes = [
    Foe(300, 530), 
    Foe(600, 530), 
    Foe(200, 430), 
    Foe(500, 350)
]

def show_menu():
    screen.clear()
    screen.fill((30, 30, 60))
    
    try:
        img = images.indino_jones
        screen.blit('indino_jones', (WIDTH/2 - img.get_width()/2, HEIGHT/2 - img.get_height()/2))
    except:
        pass
    
    screen.draw.text("DINO ADVENTURE", center=(WIDTH/2, 100), fontsize=60, color="white", shadow=(1, 1))
    
    screen.draw.filled_rect(Rect(WIDTH/2-100, 200, 200, 50), (0, 100, 200))
    screen.draw.text("Start Game", center=(WIDTH/2, 225), fontsize=30, color="white")
    
    screen.draw.filled_rect(Rect(WIDTH/2-100, 270, 200, 50), (0, 150, 0) if music_on else (150, 0, 0))
    screen.draw.text("Music: ON" if music_on else "Music: OFF", center=(WIDTH/2, 295), fontsize=30, color="white")
    
    screen.draw.filled_rect(Rect(WIDTH/2-100, 340, 200, 50), (0, 150, 0) if sounds_on else (150, 0, 0))
    screen.draw.text("Sounds: ON" if sounds_on else "Sounds: OFF", center=(WIDTH/2, 365), fontsize=30, color="white")
    
    screen.draw.filled_rect(Rect(WIDTH/2-100, 410, 200, 50), (200, 0, 0))
    screen.draw.text("Exit", center=(WIDTH/2, 435), fontsize=30, color="white")

def show_game_over():
    screen.clear()
    screen.fill((50, 50, 50))
    try:
        img = images.game_over
        screen.blit('game_over', (WIDTH/2 - img.get_width()/2, HEIGHT/2 - img.get_height()/2 - 50))
    except:
        screen.draw.text("GAME OVER", center=(WIDTH/2, HEIGHT/2 - 50), fontsize=80, color="red")
    
    screen.draw.filled_rect(Rect(WIDTH/2-100, HEIGHT/2 + 50, 200, 50), (0, 200, 0))
    screen.draw.text("RETRY", center=(WIDTH/2, HEIGHT/2 + 75), fontsize=30, color="white")

def move_clouds():
    for cloud in clouds:
        cloud['x'] -= cloud['speed']
        if cloud['x'] < -100:
            cloud['x'] = WIDTH + 100
            cloud['y'] = random.randint(80, 150)

def play_music():
    if music_on:
        try:
            music.play('background_music')
            music.set_volume(0.5)
        except:
            pass

def stop_music():
    music.stop()

def update_game():
    global game_started, game_over
    
    if game_started and not game_over:
        player.move()
        move_clouds()
        
        for foe in foes:
            foe.patrol()
            
            if (abs(player.x - foe.x) < 40 and 
                abs(player.y - foe.y) < 50):
                if player.velocity_y > 0 and player.y < foe.y:
                    foes.remove(foe)
                    player.velocity_y = -8
                else:
                    game_over = True
                    if sounds_on:
                        sounds.game_over_sound.play()
                    stop_music()

def draw_screen():
    if not game_started:
        show_menu()
    elif game_over:
        show_game_over()
    else:
        screen.clear()
        screen.fill((135, 206, 235))
        
        try:
            screen.blit('sun', (700, 80))
        except:
            screen.draw.filled_circle((700, 80), 40, (255, 255, 0))
        
        for cloud in clouds:
            try:
                cloud_img = images.cloud
                scaled_cloud = transform.scale(cloud_img, (int(cloud_img.get_width() * 0.6), int(cloud_img.get_height() * 0.6)))
                screen.blit(scaled_cloud, (cloud['x'], cloud['y']))
            except:
                screen.draw.filled_circle((cloud['x'], cloud['y']), 15, (255, 255, 255))
        
        try:
            if mountain_img:
                screen.blit(mountain_img, (WIDTH/2 - mountain_img.get_width()/2, 350 - mountain_img.get_height()/2))
        except:
            pass
        
        for platform in platforms:
            try:
                img_name = platform['image']
                img = images.__dict__[img_name]
                img_width = img.get_width()
                repeat_count = int(platform['rect'].width / img_width) + 1
                
                for i in range(repeat_count):
                    screen.blit(img_name, (platform['rect'].x + i * img_width, platform['rect'].y))
            except:
                screen.draw.filled_rect(platform['rect'], (139, 69, 19))
        
        player.draw_player()
        for foe in foes:
            foe.draw_foe()
        
        screen.draw.text("Inimigos: " + str(len(foes)), (10, 10), color="black", fontsize=24)
        screen.draw.text("Use SETAS para mover", (10, 40), color="black", fontsize=24)
        screen.draw.text("APERTE SPACE PARA PULAR", (10, 70), color="black", fontsize=24)

def handle_key_press(key):
    if game_started and not game_over:
        if key == keys.SPACE:
            player.perform_jump()
        elif key == keys.LEFT:
            global moving_left
            moving_left = True
        elif key == keys.RIGHT:
            global moving_right
            moving_right = True

def handle_key_release(key):
    if game_started and not game_over:
        if key == keys.LEFT:
            global moving_left
            moving_left = False
        elif key == keys.RIGHT:
            global moving_right
            moving_right = False

def handle_mouse_click(pos):
    global game_started, game_over, music_on, sounds_on
    
    if not game_started:
        if WIDTH/2-100 <= pos[0] <= WIDTH/2+100 and 200 <= pos[1] <= 250:
            game_started = True
            play_music()
        
        elif WIDTH/2-100 <= pos[0] <= WIDTH/2+100 and 270 <= pos[1] <= 320:
            music_on = not music_on
            if music_on:
                play_music()
            else:
                stop_music()
        
        elif WIDTH/2-100 <= pos[0] <= WIDTH/2+100 and 340 <= pos[1] <= 390:
            sounds_on = not sounds_on
        
        elif WIDTH/2-100 <= pos[0] <= WIDTH/2+100 and 410 <= pos[1] <= 460:
            exit()
    
    elif game_over:
        if WIDTH/2-100 <= pos[0] <= WIDTH/2+100 and HEIGHT/2 + 50 <= pos[1] <= HEIGHT/2 + 100:
            game_over = False
            global player, foes
            player = Player()
            foes = [
                Foe(300, 530), 
                Foe(600, 530), 
                Foe(200, 430), 
                Foe(500, 350)
            ]
            play_music()

def update():
    update_game()

def draw():
    draw_screen()

def on_key_down(key):
    handle_key_press(key)

def on_key_up(key):
    handle_key_release(key)

def on_mouse_down(pos):
    handle_mouse_click(pos)

pgzrun.go()