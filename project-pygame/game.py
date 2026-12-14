
from ursina import *
import random
import sys

app = Ursina()

window.title = "3D Car Racing Game"
window.borderless = False
window.exit_button.visible = False
window.fps_counter.enabled = True

# Game variables
score = 0
speed = 20
game_over = False
enemy_timer = 0

# Sky
Sky(color=color.rgb(120, 190, 255))

# Ground
ground = Entity(
    model='plane',
    scale=(200, 1, 200),
    position=(0, -0.6, 0),
    color=color.rgb(40, 130, 40)
)

# Road
road = Entity(
    model='cube',
    scale=(12, 0.2, 200),
    position=(0, -0.4, 0),
    color=color.dark_gray
)

# Road borders
for x in [-6.2, 6.2]:
    Entity(
        model='cube',
        scale=(0.3, 0.3, 200),
        position=(x, -0.25, 0),
        color=color.white
    )

# Road markings
lines = []

for z in range(-90, 100, 10):
    line = Entity(
        model='cube',
        scale=(0.15, 0.05, 4),
        position=(0, -0.28, z),
        color=color.yellow
    )
    lines.append(line)

# Car creation function
def create_car(car_color):
    car = Entity()

    # Main body
    Entity(
        parent=car,
        model='cube',
        scale=(1.5, 0.6, 3),
        position=(0, 0.65, 0),
        color=car_color
    )

    # Cabin
    Entity(
        parent=car,
        model='cube',
        scale=(1.1, 0.7, 1.4),
        position=(0, 1.25, -0.2),
        color=color.rgb(40, 70, 100)
    )

    # Wheels
    for x in [-0.85, 0.85]:
        for z in [-1, 1]:
            Entity(
                parent=car,
                model='cylinder',
                scale=(0.4, 0.25, 0.4),
                rotation=(0, 0, 90),
                position=(x, 0.35, z),
                color=color.black
            )

    # Headlights
    for x in [-0.5, 0.5]:
        Entity(
            parent=car,
            model='cube',
            scale=(0.3, 0.2, 0.1),
            position=(x, 0.7, 1.5),
            color=color.yellow
        )

    return car

# Player car
player = create_car(color.blue)
player.position = (0, 0, -10)

# Camera
camera.position = (0, 8, -22)
camera.rotation_x = 15
camera.fov = 90

# Enemy cars
enemies = []

def spawn_enemy():
    enemy = create_car(
        random.choice([
            color.red,
            color.orange,
            color.azure,
            color.pink
        ])
    )

    enemy.x = random.choice([-4, -2, 0, 2, 4])
    enemy.z = random.uniform(55, 80)
    enemy.speed_x = random.choice([-1, 1]) * random.uniform(0.5, 2)
    enemies.append(enemy)

# Trees
trees = []

def create_tree(x, z):
    tree = Entity(position=(x, 0, z))

    Entity(
        parent=tree,
        model='cylinder',
        scale=(0.5, 3, 0.5),
        position=(0, 1.5, 0),
        color=color.brown
    )

    Entity(
        parent=tree,
        model='sphere',
        scale=(2, 3, 2),
        position=(0, 3.5, 0),
        color=color.green
    )

    return tree

for z in range(-100, 120, 12):
    trees.append(create_tree(-10, z))
    trees.append(create_tree(10, z))

# UI
score_text = Text(
    text='Score: 0',
    position=(-0.85, 0.45),
    scale=2,
    color=color.white
)

game_text = Text(
    text='',
    origin=(0, 0),
    scale=3,
    color=color.red
)

restart_text = Text(
    text='',
    origin=(0, 0),
    y=-0.1,
    scale=1.5
)

# Restart function
def restart():
    global score, speed, game_over, enemy_timer

    score = 0
    speed = 20
    game_over = False
    enemy_timer = 0

    player.position = (0, 0, -10)
    player.rotation_y = 0

    for enemy in enemies:
        destroy(enemy)

    enemies.clear()

    game_text.text = ''
    restart_text.text = ''

    score_text.text = 'Score: 0'

# Keyboard controls
def input(key):
    if key == 'escape':
        application.quit()

    if key == 'r' and game_over:
        restart()

# Main update function
def update():
    global score, speed, game_over, enemy_timer

    if game_over:
        return

    dt = time.dt

    # Player movement
    move = 6 * dt

    if held_keys['left arrow'] or held_keys['a']:
        player.x -= move

    if held_keys['right arrow'] or held_keys['d']:
        player.x += move

    if held_keys['up arrow'] or held_keys['w']:
        player.z += move

    if held_keys['down arrow'] or held_keys['s']:
        player.z -= move

    # Road boundaries
    player.x = max(-4.8, min(4.8, player.x))
    player.z = max(-18, min(5, player.z))

    # Camera follows player
    camera.x = lerp(camera.x, player.x, 4 * dt)
    camera.z = player.z - 12
    camera.y = 8
    camera.rotation_x = 15

    # Move road markings
    for line in lines:
        line.z -= speed * dt

        if line.z < -25:
            line.z += 200

    # Move trees
    for tree in trees:
        tree.z -= speed * dt

        if tree.z < -30:
            tree.z += 220

    # Spawn enemy cars
    enemy_timer += dt

    if enemy_timer > 1.5:
        spawn_enemy()
        enemy_timer = 0

    # Move enemy cars
    for enemy in enemies[:]:

        enemy.z -= speed * dt
        enemy.x += enemy.speed_x * dt

        if enemy.x > 5 or enemy.x < -5:
            enemy.speed_x *= -1

        # Collision detection
        if distance(
            player.position,
            enemy.position
        ) < 2.2:
            game_over = True

            game_text.text = 'GAME OVER'
            restart_text.text = 'Press R to Restart'

        # Remove passed enemies
        if enemy.z < -30:
            enemies.remove(enemy)
            destroy(enemy)

            score += 1
            score_text.text = f'Score: {score}'

    # Increase difficulty
    speed = 20 + score * 0.5

# Start game
app.run()
