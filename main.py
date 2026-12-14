import pygame as pg

import random
import math
from pathlib import Path
from backend import Engine

def load_icons(path, icon_size):

    sheet = pg.image.load(str(path)).convert_alpha()
    tile_width = sheet.get_width() // 2
    tile_height = sheet.get_height() // 2
    icons = []

    for index in range(4):
        row, col = divmod(index, 2)

        tile = sheet.subsurface((
            col * tile_width,
            row * tile_height,
            tile_width,
            tile_height
        ))

        artwork = tile.subsurface(tile.get_bounding_rect())

        scale = icon_size / max(artwork.get_size())
        dimensions = (
            max(1, round(artwork.get_width() * scale)),
            max(1, round(artwork.get_height() * scale))
        )

        icons.append(pg.transform.scale(artwork, dimensions))

    return icons

#Show lost Icons on Edge
def lost_icon_layout(square, count, direction, label_rects):

    size = 16 if count <= 4 else 12
    pitch = size + 2

    if count == 1:
        offsets = [(0, 0)]

    elif count == 2:
        offsets = [(-0.5, 0), (0.5, 0)]

    elif count == 3:
        if direction == 0:
            #Top Edge
            offsets = [(0, 0), (-0.5, 1), (0.5, 1)]
        elif direction == 2:
            #Bottom Edge
            offsets = [(-0.5, 0), (0.5, 0), (0, -1)]
        elif direction == 3:
            #Left Edge
            offsets = [(-0.5, 0), (0.5, 0), (0, 1)]
        else:
            #Right Edge
            offsets = [(-0.5, 0), (0.5, 0), (0.5, -1)]

    elif count == 4:
        offsets = [(-0.5, 0), (0.5, 0), (-0.5, 1), (0.5, 1)]

    elif count == 5:
        offsets = [(-1, 0), (1, 0), (-1, 2), (1, 2), (0, 1)]

    else:
        offsets = []
        for index in range(count):
            row, col = divmod(index, 3)
            row_count = min(3, count - row * 3)
            offsets.append((col - (row_count - 1) / 2, row))

    positions = []

    for along, inward in offsets:
        if direction == 0:
            center = (
                        square.centerx + along * pitch,
                        square.top + inward * pitch
            )
        elif direction == 2:
            center = (
                        square.centerx + along * pitch,
                        square.bottom - inward * pitch
            )
        elif direction == 3:
            center = (
                        square.left + inward * pitch,
                        square.centery + along * pitch
            )
        else:
            center = (
                        square.right - inward * pitch,
                        square.centery + along * pitch
            )

        icon_rect = pg.Rect(0, 0, size, size)
        icon_rect.center = (round(center[0]), round(center[1]))

        #Shift Icon if Overlap with Label
        for label in label_rects:
            if icon_rect.colliderect(label.inflate(2, 2)):
                icon_rect.top = label.bottom + 2

        positions.append(icon_rect)

    return size, positions

#Start Round
def start_round():
    new_engine = Engine()
    new_current = new_engine.get_current()
    
    #Get Crash Position
    crash_row = new_engine.get_crash_row()
    crash_col = new_engine.get_crash_col()

    #Get Plane Icon & Random Angle
    new_plane = random.choice(plane_icons)
    new_plane = pg.transform.rotate(new_plane, random.randrange(360))

    crash_center = (
                    GRID_X + crash_col * CELL_SIZE + CELL_SIZE // 2,
                    GRID_Y + crash_row * CELL_SIZE + CELL_SIZE // 2
    )
    new_plane_rect = new_plane.get_rect(center=crash_center)

    #Check Plane Inside the Grid
    while new_plane_rect.left < ocean_area.left:
        new_plane_rect.x += CELL_SIZE
    while new_plane_rect.right > ocean_area.right:
        new_plane_rect.x -= CELL_SIZE
    while new_plane_rect.top < ocean_area.top:
        new_plane_rect.y += CELL_SIZE
    while new_plane_rect.bottom > ocean_area.bottom:
        new_plane_rect.y -= CELL_SIZE

    #Wave
    new_waves = []
    for wave_row in range(wave_rows):
        for wave_col in range(wave_columns):
            new_waves.append({
                "x": (wave_col + random.uniform(0.2, 0.8)) * zone_width,
                "y": (wave_row + random.uniform(0.2, 0.8)) * zone_height,
                "length": random.randint(32, 55),
                "alpha": random.randint(130, 180),
                "amplitude": random.uniform(2.5, 3.5),
                "frequency": random.choice([1.5, 2.0]),
                "phase": random.uniform(0, math.pi * 2),
                "width": random.choice([1, 2])
            })

    return new_engine, new_current, new_plane, new_plane_rect, new_waves

