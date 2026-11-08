import pygame as pg

pg.init()

screen = pg.display.set_mode((1024, 768))
pg.display.set_caption("Riptide - Ocean Rescue")

clock = pg.time.Clock()
font = pg.font.Font(None, 72)
running = True

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    screen.fill("#081827")

    title = font.render("RIPTIDE", True, "#ffc76b")
    screen.blit(title, (90, 105))

    pg.display.flip()
    clock.tick(60)

pg.quit()