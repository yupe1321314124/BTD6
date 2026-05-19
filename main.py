
import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1100, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BTD")

clock = pygame.time.Clock()

# ==================================================
# LOAD IMAGES
# ==================================================

map_img = pygame.image.load("Map.png")
map_img = pygame.transform.scale(map_img, (WIDTH, HEIGHT))

tower_img = pygame.image.load("Dartmonkeys.png")
tower_img = pygame.transform.scale(tower_img, (80, 80))

enemy_img = pygame.image.load("balloon.png")
enemy_img = pygame.transform.scale(enemy_img, (45, 55))

boss_img = pygame.image.load("Moab.png")
boss_img = pygame.transform.scale(boss_img, (130, 85))

hero_img = pygame.image.load("Sauda.png")
hero_img = pygame.transform.scale(hero_img, (95, 95))


 #money_img = pygame.image.load("money.png")
 #money_img = pygame.transform.scale(money_img, (55,55))


WHITE = (255,255,255)
BLACK = (20,20,30)
RED = (255,80,80)
GREEN = (50,255,100)
YELLOW = (255,220,40)
BLUE = (100,180,255)
PURPLE = (180,100,255)

font = pygame.font.SysFont("arial", 28)
money_font = pygame.font.SysFont("arial", 42, bold=True)
big_font = pygame.font.SysFont("arial", 50)

# ==================================================
# PATH
# ==================================================

path = [
    (0, 215),

    # top lane
    (235, 215),
    (235, 78),

    # upper middle
    (430, 78),
    (430, 322),

    # left side down
    (120, 322),
    (120, 540),

    # bottom lane
    (620, 540),
    (620, 220),

    # right side
    (900, 220),
    (900, 430),

    # finish
    (1100, 430)]
# ==================================================
# GAME VARIABLES
# ==================================================

money = 500
base_hp = 40
wave = 1
MAX_WAVE = 40

spawn_timer = 0
enemy_spawned = 0
enemies_per_wave = 10

game_won = False

selected_unit = None

placing_tower = False
placing_hero = False

# ==================================================
# ENEMY
# ==================================================

class Enemy:

    def __init__(self):

        self.path_index = 0

        self.x, self.y = path[0]

        self.speed = 1.4 + wave * 0.05

        self.hp = 70 + wave * 15
        self.max_hp = self.hp

        self.reward = 30
        self.is_boss = False

    def move(self):

        global base_hp

        if self.path_index + 1 >= len(path):

            base_hp -= 1
            return False

        tx, ty = path[self.path_index + 1]

        dx = tx - self.x
        dy = ty - self.y

        distance = math.sqrt(dx * dx + dy * dy)

        if distance != 0:

            dx /= distance
            dy /= distance

        self.x += dx * self.speed
        self.y += dy * self.speed

        if distance < self.speed + 2:

            self.path_index += 1

        return True

    def draw(self):

        rect = enemy_img.get_rect(center=(self.x,self.y))
        screen.blit(enemy_img, rect)

        hp_width = 40 * (self.hp / self.max_hp)

        pygame.draw.rect(screen,
                         RED,
                         (self.x - 20,
                          self.y - 35,
                          40,
                          6))

        pygame.draw.rect(screen,
                         GREEN,
                         (self.x - 20,
                          self.y - 35,
                          hp_width,
                          6))

# ==================================================
# BOSS
# ==================================================

class Boss(Enemy):

    def __init__(self):

        super().__init__()

        self.hp = 2500 + wave * 600
        self.max_hp = self.hp

        self.speed = 0.9

        self.reward = 1000

        self.is_boss = True

    def draw(self):

        rect = boss_img.get_rect(center=(self.x,self.y))
        screen.blit(boss_img, rect)

        hp_width = 120 * (self.hp / self.max_hp)

        pygame.draw.rect(screen,
                         RED,
                         (self.x - 60,
                          self.y - 60,
                          120,
                          10))

        pygame.draw.rect(screen,
                         GREEN,
                         (self.x - 60,
                          self.y - 60,
                          hp_width,
                          10))

# ==================================================
# BULLET
# ==================================================

class Bullet:

    def __init__(self, x, y, enemy, damage):

        self.x = x
        self.y = y

        self.enemy = enemy

        self.speed = 13
        self.damage = damage

    def move(self):

        if self.enemy not in enemies:
            return False

        dx = self.enemy.x - self.x
        dy = self.enemy.y - self.y

        distance = math.sqrt(dx * dx + dy * dy)

        if distance != 0:

            dx /= distance
            dy /= distance

        self.x += dx * self.speed
        self.y += dy * self.speed

        if distance < 15:

            self.enemy.hp -= self.damage
            return False

        return True

    def draw(self):

        pygame.draw.circle(screen,
                           YELLOW,
                           (int(self.x), int(self.y)),
                           6)

# ==================================================
# MONKEY TOWER
# ==================================================

