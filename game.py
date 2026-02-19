from pygame import*
from pygame import image, transform
from random import randint,choice
import sounddevice as sd
import numpy as np

sr = 16000
block = 256
mic_level = 0.0

def audio_cb(indata, frames, time, status):
   
   global mic_level
   if status:
       return
   rms = float(np.sqrt(np.mean(indata**2)))
   mic_level = 0.85 * mic_level + 0.15 * rms

init()

window_size = 1200, 800
window = display.set_mode(window_size)
clock = time.Clock()

birds = ["Bird.png","bogdanjab-ufo-3628773_1280.png"] 

bird_img = transform.scale(image.load(choice(birds)),(100,100))

pipe_img = image.load("Trubka.png")

bgs = ["Fon.jpg","lesiakower-mountains-7728691_1280.png"]

back_img = transform.scale(image.load(choice(bgs)),window_size)

player_rect = Rect(150,window_size[1] // 2-100, 100,100)

def generate_pipes(count, pipe_width=140, gap=280, min_height=50, max_height=440, distance=650):
   pipes = []
   start_x = window_size[0]
   for i in range(count):
       height = randint(min_height, max_height)
       top_pipe = Rect(start_x, 0, pipe_width, height)
       bottom_pipe = Rect(start_x, height + gap, pipe_width, window_size[1] - (height + gap))
       pipes.extend([top_pipe, bottom_pipe])
       start_x += distance
   return pipes

pipes = generate_pipes(150)
main_font = font.Font(None,100)
score = 0
lose = False
y_vel = 0.0
wait = 40
gravity = 1
THRESH = 0.001
IMPULSE = -8.0
voice_control = True
def game():
    global y_vel,wait,gravity,THRESH,IMPULSE,pipes,lose,score
    with sd.InputStream(samplerate=sr, channels=1, blocksize=block, callback=audio_cb):

        while True:
            for e in event.get():
                if e.type == QUIT:
                    quit()
            # 1. Логіка кнопки виходу в меню
            if pause_button.is_click():
                global menu
                menu = True
                return # Виходимо з функції гри назад у головний цикл

            # 2. Логіка зміни керування (Голос / Клавіатура)
            keys_control = key.get_pressed()
            
            if voice_control:
                THRESH = 0.001 # Чутливість для голосу
            else:
                THRESH = 1000 # Робимо голос недосяжним
                if keys_control[K_SPACE]: # Стрибок на пробіл
                    y_vel = IMPULSE
            if mic_level > THRESH:
                y_vel = IMPULSE
            y_vel += gravity
            player_rect.y += int(y_vel)

            window.blit(back_img,(0,0))
            window.blit(bird_img,(player_rect.x,player_rect.y))
            pause_button.draw(window)
            
            for pipe in pipes[:]:
                if not lose :
                    pipe.x -= 10
                if pipe.y == 0:
                    temp_pipe = transform.flip(transform.scale(pipe_img,(pipe.width,pipe.height)),False,True)
                    window.blit(temp_pipe,(pipe.x,pipe.y))
                else:
                    temp_pipe = transform.scale(pipe_img,(pipe.width,pipe.height))
                    window.blit(temp_pipe,(pipe.x,pipe.y))

                if pipe.x <= -100:
                    pipes.remove(pipe)
                    score += 0.5
                if player_rect.colliderect(pipe):
                    lose = True
            if len(pipes) < 8:
                pipes += generate_pipes(150)
            score_text = main_font.render(f"{int(score)}" , 1 , 'black')
            center_text = window_size[0] // 2 - score_text.get_rect().w
            window.blit(score_text,(center_text,40))
            display.update()
            clock.tick(60)
            keys = key.get_pressed()
            if keys[K_r] and lose:
                lose = False
                score = 0
                pipes = generate_pipes(150)
                player_rect.y = window_size[1] // 2 - 100
                y_vel = 0.0
            if player_rect.bottom > window_size[1]:
                player_rect.bottom = window_size[1]
                y_vel = 0.0
            if player_rect.top < 0 :
                player_rect.top = 0
                if y_vel < 0:
                    y_vel = 0.0
            if lose and wait > 1 :
                for pipe in pipes:
                    pipe.x += 8 
                wait -= 1
            else:
                lose = False
                wait = 40     
menu = running = True    
class Button():
    def __init__(self,x,y,width,height,bg = None,bg_color = (0,0,0),text = ""):
        self.rect = Rect(x,y,width,height)
        self.color = bg_color
        if bg != None :
            self.image = transform.scale(image.load(bg),(width,height))
        else:
            self.image = False
        if text != "":
            self.text = font.SysFont("arial",50).render(text,1,(0,0,0))
        else:
            self.text = False
    def draw(self,surface):
        if self.image:
            surface.blit(self.image,self.rect)
        else:
            
            draw.rect(surface,self.color,self.rect)
        if self.text:
            surface.blit(self.text,self.rect)
    def is_click(self):
        x,y = mouse.get_pos()
        return self.rect.collidepoint(x,y) and mouse.get_pressed()[0]
# Додаємо кнопку перемикання режиму (знизу екрану)
mode_button = Button(550, 650, 100, 100, bg="micro.png")
play_button = Button(500,300,200,70,bg = "Pixel_play-removebg-preview.png")
stop_button = Button(500,500,200,70,bg = "Pixel_exite-removebg-preview.png")
pause_button = Button(0,0,200,70,bg = "Pixel_stop-removebg-preview.png")
while running:
    for e in event.get():
        if e.type == QUIT:
            running = False
    if not menu :
        pass
    if menu:
        window.blit(transform.scale(image.load("Pixel_fon.png"),window_size),(0,0))
        play_button.draw(window)
        if play_button.is_click():
            menu = False
            game()
        stop_button.draw(window)
        # --- ВСТАВИТИ ЦЕ В if menu: ПІСЛЯ stop_button ---
        
        mode_button.draw(window)
        if mode_button.is_click():
            voice_control = not voice_control
            # Оновлюємо іконку, зберігаючи нову позицію (550, 650)
            if voice_control:
                mode_button = Button(550, 650, 100, 100, bg="micro.png")
            else:
                mode_button = Button(550, 650, 100, 100, bg="key.png")
            time.delay(200)
            
        # ------------------------------------------------
        if stop_button.is_click():
            running = False
    display.flip()
    time.delay(5)


