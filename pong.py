import pygame
import serial
import sys

# Configurações de jogo
PORT = '/dev/ttyUSB0'
BAUD = 9600
WIDTH, HEIGHT = 640, 480
PADDLE_W, PADDLE_H = 10, 60
BALL_R = 8
BASE_SPEED = 5          # velocidade inicial da bola
speed_multiplier = 4.0     # multiplicador de velocidade atual
MAX_MULTIPLIER = 4.0       # até 4x a velocidade base
ACCEL_STEP = 0.2           # incremento do multiplicador por colisão
MAX_PADDLE_SPEED = 12 # pixels por frame
DEADZONE = 25              # faixa morta no joystick (0–255)

# Inicializa comunicação serial
try:
    ser = serial.Serial(PORT, BAUD, timeout=0.1)
except serial.SerialException:
    print(f"Não foi possível abrir porta {PORT}")
    sys.exit()

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong Arduino")
font = pygame.font.Font(None, 36)
clock = pygame.time.Clock()

# Posições iniciais
y1 = HEIGHT // 2
y2 = HEIGHT // 2
ball_x, ball_y = WIDTH // 2, HEIGHT // 2
ball_dx, ball_dy = BASE_SPEED, BASE_SPEED
score1, score2 = 0, 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Leitura serial de 2 bytes
    data = ser.read(2)
    if len(data) == 2:
        # Eixo invertido com deadzone para não movimentar se joystick estiver neutro
        raw1, raw2 = data[0], data[1]
        if abs(raw1 - 128) > DEADZONE:
            target1 = int((255 - raw1) / 255 * (HEIGHT - PADDLE_H))
        else:
            target1 = y1
        if abs(raw2 - 128) > DEADZONE:
            target2 = int((255 - raw2) / 255 * (HEIGHT - PADDLE_H))
        else:
            target2 = y2

        # Move raquete 1 suavemente
        dy1 = target1 - y1
        if abs(dy1) > MAX_PADDLE_SPEED:
            dy1 = MAX_PADDLE_SPEED if dy1 > 0 else -MAX_PADDLE_SPEED
        y1 += dy1

        # Move raquete 2 suavemente
        dy2 = target2 - y2
        if abs(dy2) > MAX_PADDLE_SPEED:
            dy2 = MAX_PADDLE_SPEED if dy2 > 0 else -MAX_PADDLE_SPEED
        y2 += dy2

    # Atualiza posição da bola
    ball_x += ball_dx
    ball_y += ball_dy

    # Colisões com parede superior/inferior
    if ball_y - BALL_R <= 0 or ball_y + BALL_R >= HEIGHT:
        ball_dy *= -1

    # Colisões com as raquetes e aceleração
    collided = False
    if ball_x - BALL_R <= PADDLE_W and y1 < ball_y < y1 + PADDLE_H:
        collided = True
    elif ball_x + BALL_R >= WIDTH - PADDLE_W and y2 < ball_y < y2 + PADDLE_H:
        collided = True
    if collided:
        # Aumenta velocidade até o limite
        if speed_multiplier < MAX_MULTIPLIER:
            speed_multiplier = min(MAX_MULTIPLIER, speed_multiplier + ACCEL_STEP)
        # Inverte direção e aplica novo multiplicador
        sign_x = 1 if ball_dx > 0 else -1
        sign_y = 1 if ball_dy > 0 else -1
        ball_dx = -sign_x * BASE_SPEED * speed_multiplier
        ball_dy = sign_y * BASE_SPEED * speed_multiplier

    # Gol e reset da bola
    if ball_x < 0:
        score2 += 1
        # reset
        ball_x, ball_y = WIDTH // 2, HEIGHT // 2
        speed_multiplier = 1.0
        ball_dx, ball_dy = BASE_SPEED, BASE_SPEED
    elif ball_x > WIDTH:
        score1 += 1
        # reset
        ball_x, ball_y = WIDTH // 2, HEIGHT // 2
        speed_multiplier = 1.0
        ball_dx, ball_dy = -BASE_SPEED, BASE_SPEED

    # Desenha elementos na tela
    screen.fill((0, 0, 0))
    pygame.draw.rect(screen, (255, 255, 0), (0, y1, PADDLE_W, PADDLE_H))
    pygame.draw.rect(screen, (255, 0, 0), (WIDTH - PADDLE_W, y2, PADDLE_W, PADDLE_H))
    pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), BALL_R)
    score_text = font.render(f"{score1} : {score2}", True, (255, 255, 255))
    text_rect = score_text.get_rect(center=(WIDTH // 2, 30))
    screen.blit(score_text, text_rect)

    pygame.display.flip()
    clock.tick(60)

ser.close()
pygame.quit()
