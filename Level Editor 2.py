import pygame
import button1
import csv

pygame.init()

clock = pygame.time.Clock()
FPS = 60

# игровое окно
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 640
LOWER_MARGIN = 100
SIDE_MARGIN = 300

screen = pygame.display.set_mode((SCREEN_WIDTH + SIDE_MARGIN, SCREEN_HEIGHT + LOWER_MARGIN))
pygame.display.set_caption('Level Editor')

# задать параметры игры
ROWS = 20
MAX_ROWS = 102
COLS = 30
MAX_COLS = 150
TILE_SIZE = SCREEN_HEIGHT // ROWS
TILE_TYPES1 = 23  # точно?
level = 0
current_tile = 0
scroll_left = False
scroll_right = False
scroll_up = False
scroll_down = False
scroll_y = 0
scroll = 0
scroll_speed = 1
scroll_speed_y = 1

BLACK = (0, 0, 0)

# плитки хранятся в списке
img_list = []
for x in range(TILE_TYPES1):
    img = pygame.image.load(f"Level Editor 2/tile/{x}.png").convert_alpha()
    img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
    img_list.append(img)

save_img = pygame.image.load('Level Editor 2/save_button.png').convert_alpha()
load_img = pygame.image.load('Level Editor 2/load_button.png').convert_alpha()

# дать определение цветам
GREEN = (144, 201, 120)
WHITE = (255, 255, 255)
RED = (200, 25, 25)

# шрифт
font = pygame.font.Font('fonts/Roboto_Condensed-Black.ttf', 15)

# пустой список tile
world_data = []
for row in range(ROWS):
    r = [-1] * MAX_COLS
    world_data.append(r)

# создадим плитку с землёй
for tile in range(0, MAX_COLS):
    world_data[ROWS - 1][tile] = 0


# функция для вывода текста на экран
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


# нарисовать сетку
def draw_grid():
    # вертикальные линии
    for c in range(MAX_COLS + 1):
        pygame.draw.line(screen, WHITE, (c * TILE_SIZE - scroll, 0), (c * TILE_SIZE - scroll, SCREEN_HEIGHT))
    # горизонтальные линии
    for c in range(ROWS + 1):
        pygame.draw.line(screen, WHITE, (0, c * TILE_SIZE), (SCREEN_WIDTH, c * TILE_SIZE))


# функция для рисования плиток мира
def draw_world():
    for y, row in enumerate(world_data):
        for x, tile in enumerate(row):
            if tile >= 0:
                screen.blit(img_list[tile], (x * TILE_SIZE - scroll, y * TILE_SIZE - scroll_y))


# создание кнопок
save_button = button1.Button(SCREEN_WIDTH // 2, SCREEN_HEIGHT + LOWER_MARGIN - 50, save_img, 1)
load_button = button1.Button(SCREEN_WIDTH // 2 + 200, SCREEN_HEIGHT + LOWER_MARGIN - 50, load_img, 1)
# создать список кнопок
button_list = []
button_col = 0
button_row = 0
for i in range(len(img_list)):
    tile_button = button1.Button(SCREEN_WIDTH + (75 * button_col) + 50, 75 * button_row + 50, img_list[i], 1)
    button_list.append(tile_button)
    button_col += 1
    if button_col == 3:
        button_row += 1
        button_col = 0

run = True
while run:
    
    screen.fill(BLACK)

    clock.tick(FPS)

    draw_grid()
    draw_world()

    draw_text(f'Level: {level}', font, WHITE, 10, SCREEN_HEIGHT + LOWER_MARGIN - 90)
    draw_text('Нужно нажимать вверх или вниз чтобы изменить уровень', font, WHITE, 10,
              SCREEN_HEIGHT + LOWER_MARGIN - 60)

    # сохранить и загрузить данные
    if save_button.draw(screen):
        # нужно сохранить данные уроня
        with open(f'Level map 2/level{level}_data.csv', 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter=',')
            for row in world_data:
                writer.writerow(row)
    if load_button.draw(screen):
        # загрузить данные уроня
        # вернуть прокрутку к началу уровня
        scroll = 0
        with open(f'Level map 2/level{level}_data.csv', newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',')
            for x, row in enumerate(reader):
                for y, tile in enumerate(row):
                    world_data[x][y] = int(tile)

    # нарисовать панель с плитками
    pygame.draw.rect(screen, GREEN, (SCREEN_WIDTH, 0, SIDE_MARGIN, SCREEN_HEIGHT + 1))

    # выберете плитку
    button_count = 0
    for button_count, i in enumerate(button_list):
        if i.draw(screen):
            current_tile = button_count

    # чтобы выделить выбранную кнопку
    pygame.draw.rect(screen, RED, button_list[current_tile].rect, 3)

    # нужно прокрутить карту
    if scroll_left == True and scroll > 0:
        scroll -= 5 * scroll_speed
    if scroll_right == True and scroll < (MAX_COLS * TILE_SIZE) - SCREEN_WIDTH:
        scroll += 5 * scroll_speed
    if scroll_down == True and scroll_y > 0:
        scroll_y += 5 * scroll_speed
    if scroll_up == True and scroll < (MAX_ROWS * TILE_SIZE) - SCREEN_HEIGHT:
        scroll_y -= 5 * scroll_speed

    # добавить новые плитки на экран
    # получить о положении миши
    pos = pygame.mouse.get_pos()
    x = (pos[0] + scroll) // TILE_SIZE
    y = pos[1] // TILE_SIZE

    # координаты должны находиться в области
    if pos[0] < SCREEN_WIDTH and pos[1] < SCREEN_HEIGHT:
        # обновить значение миши
        if pygame.mouse.get_pressed()[0] == 1:
            if world_data[y][x] != current_tile:
                world_data[y][x] = current_tile
        if pygame.mouse.get_pressed()[2] == 1:
            world_data[y][x] = -1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        # нажатие клавиш
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                scroll_left = True
            if event.key == pygame.K_RIGHT:
                scroll_right = True
            if event.key == pygame.K_UP:
                scroll_up = True
            if event.key == pygame.K_DOWN:
                scroll_down = True
            if event.key == pygame.K_RSHIFT:
                scroll_speed = 5

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT:
                scroll_left = False
            if event.key == pygame.K_RIGHT:
                scroll_right = False
            if event.key == pygame.K_UP:
                scroll_up = False
            if event.key == pygame.K_DOWN:
                scroll_down = False
            if event.key == pygame.K_RSHIFT:
                scroll_speed = 1

    pygame.display.update()

pygame.quit()
