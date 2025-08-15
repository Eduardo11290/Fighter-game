import pygame
import random
import button
import os


pygame.init()
clock = pygame.time.Clock()
fps = 60

# game window
bottom_panel = 100
screen_width = 600
screen_height = 300 + bottom_panel
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Craiova game")

# define game variables
current_fighter = 1
total_fighters = 3
action_cooldown = 0
action_wait_time = 60
attack = False
potion = False
game_over = 0

# define fonts
font = pygame.font.SysFont("Times New Roman", 20)
big_font = pygame.font.SysFont("Times New Roman", 60)

# Define colors
red = (255, 0, 0)
green = (0, 255, 0)

# load images
#background image
background = pygame.transform.scale(pygame.image.load("background.png"), (screen_width, screen_height))
def draw_bg():
    screen.blit(background, (0, 0))
#panel image
panel_img = pygame.transform.scale(pygame.image.load("panel.png"), (screen_width, bottom_panel))
def draw_panel():
    pygame.draw.rect(screen, (255, 255, 255), (0, screen_height - bottom_panel, screen_width, bottom_panel))
    screen.blit(panel_img, (0, screen_height - bottom_panel))
    draw_text(f"{knight.name} HP: {knight.hp}", font, red, 20, screen_height - bottom_panel + 10)
    for count, i in enumerate(reversed(bandit_list)):
        draw_text(f"{i.name} HP: {i.hp}", font, red, 450, (screen_height - bottom_panel + 10) + count * 40)
#restart button image
restart_img = pygame.image.load("restart.png").convert_alpha()
#sword imamge
sword_img = pygame.image.load("sword_normal.png").convert_alpha()
#potion image
potion_img = pygame.image.load("potion.png").convert_alpha()

#create function for drawing text
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