class Tower:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.level = 1

        self.range = 190
        self.cooldown = 0

        self.damage = 22

        self.upgrade_cost = 180

    def upgrade(self):

        global money

        if money >= self.upgrade_cost:

            money -= self.upgrade_cost

            self.level += 1

            self.damage += 15

            self.range += 20

            self.upgrade_cost += 120

    def update(self):

        global bullets

        if self.cooldown > 0:
            self.cooldown -= 1

        for enemy in enemies:

            dist = math.dist((self.x,self.y),
                             (enemy.x,enemy.y))

            if dist <= self.range:

                if self.cooldown <= 0:

                    bullets.append(
                        Bullet(self.x,
                               self.y,
                               enemy,
                               self.damage)
                    )

                    self.cooldown = max(6,
                                        18 - self.level)

                    break

    def draw(self):

        if selected_unit == self:

            pygame.draw.circle(screen,
                               WHITE,
                               (self.x,self.y),
                               self.range,
                               2)

        rect = tower_img.get_rect(center=(self.x,self.y))
        screen.blit(tower_img, rect)

        lvl_text = font.render(f"Lv.{self.level}",
                               True,
                               YELLOW)

        screen.blit(lvl_text,
                    (self.x - 25,
                     self.y - 70))

# ==================================================
# HERO
# ==================================================

class Hero:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.level = 1

        self.range = 110

        self.damage = 70

        self.cooldown = 0

        self.ability1_cd = 0
        self.ability2_cd = 0

        self.slashing = False
        self.slash_timer = 0

        self.spin_attack = False
        self.spin_timer = 0

    def level_up(self):

        self.level += 1

        self.damage += 10

        self.range += 2

    def update(self):

        if self.cooldown > 0:
            self.cooldown -= 1

        if self.ability1_cd > 0:
            self.ability1_cd -= 1

        if self.ability2_cd > 0:
            self.ability2_cd -= 1

        # NORMAL ATTACK
        for enemy in enemies:

            dist = math.dist((self.x,self.y),
                             (enemy.x,enemy.y))

            if dist <= self.range:

                if self.cooldown <= 0:

                    enemy.hp -= self.damage

                    self.cooldown = max(10,
                                        28 - self.level)

                    break

        # DASH SLASH
        if self.slashing:

            self.slash_timer -= 1

            self.x += 8

            for enemy in enemies:

                dist = math.dist((self.x,self.y),
                                 (enemy.x,enemy.y))

                if dist <= 120:

                    enemy.hp -= 25 + self.level * 8

            if self.slash_timer <= 0:

                self.slashing = False

        # SPIN ATTACK
        if self.spin_attack:

            self.spin_timer -= 1

            for enemy in enemies:

                dist = math.dist((self.x,self.y),
                                 (enemy.x,enemy.y))

                if dist <= 160:

                    enemy.hp -= 10 + self.level * 4

            if self.spin_timer <= 0:

                self.spin_attack = False

    def ability1(self):

        if self.ability1_cd <= 0:

            self.slashing = True

            self.slash_timer = 240

            self.ability1_cd = 900

    def ability2(self):

        if self.ability2_cd <= 0:

            self.spin_attack = True

            self.spin_timer = 180

            self.ability2_cd = 600

    def draw(self):

        if selected_unit == self:

            pygame.draw.circle(screen,
                               BLUE,
                               (self.x,self.y),
                               self.range,
                               2)

        rect = hero_img.get_rect(center=(self.x,self.y))
        screen.blit(hero_img, rect)

        lvl_text = font.render(f"Hero Lv.{self.level}",
                               True,
                               WHITE)

        screen.blit(lvl_text,
                    (self.x - 50,
                     self.y - 90))

# ==================================================
# LISTS
# ==================================================

enemies = []
bullets = []
towers = []

hero = None

# ==================================================
# UI
# ==================================================

def draw_ui():

    # MONEY
    money_text = money_font.render(f"{money}$",
                                   True,
                                   YELLOW)

    screen.blit(money_text, (90, 15))

    # OPTIONAL MONEY IMAGE
    # screen.blit(money_img, (20,10))

    hp_text = font.render(f"HP: {base_hp}",
                          True,
                          WHITE)

    wave_text = font.render(f"Wave: {wave}/40",
                            True,
                            WHITE)

    screen.blit(hp_text, (20,75))
    screen.blit(wave_text, (20,110))

    # SIDE PANEL
    pygame.draw.rect(screen,
                     (30,30,40),
                     (880, 0, 220, 650))

    pygame.draw.line(screen,
                     WHITE,
                     (880,0),
                     (880,650),
                     3)

    title = font.render("TOWERS",
                        True,
                        YELLOW)

    screen.blit(title, (940,20))

    # MONKEY BUTTON
    global monkey_button
    monkey_button = pygame.Rect(905, 80, 170, 100)

    pygame.draw.rect(screen,
                     (60,60,80),
                     monkey_button,
                     border_radius=12)

    monkey_icon = pygame.transform.scale(tower_img,
                                         (70,70))

    screen.blit(monkey_icon, (920,95))

    monkey_text = font.render("$120",
                              True,
                              WHITE)

    screen.blit(monkey_text, (1000,110))

    # HERO BUTTON
    global hero_button
    hero_button = pygame.Rect(905, 220, 170, 100)

    pygame.draw.rect(screen,
                     (60,60,80),
                     hero_button,
                     border_radius=12)

    hero_icon = pygame.transform.scale(hero_img,
                                       (70,70))

    screen.blit(hero_icon, (920,235))

    hero_text = font.render("$700",
                            True,
                            WHITE)

    screen.blit(hero_text, (1000,250))

    # ABILITY UI
    if hero:

        pygame.draw.circle(screen,
                           (255,220,50),
                           (960, 420),
                           45)

        q_text = font.render("Q",
                             True,
                             BLACK)

        screen.blit(q_text, (950,405))

        pygame.draw.circle(screen,
                           PURPLE,
                           (1040, 420),
                           45)

        e_text = font.render("E",
                             True,
                             BLACK)

        screen.blit(e_text, (1030,405))