#Instructions Screen
def instructions():
    panel = pg.Rect(80, 100, 864, 570)
    pg.draw.rect(screen, "#102b40", panel, border_radius=12)

pg.init()

screen = pg.display.set_mode((1024, 768))
pg.display.set_caption("Riptide - Ocean Rescue")

pg.key.stop_text_input()

clock = pg.time.Clock()
font = pg.font.Font(None, 72)
status_font = pg.font.Font(None, 30) #Survivor Status
grid_font = pg.font.Font(None, 22) #Grid Labels
star_font = pg.font.SysFont("Segoe UI Symbol", 42)
running = True

GRID_SIZE = 12
CELL_SIZE = 36 #Square's Width and Height in Pixels

#Grid's Top-Left Position in the Window
GRID_X = 95
GRID_Y = 215

#Load Assets
asset_dir = Path(__file__).resolve().parent / "assets"

survivor = pg.image.load(str(asset_dir / "Survivors.png")).convert_alpha() #Survivors icon
plane_icons = load_icons(asset_dir / "Plane_L.png", CELL_SIZE * 2 - 8) #Plane icon
lost_icons = load_icons(asset_dir / "Lost.png", 32) #Lost icon

#Center Survivor Icons
survivor_icons = {size: [] for size in (10, 16, 32)}
for survivor_id in range(8):
    row, col = divmod(survivor_id, 3)
    tile = survivor.subsurface((col * 32, row * 32, 32, 32))
    artwork = tile.subsurface(tile.get_bounding_rect())
    width, height = artwork.get_size()

    for size, icons in survivor_icons.items():
        scale = size / max(width, height)
        dimensions = (round(width * scale), round(height * scale))
        icons.append(pg.transform.scale(artwork, dimensions))

#Start Page
start_background = pg.image.load(
    str(asset_dir / "Start_pg.jpg")
).convert()

start_background = pg.transform.smoothscale(
    start_background, screen.get_size()
)

#Home Page
home_image = pg.image.load(
    str(asset_dir / "Home_pg.jpg")
).convert_alpha()

white_pixels = pg.mask.from_threshold(
    home_image,
    (255, 255, 255, 255),
    (30, 30, 30, 255)
)
outer_background = white_pixels.connected_component((0, 0))

outer_background.to_surface(
    surface=home_image,
    setcolor=(0, 0, 0, 0),
    unsetcolor=None
)

home_artwork = home_image.subsurface(
    pg.Rect(300, 70, 880, 570)
)

home_background = pg.transform.smoothscale(
    home_artwork, screen.get_size()
)

#Current Direction
current_direction = ["Up", "Right", "Down", "Left"]
direction_vectors = [(0, -1), (1, 0), (0, 1), (-1, 0)]

GRID_W = GRID_SIZE * CELL_SIZE
GRID_H = GRID_SIZE * CELL_SIZE
ocean_area = pg.Rect(GRID_X, GRID_Y, GRID_W, GRID_H)
wave_surface = pg.Surface((GRID_W, GRID_H), pg.SRCALPHA)

WAVE_SPEED = 36.0 #Pixels/Second
wave_columns = 4
wave_rows = 5
zone_width = GRID_W / wave_columns
zone_height = GRID_H / wave_rows

#First Round
engine, current, plane_icon, plane_rect, waves = start_round()
lost_square_icons = {}

#Pause 
paused = False

#Start Page
page = 'start' 

#Start Button
start_button = pg.Rect(
    round(screen.get_width() * 0.397),
    round(screen.get_height() * 0.684),
    round(screen.get_width() * 0.167),
    round(screen.get_height() * 0.065)
)

