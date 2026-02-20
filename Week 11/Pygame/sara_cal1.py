import pygame
pygame.init()
screen = pygame.display.set_mode((400, 300))
running = True
clock = pygame.time.Clock()
sara = pygame.image.load("Sara/sara-cal1.png")
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    clock.tick(60)
    screen.fill((255, 255, 255))
    font = pygame.font.SysFont("Arial", 30)
    text = font.render(f"{clock.get_fps():.2f}", True, (0, 0, 0))
    screen.blit(sara, (50, 50))
    screen.blit(text, (300, 230))
    pygame.display.update()
    
pygame.quit()