import pygame as pg

import random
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

pg.init()

screen = pg.display.set_mode((1024, 768))
pg.display.set_caption("Riptide - Ocean Rescue")

clock = pg.time.Clock()
font = pg.font.Font(None, 72)
status_font = pg.font.Font(None, 30) #Survivor Status
grid_font = pg.font.Font(None, 22) #Grid Labels
running = True

GRID_SIZE = 12
CELL_SIZE = 46 #Square's Width and Height in Pixels

#Grid's Top-Left Position in the Window
GRID_X = 54
GRID_Y = 145

#Load Assets
asset_dir = Path(__file__).resolve().parent / "assets"

survivor = pg.image.load(str(asset_dir / "Survivors.png")).convert_alpha() #Survivors icon
plane_icons = load_icons(asset_dir / "Plane_L.png", CELL_SIZE * 2 - 8) #Plane icon
lost_icons = load_icons(asset_dir / "Lost.png", 32) #Lost icon

#Center Survivor Icons
survivor_icons = {size: [] for size in (14, 20, 36)}
for survivor_id in range(8):
    row, col = divmod(survivor_id, 3)
    tile = survivor.subsurface((col * 32, row * 32, 32, 32))
    artwork = tile.subsurface(tile.get_bounding_rect())
    width, height = artwork.get_size()

    for size, icons in survivor_icons.items():
        scale = size / max(width, height)
        dimensions = (round(width * scale), round(height * scale))
        icons.append(pg.transform.scale(artwork, dimensions))

engine = Engine()

current = engine.get_current()
current_names = ["Up", "Right", "Down", "Left"]

#Get Crash Position
crash_row = engine.get_crash_row()
crash_col = engine.get_crash_col()

#Get Plane Icon
plane_icon = random.choice(plane_icons)

#Get Random Angle
plane_icon = pg.transform.rotate(plane_icon, random.randrange(360))

crash_center = (
                GRID_X + crash_col * CELL_SIZE + CELL_SIZE // 2,
                GRID_Y + crash_row * CELL_SIZE + CELL_SIZE // 2
)
plane_rect = plane_icon.get_rect(center=crash_center)

#Check Plane Inside the Grid
ocean_area = pg.Rect(
    GRID_X, GRID_Y,
    GRID_SIZE * CELL_SIZE,
    GRID_SIZE * CELL_SIZE
)

#Move Plane Inward
while plane_rect.left < ocean_area.left:
    plane_rect.x += CELL_SIZE

while plane_rect.right > ocean_area.right:
    plane_rect.x -= CELL_SIZE

while plane_rect.top < ocean_area.top:
    plane_rect.y += CELL_SIZE

while plane_rect.bottom > ocean_area.bottom:
    plane_rect.y -= CELL_SIZE

lost_square_icons = {}

while running:

    milliseconds = clock.tick(60)
    engine.time_update(milliseconds)

    for event in pg.event.get():
        
        if event.type == pg.QUIT:
            running = False

        #Get Clicked Square
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            clicked_col = (mouse_x - GRID_X) // CELL_SIZE
            clicked_row = (mouse_y - GRID_Y) // CELL_SIZE

            #Check Inside the Grid
            if 0 <= clicked_row < GRID_SIZE and 0 <= clicked_col < GRID_SIZE:
                engine.IsReadytoSearch(clicked_row, clicked_col)

    screen.fill("#081827")
    lost_drawings = []

    title = font.render("RIPTIDE", True, "#ffc76b")
    screen.blit(title, (90, 45))

    #Grid Labels
    for index in range(GRID_SIZE):

        #Column
        column_label = grid_font.render(
            chr(ord("A") + index), True, "#e9f2f5"
        )
        column_position = column_label.get_rect(
            center=(
                GRID_X + index * CELL_SIZE + CELL_SIZE // 2,
                GRID_Y - 14
            )
        )
        screen.blit(column_label, column_position)

        #Row
        row_label = grid_font.render(
            str(index + 1), True, "#e9f2f5"
        )
        row_position = row_label.get_rect(
            center=(
                GRID_X - 20,
                GRID_Y + index * CELL_SIZE + CELL_SIZE // 2
            )
        )
        screen.blit(row_label, row_position)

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
            if state == 1 or state == 2:
                color = "#83929d"

            #Ocean Square
            pg.draw.rect(screen, color, rect)

            #1-pixel Border
            #Black
            pg.draw.rect(screen, "#050f18", rect, 1)

            #Plane Icon
            plane_part = rect.clip(plane_rect)

            if plane_part.width > 0 and plane_part.height > 0:
                source_area = pg.Rect(
                                        plane_part.x - plane_rect.x,
                                        plane_part.y - plane_rect.y,
                                        plane_part.width,
                                        plane_part.height
                )

                screen.blit(plane_icon, plane_part.topleft, source_area)

            #Survivor Icons
            if state == 2:
                rescued_ids = engine.rescued_survivor_ids(row, col)
                count = len(rescued_ids)

                #In 1 Square
                if count == 1: 
                    columns, size = 1, 36
                elif count <= 4:
                    columns, size = 2, 20
                else:
                    columns, size = 3, 14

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
                    screen.blit(icon, icon.get_rect(center=center))
            
            #Show Lost Survivors
            lost_here = engine.get_lost_survivors(row, col)

            if lost_here > 0:
                square = (row, col)

                if square not in lost_square_icons:
                    lost_square_icons[square] = []

                while len(lost_square_icons[square]) < lost_here:
                    lost_square_icons[square].append(random.choice(lost_icons))

                #In 1 Square
                if lost_here == 1:
                    columns, size = 1, 32
                elif lost_here <= 4:
                    columns, size = 2, 26
                else:
                    columns, size = 3, 20

                for index, icon in enumerate(lost_square_icons[square]):

                    scale = size / max(icon.get_size())
                    dimensions = (
                        max(1, round(icon.get_width() * scale)),
                        max(1, round(icon.get_height() * scale))
                    )
                    display_icon = pg.transform.scale(icon, dimensions)

                    icon_row, icon_col = divmod(index, columns)
                    icon_x = rect.x + 3 + icon_col * (size + 1)
                    icon_y = rect.y + 3 + icon_row * (size + 1)

                    if lost_here == 3 and index == 2:
                        icon_x = rect.x + 3 + (size + 1) // 2

                    position = (icon_x, icon_y)
                    lost_drawings.append((display_icon, position))

    for icon, position in lost_drawings:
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
    current_text = f"Current: {current_names[current]}"
    current_label = status_font.render(current_text, True, "#ffc76b")
    screen.blit(current_label, (650, 320))

    for index, text in enumerate(counts):
        label = status_font.render(text, True, "#e9f2f5")
        screen.blit(label, (650, 180 + index * 40))

    pg.display.flip()

engine.close()

pg.quit()