while running:

    milliseconds = clock.tick(60)

    #True: All Rescued or Lost
    if page == 'game' and not engine.IsGameOver() and not paused:
        engine.time_update(milliseconds)

    game_over = engine.IsGameOver()

    for event in pg.event.get():
        
        if event.type == pg.QUIT:
            running = False
            continue
        
        if page == 'start':
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if start_button.collidepoint(event.pos):
                    page = "game"
            continue
        
        #Press Ctrl + R to Restart
        if event.type == pg.KEYDOWN and event.key == pg.K_r:
            new_round = start_round()

            engine.close()
            engine, current, plane_icon, plane_rect, waves = new_round

            lost_square_icons.clear()
            game_over = False
            paused = False

        #Press Space to Pause
        if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
            if not game_over:
                paused = not paused

        #Get Clicked Square
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1 and not game_over and not paused:
            mouse_x, mouse_y = event.pos
            clicked_col = (mouse_x - GRID_X) // CELL_SIZE
            clicked_row = (mouse_y - GRID_Y) // CELL_SIZE

            #Check Inside the Grid
            if 0 <= clicked_row < GRID_SIZE and 0 <= clicked_col < GRID_SIZE:
                engine.IsReadytoSearch(clicked_row, clicked_col)

    #Draw Background
    if page == "start":
        screen.blit(start_background, (0, 0))
        pg.display.flip()
        continue
    screen.fill("#081827")
    screen.blit(home_background, (0, 0))

    lost_drawings = []
    rescued_drawings = []

    label_rects = []

    plane_overlaps_rescue = False

    #Grid Labels
    for index in range(GRID_SIZE):

        #Column
        column_label = grid_font.render(chr(ord("A") + index), True, "#e9f2f5")

        column_position = column_label.get_rect(
            center=(
                    GRID_X + index * CELL_SIZE + CELL_SIZE // 2,
                    GRID_Y - 14
            )
        )
        screen.blit(column_label, column_position)

        label_rects.append(column_position) 

        #Row
        row_label = grid_font.render(str(index + 1), True, "#e9f2f5")

        row_position = row_label.get_rect(
                                            center=(
                                                    GRID_X - 20,
                                                    GRID_Y + index * CELL_SIZE + CELL_SIZE // 2
                                            )
        )       

        screen.blit(row_label, row_position)
        label_rects.append(row_position)

    #Ocean Grid
    for row in range(GRID_SIZE):

        for col in range(GRID_SIZE):
            #Set Square's Position and Size.
            rect = pg.Rect( GRID_X + col * CELL_SIZE,
                            GRID_Y + row * CELL_SIZE,
                            CELL_SIZE,
                            CELL_SIZE
            )

            #Ocean Colors
            #Dark Blue; Lighter Dark Blue
            color = "#0d3a59" if (row + col) % 2 else "#103f60"

            state = engine.square_color(row, col)

            #Clicked Color
            #Gray
            if state == 1:
                color = "#83929d"

            #Ocean Square
            pg.draw.rect(screen, color, rect)

            #1-pixel Border
            #Black
            pg.draw.rect(screen, "#050f18", rect, 1)

            #Plane Icon
            if state == 2 and rect.colliderect(plane_rect):
                plane_overlaps_rescue = True

            #Survivor Icons
            if state == 2:
                rescued_ids = engine.rescued_survivor_ids(row, col)
                count = len(rescued_ids)

                #In 1 Square
                if count == 1: 
                    columns, size = 1, 32
                elif count <= 4:
                    columns, size = 2, 16
                else:
                    columns, size = 3, 10

                pitch = size + 1
                rows = (count + columns - 1) // columns

                for index, survivor_id in enumerate(rescued_ids):
                    icon_row, icon_col = divmod(index, columns)
                    row_count = min(columns, count - icon_row * columns)
                    center = (
                              rect.centerx + icon_col * pitch - (row_count - 1) * pitch // 2,
                              rect.centery + icon_row * pitch - (rows - 1) * pitch // 2,
                    )
                    icon = survivor_icons[size][survivor_id]

                    rescued_drawings.append((icon, icon.get_rect(center=center)))

            #Show Lost Survivors
            exit_directions = []
            if row == 0:
                exit_directions.append(0)

            if col == GRID_SIZE - 1:
                exit_directions.append(1)

            if row == GRID_SIZE - 1:
                exit_directions.append(2)

            if col == 0:
                exit_directions.append(3)

            for direction in exit_directions:

                lost_here = engine.get_lost_direction(row, col, direction)

                if lost_here <= 0:
                    continue

                square = (row, col, direction)

                if square not in lost_square_icons:
                    lost_square_icons[square] = []

                while len(lost_square_icons[square]) < lost_here:
                    lost_square_icons[square].append(
                        random.choice(lost_icons)
                    )

                size, positions = lost_icon_layout(
                    rect, lost_here, direction, label_rects
                )

                for icon, position in zip(
                    lost_square_icons[square], positions
                ):
                    scale = size / max(icon.get_size())
                    dimensions = (
                                    max(1, round(icon.get_width() * scale)),
                                    max(1, round(icon.get_height() * scale))
                    )
                    display_icon = pg.transform.scale(icon, dimensions)

                    lost_drawings.append((display_icon, position.topleft))

    #Wave Movement
    wave_dx, wave_dy = direction_vectors[current]
    wave_px, wave_py = -wave_dy, wave_dx
    wave_seconds = milliseconds / 1000.0

    if game_over or paused:
        wave_seconds = 0

    wave_surface.fill((0, 0, 0, 0))

    for wave in waves:
        wave["x"] += wave_dx * WAVE_SPEED * wave_seconds
        wave["y"] += wave_dy * WAVE_SPEED * wave_seconds

        margin = wave["length"]
        wave["x"] = (
            (wave["x"] + margin) % (GRID_W + 2 * margin)
            - margin
        )
        wave["y"] = (
            (wave["y"] + margin) % (GRID_H + 2 * margin)
            - margin
        )

        points = []
        steps = 10

        for point_index in range(steps + 1):
            fraction = point_index / steps
            along = (fraction - 0.5) * wave["length"]

            curve = math.sin(
                fraction * math.pi * 2 * wave["frequency"]
                + wave["phase"]
            ) * wave["amplitude"]

            point_x = (
                wave["x"] + wave_px * along + wave_dx * curve
            )
            point_y = (
                wave["y"] + wave_py * along + wave_dy * curve
            )
            points.append((point_x, point_y))

        pg.draw.lines(
            wave_surface,
            (255, 255, 255, wave["alpha"]),
            False,
            points,
            wave["width"]
        )

    screen.blit(wave_surface, (GRID_X, GRID_Y))

    plane_icon.set_alpha(180 if plane_overlaps_rescue else 255)
    screen.blit(plane_icon, plane_rect)

    for icon, position in lost_drawings:
        screen.blit(icon, position)

    for icon, position in rescued_drawings:
        screen.blit(icon, position)

    drifting = engine.count(0)
    rescued = engine.count(1)
    lost = engine.count(2)

    #Survivor counts
    counts = [
        f"Drifting: {drifting}",
        f"Rescued: {rescued}",
        f"Lost: {lost}"
    ]


    #Progress bar
    for index in range(8):
        #Rescued survivors - left
        if index < rescued:
            segment_color = "#42d6a4"

        #Lost survivors - right
        elif index >= 8 - lost:
            segment_color = "#f16c75"

        #Drifting survivors - middle
        else:
            segment_color = "#657888"

        segment = pg.Rect(650 + index * 38, 380, 33, 24)
        pg.draw.rect(screen, segment_color, segment)

    #Current Direction
    current_text = f"Current: {current_direction[current]}"
    current_label = status_font.render(current_text, True, "#102b40")
    screen.blit(current_label, (650, 320))

    for index, text in enumerate(counts):
        label = status_font.render(text, True, "#102b40")
        screen.blit(label, (650, 180 + index * 40))

    if game_over:
        stars = engine.get_stars()

        stars = engine.get_stars()

        # Fill earned stars and outline the remaining stars.
        result_text = "★" * stars + "☆" * (3 - stars)

        result_label = star_font.render(
            result_text, True, "#ffc76b"
        )
        screen.blit(result_label, (650, 440))

    if paused and not game_over:
        pause_label = status_font.render(
            "Paused - Space to resume", True, "#ffc76b"
        )
        screen.blit(pause_label, (650, 480))

    pg.display.flip()

engine.close()

pg.quit()