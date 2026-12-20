"""Riftloom entry point. Importing this module never initializes a window."""

import argparse
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame as pg

from assets_gen.terrain import HEIGHT, WIDTH
from game.app import App
from game.window import handle, logical, present, viewport


def run():
    window = pg.display.get_surface()
    canvas = pg.Surface((WIDTH, HEIGHT))
    app = App()
    clock = pg.time.Clock()
    app.draw(canvas)
    while app.running:
        dt = min(0.10, clock.tick(60) / 1000.0)
        for event in pg.event.get():
            handle(app, event, viewport(window.get_size()))
        if not app.running:
            break
        rect = viewport(window.get_size())
        app.mouse = logical(pg.mouse.get_pos(), rect)
        app.update(dt)
        app.draw(canvas)
        present(window, canvas, rect)


def main():
    parser = argparse.ArgumentParser(description="Riftloom / sky island tower defense")
    parser.add_argument("--smoke-test", action="store_true", help="run deterministic headless checks")
    args = parser.parse_args()
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pg.display.init()
    try:
        pg.display.set_caption("Riftloom  /  Tower Defense")
        pg.display.set_mode((WIDTH, HEIGHT), pg.RESIZABLE)
        if args.smoke_test:
            from game.smoke import verify

            verify()
        else:
            run()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