# ==================================================
# MAIN LOOP
# ==================================================

running = True

while running:

    clock.tick(144)

    screen.blit(map_img, (0,0))

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mx, my = pygame.mouse.get_pos()

            # CLICK MONKEY BUTTON
            if monkey_button.collidepoint((mx,my)):

                placing_tower = True
                placing_hero = False

            # CLICK HERO BUTTON
            elif hero_button.collidepoint((mx,my)):

                placing_hero = True
                placing_tower = False

            # PLACE TOWER
            elif placing_tower:

                if money >= 120 and mx < 880:

                    towers.append(Tower(mx,my))

                    money -= 120

                    placing_tower = False

            # PLACE HERO
            elif placing_hero:

                if hero is None and money >= 700 and mx < 880:

                    hero = Hero(mx,my)

                    money -= 700

                    placing_hero = False

            # SELECT UNIT
            selected_unit = None

            for tower in towers:

                dist = math.dist((mx,my),
                                 (tower.x,tower.y))

                if dist <= 45:

                    selected_unit = tower

            if hero:

                dist = math.dist((mx,my),
                                 (hero.x,hero.y))

                if dist <= 50:

                    selected_unit = hero

            # MIDDLE CLICK UPGRADE
            if event.button == 2:

                for tower in towers:

                    dist = math.dist((mx,my),
                                     (tower.x,tower.y))

                    if dist <= 50:

                        tower.upgrade()

        # HERO ABILITIES
        if event.type == pygame.KEYDOWN:

            if hero:

                if event.key == pygame.K_q:
                    hero.ability1()

                if event.key == pygame.K_e:
                    hero.ability2()

    # SPAWN ENEMIES
    if not game_won:

        spawn_timer += 1

        if enemy_spawned < enemies_per_wave:

            if spawn_timer >= 45:

                if wave == 40:

                    if enemy_spawned < 3:
                        enemies.append(Boss())
                    else:
                        enemies.append(Enemy())

                elif wave % 5 == 0 and enemy_spawned == 0:

                    enemies.append(Boss())

                else:

                    enemies.append(Enemy())

                enemy_spawned += 1
                spawn_timer = 0

    # NEXT WAVE
    if enemy_spawned >= enemies_per_wave and len(enemies) == 0:

        if wave < MAX_WAVE:

            wave += 1

            enemy_spawned = 0

            enemies_per_wave += 2

            money += 350

            if hero:
                hero.level_up()

        else:
            game_won = True

    # HERO
    if hero:

        hero.update()
        hero.draw()

    # TOWERS
    for tower in towers:

        tower.update()
        tower.draw()

    # BULLETS
    for bullet in bullets[:]:

        if bullet.move():

            bullet.draw()

        else:

            bullets.remove(bullet)

    # ENEMIES
    for enemy in enemies[:]:

        alive = enemy.move()

        if not alive:

            enemies.remove(enemy)
            continue

        if enemy.hp <= 0:

            enemies.remove(enemy)

            money += enemy.reward

            continue

        enemy.draw()

    # UI
    draw_ui()

    # GHOST PREVIEW
    mx, my = pygame.mouse.get_pos()

    if placing_tower:

        ghost = pygame.transform.scale(tower_img,
                                       (80,80))

        ghost.set_alpha(150)

        rect = ghost.get_rect(center=(mx,my))

        screen.blit(ghost, rect)

    if placing_hero:

        ghost = pygame.transform.scale(hero_img,
                                       (95,95))

        ghost.set_alpha(150)

        rect = ghost.get_rect(center=(mx,my))

        screen.blit(ghost, rect)

    # WIN
    if game_won:

        win = big_font.render("YOU BEAT WAVE 40!",
                              True,
                              GREEN)

        screen.blit(win,
                    (260, 260))

    # GAME OVER
    if base_hp <= 0:

        over = big_font.render("GAME OVER",
                               True,
                               RED)

        screen.blit(over,
                    (350, 260))

    pygame.display.flip()

pygame.quit()