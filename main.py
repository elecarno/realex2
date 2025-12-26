import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 800, 800
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("realex2")

COL_GRAY =  (25, 25, 25)
COL_LIGHT_GRAY = (100, 100, 100)
COL_WHITE = (220, 220, 220)
COL_RED =   (200, 0, 0)
COL_GREEN = (0, 200, 0)
COL_BLUE =  (0, 0, 200)
COL_YELLOW = (200, 200, 0)

FONT = pygame.font.SysFont("couriernew", 16)

def draw_gradient_line(win, start_colour, end_colour, start_pos, end_pos, width):
    def interpolate_colour(start_colour, end_colour, factor):
        return (
            start_colour[0] + (end_colour[0] - start_colour[0]) * factor,
            start_colour[1] + (end_colour[1] - start_colour[1]) * factor,
            start_colour[2] + (end_colour[2] - start_colour[2]) * factor
        )

    x1, y1 = start_pos
    x2, y2 = end_pos
    distance = math.hypot(x2 - x1, y2 - y1)
    steps = int(distance)  # The number of segments
    if steps == 0:
        return
    
    dx = (x2 - x1) / steps
    dy = (y2 - y1) / steps

    for i in range(steps):
        factor = i / steps
        colour = interpolate_colour(start_colour, end_colour, factor)
        start_segment = (x1 + dx * i, y1 + dy * i)
        end_segment = (x1 + dx * (i + 1), y1 + dy * (i + 1))
        pygame.draw.line(win, colour, start_segment, end_segment, width)

class Particle:    
    SCALE = 1
    TIMESTEP = 1 / 60
    RADIUS = 5

    def __init__(self, x, y, colour):
        self.x = x
        self.y = y
        self.colour = colour

        self.path = []

        self.x_vel = 0
        self.y_vel = 0
        self.x_acc = 0
        self.y_acc = 0

    def get_vel(self):
        return math.sqrt(self.x_vel**2 + self.y_vel**2)

    def get_acc(self):
        return math.sqrt(self.x_acc**2 + self.y_acc**2)

    def draw(self, win):
        x = self.x * self.SCALE + WIDTH / 2
        y = self.y * self.SCALE + HEIGHT / 2

        pygame.draw.circle(win, self.colour, (x, y), self.RADIUS)

        if len(self.path) > 2:
            updated_points = []
            for point in self.path:
                x, y = point
                x = x * self.SCALE + WIDTH / 2
                y = y * self.SCALE + HEIGHT / 2
                updated_points.append((x, y))

            if len(self.path) > 100:
                self.path.pop(0)

            if show_trails:
                pygame.draw.lines(win, self.colour, False, updated_points, 2)

        vector_scale = 1
        if show_vectors:
            #pygame.draw.line(win, COL_RED, (x,y), (x, y+self.y_vel*vector_scale), 2)
            #pygame.draw.line(win, COL_GREEN, (x,y), (x+self.x_vel*vector_scale, y), 2)
            pygame.draw.line(win, COL_YELLOW, (x,y), (x+self.x_vel*vector_scale, y+self.y_vel*vector_scale), 2)
            pygame.draw.line(win, COL_RED, (x,y), (x+self.x_acc*vector_scale, y+self.y_acc*vector_scale), 2)

    def update_position(self):
        self.x_vel += self.x_acc * self.TIMESTEP
        self.y_vel += self.y_acc * self.TIMESTEP

        self.x += self.x_vel * self.TIMESTEP
        self.y += self.y_vel * self.TIMESTEP

        # window border collision
        x = self.x * self.SCALE + WIDTH / 2
        y = self.y * self.SCALE + HEIGHT / 2

        if x <= 0 or x >= WIDTH:
            self.x_vel = -self.x_vel
            self.x_acc = -self.x_acc

        if y <= 0 or y >= HEIGHT:
            self.y_vel = -self.y_vel
            self.y_acc = -self.y_acc

        self.path.append((self.x, self.y))



