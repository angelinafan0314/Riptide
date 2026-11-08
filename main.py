import pygame as pg

pg.init()

screen = pg.display.set_mode((1024, 768))
pg.display.set_caption("Riptide - Ocean Rescue")

clock = pg.time.Clock()
font = pg.font.Font(None, 72)
running = True

GRID_SIZE = 12
CELL_SIZE = 46 #Square's Width and Height in Pixels

#Grid's Top-Left Position in the Window
GRID_X = 54
GRID_Y = 145

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    screen.fill("#081827")

    title = font.render("RIPTIDE", True, "#ffc76b")
    screen.blit(title, (90, 105))

    #Ocean Grid
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            #Set this Square's Position and Size.
            rect = pg.Rect( GRID_X + col * CELL_SIZE,
                            GRID_Y + row * CELL_SIZE,
                            CELL_SIZE,
                            CELL_SIZE
            )

            #Two Ocean Colors
            #Dark Blue; Lighter Dark Blue
            color = "#0d3a59" if (row + col) % 2 else "#103f60"

            #Ocean Square
            pg.draw.rect(screen, color, rect)

            #1-pixel Border
            #Black
            pg.draw.rect(screen, "#050f18", rect, 1)

    pg.display.flip()
    clock.tick(60)

pg.quit()