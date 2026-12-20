"""One letterboxed viewport for display, event coordinates and hover tracking."""

import pygame as pg

from assets_gen.terrain import HEIGHT, WIDTH


def viewport(size):
    w, h = size
    scale = min(w / WIDTH, h / HEIGHT)
    rect = pg.Rect(0, 0, max(1, round(WIDTH * scale)), max(1, round(HEIGHT * scale)))
    rect.center = (w // 2, h // 2)
    return rect


def logical(point, rect):
    if not rect.collidepoint(point):
        return (-1, -1)
    return ((point[0] - rect.x) * WIDTH // rect.w, (point[1] - rect.y) * HEIGHT // rect.h)


def handle(app, event, rect):
    if event.type == pg.QUIT:
        app.running = False
    elif event.type == pg.MOUSEMOTION:
        app.mouse = logical(event.pos, rect)
    elif event.type == pg.MOUSEBUTTONDOWN:
        app.click(logical(event.pos, rect), event.button)
    elif event.type == pg.KEYDOWN and not getattr(event, "repeat", False):
        app.key(event.key)
    elif event.type == pg.WINDOWFOCUSLOST and app.screen == "play":
        app.goto("pause")


def present(window, canvas, rect):
    if rect.size == (WIDTH, HEIGHT):
        scaled = canvas
    else:
        scaled = pg.transform.scale(canvas, rect.size)
    window.fill("#080f1e")
    window.blit(scaled, rect)
    pg.display.flip()