class MainParticle(Particle):
    def __init__(self, x, y, colour, size, energy):
        super().__init__(x, y, colour)
        self.size = size
        self.energy = energy
        
        self.max_vel = 999999
        self.max_acc = 999999
        self.resistance = 0.05

    def draw_text(self, win):
        if show_text:
            x = self.x * self.SCALE + WIDTH / 2
            y = self.y * self.SCALE + HEIGHT / 2

            # size_text = FONT.render(f"{round(self.size, 2)}", 1, COL_WHITE)
            # win.blit(size_text, (x - size_text.get_width()/2, y+10))

            max_vel_text = FONT.render(f"M_v: {round(self.max_vel, 2)}", 1, COL_GREEN)
            win.blit(max_vel_text, (x - max_vel_text.get_width()/2, y+10))

            vel_text = FONT.render(f"v: {round(self.get_vel(), 2)}", 1, COL_WHITE)
            win.blit(vel_text, (x - vel_text.get_width()/2, y+25))

            max_acc_text = FONT.render(f"M_a: {round(self.max_acc, 2)}", 1, COL_GREEN)
            win.blit(max_acc_text, (x - max_acc_text.get_width()/2, y-25))

            acc_text = FONT.render(f"a: {round(self.get_acc(), 2)}", 1, COL_WHITE)
            win.blit(acc_text, (x - acc_text.get_width()/2, y-40))
        

    def calc_max_vel(self):
        self.max_vel = self.size ** 2

    def calc_max_acc(self):
        if self.get_vel() > 0:
            self.max_acc = self.max_vel/(self.get_vel() * self.resistance) - 1/self.resistance

    def apply_force(self, force, direction):
        fac = 0
        if self.y_acc == 0 or self.x_acc == 0:
            fac = 0
        else:
            fac = self.y_acc/self.x_acc
        acc_dir = 0
        if self.x_acc > 0 and self.y_acc > 0:
            acc_dir = math.atan(fac)
        if self.x_acc < 0 and self.y_acc > 0:
            acc_dir = math.atan(fac) + math.pi
        if self.x_acc < 0 and self.y_acc < 0:
            acc_dir = math.atan(fac) + math.pi
        if self.x_acc > 0 and self.y_acc < 0:
            acc_dir = math.atan(fac) + 2*math.pi

        if self.get_acc() > self.max_acc:
            self.x_acc = self.max_acc * math.cos(acc_dir)
            self.y_acc = self.max_acc * math.sin(acc_dir)
        else:
            self.x_acc += force * math.cos(direction)
            self.y_acc += force * math.sin(direction)

    def update_pos(self):
        self.x_vel += self.x_acc * self.TIMESTEP
        self.y_vel += self.y_acc * self.TIMESTEP

        if self.get_vel() < self.max_vel:
            self.x += self.x_vel * self.TIMESTEP
            self.y += self.y_vel * self.TIMESTEP

        self.x += self.x_vel * self.TIMESTEP
        self.y += self.y_vel * self.TIMESTEP

        # window border collision
        x = self.x * self.SCALE + WIDTH / 2
        y = self.y * self.SCALE + HEIGHT / 2

        if x <= 0 or x >= WIDTH:
            self.x_vel = -self.x_vel
            self.x_acc = -self.x_acc

        if y <= 0 or y >= HEIGHT:
            self.y_vel = -self.y_vel
            self.y_acc = -self.y_acc

        self.path.append((self.x, self.y))


def main():
    running = True
    paused = False
    clock = pygame.time.Clock()

    # globals
    global show_vectors
    global show_trails
    global show_text

    # settings
    show_vectors = True
    show_trails = True
    show_text = False

    spawn_radius = 300
    num_of_particles = 10

    # create particles
    particles = []
    for i in range(num_of_particles):
        x = random.randrange(-spawn_radius, spawn_radius)
        y = random.randrange(-spawn_radius, spawn_radius)
        size = random.randrange(5, 100)
        energy = random.randrange(5, 250)
        particle = MainParticle(x, y, COL_WHITE, size, energy)
        particles.append(particle)

    # sim loop
    while running:
        clock.tick(60)
        WIN.fill(COL_GRAY)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    paused = not paused
                if event.key == pygame.K_t:
                    show_text = not show_text
                if event.key == pygame.K_k:
                    show_trails = not show_trails
                if event.key == pygame.K_v:
                    show_vectors = not show_vectors

        for particle in particles:
            if not paused:
                particle.calc_max_vel()
                particle.calc_max_acc()
                particle.apply_force(1, math.pi / 4)
                particle.update_pos()
            particle.draw(WIN)
            particle.draw_text(WIN)
        
        pygame.display.update()

    pygame.quit()

main()