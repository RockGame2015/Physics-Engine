import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Falling Ball – Physically Correct")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 22)

MAX_HEIGHT = 10.0        # meters (top of scale)
gravity = 9.81           # m/s^2

top_margin = 40
ground_y = HEIGHT - 50
usable_height = ground_y - top_margin

def meters_to_pixels(h):
    return ground_y - (h / MAX_HEIGHT) * usable_height

BALL_RADIUS_M = 0.15     # meters (realistic ball radius)
radius_px = int((BALL_RADIUS_M / MAX_HEIGHT) * usable_height)

x = WIDTH // 2 - 100

height_m = 5.0           # center of mass height
velocity = 0.0
time_elapsed = 0.0

input_text = "5.0"
simulation_running = False
start_height_m = height_m

drop_history = []        # (time, impact_velocity)

def reset_ball(h):
    global height_m, velocity, simulation_running, time_elapsed
    height_m = h
    velocity = 0.0
    time_elapsed = 0.0
    simulation_running = False

reset_ball(float(input_text))


running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if not simulation_running:
                if event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                elif event.unicode.isdigit() or event.unicode == ".":
                    input_text += event.unicode

            if event.key == pygame.K_RETURN and input_text:
                h = float(input_text)
                h = max(BALL_RADIUS_M, min(h, MAX_HEIGHT))
                start_height_m = h
                reset_ball(h)
                simulation_running = True

            if event.key == pygame.K_r and input_text:
                reset_ball(float(input_text))

    if simulation_running:
        time_elapsed += dt
        velocity -= gravity * dt
        height_m += velocity * dt

        if height_m <= BALL_RADIUS_M:
            height_m = BALL_RADIUS_M

            # store real impact data
            drop_history.append((time_elapsed, abs(velocity)))
            drop_history = drop_history[-5:]

            velocity = 0.0
            simulation_running = False

    screen.fill((30, 30, 30))

    
    pygame.draw.line(screen, (200, 200, 200), (0, ground_y), (WIDTH, ground_y), 2)

    # Height scale
    scale_x = 50
    pygame.draw.line(screen, (180, 180, 180), (scale_x, top_margin), (scale_x, ground_y), 2)

    for i in range(int(MAX_HEIGHT) + 1):
        y = meters_to_pixels(i)
        pygame.draw.line(screen, (180, 180, 180),
                         (scale_x - 5, y),
                         (scale_x + 5, y), 2)
        label = font.render(f"{i} m", True, (200, 200, 200))
        screen.blit(label, (5, y - 10))

    # Start marker (red)
    marker_y = meters_to_pixels(start_height_m)
    pygame.draw.circle(screen, (220, 60, 60),
                       (x, int(marker_y)), 5)

    # Ball (center of mass)
    ball_y = meters_to_pixels(height_m)
    pygame.draw.circle(screen, (100, 200, 255), (x, int(ball_y)), radius_px)

    screen.blit(font.render(f"Start height (m): {input_text}", True, (255, 255, 255)), (100, 10))
    screen.blit(font.render("ENTER = start | R = reset", True, (180, 180, 180)), (100, 30))

    panel_x = WIDTH - 280
    pygame.draw.rect(screen, (45, 45, 45), (panel_x, 0, 280, HEIGHT))

    screen.blit(font.render("Last 5 Drops", True, (255, 255, 255)), (panel_x + 20, 20))

    y_offset = 60
    for i, (t, v) in enumerate(drop_history):
        screen.blit(
            font.render(f"{i+1}. t = {t:.2f} s   v = {v:.2f} m/s", True, (200, 200, 200)),
            (panel_x + 20, y_offset)
        )
        y_offset += 25

    if drop_history:
        avg_t = sum(t for t, _ in drop_history) / len(drop_history)
        avg_v = sum(v for _, v in drop_history) / len(drop_history)

        pygame.draw.line(screen, (100, 100, 100),
                         (panel_x + 20, y_offset + 10),
                         (WIDTH - 20, y_offset + 10), 1)

        screen.blit(
            font.render(f"Average: t = {avg_t:.2f} s   v = {avg_v:.2f} m/s",
                        True, (255, 220, 180)),
            (panel_x + 20, y_offset + 25)
        )

    pygame.display.flip()

pygame.quit()
sys.exit()
