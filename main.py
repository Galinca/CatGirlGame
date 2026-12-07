import pygame
import os
import random
import math
from pygame.locals import *
from os import listdir
from os.path import isfile, join

pygame.init()
pygame.display.set_caption('CatGirl')

screen_width = 1000
screen_height = 700
fps = 60
player_vel = 5
block_size = 96

DoorsCoords = [[500, screen_height-block_size-200],
               [1000, screen_height-block_size-64*6.5],
               [1600, screen_height-block_size-200],
               [1590+block_size, screen_height-block_size-64*7.5],
               [2200, screen_height-block_size-64*6.5],
               [2300, screen_height-block_size-200],
               [2430, screen_height-block_size-64*6.5],
               [2545, screen_height-block_size-200],
               [2660, screen_height-block_size-64*6.5],
               [2980+block_size*4, screen_height-block_size-64*7.5],
               [3000+block_size*4, screen_height-block_size-200]]
LeversCoords = [[400, screen_height-block_size-64],
                [1000, screen_height-block_size-64],
                [1600, screen_height-block_size*5.1],
                [1590+block_size, screen_height-block_size-64],
                [2200, screen_height-block_size-64],
                [2300, screen_height-block_size-64*4.7],
                [2430, screen_height-block_size-64],
                [2545, screen_height-block_size-64*4.7],
                [2660, screen_height-block_size-64],
                [2950+block_size*4, screen_height-block_size-64],
                [3000+block_size*4, screen_height-block_size-64*4.7]]
PlatformsCoords = [[600, screen_height-block_size*2.5],
                   [700, screen_height-block_size*3.5],
                   [700+block_size, screen_height-block_size*3.5],
                   [700+block_size*2, screen_height-block_size*3.5],
                   [700+block_size*3, screen_height-block_size*3.5],
                   [1200, screen_height-block_size*2.5],
                   [1400, screen_height - block_size * 3.5],
                   [1600, screen_height - block_size * 4.5],
                   [1800, screen_height - block_size * 3.5],
                   [2000, screen_height - block_size * 2.5],
                   [2200, screen_height - block_size * 3.5],
                   [2200+block_size, screen_height - block_size * 3.5],
                   [2200+block_size*2, screen_height - block_size * 3.5],
                   [2200+block_size*3, screen_height - block_size * 3.5],
                   [2200+block_size*4, screen_height - block_size * 3.5],
                   [2800, screen_height-block_size*2.5],
                   [3000, screen_height-block_size*3.5],
                   [3000+block_size, screen_height-block_size*4.5],
                   [3000+block_size, screen_height-block_size*4.5],
                   [3000+block_size*2, screen_height-block_size*4.5],
                   [3000+block_size*3, screen_height-block_size*4.5],
                   [3000+block_size*4, screen_height-block_size*3.5]]

DoorsX = [coords[0] for coords in DoorsCoords]
DoorsY = [coords[1] for coords in DoorsCoords]
LeversX = [coords[0] for coords in LeversCoords]
LeversY = [coords[1] for coords in LeversCoords]
PlatformsX = [coords[0] for coords in PlatformsCoords]
PlatformsY = [coords[1] for coords in PlatformsCoords]

screen = pygame.display.set_mode((screen_width, screen_height))

def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]

def load_sprite_sheets(dir1, dir2, width, height, direction=False):
    path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path, f))]

    all_sprites = {}

    for image in images:
        sprite_sheet = pygame.image.load(join(path, image)).convert_alpha()

        sprites = []
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0, 0), rect)
            sprites.append(pygame.transform.scale2x(surface))

        if direction:
            all_sprites[image.replace(".png", "") + "_right"] = sprites
            all_sprites[image.replace(".png", "") + "_left"] = flip(sprites)
        else:
            all_sprites[image.replace(".png", "")] = sprites

    return all_sprites

def load_asset(name, x, y, width, height):
    path = join("assets", "terrain", name)
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
    rect = pygame.Rect(x, y, width, height)
    surface.blit(image, (0, 0), rect)
    return pygame.transform.scale2x(surface)

def load_block(size):
    return load_asset("Terrain.png", 96, 0, size, size)

def load_door(length):
    return load_asset("Door.png", 0, 0, 20, length)

def load_lever():
    return load_asset("Lever.png", 0, 0, 64, 64)

class Player(pygame.sprite.Sprite):
    COLOR = (255, 0, 0)
    GRAVITY = 2
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height, name):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.SPRITES = load_sprite_sheets("characters", name, 32, 32, True)

    def jump(self):
        self.y_vel = -self.GRAVITY * 5
        self.animation_count = 0
        self.jump_count += 1
        if self.jump_count == 1:
            self.fall_count = 0

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def move_left(self, vel):
        self.x_vel = -vel
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, vel):
        self.x_vel = vel
        if self.direction != "right":
            self.direction =  "right"
            self.animation_count = 0

    def loop(self, fps):
        self.y_vel += min(1, (self.fall_count / fps) * self.GRAVITY)
        self.move(self.x_vel, self.y_vel)

        self.fall_count += 1
        self.update_sprite()

    def landed(self):
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0

    def update_sprite(self):
        sprite_sheet = "idle"
        if self.y_vel < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        elif self.y_vel > self.GRAVITY * 2:
            sprite_sheet = "fall"
        elif self.x_vel != 0:
            sprite_sheet = "run"

        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.sprite = sprites[sprite_index]
        self.animation_count += 1
        self.update()

    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)

    def draw(self, window, offset_x):
        window.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))