#fighter class
class Fighter():
    def __init__(self, x, y, name, max_hp, strength, potions, flip=False, idle_frames=6, attack_frames=6, hurt_frames=2, dead_frames=3):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.strength = strength
        self.start_potions = potions
        self.potions = potions
        self.alive = True
        self.animation_list = []
        self.frame_index = 0
        self.action = 0
        self.update_time = pygame.time.get_ticks()
        # Load idle images
        temp_list = []
        for i in range(idle_frames):
            filename = f"{self.name}{i}.png"
            if os.path.exists(filename):
                img = pygame.image.load(filename).convert_alpha()
                if flip:
                    img = pygame.transform.flip(img, True, False)
                img = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
                temp_list.append(img)
        self.animation_list.append(temp_list)

        # Load attack images
        temp_list = []
        for i in range(attack_frames):
            filename = f"{self.name}_attack{i}.png"
            if os.path.exists(filename):
                img = pygame.image.load(filename).convert_alpha()
                if flip:
                    img = pygame.transform.flip(img, True, False)
                img = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
                temp_list.append(img)
        self.animation_list.append(temp_list)

        # Load hurt images
        temp_list = []
        for i in range(hurt_frames):
            filename = f"{self.name}_hurt{i}.png"
            if os.path.exists(filename):
                img = pygame.image.load(filename).convert_alpha()
                if flip:
                    img = pygame.transform.flip(img, True, False)
                img = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
                temp_list.append(img)
        self.animation_list.append(temp_list)

        #load death images
        temp_list = []
        for i in range(dead_frames):
            filename = f"{self.name}_dead{i}.png"
            if os.path.exists(filename):
                img = pygame.image.load(filename).convert_alpha()
                if flip:
                    img = pygame.transform.flip(img, True, False)
                img = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
                temp_list.append(img)
        self.animation_list.append(temp_list)

        self.image = self.animation_list[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

    def update(self):
        animation_cooldown = 100
        #handle animation
        #update image
        self.image = self.animation_list[self.action][self.frame_index]
        #check if enough time has passed since the last update
        if pygame.time.get_ticks() - self.update_time > animation_cooldown:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
            #if the animation has run out then reset back to the start
            if self.frame_index >= len(self.animation_list[self.action]):
                if self.action == 3:
                    self.frame_index = len(self.animation_list[self.action]) - 1  # keep on last frame of death
                else:
                    self.idle()

    def idle(self):
        #set variables to idle animation
        self.action = 0
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def attack(self, target):
        #deal damage to enemy
        rand = random.randint(-5, +5)
        damage = self.strength + rand
        target.hp -= damage
        #run enemy hurt animation
        target.hurt()
        #check if target has died
        if target.hp < 1:
            target.hp = 0
            target.alive = False
            target.death()
        damage_text = DamageText(target.rect.centerx, target.rect.y, str(damage), red)
        damage_text_group.add(damage_text)
        #set variables to attack animation
        self.action = 1
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def hurt(self):
        #set variables to hurt animation
        self.action = 2
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def death(self):
        #set variables to death animation
        self.action = 3
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def reset(self):
        self.alive = True
        self.potions = self.start_potions
        self.hp = self.max_hp
        self.frame_index = 0
        self.action = 0
        self.update_time = pygame.time.get_ticks()

    def draw(self):
        screen.blit(self.animation_list[self.action][self.frame_index], self.rect)

class health_bar():
    def __init__(self, x, y, hp, max_hp):
        self.x = x
        self.y = y
        self.hp = hp
        self.max_hp = max_hp

    def draw(self, hp):
        #update with new health
        self.hp = hp
        #calculate health ratio
        ratio = self.hp / self.max_hp
        pygame.draw.rect(screen, red, (self.x, self.y, 100, 20))
        pygame.draw.rect(screen, green, (self.x, self.y, 100 * ratio, 20))

class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, color):
        pygame.sprite.Sprite.__init__(self)
        self.image = font.render(damage, True, color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.counter = 0

    def update(self):
        #move damage text up
        self.rect.y -= 1
        #delete the text after a few seconds
        self.counter -= 1
        if self.counter > 30:
            self.kill()

damage_text_group = pygame.sprite.Group()



# create fighters
knight = Fighter(100, 170, "Fighter", 30, 10, 3, idle_frames=6, attack_frames=6, hurt_frames=2, dead_frames=3)
bandit1 = Fighter(550, 170, "Bandit", 20, 5, 1, flip=True, idle_frames=6, attack_frames=4, hurt_frames=3, dead_frames=3)
bandit2 = Fighter(400, 170, "Bandit", 20, 5, 1, flip=True, idle_frames=6, attack_frames=4, hurt_frames=3, dead_frames=3)
bandit_list = [bandit1, bandit2]

# create health bars
knight_healt_bar = health_bar(20, screen_height - bottom_panel + 30, knight.hp, knight.max_hp)
bandit1_health_bar = health_bar(450, screen_height - bottom_panel + 70, bandit1.hp, bandit1.max_hp)
bandit2_health_bar = health_bar(450, screen_height - bottom_panel + 30, bandit2.hp, bandit2.max_hp)

#create buttons
potion_button = button.Button(screen, 40, screen_height - bottom_panel + 60, potion_img, 34, 34)
restart_button = button.Button(screen, 300, 120, restart_img, 50, 50)

# main loop
run = True
while run:
    clock.tick(fps)

    # handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    # draw background
    draw_bg()
    draw_panel()

    # draw health bars
    knight_healt_bar.draw(knight.hp)
    bandit1_health_bar.draw(bandit1.hp)
    bandit2_health_bar.draw(bandit2.hp)

    # draw fighters
    knight.update()
    knight.draw()
    for bandit in bandit_list:
        bandit.update()
        bandit.draw()


    #draw damage text
    damage_text_group.update()
    damage_text_group.draw(screen)
    #control player actions
    # click detection
    attack = False
    potion = False
    target = None
    pos = pygame.mouse.get_pos()
    mouse_pressed = pygame.mouse.get_pressed()[0]
    pygame.mouse.set_visible(True)

    for bandit in reversed(bandit_list):  # check top-most first
        if bandit.alive and bandit.rect.collidepoint(pos):
            #makes mouse cursor invisible when hovering over bandit
            pygame.mouse.set_visible(False)
            # draw sword image instead of mouse at position
            screen.blit(sword_img, pos)
            if mouse_pressed:
                attack = True
                target = bandit
            break

    if potion_button.draw():
        print("Potion")
        potion = True
    #show number of potions remaining
    draw_text(str(knight.potions), font, red, 80, screen_height - bottom_panel + 70)        

    if game_over == 0:
        # player actions
        if knight.alive == True:
            if current_fighter == 1:
                action_cooldown += 1
                if action_cooldown >= action_wait_time:
                    if attack and target is not None:
                        knight.attack(target)
                        current_fighter += 1
                        action_cooldown = 0
                    #potion
                    if potion == True:
                        if knight.potions > 0:
                            #chech if the potion will heal the player beyond max health
                            if knight.max_hp - knight.hp > 15:
                                heal_amount = 15
                            else:
                                heal_amount = knight.max_hp - knight.hp
                            knight.hp += heal_amount
                            knight.potions -= 1
                            damage_text = DamageText(knight.rect.centerx, knight.rect.y, str(heal_amount), green)
                            damage_text_group.add(damage_text)
                            current_fighter += 1
                            action_cooldown = 0
        else:
            game_over = -1

        # enemy actions
        for count, bandit in enumerate(bandit_list):
            if current_fighter == 2 + count and bandit.alive:
                action_cooldown += 1
                if action_cooldown >= action_wait_time:
                    #chech if the potion will heal the bandit beyond max health
                    if bandit.potions > 0 and (bandit.hp / bandit.max_hp) < 0.5:
                        heal_amount = min(15, bandit.max_hp - bandit.hp)
                        bandit.hp += heal_amount
                        bandit.potions -= 1
                        damage_text = DamageText(bandit.rect.centerx, bandit.rect.y, str(heal_amount), green)
                        damage_text_group.add(damage_text)
                        print(f"Bandit {count+1} healed {heal_amount} HP!")
                    else:
                        bandit.attack(knight)
                    current_fighter += 1
                    action_cooldown = 0
            elif current_fighter == 2 + count:
                current_fighter += 1  # skip dead bandit
                    

        # reset fighter order
        if current_fighter > total_fighters:
            current_fighter = 1
    
    #check if all bandits are dead
    alive_bandits = 0
    for bandit in bandit_list:
        if bandit.alive == True:
            alive_bandits += 1
    if alive_bandits == 0:
        game_over = 1

    # check game over
    if game_over != 0:
        if game_over == 1:
            # Victory
            draw_text("Victory!", big_font, green, screen_width // 2 - 60, screen_height // 2 - 150)
        elif game_over == -1:
            # Defeat
            draw_text("Defeat!", big_font, red, screen_width // 2 - 50, screen_height // 2 - 150)
        if restart_button.draw():
            knight.reset()
            for bandit in bandit_list:
                bandit.reset()
            current_fighter = 1
            action_cooldown = 0
            game_over = 0
    pygame.display.update()

pygame.quit()
