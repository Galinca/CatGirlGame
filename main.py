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


def load_block(size):
    path = join("assets", "terrain", "Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(96, 0, size, size)
    surface.blit(image, (0, 0), rect)
    return pygame.transform.scale2x(surface)

class Player(pygame.sprite.Sprite):
    COLOR = (255, 0, 0)
    GRAVITY = 1
    SPRITES = load_sprite_sheets("characters", "testguy", 32, 32, True)
    ANIMATION_DELAY = 3
    JUMP_VEL = -10

    def __init__(self, x, y, width, height):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.sprite = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.on_ground = False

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

    def jump(self):
        if self.on_ground:
            self.y_vel = self.JUMP_VEL
            self.on_ground = False
            self.fall_count = 0

    def update_sprite(self):
        sprite_sheet = "idle"
        if self.x_vel != 0:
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

    def landed(self):
        self.fall_count = 0
        self.y_vel = 0

    def hit_head(self):
        self.y_vel *= -1

    def draw(self, window):
        window.blit(self.sprite, (self.rect.x, self.rect.y))

class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name

    def draw(self, window):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size)
        block = load_block(size)
        self.image.blit(block, (0, 0))
        self.mask = pygame.mask.from_surface(self.image)

def get_background(name):
    image = pygame.image.load(join("assets", "background", name))
    _, _, width, height = image.get_rect()
    pos = [width, height]
    return pos, image

def draw(window, bg_pos, bg_image, player, objects):
    window.blit(bg_image, [0, 0])

    for obj in objects:
        obj.draw(window)

    player.draw(window)

    pygame.display.update()

def handle_vertical_collision(player, objects, dy):
    collided_objects = []
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            if dy > 0:
                player.rect.bottom = obj.rect.top
                player.landed()
                player.on_ground = True
            elif dy < 0:
                player.rect.top = obj.rect.bottom
                player.y_vel = 0
            collided_objects.append(obj)
    return collided_objects

def handle_move(player, objects, left, right):
    keys = pygame.key.get_pressed()

    player.x_vel = 0
    if keys[pygame.K_LEFT]:
        player.move_left(player_vel)
    if keys[pygame.K_RIGHT]:
        player.move_right(player_vel)
    player.rect.x += player.x_vel
    player.rect.y += player.y_vel
    player.on_ground = False
    handle_vertical_collision(player, objects, player.y_vel)



def main(window):
    clock = pygame.time.Clock()
    bg_pos, bg_image = get_background("BG.png")

    block_size = 96

    player = Player(80, 100, 50, 50)
    player2 = Player(200, 100, 50, 50)
    floor = [Block(i * block_size, screen_height - block_size, block_size)
             for i in range(-screen_width // block_size, (screen_width * 2) // block_size)]
    platforms = [
        Block(150, 450, block_size),
        Block(300, 300, block_size),
        Block(450, 150, block_size),
        Block(450, 470, block_size),
        Block(600, 300, block_size),
        Block(750, 450, block_size)
    ]

    objects = floor + platforms
    
    run = True
    while run:
        clock.tick(fps)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    player.jump()
                if event.key == pygame.K_w:
                    player2.jump()

        player.loop(fps)
        player2.loop(fps)
        handle_move(player, objects, pygame.K_LEFT, pygame.K_RIGHT)
        handle_move(player2, objects, pygame.K_a, pygame.K_d)
        draw(window, bg_pos, bg_image, player, floor)
        player2.draw(window)

        pygame.display.update()

    pygame.quit()
    quit()



if __name__ == "__main__":
    main(screen)