class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name

    def draw(self, window, offset_x):
        window.blit(self.image, (self.rect.x - offset_x, self.rect.y))

class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size)
        block = load_block(size)
        self.image.blit(block, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)

class Door(Object):
    def __init__(self, x, y, length):
        super().__init__(x, y, 20, length)
        door = load_door(length)
        self.image.blit(door, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)

class Lever(Object):
    def __init__(self, x, y, door):
        super().__init__(x, y, 64, 64)
        lever = load_lever()
        self.image.blit(lever, (0,0))
        self.mask = pygame.mask.from_surface(self.image)
        self.door = door
        self.pressed = False

    def press(self):
        if -self.door.height < self.door.rect.y < screen_height:
            if self.door.rect.y >= (screen_height-block_size)//2:
                self.door.rect.y += 3
            else:
                self.door.rect.y -= 3

def get_background(name):
    image = pygame.image.load(join("assets", "background", name))
    _, _, width, height = image.get_rect()
    pos = [width, height]
    return pos, image

def draw(window, bg_pos, bg_image, player1, player2, objects, offset_x):
    window.blit(bg_image, [0, 0])

    for obj in objects:
        obj.draw(window, offset_x)

    player1.draw(window, offset_x)
    player2.draw(window, offset_x)

    pygame.display.update()

def handle_press_levers(player, levers):
    for lever in levers:
        if pygame.sprite.collide_mask(player, lever):
            lever.press()

def handle_vertical_collision(player, objects, dy):
    collided_objects = []
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            if dy > 0:
                player.rect.bottom = obj.rect.top
                player.landed()
            elif dy < 0:
                player.rect.top = obj.rect.bottom
                player.y_vel *= -1

            collided_objects.append(obj)

    return collided_objects

def collide(player, objects, dx):
    player.move(dx, 0)
    #player.update()
    collided_object = None
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            collided_object = obj
            break
    player.move(-dx, 0)
    #player.update()
    return collided_object

def handle_move(player1, player2, objects, levers):
    keys = pygame.key.get_pressed()

    player1.x_vel = 0
    player2.x_vel = 0

    collide_left_1 = collide(player1, objects, -player_vel-2)
    collide_right_1 = collide(player1, objects, player_vel+2)
    collide_left_2 = collide(player2, objects, -player_vel-2)
    collide_right_2 = collide(player2, objects, player_vel+2)

    if keys[pygame.K_a] and not collide_left_1:
        player1.move_left(player_vel)
    if keys[pygame.K_d] and not collide_right_1:
        player1.move_right(player_vel)

    if keys[pygame.K_LEFT] and not collide_left_2:
        player2.move_left(player_vel)
    if keys[pygame.K_RIGHT] and not collide_right_2:
        player2.move_right(player_vel)

    handle_vertical_collision(player1, objects, player1.y_vel)
    handle_vertical_collision(player2, objects, player2.y_vel)

    handle_press_levers(player1, levers)
    handle_press_levers(player2, levers)


def main(window):
    clock = pygame.time.Clock()
    bg_pos, bg_image = get_background("BG.png")

    player1 = Player(100, 100, 50, 50, "girl")
    player2 = Player(120, 100, 50, 50, "сat")
    floor = [Block(i * block_size, screen_height - block_size, block_size)
             for i in range(-screen_width // block_size, (screen_width * 4) // block_size)]
    doors = [Door(DoorsX[i], DoorsY[i], 200) for i in range(len(DoorsCoords))]
    levers = [Lever(LeversX[i], LeversY[i], doors[i]) for i in range(len(LeversCoords))]
    platforms = [Block(PlatformsX[i], PlatformsY[i], block_size) for i in range(len(PlatformsCoords))]
    objects = [*floor, *doors, *platforms]

    offset_x = 0
    scroll_area_width = 300

    run = True
    while run:
        clock.tick(fps)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w and player1.jump_count < 2:
                    player1.jump()
                if event.key == pygame.K_UP and player2.jump_count < 2:
                    player2.jump()
                if event.key == pygame.K_MINUS:
                    offset_x -= 200
                if event.key == pygame.K_EQUALS:
                    offset_x += 200
                if event.key == pygame.K_l:
                    levers[0].press()

        player1.loop(fps)
        player2.loop(fps)
        handle_move(player1, player2, objects, levers)
        draw(window, bg_pos, bg_image, player1, player2, [*objects, *levers], offset_x)

        if (player1.rect.right - offset_x >= screen_width - scroll_area_width and player1.x_vel > 0) or (player1.rect.left - offset_x <= scroll_area_width and player1.x_vel < 0):
            offset_x += player1.x_vel

    pygame.quit()
    quit()



if __name__ == "__main__":
    main(screen)
