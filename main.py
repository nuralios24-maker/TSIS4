import pygame
import random
import json
import os
from datetime import datetime

import db
from config import WIDTH, HEIGHT, CELL, FPS

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 150, 0)
RED = (255, 0, 0)
DARK_RED = (120, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (160, 0, 255)
GRAY = (180, 180, 180)
DARK_GRAY = (80, 80, 80)

font = pygame.font.SysFont("arial", 28)
small_font = pygame.font.SysFont("arial", 20)

# Buttons
PLAY_BUTTON = pygame.Rect(300, 180, 200, 50)
LEADER_BUTTON = pygame.Rect(300, 250, 200, 50)
SETTINGS_BUTTON = pygame.Rect(300, 320, 200, 50)
QUIT_BUTTON = pygame.Rect(300, 390, 200, 50)

RETRY_BUTTON = pygame.Rect(300, 300, 200, 50)
MENU_BUTTON = pygame.Rect(300, 370, 200, 50)
BACK_BUTTON = pygame.Rect(300, 520, 200, 50)

GRID_BUTTON = pygame.Rect(270, 200, 260, 45)
SOUND_BUTTON = pygame.Rect(270, 270, 260, 45)
COLOR_BUTTON = pygame.Rect(270, 340, 260, 45)
SAVE_BACK_BUTTON = pygame.Rect(270, 430, 260, 45)


def load_settings():
    if not os.path.exists("settings.json"):
        data = {
            "snake_color": [0, 255, 0],
            "grid": True,
            "sound": False
        }

        with open("settings.json", "w") as file:
            json.dump(data, file, indent=4)

    with open("settings.json", "r") as file:
        return json.load(file)


def save_settings(settings):
    with open("settings.json", "w") as file:
        json.dump(settings, file, indent=4)


settings = load_settings()


def draw_text(text, x, y, color=WHITE, f=font):
    img = f.render(text, True, color)
    screen.blit(img, (x, y))


def draw_button(rect, text):
    pygame.draw.rect(screen, GRAY, rect)
    pygame.draw.rect(screen, WHITE, rect, 2)

    img = font.render(text, True, BLACK)
    img_rect = img.get_rect(center=rect.center)
    screen.blit(img, img_rect)


def draw_grid():
    if settings["grid"]:
        for x in range(0, WIDTH, CELL):
            pygame.draw.line(screen, DARK_GRAY, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, CELL):
            pygame.draw.line(screen, DARK_GRAY, (0, y), (WIDTH, y))


def random_cell(snake, obstacles):
    while True:
        x = random.randrange(0, WIDTH, CELL)
        y = random.randrange(0, HEIGHT, CELL)
        pos = [x, y]

        if pos not in snake and pos not in obstacles:
            return pos


def make_food(snake, obstacles):
    pos = random_cell(snake, obstacles)

    food_type = random.choice(["normal", "bonus", "normal"])
    if food_type == "normal":
        points = 1
        color = RED
    else:
        points = 3
        color = YELLOW

    return {
        "pos": pos,
        "type": food_type,
        "points": points,
        "color": color,
        "spawn_time": pygame.time.get_ticks()
    }


def make_poison(snake, obstacles):
    return {
        "pos": random_cell(snake, obstacles),
        "spawn_time": pygame.time.get_ticks()
    }


def make_powerup(snake, obstacles):
    power_type = random.choice(["speed", "slow", "shield"])

    if power_type == "speed":
        color = BLUE
    elif power_type == "slow":
        color = PURPLE
    else:
        color = WHITE

    return {
        "pos": random_cell(snake, obstacles),
        "type": power_type,
        "color": color,
        "spawn_time": pygame.time.get_ticks()
    }


def make_obstacles(snake, level):
    obstacles = []

    if level < 3:
        return obstacles

    count = level + 2

    while len(obstacles) < count:
        x = random.randrange(0, WIDTH, CELL)
        y = random.randrange(0, HEIGHT, CELL)
        pos = [x, y]

        head = snake[0]

        near_head = abs(pos[0] - head[0]) <= CELL * 2 and abs(pos[1] - head[1]) <= CELL * 2

        if pos not in snake and pos not in obstacles and not near_head:
            obstacles.append(pos)

    return obstacles


def username_menu():
    username = ""

    while True:
        screen.fill(BLACK)

        draw_text("Enter username:", 280, 180)
        pygame.draw.rect(screen, WHITE, (250, 240, 300, 50), 2)
        draw_text(username, 260, 250)

        draw_text("Press ENTER to continue", 260, 330, YELLOW, small_font)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if username != "":
                        return username

                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                else:
                    if len(username) < 15:
                        username += event.unicode

        pygame.display.update()
        clock.tick(30)


def main_menu(username):
    while True:
        screen.fill(BLACK)

        draw_text("SNAKE GAME", 315, 90, GREEN)
        draw_text("Player: " + username, 315, 130, WHITE, small_font)

        draw_button(PLAY_BUTTON, "Play")
        draw_button(LEADER_BUTTON, "Leaderboard")
        draw_button(SETTINGS_BUTTON, "Settings")
        draw_button(QUIT_BUTTON, "Quit")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.collidepoint(event.pos):
                    return "play"

                elif LEADER_BUTTON.collidepoint(event.pos):
                    return "leaderboard"

                elif SETTINGS_BUTTON.collidepoint(event.pos):
                    return "settings"

                elif QUIT_BUTTON.collidepoint(event.pos):
                    pygame.quit()
                    quit()

        pygame.display.update()
        clock.tick(30)


def leaderboard_screen():
    while True:
        screen.fill(BLACK)

        draw_text("LEADERBOARD TOP 10", 260, 40, YELLOW)

        try:
            leaders = db.get_leaderboard()
        except:
            leaders = []

        y = 100
        draw_text("Rank   User        Score   Level   Date", 90, y, WHITE, small_font)
        y += 35

        rank = 1
        for item in leaders:
            username, score, level, played_at = item
            date_text = str(played_at).split(".")[0]

            row = f"{rank}.     {username[:10]:10}  {score:5}   {level:5}   {date_text}"
            draw_text(row, 90, y, WHITE, small_font)

            y += 30
            rank += 1

        draw_button(BACK_BUTTON, "Back")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if BACK_BUTTON.collidepoint(event.pos):
                    return

        pygame.display.update()
        clock.tick(30)


def settings_screen():
    global settings

    colors = [
        [0, 255, 0],
        [0, 0, 255],
        [255, 255, 0],
        [160, 0, 255],
        [255, 255, 255]
    ]

    color_index = 0

    while True:
        screen.fill(BLACK)

        draw_text("SETTINGS", 330, 100, YELLOW)

        grid_text = "Grid: ON" if settings["grid"] else "Grid: OFF"
        sound_text = "Sound: ON" if settings["sound"] else "Sound: OFF"

        draw_button(GRID_BUTTON, grid_text)
        draw_button(SOUND_BUTTON, sound_text)
        draw_button(COLOR_BUTTON, "Change Snake Color")
        draw_button(SAVE_BACK_BUTTON, "Save & Back")

        pygame.draw.rect(screen, settings["snake_color"], (370, 395, 60, 30))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if GRID_BUTTON.collidepoint(event.pos):
                    settings["grid"] = not settings["grid"]

                elif SOUND_BUTTON.collidepoint(event.pos):
                    settings["sound"] = not settings["sound"]

                elif COLOR_BUTTON.collidepoint(event.pos):
                    color_index += 1
                    if color_index >= len(colors):
                        color_index = 0

                    settings["snake_color"] = colors[color_index]

                elif SAVE_BACK_BUTTON.collidepoint(event.pos):
                    save_settings(settings)
                    return

        pygame.display.update()
        clock.tick(30)


def game_over_screen(username, score, level, best):
    try:
        db.save_result(username, score, level)
    except:
        print("Database save error")

    while True:
        screen.fill(BLACK)

        draw_text("GAME OVER", 310, 130, RED)
        draw_text("Score: " + str(score), 330, 190)
        draw_text("Level: " + str(level), 330, 230)
        draw_text("Personal Best: " + str(max(score, best)), 300, 270, YELLOW)

        draw_button(RETRY_BUTTON, "Retry")
        draw_button(MENU_BUTTON, "Main Menu")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if RETRY_BUTTON.collidepoint(event.pos):
                    return "retry"

                elif MENU_BUTTON.collidepoint(event.pos):
                    return "menu"

        pygame.display.update()
        clock.tick(30)


def play_game(username):
    snake = [[WIDTH // 2, HEIGHT // 2]]
    direction = [CELL, 0]
    next_direction = [CELL, 0]

    score = 0
    level = 1
    eaten = 0

    speed = FPS
    best = db.get_best_score(username)

    obstacles = make_obstacles(snake, level)

    food = make_food(snake, obstacles)
    poison = make_poison(snake, obstacles)

    powerup = None
    active_power = None
    active_power_end = 0
    shield = False

    last_power_spawn = pygame.time.get_ticks()

    running_game = True

    while running_game:
        now = pygame.time.get_ticks()

        screen.fill(BLACK)
        draw_grid()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != [0, CELL]:
                    next_direction = [0, -CELL]

                elif event.key == pygame.K_DOWN and direction != [0, -CELL]:
                    next_direction = [0, CELL]

                elif event.key == pygame.K_LEFT and direction != [CELL, 0]:
                    next_direction = [-CELL, 0]

                elif event.key == pygame.K_RIGHT and direction != [-CELL, 0]:
                    next_direction = [CELL, 0]

        direction = next_direction

        head = snake[0].copy()
        head[0] += direction[0]
        head[1] += direction[1]

        wall_collision = head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT
        self_collision = head in snake
        obstacle_collision = head in obstacles

        if wall_collision or self_collision or obstacle_collision:
            if shield:
                shield = False

                if wall_collision:
                    head[0] = max(0, min(WIDTH - CELL, head[0]))
                    head[1] = max(0, min(HEIGHT - CELL, head[1]))

                if self_collision or obstacle_collision:
                    head = snake[0].copy()
            else:
                return score, level, best

        snake.insert(0, head)

        ate_food = False

        if head == food["pos"]:
            score += food["points"]
            eaten += 1
            ate_food = True
            food = make_food(snake, obstacles)

            if eaten % 4 == 0:
                level += 1
                speed += 1
                obstacles = make_obstacles(snake, level)

        if head == poison["pos"]:
            if len(snake) > 2:
                snake.pop()
                snake.pop()
            else:
                return score, level, best

            poison = make_poison(snake, obstacles)

        if powerup is not None and head == powerup["pos"]:
            if powerup["type"] == "speed":
                active_power = "speed"
                active_power_end = now + 5000

            elif powerup["type"] == "slow":
                active_power = "slow"
                active_power_end = now + 5000

            elif powerup["type"] == "shield":
                shield = True

            powerup = None

        if not ate_food:
            snake.pop()

        if now - food["spawn_time"] > 7000:
            food = make_food(snake, obstacles)

        if now - poison["spawn_time"] > 9000:
            poison = make_poison(snake, obstacles)

        if powerup is None and now - last_power_spawn > 10000:
            powerup = make_powerup(snake, obstacles)
            last_power_spawn = now

        if powerup is not None:
            if now - powerup["spawn_time"] > 8000:
                powerup = None

        current_speed = speed

        if active_power is not None:
            if now < active_power_end:
                if active_power == "speed":
                    current_speed = speed + 5

                elif active_power == "slow":
                    current_speed = max(4, speed - 4)
            else:
                active_power = None

        for block in obstacles:
            pygame.draw.rect(screen, DARK_GRAY, (block[0], block[1], CELL, CELL))

        pygame.draw.rect(screen, food["color"], (food["pos"][0], food["pos"][1], CELL, CELL))
        pygame.draw.rect(screen, DARK_RED, (poison["pos"][0], poison["pos"][1], CELL, CELL))

        if powerup is not None:
            pygame.draw.rect(screen, powerup["color"], (powerup["pos"][0], powerup["pos"][1], CELL, CELL))

        snake_color = settings["snake_color"]

        for part in snake:
            pygame.draw.rect(screen, snake_color, (part[0], part[1], CELL, CELL))

        draw_text("Score: " + str(score), 10, 10, WHITE, small_font)
        draw_text("Level: " + str(level), 10, 35, WHITE, small_font)
        draw_text("Best: " + str(best), 10, 60, YELLOW, small_font)

        if shield:
            draw_text("Shield: ON", 650, 10, BLUE, small_font)

        if active_power is not None:
            draw_text("Power: " + active_power, 650, 35, PURPLE, small_font)

        pygame.display.update()
        clock.tick(current_speed)


def main():
    try:
        db.create_tables()
    except:
        print("Database connection error")

    username = username_menu()

    while True:
        action = main_menu(username)

        if action == "play":
            while True:
                score, level, best = play_game(username)
                result = game_over_screen(username, score, level, best)

                if result == "menu":
                    break

        elif action == "leaderboard":
            leaderboard_screen()

        elif action == "settings":
            settings_screen()


main()