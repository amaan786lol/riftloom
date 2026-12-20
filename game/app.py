"""Scene transitions and input. The match owns every gameplay transaction."""

from random import SystemRandom

import pygame as pg

from assets_gen.audio import Audio
from assets_gen.ink import INK
from assets_gen.terrain import BOARD_W, HEIGHT, WIDTH
from data.balance import TARGETS, TICK, TOWERS, roll_rules
from game.board import project, unproject
from game.effects import Effects
from game.hud import hud
from game.match import Match
from game.menus import menu, overlay
from game.renderer import Renderer
from game.widgets import Controls

BATTLE_SCREENS = ("play", "pause", "victory", "defeat")
SHORTCUTS = {
    pg.K_SPACE: "wave",
    pg.K_t: "target",
    pg.K_u: "upgrade",
    pg.K_s: "sell",
    pg.K_f: "speed",
    pg.K_p: "pause",
    pg.K_w: "weave",
}


class App:
    def __init__(self, seed_source=None):
        self.seed_source = seed_source or SystemRandom()
        self.audio = Audio()
        self.renderer = Renderer()
        self.running = True
        self.screen = "title"
        self.back_to = "title"
        self.land = 0
        self.seed = 0
        self.page = 0
        self.match = None
        self.time = 0.0
        self.battle_time = 0.0
        self.fade = 0.0
        self.curtain = pg.Surface((WIDTH, HEIGHT))
        self.curtain.fill(INK)
        self.mouse = (-1, -1)
        self.zones = []
        self.cancel()

    def sound_label(self):
        if not self.audio.sounds:
            return "No audio"
        return "Sound off" if self.audio.muted else "Sound on"

    def goto(self, screen):
        self.screen = screen
        self.zones = []
        self.fade = 0.16

    def cancel(self):
        self.selected = None
        self.building = None
        self.weaving = False

    def start(self, endless):
        self.match = Match(self.land, endless, self.seed)
        self.cancel()
        self.effects = Effects()
        self.speed = 1
        self.battle_time = 0.0
        self.accumulator = 0.0
        self.notice = ""
        self.notice_left = 0.0
        self.goto("play")

    def tell(self, value, error=False):
        self.notice = value
        self.notice_left = 1.55
        if error:
            self.audio.play("bad")

    def back(self):
        if self.screen == "play":
            if self.selected or self.building is not None or self.weaving:
                self.cancel()
            else:
                self.goto("pause")
        elif self.screen == "pause":
            self.goto("play")
        elif self.screen == "guide":
            self.goto(self.back_to)
        elif self.screen == "modes":
            self.goto("maps")
        elif self.screen != "title":
            self.goto("title")

    def menu_action(self, key):
        if key in ("play", "maps"):
            self.goto("maps")
        elif key == "back":
            self.back()
        elif key == "title":
            self.match = None
            self.cancel()
            self.goto("title")
        elif key == "guide":
            self.back_to = "pause" if self.screen == "play" else self.screen
            self.page = 0
            self.goto("guide")
        elif key in ("next", "prev"):
            self.page = (self.page + (1 if key == "next" else -1)) % 3
        elif key.startswith("land"):
            self.land = int(key[-1])
            self.seed = self.seed_source.randrange(10**9)
            self.goto("modes")
        elif key == "roll":
            rules = roll_rules(self.seed)
            while roll_rules(self.seed) == rules:
                self.seed = self.seed_source.randrange(10**9)
        elif key in ("standard", "endless"):
            self.start(key == "endless")
        elif key == "resume":
            self.goto("play")
        elif key == "restart":
            self.start(self.match.waves.endless)
        elif key == "mute":
            self.audio.toggle()
        elif key == "quit":
            self.running = False

    def play_action(self, key):
        m, t = self.match, self.selected
        if key.startswith("build"):
            kind = int(key[-1])
            self.cancel()
            self.building = kind
            if m.cash < TOWERS[kind].costs[0]:
                self.tell("Need more shards", True)
        elif key == "target" and t and t.kind != 5:
            t.priority = (t.priority + 1) % len(TARGETS)
        elif key == "wave":
            if not m.launch():
                self.tell("Finish the current deployment", True)
        elif key == "upgrade" and t:
            if m.upgrade(t):
                self.tell(t.spec.upgrades[t.tier - 1])
            else:
                self.tell(
                    "Weaving" if t.sleeping else "Max tier" if t.tier == 3 else "Need more shards", True
                )
        elif key == "sell" and t:
            if m.sell(t):
                self.tell(f"Sold for {t.refund} shards")
                self.cancel()
            else:
                self.tell("Weaving / tower locked", True)
        elif key == "weave":
            if self.weaving:
                self.weaving = False
            elif m.fighting and m.towers and not m.weave.recharge:
                self.building = None
                self.weaving = True
                self.notice_left = 0
            else:
                self.tell("Weave needs combat, a tower and charge", True)
        elif key == "speed":
            self.speed = {1: 2, 2: 3, 3: 1}[self.speed]
        elif key == "pause":
            self.goto("pause")
        else:
            self.menu_action(key)

    def act(self, key):
        self.audio.play("click")
        if self.screen == "play":
            self.play_action(key)
        else:
            self.menu_action(key)

    def board_click(self, point):
        m = self.match
        cell = unproject(point)
        t = m.towers.get(cell)
        # A tower head sits above its footprint. Allow a click on either.
        if not t and self.building is None and cell not in m.board.roads:
            below = m.towers.get((cell[0], cell[1] + 1))
            if below:
                x, y = project(below.cell)
                if abs(point[0] - x) <= 17 and y - 49 <= point[1] <= y:
                    t = below
        if self.weaving:
            if t:
                self.selected = t
                self.notice_left = 0
            elif self.selected and m.stitch(self.selected, cell):
                self.cancel()
                self.tell("Road woven / tower asleep for 8s")
            else:
                self.tell(
                    "Pick a road away from the gates" if self.selected else "Pick a tower first", True
                )
        elif self.building is not None:
            error = m.build_error(self.building, cell)
            if error:
                self.tell(error, True)
            else:
                self.selected = m.build(self.building, cell)
                self.building = None
                self.notice_left = 0
        else:
            self.selected = t
            if not t and cell in m.board.buildable:
                self.tell("Choose a tower with 1 - 6")

    def click(self, point, button=1):
        self.mouse = point
        if button == 3 and self.screen == "play":
            self.cancel()
            return
        if button != 1:
            return
        for key, rect in reversed(self.zones):
            if rect.collidepoint(point):
                self.act(key)
                return
        x, y = point
        if self.screen == "play" and 0 <= x < BOARD_W and 61 <= y < 587:
            self.board_click(point)

    def key(self, key):
        if key == pg.K_ESCAPE:
            self.back()
        elif key == pg.K_m:
            self.audio.toggle()
        elif key == pg.K_h and self.screen in ("title", "play", "pause", "guide"):
            self.act("back" if self.screen == "guide" else "guide")
        elif self.screen == "play":
            if pg.K_1 <= key <= pg.K_6:
                self.act("build" + str(key - pg.K_1))
            elif key in SHORTCUTS:
                self.act(SHORTCUTS[key])
        elif self.screen == "pause" and key in (pg.K_RETURN, pg.K_p, pg.K_SPACE):
            self.act("resume")
        elif self.screen == "title" and key == pg.K_RETURN:
            self.act("play")
        elif self.screen == "maps" and pg.K_1 <= key <= pg.K_3:
            self.act("land" + str(key - pg.K_1))
        elif self.screen == "modes" and key == pg.K_RETURN:
            self.act("standard")
        elif self.screen == "guide" and key in (pg.K_LEFT, pg.K_RIGHT):
            self.act("next" if key == pg.K_RIGHT else "prev")
        elif self.screen in ("victory", "defeat") and key == pg.K_RETURN:
            self.act("restart")

    def feedback(self):
        m = self.match
        for e in m.events:
            self.effects.accept(e)
            self.audio.play("shot" + str(e.value) if e.name == "shoot" else e.name)
            if e.name == "clear":
                self.tell(f"Wave clear  +{e.value} shards")
            elif e.name == "wave":
                self.tell(f"Wave {e.value} inbound")
            elif e.name == "regent":
                self.tell("The Regent approaches")
            elif e.name == "shield":
                self.tell("Regent shielded / Kites incoming")
            elif e.name == "leak":
                self.tell("Core hit  -" + str(e.value))
        m.events.clear()

    def update(self, dt):
        self.time += dt
        self.fade = max(0.0, self.fade - dt)
        if self.screen != "play":
            return
        self.notice_left = max(0.0, self.notice_left - dt)
        self.effects.update(dt)
        self.battle_time += dt
        rate = 0.25 if self.weaving else self.speed
        self.accumulator += dt * rate
        while self.accumulator >= TICK:
            self.match.step()
            self.accumulator -= TICK
        self.feedback()
        if not self.match.fighting:
            self.weaving = False
        if self.match.result:
            self.audio.play(self.match.result)
            self.goto(self.match.result)

    def draw(self, s):
        ui = Controls(s, self)
        if self.screen in BATTLE_SCREENS:
            s.fill(INK)
            self.renderer.draw(s, self)
            hud(ui)
            if self.screen != "play":
                ui.zones.clear()
                overlay(ui)
        else:
            menu(ui)
        self.zones = ui.zones
        if self.fade:
            self.curtain.set_alpha(round(155 * (self.fade / 0.16) ** 2))
            s.blit(self.curtain, (0, 0))
