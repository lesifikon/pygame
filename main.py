import pygame
from pygame import mixer
import sys
import os
import random
import csv
import button1
import math
from button import *


mixer.init()
pygame.init()

info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Божественный рофл")
pygame.display.set_icon(pygame.image.load('images/icon.webp'))

clock = pygame.time.Clock()
MAX_FPS = 60

fullscreen = False

# определить шрифт
font = pygame.font.Font('fonts/Roboto_Condensed-Black.ttf', 30)

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
pygame.mixer.music.load('sounds/music/menu/menu.mp3')
pygame.mixer.music.set_volume(0.3)  # громкомть музыки
pygame.mixer.music.play(-1, 0.0, 5000)

#=========================text======================
message = 'тралалела тралала. трипа тропа та та та. пр пр патапим.'
snip = font.render('', True, 'white')
counter = 0
speed = 1
done = False
#=========================text======================

def main_menu():
    bg = pygame.image.load('images/bg.png')

    # кнопки в меню
    play_button = ImageButton(WIDTH / 2 - (240 / 2), 280, 64, 32, "", "images/button/button_play1.png",
                              "images/button/button_play2.png", "sounds/click.mp3")
    exit_button = ImageButton(WIDTH / 2 + (100 / 2), 280, 64, 32, "", "images/button/button_exit1.png",
                              "images/button/button_exit2.png", "sounds/click.mp3")
    running = True
    while running:

        screen.fill((0, 0, 0))
        screen.blit(bg, (0, 0))

        font = pygame.font.Font(None, 72)
        text_surface = font.render("Божественный рофл", True, (121, 177, 201))
        text_rect = text_surface.get_rect(center=(300, 50))
        screen.blit(text_surface, text_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()

            if event.type == pygame.USEREVENT and event.button == exit_button:
                running = False
                pygame.quit()
                sys.exit()

            if event.type == pygame.USEREVENT and event.button == play_button:
                pygame.mixer.music.stop()
                fade()
                song1_game()
            # 23,06,2025 надо сделать ивент кнопок

            # это звук кнопок в меню
            for btn in [play_button, exit_button]:
                btn.handle_event(event)

        # это кнопки в меню
        for btn in [play_button, exit_button]:
            btn.check_hover(pygame.mouse.get_pos())
            btn.draw(screen)

        pygame.display.flip()


def song1_game():
    # игровые переменные
    GRAVITY = 0.75
    SCROLL_THRESH = 600
    ROWS = 16
    COLS = 150
    TILE_SIZE = HEIGHT // ROWS
    TILE_TYPES = 24
    MAX_LEVELS = 9
    screen_scroll = 0
    bg_scroll = 0
    level = 1
    start_game = False
    start_intro = False
    movement = True

    # как определять переменные действия игрока
    moving_left = False
    moving_right = False
    shoot = False
    grenade = False
    grenade_thrown = False

    font = pygame.font.Font('fonts/Roboto_Condensed-Black.ttf', 30)

    def draw_text(text, font, text_col, x, y):
        img = font.render(text, True, text_col)
        screen.blit(img, (x, y))

    # загрузка музыки и звуков
    pygame.mixer.music.load('sounds/music/hell/Dante.mp3')
    pygame.mixer.music.set_volume(0.1)  # громкомть музыки
    pygame.mixer.music.play(-1, 0.0, 5000)
    jump_fx = pygame.mixer.Sound('sounds/music/player/audio_jump.wav')
    jump_fx.set_volume(0.3)
    shot_fx = pygame.mixer.Sound('sounds/music/player/audio_shot.wav')
    shot_fx.set_volume(0.5)
    grenade_fx = pygame.mixer.Sound('sounds/music/player/audio_grenade.wav')
    grenade_fx.set_volume(0.5)
    hit_fx = pygame.mixer.Sound('sounds/music/player/audio_hit.mp3')
    hit_fx.set_volume(0.1)

    # загружайте изображение
    # кнопки
    play1_img = pygame.image.load('images/button/button_play1.png').convert_alpha()  # поменять потом на: уверен?
    exit1_img = pygame.image.load('images/button/button_exit1.png').convert_alpha()  # поменять потом на: ты можешь уйти
    restart_img = pygame.image.load('images/button/button_exit1.png').convert_alpha()  # поменять на: рестарт
    # задний фон
    pine1_img = pygame.image.load('Level Editor 1/pine1.png').convert_alpha()
    pine2_img = pygame.image.load('Level Editor 1/pine2.png').convert_alpha()
    pine3_img = pygame.image.load('Level Editor 1/pine3.png').convert_alpha()
    mountain_img = pygame.image.load('Level Editor 1/mountain.png').convert_alpha()
    sky_img = pygame.image.load('Level Editor 1/sky.png').convert_alpha()
    ## редактор карт
    ##================================================================
    # плитки нужно загрузить в список
    img_list = []
    for x in range(TILE_TYPES):
        img = pygame.image.load(f'Level Editor 1/tile/{x}.png')
        img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
        img_list.append(img)
    ##================================================================
    # крест
    cross_boss = pygame.image.load('images/cross_boss.png').convert_alpha()
    # меч
    sword_imd = pygame.image.load('images/sword strike/2.png').convert_alpha()
    # пуля
    bullet_img = pygame.image.load('images/bullet.png').convert_alpha()
    # граната
    grenade_img = pygame.image.load('images/grenade.png').convert_alpha()
    # боеприпасы
    health_box_img = pygame.image.load('images/health_box.png').convert_alpha()
    ammo_box_img = pygame.image.load('images/ammo_box.png').convert_alpha()
    grenade_box_img = pygame.image.load('images/grenade_box.png').convert_alpha()
    item_boxes = {
        'Health': health_box_img,
        'Ammo': ammo_box_img,
        'Grenade': grenade_box_img
    }

    def draw_bg():
        width = sky_img.get_width()
        for x in range(10):
            screen.blit(sky_img, ((x * width) - bg_scroll * 0.5, 0))
            screen.blit(mountain_img, ((x * width) - bg_scroll * 0.6, HEIGHT - mountain_img.get_height() - 389))
            screen.blit(pine1_img, ((x * width) - bg_scroll * 0.7, HEIGHT - pine1_img.get_height() - 190))
            screen.blit(pine2_img, ((x * width) - bg_scroll * 0.8, HEIGHT - pine2_img.get_height() - 140))
            screen.blit(pine3_img, ((x * width) - bg_scroll * 0.9, HEIGHT - pine2_img.get_height() + 100))

    # функция для сброса уровня
    def reset_level():
        enemy_grop.empty()
        enemy1_grop.empty()
        enemy2_grop.empty()
        bullet_group.empty()
        grenade_group.empty()
        exit_group.empty()
        item_box_group.empty()
        decoration_group.empty()
        water_group.empty()
        exit_group.empty()
        economy_group.empty()

        # пустой список тайлов
        data = []
        for row in range(ROWS):
            r = [-1] * COLS
            data.append(r)

        return data

    class Peoples(pygame.sprite.Sprite):
        def __init__(self, char_type, x, y, scale, speed, ammo, health, grenades):
            pygame.sprite.Sprite.__init__(self)
            self.alive = True
            self.char_type = char_type
            self.speed = speed
            self.ammo = ammo
            self.start_ammo = ammo
            self.shoot_cooldown = 0
            self.grenades = grenades
            self.health = health
            self.max_health = self.health
            self.direction = 1
            self.vel_y = 0
            self.jump = False
            self.in_air = True
            self.flip = False
            self.animation_list = []
            self.frame_index = 0
            self.action = 0
            self.update_time = pygame.time.get_ticks()
            self.moving = False
            # специальные переменные для ai_shoot
            self.move_counter = 0
            self.vision = pygame.Rect(0, 0, 150, 20)
            self.idling = False
            self.idling_counter = 0
            # специальные переменные для ai_boom
            self.move_counter1 = 0
            self.vision1 = pygame.Rect(0, 0, 150, 20)
            self.vision_1 = pygame.Rect(0, 0, 50, 20)
            self.idling1 = False
            self.idle_boom = True
            self.idling_counter1 = 0
            # специальные переменные для ai_boom
            self.move_counter2 = 0
            self.vision2 = pygame.Rect(0, 0, 150, 20)
            self.vision_2 = pygame.Rect(0, 0, 60, 20)
            self.idling2 = False
            self.idle_animal = True
            self.idling_counter2 = 0
            # специальные переменные для economy_of_sin
            self.vision3 = pygame.Rect(0, 0, 900, 20)
            self.vision_Boss0 = pygame.Rect(0, 0, 2000, 10)
            self.vision_Boss1 = pygame.Rect(0, 0, 2000, 10)
            self.vision_Boss2 = pygame.Rect(0, 0, 2, 2000)
            self.vision_Boss3 = pygame.Rect(0, 0, 2, 2000)
            self.vision_Boss4 = pygame.Rect(0, 0, 2, 2000)
            self.up_line = pygame.Rect(0, 0, 30000, 2)
            self.move_counter_boss = 0
            self.start = True
            self.see = False
            self.timer = 1050
            self.stage2 = False
            self.ammo_boss = 10000
            self.shoot_cooldown_boss = 0

            # загрузить все изображения для игроков
            animation_types = ['Idle', 'Run', 'Jump', 'Death', 'Event']
            for animation in animation_types:
                # сбросите временный список изображений
                temp_list = []
                # количество файлов в папке
                mum_of_frames = len(os.listdir(f'images/{self.char_type}/{animation}'))
                for i in range(mum_of_frames):
                    img = pygame.image.load(f'images/{self.char_type}/{animation}/{i}.png').convert_alpha()
                    img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
                    temp_list.append(img)
                self.animation_list.append(temp_list)

            self.image = self.animation_list[self.action][self.frame_index]
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            self.width = self.image.get_width()
            self.height = self.image.get_height()

        def update(self):
            self.update_animation()
            self.check_alive()
            # обновить время перезарядки
            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= 1
            # обновить время перезарядки
            if self.shoot_cooldown_boss > 0:
                self.shoot_cooldown_boss -= 1

        def move(self, moving_left, moving_right):
            # сброс переменных движения
            screen_scroll = 0
            dx = 0
            dy = 0
            # присвоить переменной движение если игрок движеться в лева или права
            if moving_left:
                dx = -self.speed
                self.flip = True
                self.direction = -1
            if moving_right:
                dx = self.speed
                self.flip = False
                self.direction = 1
            # Jump
            if self.jump == True and self.in_air == False:
                self.vel_y = -15
                self.jump = False
                self.in_air = True

            # примени силу тяжести
            self.vel_y += GRAVITY
            if self.vel_y > 10:
                self.vel_y
            dy += self.vel_y

            # проверить столкновения
            for tile in world.obstacle_list:
                # проверка на столкновение по оси x
                if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                    if self.char_type == 'Peoples/Demon shooter' and self.char_type == 'Peoples/Demon boom':
                        self.direction *= -1
                        self.move_counter = 0
                # проверка на столкновение по оси y
                if tile[1].colliderect(self.rect.x, self.rect.y + dy + 2, self.width, self.height):
                    # проверить нахожусь ли я ниже земли, тоесть прыгаю
                    if self.vel_y < 0:
                        self.vel_y = 0
                        dy = tile[1].bottom - self.rect.top
                    # проверить не нахожусь ли я над зеьлёй, тоесть не падаю
                    elif self.vel_y >= 0:
                        self.vel_y = 0
                        self.in_air = False
                        dy = tile[1].top - self.rect.bottom

            # проверка на столкновение с водой
            if pygame.sprite.spritecollide(self, water_group, False):
                self.health = 0

            # проверить столкновение с выходом
            level_complete = False
            if pygame.sprite.spritecollide(self, exit_group, False):
                level_complete = True

            # проверьте не упал ли игрок с карты
            if self.rect.bottom > HEIGHT:
                self.health = 0

            # проверить не выходит ли игрок за пределы экрана
            if self.char_type == 'Peoples/Dante':
                if self.rect.left + dx < 0 or self.rect.right + dx > WIDTH:
                    dx = 0

            # нужно обновить положение треугольника
            self.rect.x += dx
            self.rect.y += dy

            # прокрутка обновляется в зависимости положения игрока
            if self.char_type == 'Peoples/Dante':
                if (self.rect.right > WIDTH - SCROLL_THRESH and bg_scroll < (
                        world.level_length * TILE_SIZE) - WIDTH) \
                        or (self.rect.left < SCROLL_THRESH and bg_scroll > abs(dx)):
                    self.rect.x -= dx
                    screen_scroll = -dx

            return screen_scroll, level_complete

        # если меняешь масштаб, то поменяй и появление пули
        def shoot(self):
            if self.shoot_cooldown == 0 and self.ammo > 0:
                self.shoot_cooldown = 20
                bullet = Bullet(self.rect.centerx + (0.8 * self.rect.size[0] * self.direction),
                                self.rect.centery,
                                self.direction)
                bullet_group.add(bullet)
                # количество боеприпасов уменьшено
                self.ammo -= 1
                shot_fx.play()

        def shoot_boss(self):
            if self.shoot_cooldown_boss == 0 and self.ammo_boss > 0:
                self.shoot_cooldown_boss = 20
                bullet_boss = Bullet_boss(self.rect.centerx,
                                          self.rect.centery + (0.8 * self.rect.size[0]),
                                          self.direction)
                bullet_group.add(bullet_boss)
                # количество боеприпасов уменьшено
                self.ammo_boss -= 1
                shot_fx.play()

        def ai_shoot(self):
            if self.alive and player.alive:
                if self.idling == False and random.randint(1, 200) == 1:
                    self.update_action(0)  # 0: idle
                    self.idling = True
                    self.idling_counter = 50
                # находиться ли ИИ рядом с игроком
                if self.vision.colliderect(player.rect):
                    # персонаж перестаёт бежать
                    self.update_action(2)
                    # выстрел
                    self.shoot()
                else:
                    if self.idling == False:
                        if self.direction == 1:
                            ai_shoot_moving_right = True
                        else:
                            ai_shoot_moving_right = False
                        ai_shoot_moving_left = not ai_shoot_moving_right
                        self.move(ai_shoot_moving_left, ai_shoot_moving_right)
                        self.update_action(1)  # 1: run
                        self.move_counter += 1
                        # обновить обзор ИИ при движении игрока
                        self.vision.center = (self.rect.centerx + 75 * self.direction, self.rect.centery)
                        # pygame.draw.rect(screen, (255, 255, 255), self.vision)

                        if self.move_counter > TILE_SIZE:
                            self.direction *= -1
                            self.move_counter *= -1
                    else:
                        self.idling_counter -= 1
                        if self.idling_counter <= 0:
                            self.idling = False
            # прокрутка
            self.rect.x += screen_scroll

        def ai_boom(self):
            if self.alive and player.alive:
                if self.idling1 == False and random.randint(1, 200) == 1 and self.idle_boom == True:
                    self.update_action(0)  # 0: idle
                    self.idling1 = True
                    self.idling_counter1 = 50
                # находиться ли ИИ рядом с игроком
                if self.vision1.colliderect(player.rect):
                    # персонаж начинает бежать
                    self.update_action(1)  # 1:Run
                    # бежит
                    self.direction = self.direction
                    self.move_counter1 = 0
                    self.idle_boom = False

                if self.vision_1.colliderect(player.rect):
                    self.kill()
                    boom = Boom(self.rect.x, self.rect.y, 3)
                    boom_group.add(boom)
                    # урон наноситься всем кто находиться по близости
                    if abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - player.rect.centery) < TILE_SIZE * 2:
                        player.health -= 75
                    for enemy in enemy_grop:
                        if abs(self.rect.centerx - enemy.rect.centerx) < TILE_SIZE * 2 and \
                                abs(self.rect.centery - enemy.rect.centery) < TILE_SIZE * 2:
                            enemy.health -= 100
                    for enemy1 in enemy1_grop:
                        if abs(self.rect.centerx - enemy1.rect.centerx) < TILE_SIZE * 2 and \
                                abs(self.rect.centery - enemy1.rect.centery) < TILE_SIZE * 2:
                            enemy1.health -= 100
                    for enemy2 in enemy2_grop:
                        if abs(self.rect.centerx - enemy2.rect.centerx) < TILE_SIZE * 2 and \
                                abs(self.rect.centery - enemy2.rect.centery) < TILE_SIZE * 2:
                            enemy2.health -= 100

                else:
                    if self.idling1 == False:
                        if self.direction == 1:
                            ai_boom_moving_right = True
                        else:
                            ai_boom_moving_right = False
                        ai_boom_moving_left = not ai_boom_moving_right
                        self.move(ai_boom_moving_left, ai_boom_moving_right)
                        self.update_action(1)  # 1: run
                        self.move_counter1 += 1
                        # обновить обзор ИИ при движении игрока
                        self.vision1.center = (self.rect.centerx + 100 * self.direction, self.rect.centery)
                        # pygame.draw.rect(screen, (255, 0, 255), self.vision1)
                        # обновить обзор ИИ при движении игрока
                        self.vision_1.center = (self.rect.centerx + 20 * self.direction, self.rect.centery)
                        # pygame.draw.rect(screen, (255, 255, 255), self.vision_1)

                        if self.move_counter1 > TILE_SIZE:
                            self.direction *= -1
                            self.move_counter1 *= -1
                    else:
                        self.idling_counter1 -= 1
                        if self.idling_counter1 <= 0:
                            self.idling1 = False

            else:
                self.kill()
                boom = Boom(self.rect.x, self.rect.y, 3)
                boom_group.add(boom)
                # урон наноситься всем кто находиться по близости
                if abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 2 and \
                        abs(self.rect.centery - player.rect.centery) < TILE_SIZE * 2:
                    player.health -= 75
                for enemy in enemy_grop:
                    if abs(self.rect.centerx - enemy.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy.rect.centery) < TILE_SIZE * 2:
                        enemy.health -= 100
                for enemy1 in enemy1_grop:
                    if abs(self.rect.centerx - enemy1.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy1.rect.centery) < TILE_SIZE * 2:
                        enemy1.health -= 100
                for enemy2 in enemy2_grop:
                    if abs(self.rect.centerx - enemy2.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy2.rect.centery) < TILE_SIZE * 2:
                        enemy2.health -= 100
            # прокрутка
            self.rect.x += screen_scroll

        def ai_animal(self):
            if self.alive and player.alive:
                if self.idling1 == False and random.randint(1, 200) == 1 and self.idle_boom == True:
                    self.update_action(0)  # 0: idle
                    self.idling1 = True
                    self.idling_counter1 = 50
                # находиться ли ИИ рядом с игроком
                if self.vision1.colliderect(player.rect):
                    # персонаж начинает бежать
                    self.update_action(0)  # 1: idle
                    # бежит
                    self.direction = self.direction
                    self.move_counter1 = 0
                    self.idle_boom = False

                if self.vision_1.colliderect(player.rect):
                    hit_fx.play()
                    if self.direction == -1:
                        hit = SwordStrike(self.rect.x - 40, self.rect.y, 3)  # поаернуть его
                        hit_group.add(hit)
                    if self.direction == 1:
                        hit = SwordStrike(self.rect.x + 120, self.rect.y, 3)
                        hit_group.add(hit)

                else:
                    if self.idling1 == False:
                        if self.direction == 1:
                            ai_boom_moving_right = True
                        else:
                            ai_boom_moving_right = False
                        ai_boom_moving_left = not ai_boom_moving_right
                        self.move(ai_boom_moving_left, ai_boom_moving_right)
                        self.update_action(1)  # 1: run
                        self.move_counter1 += 1
                        # обновить обзор ИИ при движении игрока
                        self.vision1.center = (self.rect.centerx + 100 * self.direction, self.rect.centery)
                        # pygame.draw.rect(screen, (255, 0, 255), self.vision1)
                        # обновить обзор ИИ при движении игрока
                        self.vision_1.center = (self.rect.centerx + 30 * self.direction, self.rect.centery)
                        # pygame.draw.rect(screen, (255, 255, 255), self.vision_1)

                        if self.move_counter1 > TILE_SIZE:
                            self.direction *= -1
                            self.move_counter1 *= -1
                    else:
                        self.idling_counter1 -= 1
                        if self.idling_counter1 <= 0:
                            self.idling1 = False

            # прокрутка
            self.rect.x += screen_scroll

        def economy_of_sin(self):

            def vision3_I_Lox():
                # находиться ли ИИ рядом с игроком
                if self.vision3.colliderect(player.rect):
                    self.moving = True

                    return self.moving

                else:
                    # обновить обзор ИИ при движении игрока
                    self.vision3.center = (self.rect.centerx + 100 * self.direction, self.rect.centery + 150)
                    # pygame.draw.rect(screen, (255, 0, 255), self.vision3)

            def eyes():
                self.vision_Boss0.center = (self.rect.centerx + 1000 * self.direction, self.rect.centery)
                # pygame.draw.rect(screen, (255, 0, 255), self.vision_Boss0)

                # self.vision_Boss1.center = (self.rect.centerx - 1000 * self.direction, self.rect.centery)
                # pygame.draw.rect(screen, (255, 0, 255), self.vision_Boss1)

                self.vision_Boss2.center = (self.rect.centerx + 1 * self.direction, self.rect.centery)
                # pygame.draw.rect(screen, (255, 0, 255), self.vision_Boss2)

                self.vision_Boss3.center = (self.rect.centerx + 45 * self.direction, self.rect.centery)
                # pygame.draw.rect(screen, (255, 0, 255), self.vision_Boss3)

                self.vision_Boss4.center = (self.rect.centerx - 45 * self.direction, self.rect.centery)
                # pygame.draw.rect(screen, (255, 0, 255), self.vision_Boss4)

            def up():
                dx = 0
                dy = 0

                # проверить не выходит ли игрок за пределы экрана
                if self.char_type == 'Peoples/Economy':
                    if self.rect.left + dx < 0 or self.rect.right + dx > WIDTH:
                        dx = 0
                # подлитеть к линии
                if not self.up_line.colliderect(self.vision_Boss0):
                    self.vel_y -= 0.15

                if self.up_line.colliderect(self.vision_Boss0):
                    self.vel_y = 0

                dy += self.vel_y

                # нужно обновить положение треугольника
                self.rect.x += dx
                self.rect.y += dy

            def shoot_boss_boss():
                if self.vision_Boss2.colliderect(player.rect) and self.stage2 == True:
                    self.shoot_boss()

            def hunter():
                dx = 0

                shoot_boss_boss()

                if not self.vision_Boss2.colliderect(player.rect) and self.see == False:

                    self.speed += 0.25

                    if self.start == True:
                        dx = -self.speed
                        self.flip = True
                        self.direction = -1

                    if self.flip == True:
                        dx = -self.speed

                    if self.flip == False:
                        dx = self.speed

                    # проверить не выходит ли игрок за пределы экрана
                    if self.char_type == 'Peoples/Economy':
                        if self.rect.left + dx < 0 or self.rect.right + dx > WIDTH:

                            if self.rect.left + dx < 0:
                                self.flip = False
                                self.start = False

                            if self.rect.right + dx > WIDTH:
                                self.flip = True
                                self.start = False

                    # присвоить переменной движение если игрок движеться в лева или права

                else:
                    self.see = True
                    self.speed = 5.5
                    if self.vision_Boss3.colliderect(player.rect):
                        dx = -self.speed
                    if self.vision_Boss4.colliderect(player.rect):
                        dx = self.speed

                self.rect.x += dx

            def fell():
                self.vel_y += GRAVITY
                dx = self.direction * (self.speed + 5)
                dy = self.vel_y

                # проверить столкновение с уровнем
                for tile in world.obstacle_list:
                    # не исчезла ли граната с экранна?
                    if tile[1].colliderect(self.rect.x + dy, self.rect.y, self.width, self.height):
                        self.direction *= -1
                        dx = self.direction * self.speed
                        # проверка на столкновение по оси y
                        if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                            self.speed = 0
                            # проверить нахожусь ли я ниже земли, тоесть прыгаю
                            if self.vel_y < 0:
                                self.vel_y = 0
                                dy = tile[1].bottom - self.rect.top
                            # проверить не нахожусь ли я над зеьлёй, тоесть не падаю
                            elif self.vel_y >= 0:
                                self.vel_y = 0
                                dy = tile[1].top - self.rect.bottom

                # обновить положение гранаты
                self.rect.x += dx
                self.rect.y += dy

            def fell1():
                self.vel_y += GRAVITY
                dx = self.direction * (self.speed + 5)
                dy = self.vel_y

                # проверить столкновение с уровнем
                for tile in world.obstacle_list:
                    # не исчезла ли граната с экранна?
                    if tile[1].colliderect(self.rect.x + dy, self.rect.y, self.width, self.height):
                        self.direction *= -1
                        dx = self.direction * self.speed
                        # проверка на столкновение по оси y
                        if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                            self.speed = 0
                            # проверить нахожусь ли я ниже земли, тоесть прыгаю
                            if self.vel_y < 0:
                                self.vel_y = 0
                                dy = tile[1].bottom - self.rect.top
                            # проверить не нахожусь ли я над зеьлёй, тоесть не падаю
                            elif self.vel_y >= 0:
                                self.vel_y = 0
                                dy = tile[1].top - self.rect.bottom

                # обновить положение гранаты
                self.rect.x -= dx
                self.rect.y += dy

            def shoot_boss():
                self.direction = 1
                if self.vision_Boss0.colliderect(player.rect):
                    self.shoot()

            def shoot_boss1():
                self.direction = -1
                if self.vision_Boss0.colliderect(player.rect):
                    self.shoot()

            if self.alive and player.alive and self.stage2 == False:
                self.update_action(0)  # 0: idle

                vision3_I_Lox()

                if self.moving == True:
                    if self.timer > 0:
                        self.timer -= 0.5
                    # сами линия
                    self.up_line.center = (2000, 250)
                    # pygame.draw.rect(screen, (255, 0, 255), self.up_line)
                    if economy.rect.colliderect(player.rect):
                        player.health -= 1000000
                    # pygame.draw.rect(screen, (255, 0, 255), economy)
                    eyes()

                    if self.timer > 900:
                        self.direction = -1
                        up()
                        hunter()

                    if self.timer > 800 and self.timer < 900:
                        self.see = False
                        fell()

                    if self.timer > 600 and self.timer < 800:
                        shoot_boss()

                    if self.timer > 350 and self.timer < 600:
                        self.direction = -1
                        up()
                        hunter()

                    if self.timer > 250 and self.timer < 350:
                        self.see = False
                        fell1()

                    if self.timer > 5 and self.timer < 250:
                        shoot_boss1()

                    if self.timer > 0 and self.timer < 5:
                        self.direction = -1
                        self.timer = 1050

                    if economy.health <= 151:
                        self.direction = 1
                        self.see = False
                        economy.health = +1000
                        self.stage2 = True
                        self.timer = 1050

            if self.alive and player.alive and self.stage2 == True:
                if self.timer > 0:
                    self.timer -= 0.5
                # линия
                self.up_line.center = (2000, 250)
                # pygame.draw.rect(screen, (255, 0, 255), self.up_line)
                if economy.rect.colliderect(player.rect):
                    player.health -= 1000000
                # pygame.draw.rect(screen, (255, 0, 255), economy)
                eyes()

                if self.timer > 900:
                    self.direction = -1
                    up()
                    hunter()

                if self.timer > 800 and self.timer < 900:
                    self.see = False
                    fell()

                if self.timer > 600 and self.timer < 800:
                    shoot_boss()

                if self.timer > 350 and self.timer < 600:
                    self.direction = -1
                    up()
                    hunter()

                if self.timer > 250 and self.timer < 350:
                    self.see = False
                    fell1()

                if self.timer > 5 and self.timer < 250:
                    shoot_boss1()

                if self.timer > 0 and self.timer < 5:
                    self.direction = -1
                    self.timer = 1050

            if self.alive == False:
                exit_boss = Exit(cross_boss, economy.rect.centerx - 20, economy.rect.centery - 5)
                exit_group.add(exit_boss)

            # прокрутка
            self.rect.x += screen_scroll

        def update_animation(self):
            # обновляет анимацию
            ANIMATION_COOLDOWN = 100
            # изображение обновляется в зависимости от текущего кадра
            self.image = self.animation_list[self.action][self.frame_index]
            # прошло ли достаточно времени с момента прошлого обновления
            if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
                self.update_time = pygame.time.get_ticks()
                self.frame_index += 1
            # если анимация закончилась, то нужно вернуться к началу
            if self.frame_index >= len(self.animation_list[self.action]):
                if self.action == 3:
                    self.frame_index = len(self.animation_list[self.action]) - 1
                else:
                    self.frame_index = 0

        def update_action(self, new_action):
            # отличается ли новое действие от приведущего
            if new_action != self.action:
                self.action = new_action
                # обновить настройки анимации
                self.frame_index = 0
                self.update_time = pygame.time.get_ticks()

        def check_alive(self):
            if self.health <= 0:
                self.health = 0
                self.speed = 0
                self.alive = False
                self.update_action(3)

        def draw(self):
            screen.blit(pygame.transform.flip(self.image, self.flip, False), self.rect)

    # редактор карт
    # ================================================================
    class World():
        def __init__(self):
            self.obstacle_list = []

        def process_data(self, data):
            global player, health_bar
            self.level_length = len(data[0])
            # пройти по каждому значению по файлу данный уровня
            for y, row in enumerate(data):
                for x, tile in enumerate(row):
                    if tile >= 0:
                        img = img_list[tile]
                        img_rect = img.get_rect()
                        img_rect.x = x * TILE_SIZE
                        img_rect.y = y * TILE_SIZE
                        tile_data = (img, img_rect)
                        if tile >= 0 and tile <= 8:
                            self.obstacle_list.append(tile_data)
                        elif tile >= 9 and tile <= 10:
                            water = Water(img, x * TILE_SIZE, y * TILE_SIZE)
                            water_group.add(water)
                        elif tile >= 11 and tile <= 14:
                            decoration = Decoration(img, x * TILE_SIZE, y * TILE_SIZE)
                            decoration_group.add(decoration)
                        elif tile == 15:  # создать игрока
                            player = Peoples('Peoples/Dante', x * TILE_SIZE, y * TILE_SIZE, 3, 5, 20, 100, 5)
                            health_bar = HealthBar(10, 10, player.health, player.health, 254, 24)
                        elif tile == 16:  # создать врага
                            enemy = Peoples('Peoples/Demon shooter', x * TILE_SIZE, y * TILE_SIZE, 2.5, 3, 20, 50, 0)
                            enemy_grop.add(enemy)
                        elif tile == 17:  # патроны
                            item_box = ItemBox('Ammo', x * TILE_SIZE, y * TILE_SIZE)
                            item_box_group.add(item_box)
                        elif tile == 18:  # гаранаты
                            item_box = ItemBox('Grenade', x * TILE_SIZE, y * TILE_SIZE)
                            item_box_group.add(item_box)
                        elif tile == 19:  # хилл
                            item_box = ItemBox('Health', x * TILE_SIZE, y * TILE_SIZE)
                            item_box_group.add(item_box)
                        elif tile == 20:  # выход
                            exit = Exit(img, x * TILE_SIZE, y * TILE_SIZE)
                            exit_group.add(exit)
                        elif tile == 21:  # взрывной моб
                            enemy1 = Peoples('Peoples/Demon boom', x * TILE_SIZE, y * TILE_SIZE, 3, 4, 20, 25, 0)
                            enemy1_grop.add(enemy1)
                        elif tile == 22:  # животное моб
                            enemy2 = Peoples('Peoples/Demon animal', x * TILE_SIZE, y * TILE_SIZE, 3, 2, 20, 80, 0)
                            enemy2_grop.add(enemy2)
                        elif tile == 23:  # босс
                            economy = Peoples('Peoples/Economy', x * TILE_SIZE, y * TILE_SIZE + 19, 3, 1, 100000,
                                              1000, 0)
                            economy_group.add(economy)

            return player, health_bar

        def draw(self):
            for tile in self.obstacle_list:
                tile[1][0] += screen_scroll
                screen.blit(tile[0], tile[1])

    class Decoration(pygame.sprite.Sprite):
        def __init__(self, img, x, y):
            pygame.sprite.Sprite.__init__(self)
            self.image = img
            self.rect = self.image.get_rect()
            self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

        def update(self):
            self.rect.x += screen_scroll

    class Water(pygame.sprite.Sprite):
        def __init__(self, img, x, y):
            pygame.sprite.Sprite.__init__(self)
            self.image = img
            self.rect = self.image.get_rect()
            self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

        def update(self):
            self.rect.x += screen_scroll

    class Exit(pygame.sprite.Sprite):
        def __init__(self, img, x, y):
            pygame.sprite.Sprite.__init__(self)
            self.image = img
            self.rect = self.image.get_rect()
            self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

        def update(self):
            self.rect.x += screen_scroll

    # ====================================================================================

    class ItemBox(pygame.sprite.Sprite):
        def __init__(self, item_type, x, y):
            pygame.sprite.Sprite.__init__(self)
            self.item_type = item_type
            self.image = item_boxes[self.item_type]
            self.rect = self.image.get_rect()
            self.rect.midtop = (x + TILE_SIZE // 2, y + (TILE_SIZE - self.image.get_height()))

        def update(self):
            # прокрутка
            self.rect.x += screen_scroll

            # подобрал ли игрок ящик
            if pygame.sprite.collide_rect(self, player):
                # игрок подобрал коробку
                if self.item_type == 'Health':
                    player.health += 25
                    if player.health > player.max_health:
                        player.health = player.max_health
                elif self.item_type == 'Ammo':
                    player.ammo += 15
                elif self.item_type == 'Grenade':
                    player.grenades += 3
                # удалить ящик с предметами
                self.kill()

    class HealthBar():
        def __init__(self, x, y, health, max_health, width, height):
            self.x = x
            self.y = y
            self.health = health
            self.max_health = max_health
            self.width = width
            self.height = height

        def draw(self, health):
            # нужно обновить здоровье
            self.health = health
            # рассчитать коофицент здоровья
            ratio = self.health / self.max_health
            pygame.draw.rect(screen, (0, 0, 0), (self.x - 2, self.y - 2, self.width, self.height))
            pygame.draw.rect(screen, (250, 33, 17), (self.x, self.y, self.width - 4, self.height - 4))
            pygame.draw.rect(screen, (161, 255, 74), (self.x, self.y, (self.width - 4) * ratio, self.height - 4))

    class SwordStrike(pygame.sprite.Sprite):
        def __init__(self, x, y, scale):
            pygame.sprite.Sprite.__init__(self)
            self.images = []
            for num in range(0, 2):
                img = pygame.image.load(f'images/sword strike/{num}.png').convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                self.images.append(img)
            self.frame_index = 0
            self.image = self.images[self.frame_index]
            self.rect = self.image.get_rect()
            self.rect.center = (x, y + 60)
            self.counter = 0

        def update(self):
            # прокрутка
            self.rect.x += screen_scroll
            EXPLOSION_SPEED = 4
            # нужно обновить анимацию взрыва
            self.counter += 1

            if self.counter >= EXPLOSION_SPEED:
                self.counter = 0
                self.frame_index += 1
                # если анимация закончилась, то удалим взрыв
                if self.frame_index >= len(self.images):
                    self.kill()
                else:
                    self.image = self.images[self.frame_index]

            # проверить столкновение с персонажеми
            if pygame.sprite.spritecollide(player, hit_group, False):
                if player.alive:
                    player.health -= 1
                    self.kill()
            for enemy in enemy_grop:
                if pygame.sprite.spritecollide(enemy, hit_group, False):
                    if enemy.alive:
                        enemy.health -= 100
                        self.kill()
            for enemy1 in enemy1_grop:
                if pygame.sprite.spritecollide(enemy1, hit_group, False):
                    if enemy1.alive:
                        enemy1.health -= 100
                        self.kill()
            for enemy2 in enemy2_grop:
                if pygame.sprite.spritecollide(enemy2, hit_group, False):
                    if enemy2.alive:
                        enemy2.health -= 100
                        self.kill()

    class Bullet(pygame.sprite.Sprite):
        def __init__(self, x, y, direction):
            pygame.sprite.Sprite.__init__(self)
            self.speed = 10
            self.image = bullet_img
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            self.direction = direction

        def update(self):
            # пуля должна двигаться
            self.rect.x += (self.direction * self.speed) + screen_scroll
            # не исчезла ли пуля с экранна?
            if self.rect.right < 0 or self.rect.left > WIDTH:
                self.kill()
            # проверить столкновение с уровнем
            for tile in world.obstacle_list:
                if tile[1].colliderect(self.rect):
                    self.kill()

            # проверить столкновение с персонажеми
            if pygame.sprite.spritecollide(player, bullet_group, False):
                if player.alive:
                    player.health -= 5
                    self.kill()
            for enemy in enemy_grop:
                if pygame.sprite.spritecollide(enemy, bullet_group, False):
                    if enemy.alive:
                        enemy.health -= 15
                        self.kill()
            for enemy1 in enemy1_grop:
                if pygame.sprite.spritecollide(enemy1, bullet_group, False):
                    if enemy1.alive:
                        enemy1.health -= 15
                        self.kill()
            for enemy2 in enemy2_grop:
                if pygame.sprite.spritecollide(enemy2, bullet_group, False):
                    if enemy2.alive:
                        enemy2.health -= 15
                        self.kill()
            for economy in economy_group:
                if pygame.sprite.spritecollide(economy, bullet_group, False):
                    if economy.alive:
                        economy.health -= 15
                        self.kill()

    class Bullet_boss(pygame.sprite.Sprite):
        def __init__(self, x, y, direction):
            pygame.sprite.Sprite.__init__(self)
            self.speed = 4
            self.image = bullet_img
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            self.direction = direction
            self.rect.y += 10

        def update(self):
            # пуля должна двигаться
            self.rect.x += screen_scroll
            self.rect.y += 10
            # не исчезла ли пуля с экранна?
            if self.rect.right < 0 or self.rect.left > WIDTH:
                self.kill()
            # проверить столкновение с уровнем
            for tile in world.obstacle_list:
                if tile[1].colliderect(self.rect):
                    self.kill()

            # проверить столкновение с персонажеми
            if pygame.sprite.spritecollide(player, bullet_group, False):
                if player.alive:
                    player.health -= 5
                    self.kill()
            for enemy in enemy_grop:
                if pygame.sprite.spritecollide(enemy, bullet_group, False):
                    if enemy.alive:
                        enemy.health -= 15
                        self.kill()
            for enemy1 in enemy1_grop:
                if pygame.sprite.spritecollide(enemy1, bullet_group, False):
                    if enemy1.alive:
                        enemy1.health -= 15
                        self.kill()
            for enemy2 in enemy2_grop:
                if pygame.sprite.spritecollide(enemy2, bullet_group, False):
                    if enemy2.alive:
                        enemy2.health -= 10
                        self.kill()
            for economy in economy_group:
                if pygame.sprite.spritecollide(economy, bullet_group, False):
                    if economy.alive:
                        economy.health -= 15
                        self.kill()

    class Grenade(pygame.sprite.Sprite):
        def __init__(self, x, y, direction):
            pygame.sprite.Sprite.__init__(self)
            self.timer = 100
            self.vel_y = -11
            self.speed = 7
            self.image = grenade_img
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            self.width = self.image.get_width()
            self.height = self.image.get_height()
            self.direction = direction

        def update(self):
            self.vel_y += GRAVITY
            dx = self.direction * self.speed
            dy = self.vel_y

            # проверить столкновение с уровнем
            for tile in world.obstacle_list:
                # не исчезла ли граната с экранна?
                if tile[1].colliderect(self.rect.x + dy, self.rect.y, self.width, self.height):
                    self.direction *= -1
                    dx = self.direction * self.speed
                    # проверка на столкновение по оси y
                    if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                        self.speed = 0
                        # проверить нахожусь ли я ниже земли, тоесть прыгаю
                        if self.vel_y < 0:
                            self.vel_y = 0
                            dy = tile[1].bottom - self.rect.top
                        # проверить не нахожусь ли я над зеьлёй, тоесть не падаю
                        elif self.vel_y >= 0:
                            self.vel_y = 0
                            dy = tile[1].top - self.rect.bottom

            # обновить положение гранаты
            self.rect.x += dx + screen_scroll
            self.rect.y += dy

            # таймер обратного отсчета
            self.timer -= 1
            if self.timer <= 0:
                self.kill()
                grenade_fx.play()
                explosion = Explosion(self.rect.x, self.rect.y, 1)
                explosion_group.add(explosion)
                # урон наноситься всем кто находиться по близости
                if abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 2 and \
                        abs(self.rect.centery - player.rect.centery) < TILE_SIZE * 2:
                    player.health -= 50
                for enemy in enemy_grop:
                    if abs(self.rect.centerx - enemy.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy.rect.centery) < TILE_SIZE * 2:
                        enemy.health -= 75
                for enemy1 in enemy1_grop:
                    if abs(self.rect.centerx - enemy1.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy1.rect.centery) < TILE_SIZE * 2:
                        enemy1.health -= 75
                for enemy2 in enemy2_grop:
                    if abs(self.rect.centerx - enemy2.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - enemy2.rect.centery) < TILE_SIZE * 2:
                        enemy2.health -= 75
                for economy in economy_group:
                    if abs(self.rect.centerx - economy.rect.centerx) < TILE_SIZE * 2 and \
                            abs(self.rect.centery - economy.rect.centery) < TILE_SIZE * 2:
                        economy.health -= 100  # 100

    class Explosion(pygame.sprite.Sprite):
        def __init__(self, x, y, scale):
            pygame.sprite.Sprite.__init__(self)
            self.images = []
            for num in range(1, 7):
                img = pygame.image.load(f'images/cross/{num}.png').convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                self.images.append(img)
            self.frame_index = 0
            self.image = self.images[self.frame_index]
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            self.counter = 0

        def update(self):
            # прокрутка
            self.rect.x += screen_scroll
            EXPLOSION_SPEED = 4
            # нужно обновить анимацию взрыва
            self.counter += 1

            if self.counter >= EXPLOSION_SPEED:
                self.counter = 0
                self.frame_index += 1
                # если анимация закончилась, то удалим взрыв
                if self.frame_index >= len(self.images):
                    self.kill()
                else:
                    self.image = self.images[self.frame_index]

    class Boom(pygame.sprite.Sprite):
        def __init__(self, x, y, scale):
            pygame.sprite.Sprite.__init__(self)
            self.images = []
            for num in range(0, 2):
                img = pygame.image.load(f'images/Boom/{num}.png').convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                self.images.append(img)
            self.frame_index = 0
            self.image = self.images[self.frame_index]
            self.rect = self.image.get_rect()
            self.rect.center = (x + 15, y + 35)
            self.counter = 0

        def update(self):
            # прокрутка
            self.rect.x += screen_scroll
            EXPLOSION_SPEED = 4
            # нужно обновить анимацию взрыва
            self.counter += 1

            if self.counter >= EXPLOSION_SPEED:
                self.counter = 0
                self.frame_index += 1
                # если анимация закончилась, то удалим взрыв
                if self.frame_index >= len(self.images):
                    self.kill()
                else:
                    self.image = self.images[self.frame_index]

    class ScreenFade():
        def __init__(self, direction, color, speed):
            self.direction = direction
            self.color = color
            self.speed = speed
            self.fade_counter = 0

        def fade(self):
            fade_complete = False
            self.fade_counter += self.speed
            if self.direction == 1:  # экран будет полностью изчезать
                pygame.draw.rect(screen, self.color, (0 - self.fade_counter, 0, WIDTH // 2, HEIGHT))
                pygame.draw.rect(screen, self.color, (WIDTH // 2 + self.fade_counter, 0, WIDTH, HEIGHT))
                pygame.draw.rect(screen, self.color, (0, 0 - self.fade_counter, WIDTH, HEIGHT // 2))
                pygame.draw.rect(screen, self.color, (0, HEIGHT // 2 + self.fade_counter, WIDTH, HEIGHT))
            if self.direction == 2:  # экран будет постепенно изчезать по вертикале
                pygame.draw.rect(screen, self.color, (0, 0, WIDTH, 0 + self.fade_counter))
            if self.fade_counter >= WIDTH:
                fade_complete = True

            return fade_complete

    # нужно создать затухение экрана
    intro_fade = ScreenFade(1, (0, 0, 0), 6)
    death_fade = ScreenFade(2, (235, 65, 54), 6)

    # создание кнопок
    start5_button = button1.Button(WIDTH // 2 - 130, HEIGHT // 2 - 150, play1_img, 2)
    exit5_button = button1.Button(WIDTH // 2 - 110, HEIGHT // 2 + 50, exit1_img, 2)
    restart_button = button1.Button(WIDTH // 2 - 100, HEIGHT // 2 - 50, restart_img, 3)

    # раздел для создания групп спрайтов
    enemy_grop = pygame.sprite.Group()
    enemy1_grop = pygame.sprite.Group()
    enemy2_grop = pygame.sprite.Group()
    bullet_group = pygame.sprite.Group()
    grenade_group = pygame.sprite.Group()
    explosion_group = pygame.sprite.Group()
    boom_group = pygame.sprite.Group()
    hit_group = pygame.sprite.Group()
    item_box_group = pygame.sprite.Group()
    decoration_group = pygame.sprite.Group()
    water_group = pygame.sprite.Group()
    economy_group = pygame.sprite.Group()
    exit_group = pygame.sprite.Group()

    # редактор карт
    # ================================================================
    # пустой список плиток
    world_data = []
    for row in range(ROWS):
        r = [-1] * COLS
        world_data.append(r)
    # нужно загрузить данные об уровне и загрузить
    with open(f'Level map 1/level{level}_data.csv', newline='') as csvfile:
        reader = csv.reader(csvfile, delimiter=',')
        for x, row in enumerate(reader):
            for y, tile in enumerate(row):
                world_data[x][y] = int(tile)
    world = World()
    player, health_bar = world.process_data(world_data)

    # ================================================================

    running = True
    while running:

        if start_game == False:
            # нарисовать меню
            Hell = pygame.image.load('images/hell.png').convert_alpha()
            screen.blit(Hell, (0, 0))
            
            # кнопки
            if start5_button.draw(screen):
                start_game = True
                start_intro = True
            if exit5_button.draw(screen):
                running = False

        else:
            # обновить фон
            screen.fill((200, 25, 25))  # сюда нода задний фон
            draw_bg()
            # нарисовать карту мира
            world.draw()

            # показать здоровье игрока
            health_bar.draw(player.health)
            # показать количество боеприпасов
            draw_text('Боеприпасов: ', font, (247, 223, 148), 10, 35)
            for x in range(player.ammo):
                screen.blit(bullet_img, (185 + (x * 10), 51))
            # показать количество гранат
            draw_text('Крестов: ', font, (247, 223, 148), 10, 60)
            for x in range(player.grenades):
                screen.blit(grenade_img, (125 + (x * 15), 72))

            player.update()
            player.draw()

            for enemy in enemy_grop:
                enemy.ai_shoot()
                enemy.update()
                enemy.draw()

            for enemy1 in enemy1_grop:
                enemy1.ai_boom()
                enemy1.update()
                enemy1.draw()

            for enemy2 in enemy2_grop:
                enemy2.ai_animal()
                enemy2.update()
                enemy2.draw()

            for economy in economy_group:
                economy.economy_of_sin()
                economy.update()
                economy.draw()
                health_bar_economy = HealthBar(WIDTH / 2 - (550 / 2), 1030, economy.health,
                                               1000,
                                               554, 24)

            if level == 9:
                health_bar_economy.draw(economy.health)

            # раздел для обновления и рисования
            bullet_group.update()
            grenade_group.update()
            explosion_group.update()
            boom_group.update()
            hit_group.update()
            item_box_group.update()
            decoration_group.update()
            water_group.update()
            exit_group.update()
            economy_group.update()
            bullet_group.draw(screen)
            grenade_group.draw(screen)
            explosion_group.draw(screen)
            boom_group.draw(screen)
            hit_group.draw(screen)
            item_box_group.draw(screen)
            decoration_group.draw(screen)
            water_group.draw(screen)
            exit_group.draw(screen)
            economy_group.draw(screen)

            # показать вступление
            if start_intro == True:
                if intro_fade.fade():
                    start_intro = False
                    intro_fade.fade_counter = 0

            # обновить действие игрока
            if player.alive:
                # выстрел пули
                if shoot:
                    player.shoot()
                # кинуть гранату
                elif grenade and grenade_thrown == False and player.grenades > 0:
                    grenade = Grenade(player.rect.centerx + (0.8 * player.rect.size[0] * player.direction), \
                                      player.rect.top, \
                                      player.direction)
                    grenade_group.add(grenade)
                    # уменьшить количество гранат
                    player.grenades -= 1
                    grenade_thrown = True
                if player.in_air:
                    player.update_action(2)  # 2: Jump
                elif moving_left or moving_right:
                    player.update_action(1)  # 1: Run
                else:
                    player.update_action(0)  # 0: Idle
                screen_scroll, level_complete = player.move(moving_left, moving_right)
                bg_scroll -= screen_scroll
                # проверьте прошёл ли игрок уровень
                if level_complete:
                    start_intro = True
                    level += 1
                    bg_scroll = 0
                    world_data = reset_level()
                    if level <= MAX_LEVELS:
                        # нужно загрузить данные об уровне и загрузить
                        with open(f'Level map 1/level{level}_data.csv', newline='') as csvfile:
                            reader = csv.reader(csvfile, delimiter=',')
                            for x, row in enumerate(reader):
                                for y, tile in enumerate(row):
                                    world_data[x][y] = int(tile)
                        world = World()
                        player, health_bar = world.process_data(world_data)
                    else:
                        running = False
                        pygame.mixer.music.stop()
                        fade()
                        song2_game()

            else:
                screen_scroll = 0
                if death_fade.fade():
                    if restart_button.draw(screen):
                        death_fade.fade_counter = 0
                        start_intro = 0
                        bg_scroll = 0
                        world_data = reset_level()
                        # нужно загрузить данные об уровне и загрузить
                        with open(f'Level map 1/level{level}_data.csv', newline='') as csvfile:
                            reader = csv.reader(csvfile, delimiter=',')
                            for x, row in enumerate(reader):
                                for y, tile in enumerate(row):
                                    world_data[x][y] = int(tile)
                        world = World()
                        player, health_bar = world.process_data(world_data)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()

            if movement == True:
                # нажатия на клавиотуре
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_a:
                        moving_left = True
                    if event.key == pygame.K_d:
                        moving_right = True
                    if event.key == pygame.K_SPACE:
                        shoot = True
                    # if event.key == pygame.KMOD_SHIFT:
                    #    sword = True
                    if event.key == pygame.K_q:
                        grenade = True
                    if event.key == pygame.K_w and player.alive:
                        player.jump = True
                        jump_fx.play()
                # кнопка клавиатуры отпущена
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_a:
                        moving_left = False
                    if event.key == pygame.K_d:
                        moving_right = False
                    if event.key == pygame.K_SPACE:
                        shoot = False
                    # if event.key == pygame.KMOD_SHIFT:
                    #    sword = False
                    if event.key == pygame.K_q:
                        grenade = False
                        grenade_thrown = False

        pygame.display.flip()
        clock.tick(MAX_FPS)


def song2_game():
    
    # background_for_text = pygame.image.load('images/song2_game/background for text.png').convert_alpha()
    
    PLAYER_LAYER = 4
    NPS_LAYER = 3
    BLOCK_LAYER = 2
    GROUND_LAYER = 1

    TILESIZE = 32
    PLAYER_SPEED = 3
    NPS_SPEED = 2
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)
    BLUE = (0, 0, 255)
    ROWS = 60
    COLS = 34

    tilemap = [
        'BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B...........................................N..............B',
        'B..........................................................B',
        'B..........................................................B',
        'B.................N........................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B...........................P..............................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B.......................................N..................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'B..........................................................B',
        'BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB',
    ]

    class Spritesheet:
        def __init__(self, file):
            self.sheet = pygame.image.load(file).convert()
            
        def get_sprite(self, x, y, width, height):
            sprite = pygame.Surface([width, height])
            sprite.blit(self.sheet, (0, 0), (x, y, width, height))
            sprite.set_colorkey(BLACK)
            return sprite
    
    
    class Player(pygame.sprite.Sprite):
        def __init__(self, game, x, y):
            
            self.game = game
            self._layer = PLAYER_LAYER
            self.groups = self.game.all_sprites
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x * TILESIZE
            self.y = y * TILESIZE
            self.width = TILESIZE
            self.height = TILESIZE
            
            self.x_change = 0
            self.y_change = 0
            
            self.facing = 'down'
            self.animation_loop = 1
            
            self.image = self.game.character_spritesheet.get_sprite(0, 0, self.width, self.height)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y
            
        def collide_NPS(self):
            meeting = pygame.sprite.spritecollide(self.game.player, self.game.nps, False)
            if meeting:
                self.game.nove = 1
                return self.game.nove
                
            
        def update(self):
            self.collide_NPS()
            if self.game.nove == 0:
                self.move = True
            if self.game.nove == 1:
                self.move = False
                
            if self.move == True:
                self.movement()
            self.animate()
            
            self.rect.x += self.x_change
            self.collide_blocks('x')
            self.rect.y += self.y_change
            self.collide_blocks('y')
            
            self.x_change = 0
            self.y_change = 0
        
        def movement(self):
            keys = pygame.key.get_pressed()
            if keys[pygame.K_a]:
                for sprite in self.game.all_sprites:
                    sprite.rect.x += PLAYER_SPEED
                self.x_change -= PLAYER_SPEED
                self.facing = 'left'
            if keys[pygame.K_d]:
                for sprite in self.game.all_sprites:
                    sprite.rect.x -= PLAYER_SPEED
                self.x_change += PLAYER_SPEED
                self.facing = 'right'
            if keys[pygame.K_w]:
                for sprite in self.game.all_sprites:
                    sprite.rect.y += PLAYER_SPEED
                self.y_change -= PLAYER_SPEED
                self.facing = 'up'
            if keys[pygame.K_s]:
                for sprite in self.game.all_sprites:
                    sprite.rect.y -= PLAYER_SPEED
                self.y_change += PLAYER_SPEED
                self.facing = 'down'
            # настройка камеры на стрелки
            if keys[pygame.K_LEFT]:
                for sprite in self.game.all_sprites:
                    sprite.rect.x += PLAYER_SPEED
            if keys[pygame.K_RIGHT]:
                for sprite in self.game.all_sprites:
                    sprite.rect.x -= PLAYER_SPEED
            if keys[pygame.K_UP]:
                for sprite in self.game.all_sprites:
                    sprite.rect.y += PLAYER_SPEED
            if keys[pygame.K_DOWN]:
                for sprite in self.game.all_sprites:
                    sprite.rect.y -= PLAYER_SPEED
            
        
        #def collide_NPS(self):
           # meeting = pygame.sprite.spritecollide(self, self.game.nps, False)
            #if meeting:
                #Talk(self, 0, 0)
                #for sprite in self.game.all_sprites:
                    #sprite.rect.y += 350
                
                
        
        def collide_blocks(self, direction):
            if direction == 'x':
                hits = pygame.sprite.spritecollide(self, self.game.blocks, False)
                if hits:
                    if self.x_change > 0:
                        self.rect.x = hits[0].rect.left - self.rect.width
                    if self.x_change < 0:
                        self.rect.x = hits[0].rect.right
        
            if direction == 'y':
                hits = pygame.sprite.spritecollide(self, self.game.blocks, False)
                if hits:
                    if self.y_change > 0:
                        self.rect.y = hits[0].rect.top - self.height
                    if self.y_change < 0:
                        self.rect.y = hits[0].rect.bottom
                        
                        
        def animate(self):
            down_animations = [self.game.character_spritesheet.get_sprite(0, 0, self.width, self.height),
                           self.game.character_spritesheet.get_sprite(0, 96, self.width, self.height),
                           self.game.character_spritesheet.get_sprite(32, 96, self.width, self.height)]

            up_animations = [self.game.character_spritesheet.get_sprite(320, 176, self.width, self.height),
                         self.game.character_spritesheet.get_sprite(320, 128, self.width, self.height),
                         self.game.character_spritesheet.get_sprite(352, 128, self.width, self.height)]

            left_animations = [self.game.character_spritesheet.get_sprite(304, 224, self.width, self.height),
                           self.game.character_spritesheet.get_sprite(224, 192, self.width, self.height),
                           self.game.character_spritesheet.get_sprite(256, 192, self.width, self.height)]

            right_animations = [self.game.character_spritesheet.get_sprite(368, 64, self.width, self.height),
                            self.game.character_spritesheet.get_sprite(352, 16, self.width, self.height),
                            self.game.character_spritesheet.get_sprite(384, 16, self.width, self.height)]
            
            if self.facing == "down":
                if self.y_change == 0:
                    self.image = self.game.character_spritesheet.get_sprite(0, 0, self.width, self.height)
                else:
                    self.image = down_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "up":
                if self.y_change == 0:
                    self.image = self.game.character_spritesheet.get_sprite(320, 176, self.width, self.height)
                else:
                    self.image = up_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "left":
                if self.x_change == 0:
                    self.image = self.game.character_spritesheet.get_sprite(304, 224, self.width, self.height)
                else:
                    self.image = left_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "right":
                if self.x_change == 0:
                    self.image = self.game.character_spritesheet.get_sprite(368, 64, self.width, self.height)
                else:
                    self.image = right_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
                        
    class NPS(pygame.sprite.Sprite):
        def __init__(self, game, x, y, move, nomer):
            
            self.move = move
            self.nomer = nomer
            self.game = game
            self._layer = NPS_LAYER
            self.groups = self.game.all_sprites, self.game.nps
            pygame.sprite.Sprite.__init__(self, self.groups)
                
            self.x = x * TILESIZE
            self.y = y * TILESIZE
            self.width = TILESIZE
            self.height = TILESIZE
            
            self.x_change = 0
            self.y_change = 0
            
            if self.move == True:
                if self.nomer == 1:
                    self.animation_loop = 1
                    self.movement_loop = 0
                    self.max_travel = random.randint(7, 30)
                    self.facing = random.choice(['left', 'right'])
                    
            
            self.image = self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height)
            self.image.set_colorkey(BLACK)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y
            
        
        def update(self):
            if self.move == True:
                self.movement()
                #self.animate()
            
            self.rect.x += self.x_change
            self.rect.y += self.y_change
            
            self.x_change = 0
            self.y_change = 0
            
        def movement(self):
            if self.facing == 'left':
                self.x_change -= NPS_SPEED
                self.movement_loop -= 1
                if self.movement_loop <= -self.max_travel:
                    self.facing = 'right'
                    
            if self.facing == 'right':
                self.x_change += NPS_SPEED
                self.movement_loop += 1
                if self.movement_loop >= self.max_travel:
                    self.facing = 'left'
                    
        def animate(self): # тут нет анимации )
            down_animations = [self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(0, 96, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(32, 96, self.width, self.height)]

            up_animations = [self.game.women_spritesheet.get_sprite(320, 176, self.width, self.height),
                         self.game.women_spritesheet.get_sprite(320, 128, self.width, self.height),
                         self.game.women_spritesheet.get_sprite(352, 128, self.width, self.height)]

            left_animations = [self.game.women_spritesheet.get_sprite(304, 224, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(224, 192, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(256, 192, self.width, self.height)]

            right_animations = [self.game.women_spritesheet.get_sprite(368, 64, self.width, self.height),
                            self.game.women_spritesheet.get_sprite(352, 16, self.width, self.height),
                            self.game.women_spritesheet.get_sprite(384, 16, self.width, self.height)]
            
            if self.facing == "down":
                if self.y_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height)
                else:
                    self.image = down_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "up":
                if self.y_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(320, 176, self.width, self.height)
                else:
                    self.image = up_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "left":
                if self.x_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(304, 224, self.width, self.height)
                else:
                    self.image = left_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "right":
                if self.x_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(368, 64, self.width, self.height)
                else:
                    self.image = right_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
            
    
    class NPS1(pygame.sprite.Sprite):
        def __init__(self, game, x, y, move, nomer):
            
            self.move = move
            self.nomer = nomer
            self.game = game
            self._layer = NPS_LAYER
            self.groups = self.game.all_sprites, self.game.nps1
            pygame.sprite.Sprite.__init__(self, self.groups)
                
            self.x = x * TILESIZE
            self.y = y * TILESIZE
            self.width = TILESIZE
            self.height = TILESIZE
            
            self.x_change = 0
            self.y_change = 0
            
            if self.move == True:
                if self.nomer == 1:
                    self.animation_loop = 1
                    self.movement_loop = 0
                    self.max_travel = random.randint(7, 30)
                    self.facing = random.choice(['left', 'right'])
                    
            
            self.image = self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height)
            self.image.set_colorkey(BLACK)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y
            
        
        def update(self):
            if self.move == True:
                self.movement()
                #self.animate()
            
            self.rect.x += self.x_change
            self.rect.y += self.y_change
            
            self.x_change = 0
            self.y_change = 0
            
        def movement(self):
            if self.facing == 'left':
                self.x_change -= NPS_SPEED
                self.movement_loop -= 1
                if self.movement_loop <= -self.max_travel:
                    self.facing = 'right'
                    
            if self.facing == 'right':
                self.x_change += NPS_SPEED
                self.movement_loop += 1
                if self.movement_loop >= self.max_travel:
                    self.facing = 'left'
                    
        def animate(self): # тут нет анимации )
            down_animations = [self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(0, 96, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(32, 96, self.width, self.height)]

            up_animations = [self.game.women_spritesheet.get_sprite(320, 176, self.width, self.height),
                         self.game.women_spritesheet.get_sprite(320, 128, self.width, self.height),
                         self.game.women_spritesheet.get_sprite(352, 128, self.width, self.height)]

            left_animations = [self.game.women_spritesheet.get_sprite(304, 224, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(224, 192, self.width, self.height),
                           self.game.women_spritesheet.get_sprite(256, 192, self.width, self.height)]

            right_animations = [self.game.women_spritesheet.get_sprite(368, 64, self.width, self.height),
                            self.game.women_spritesheet.get_sprite(352, 16, self.width, self.height),
                            self.game.women_spritesheet.get_sprite(384, 16, self.width, self.height)]
            
            if self.facing == "down":
                if self.y_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(0, 0, self.width, self.height)
                else:
                    self.image = down_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "up":
                if self.y_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(320, 176, self.width, self.height)
                else:
                    self.image = up_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "left":
                if self.x_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(304, 224, self.width, self.height)
                else:
                    self.image = left_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
                        
            if self.facing == "right":
                if self.x_change == 0:
                    self.image = self.game.women_spritesheet.get_sprite(368, 64, self.width, self.height)
                else:
                    self.image = right_animations[math.floor(self.animation_loop)]
                    self.animation_loop += 0.1
                    if self.animation_loop >= 3:
                        self.animation_loop = 1
            
            
    
    class Block(pygame.sprite.Sprite):
        def __init__(self, game, x, y):
            
            self.game = game
            self._layer = BLOCK_LAYER
            self.groups = self.game.all_sprites, self.game.blocks
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x * TILESIZE
            self.y = y * TILESIZE
            self.width = TILESIZE
            self.height = TILESIZE
            
            self.image = self.game.terrain_spritesheet.get_sprite(32, 0, self.width, self.height)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y


    class Ground(pygame.sprite.Sprite):
        def __init__(self, game, x, y):
            self.game = game
            self._layer = GROUND_LAYER
            self.groups = self.game.all_sprites
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x * TILESIZE
            self.y = y * TILESIZE
            self.width = TILESIZE
            self.height = TILESIZE
            
            self.image = self.game.terrain_spritesheet.get_sprite(0, 0, self.width, self.height)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y

# Talk ==============================================================================
    class Talk(pygame.sprite.Sprite):
        def __init__(self, game, x, y):
            
            self.game = game
            self._layer = PLAYER_LAYER
            self.groups = self.game.all_sprites, self.game.talk
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x
            self.y = y
            self.width = 1220
            self.height = 350
            
            self.loop = 0
            
            self.image = self.game.talk_spritesheet.get_sprite(378, 718, self.width, self.height)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y

            
        # def face_Dante(self):
        #     self.face = self.game.talk_spritesheet.get_sprite(64, 16, 128, 128)
        #     if self.number == 1:
        #         pass # нпс
        
            
        # def text(self):
        #     if self.number == 1:
        #         with open(file='Text/1.txt', mode='rt', encoding='utf-8') as file:
        #             if self.game.letter < 100:
        #                 self.game.letter += 1
        #             title = self.game.font.render(file.read(self.game.letter), True, BLUE)
        #             title_rect = title.get_rect(x=500, y=500)
                    
        #             self.game.screen.blit(title, title_rect)
                
            
        def update(self):
            self.collide()
            
        def collide(self):    
            self.loop += 0.5
            if self.loop >= 5:
                self.kill()
                
    class Face(pygame.sprite.Sprite):
        def __init__(self, game, x, y):
            
            self.game = game
            self._layer = PLAYER_LAYER
            self.groups = self.game.all_sprites, self.game.talk
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x
            self.y = y
            
            self.loop = 0
            
            self.image = self.game.talk_spritesheet.get_sprite(16, 716, 350, 350)
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y
            
        def update(self):
            self.collide()
            
        def collide(self):    
            self.loop += 0.5
            if self.loop >= 5:
                self.kill()
                
    class Face_NPS(pygame.sprite.Sprite):
        def __init__(self, game, x, y, number):
            
            self.game = game
            self._layer = PLAYER_LAYER
            self.number = number
            self.groups = self.game.all_sprites, self.game.talk
            pygame.sprite.Sprite.__init__(self, self.groups)
            
            self.x = x
            self.y = y
            self.width = 350
            self.height = 350
            
            self.loop = 0
            
            if self.number == 1:
                self.image = self.game.talk_spritesheet.get_sprite(2884, 724, self.width, self.height) 
            if self.number == 2:
                self.image = self.game.talk_spritesheet.get_sprite(16, 716, self.width, self.height) 
            if self.number == 3:
                self.image = self.game.talk_spritesheet.get_sprite(16, 716, self.width, self.height) 
            if self.number == 4:
                self.image = self.game.talk_spritesheet.get_sprite(16, 716, self.width, self.height) 
            
            self.rect = self.image.get_rect()
            self.rect.x = self.x
            self.rect.y = self.y
            
        def update(self):
            self.collide()
            
        def collide(self):    
            self.loop += 0.5
            if self.loop >= 5:
                self.kill() 
#=========================================================================================================================================
    class Game():
        def __init__(self):
            
            #=========================text======================
            self.snip = font.render('', True, 'white')
            self.counter = 0
            self.speed = 1
            self.done = False
            #=========================text======================
            
            self.screen = screen
            self.clock = clock
            self.font = font
            self.running = True
            self.width = WIDTH
            self.height = HEIGHT
            self.nove = 0
            self.letter = 1
            
            
            self.character_spritesheet = Spritesheet('images/song2_game/Dante.png') # игрок
            self.terrain_spritesheet = Spritesheet('images/song2_game/surface.png') # поверхность
            self.women_spritesheet = Spritesheet('images/song2_game/women.png') # женщина
            self.talk_spritesheet = Spritesheet('images/song2_game/talk.png') # фнимация появлине и место диалога + аватарки пресов
            
            
        def createTilemap(self):
            for i, row in enumerate(tilemap):
                for j, column in enumerate(row):
                    Ground(self, j, i)
                    if column == "B":
                        Block(self, j, i)
                    if column == "N":
                        NPS(self, j, i, False, 0) # 4=будет ли двигаться? 5=номер анимации
                    if column == "P":
                        self.player = Player(self, j, i)
                        
        def collide_NPS(self):
            meeting = pygame.sprite.spritecollide(self.player, self.nps, False)
            if meeting:
                Talk(self, 350, 730)
                Face(self, 0, 730)
                Face_NPS(self, 1570, 730, 1)
                self.text()
        
        
        def new(self):
            #self.createTilemap()
            # Начинаеться новая игра
            self.playing = True
            
            self.all_sprites = pygame.sprite.LayeredUpdates()
            self.blocks = pygame.sprite.LayeredUpdates()
            self.nps = pygame.sprite.LayeredUpdates()
            self.nps1 = pygame.sprite.LayeredUpdates()
            self.talk = pygame.sprite.LayeredUpdates()
            
            self.createTilemap()
            #Player(self, 1, 2)

            
        def events(self):
            # события цикла этой игры
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.playing = False
                    self.running = False
        
        
        def update(self):
            # обновление игрового цикла
            self.all_sprites.update()
            self.collide_NPS()
            
            
        def draw(self):
            # рисовать игровой цикл
            self.screen.fill(BLACK)
            self.all_sprites.draw(self.screen)
            
            #                                                 #350, 730, 1220, 350
            # pygame.draw.rect(self.screen, (138, 115, 107), [0, 0, 0, 0])  #background_for_text
            # if self.counter < self.speed * len(self.message):
            #     self.counter += 1
            # elif self.counter >= self.speed * len(self.message):
            #     self.done = True
            
            # self.snip = font.render(self.message[0:self.counter//self.speed], True, 'white')
            self.screen.blit(self.snip, (370, 730))
        
            self.clock.tick(MAX_FPS)
            pygame.display.update()
            
        def text(self):
            self.message = "Я вернулся, дорогая"

            pygame.draw.rect(self.screen, (138, 115, 107), [0, 0, 0, 0])  #background_for_text
            if self.counter < self.speed * len(self.message):
                self.counter += 1
            elif self.counter >= self.speed * len(self.message):
                self.done = True
            
            self.snip = font.render(self.message[0:self.counter//self.speed], True, 'white')
            # self.screen.blit(self.snip, (370, 730))
            
            
        def main(self):
            # игровой цикл
            while self.playing:
                self.events()
                self.update()
                self.draw()
            self.running = False
            
            
        def camera(self):
            pass
            
        

            
        def intro_screen(self):
            pass
        

    g = Game()
    g.intro_screen()
    g.new()
    while g.running:
        g.main()
            
    pygame.quit()
    sys.exit()
    
    
    
def fade():
    running = True
    fade_alpha = 0  # уровень прозраности

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Анимация затухания экрана
        fade_surface = pygame.Surface((WIDTH, HEIGHT))
        fade_surface.fill((0, 0, 0))
        fade_surface.set_alpha(fade_alpha)
        screen.blit(fade_surface, (0, 0))

        # Увеличеваем прозрачность
        fade_alpha += 5
        if fade_alpha >= 105:
            fade_alpha = 255
            running = False

        pygame.display.flip()
        clock.tick(MAX_FPS)  # ограничение FPS

if __name__ == "__main__":
    main_menu()
