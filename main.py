import pygame, sys, random

pygame.init()

W, H = 400, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
font = pygame.font.SysFont("couriernew", 42, bold=True)
font_sm = pygame.font.SysFont("couriernew", 22)

GRAVITY = 0.4
JUMP = -8
PIPE_W = 55
GAP = 160
PIPE_SPEED = 2.5
FPS = 60

def init():
    return {
        "y": H // 2, "vy": 0,
        "pipes": [], "score": 0,
        "frame": 0, "state": "wait"
    }

def jump(g):
    if g["state"] in ("wait", "play"):
        g["vy"] = JUMP
        g["state"] = "play"
    elif g["state"] == "dead":
        score = g["score"]
        g.update(init())
        return score
    return None

def spawn_pipe(g):
    top = random.randint(80, H - GAP - 80)
    g["pipes"].append({"x": W, "top": top, "scored": False})

def draw_bird(y, vy):
    angle = max(-30, min(70, vy * 3))
    surf = pygame.Surface((34, 26), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (255, 215, 0), (0, 0, 34, 26))
    pygame.draw.ellipse(surf, (255, 165, 0), (2, 14, 20, 12))
    pygame.draw.circle(surf, (255, 255, 255), (22, 8), 7)
    pygame.draw.circle(surf, (30, 30, 30), (24, 8), 4)
    pygame.draw.circle(surf, (255, 255, 255), (25, 7), 2)
    pygame.draw.polygon(surf, (255, 107, 53), [(28, 9), (34, 12), (28, 15)])
    rotated = pygame.transform.rotate(surf, -angle)
    rect = rotated.get_rect(center=(80, int(y)))
    screen.blit(rotated, rect)

def draw_pipe(pipe):
    color1 = (46, 204, 113)
    color2 = (39, 174, 96)
    top = pipe["top"]
    btm = top + GAP
    x = int(pipe["x"])
    pygame.draw.rect(screen, color1, (x, 0, PIPE_W, top))
    pygame.draw.rect(screen, color2, (x - 5, top - 24, PIPE_W + 10, 24))
    pygame.draw.rect(screen, color1, (x, btm, PIPE_W, H - btm))
    pygame.draw.rect(screen, color2, (x - 5, btm, PIPE_W + 10, 24))

def draw_bg(frame):
    screen.fill((26, 26, 46))
    for i in range(40):
        sx = int((i * 97 + frame * 0.1) % W)
        sy = int((i * 57) % (H * 0.7))
        r = 2 if i % 3 == 0 else 1
        pygame.draw.circle(screen, (200, 200, 200), (sx, sy), r)
    pygame.draw.rect(screen, (139, 105, 20), (0, H - 40, W, 40))
    pygame.draw.rect(screen, (90, 138, 0), (0, H - 40, W, 10))

def collides(pipe, y):
    bx, by, bw, bh = 80 - 13, y - 9, 26, 18
    in_x = bx + bw > pipe["x"] and bx < pipe["x"] + PIPE_W
    in_top = by < pipe["top"]
    in_bot = by + bh > pipe["top"] + GAP
    return in_x and (in_top or in_bot)

def draw_overlay(g, best):
    if g["state"] == "wait":
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, 100))
        screen.blit(s, (0, 0))
        t = font.render("FLAPPY BIRD", True, (255, 215, 0))
        screen.blit(t, t.get_rect(center=(W//2, H//2 - 60)))
        t2 = font_sm.render("Нажми ПРОБЕЛ или клик", True, (255, 255, 255))
        screen.blit(t2, t2.get_rect(center=(W//2, H//2)))

    elif g["state"] == "dead":
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, 130))
        screen.blit(s, (0, 0))
        t = font.render("GAME OVER", True, (233, 69, 96))
        screen.blit(t, t.get_rect(center=(W//2, H//2 - 80)))
        t2 = font.render(f"Счёт: {g['score']}", True, (255, 255, 255))
        screen.blit(t2, t2.get_rect(center=(W//2, H//2 - 20)))
        t3 = font_sm.render(f"Рекорд: {best}", True, (255, 215, 0))
        screen.blit(t3, t3.get_rect(center=(W//2, H//2 + 25)))
        t4 = font_sm.render("Нажми ПРОБЕЛ для рестарта", True, (180, 180, 180))
        screen.blit(t4, t4.get_rect(center=(W//2, H//2 + 65)))

    elif g["state"] == "play":
        sc = font.render(str(g["score"]), True, (255, 255, 255))
        screen.blit(sc, sc.get_rect(center=(W//2, 60)))

g = init()
best = 0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            if event.type == pygame.KEYDOWN and event.key != pygame.K_SPACE:
                continue
            prev = jump(g)
            if prev is not None and prev > best:
                best = prev

    if g["state"] == "play":
        g["vy"] += GRAVITY
        g["y"] += g["vy"]
        g["frame"] += 1

        if g["frame"] % 85 == 0:
            spawn_pipe(g)

        for p in g["pipes"]:
            p["x"] -= PIPE_SPEED
            if not p["scored"] and p["x"] + PIPE_W < 80:
                p["scored"] = True
                g["score"] += 1
            if collides(p, g["y"]):
                if g["score"] > best:
                    best = g["score"]
                g["state"] = "dead"

        g["pipes"] = [p for p in g["pipes"] if p["x"] + PIPE_W > 0]

        if g["y"] > H - 40 or g["y"] < 0:
            if g["score"] > best:
                best = g["score"]
            g["state"] = "dead"

    draw_bg(g["frame"])
    for p in g["pipes"]:
        draw_pipe(p)
    draw_bird(g["y"], g["vy"])
    draw_overlay(g, best)

    pygame.display.flip()
    clock.tick(FPS)