import tkinter as tk
import random
from PIL import Image, ImageTk
import pygame

root = tk.Tk()
root.title("もぐら叩きゲーム")

pygame.mixer.init()
# hammer_sound = pygame.mixer.Sound("hammer.wav")
hit_sound = pygame.mixer.Sound("sounds/ugya.wav")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

root.geometry(f"{screen_width}x{screen_height}")

# --- コントロールパネル ---
control_frame = tk.Frame(root, bg="white")
control_frame.pack(fill="x", pady=10)

# --- 初期設定 ---
score=0
left_time=30

bg_original = Image.open("bg_image.png")
original_width, original_height = bg_original.size
bg_image = bg_original.resize((screen_width, screen_height), Image.LANCZOS)
bg_photo = ImageTk.PhotoImage(bg_image)

canvas = tk.Canvas(root, width=screen_width, height=screen_height)
canvas.pack(fill=tk.BOTH, expand=True)

canvas.create_image(0,0, anchor=tk.NW, image=bg_photo)
score_text=canvas.create_text(100, 100, text=f"スコア：{score}", font=("Arial Rounded MT Bold", 40, "bold"),fill="white")
time_text=canvas.create_text(400, 100, text=f"残り時間：{left_time}", font=("Arial Rounded MT Bold", 40, "bold"), fill="red")

def update_score_display():
    canvas.itemconfig(score_text, text=f"スコア：{score}")

def update_time_display():
    canvas.itemconfig(time_text, text=f"残り時間：{left_time}")

mole_size = 150
mole_image = Image.open("mole.png").resize((mole_size, mole_size), Image.LANCZOS)
mole_photo = ImageTk.PhotoImage(mole_image)

mole_dead_image = Image.open("mole_dead.png").resize((mole_size, mole_size), Image.LANCZOS)
mole_dead_photo = ImageTk.PhotoImage(mole_dead_image)

holes_ratio = [
    (342/1920, 729/1080), (1577/1920, 740/1080),
    (406/1920, 557/1080), (1523/1920, 563/1080),
    (416/1920, 402/1080), (960/1920, 409/1080), (1484/1920, 407/1080)
]

active_moles={}

def spawn_mole():
    root.config(cursor="none")
    if left_time <= 0:#left_time < 0だともぐらが出続けてしまう
        return
    x_ratio, y_ratio = random.choice(holes_ratio)
    x = int(x_ratio * screen_width)
    y = int(y_ratio * screen_height)
    start_y = y + mole_size//2
    mole_id = canvas.create_image(x, start_y, image=mole_photo)
    active_moles[mole_id] = y
    go_up_mole(mole_id)
    root.after(random.randint(1000, 2000), spawn_mole)

def go_up_mole(mole_id):#引数が必要！
    if mole_id not in active_moles:
        return
    target_y = active_moles[mole_id]
    x, y = canvas.coords(mole_id)
    if y > target_y:
        canvas.coords(mole_id, x, y-5)
        root.after(50, lambda:go_up_mole(mole_id))
    else:#elseは必須。理由はnotionを確認
        go_down_mole(mole_id)

def go_down_mole(mole_id):
    if mole_id not in active_moles:
        return
    x, y = canvas.coords(mole_id)
    target_y = active_moles[mole_id] + mole_size // 2

    if y < target_y:
        canvas.coords(mole_id, x, y+10)
        root.after(50, lambda:go_down_mole(mole_id))
    else:#elseは必須。理由はnotionを確認
        canvas.delete(mole_id)
        del active_moles[mole_id]

hammer_img = Image.open("hammer.png").resize((120, 120))
hammer_photo = ImageTk.PhotoImage(hammer_img)

hammer=canvas.create_image(-100, -100, image=hammer_photo)

def follow_cursor(event):
    canvas.coords(hammer, event.x, event.y)
    canvas.tag_raise(hammer)

canvas.bind("<Motion>", follow_cursor)

def whack(event):
    global score

    for mole_id in list(active_moles):

        x, y = canvas.coords(mole_id)

        if (x - mole_size//2 <= event.x <= x + mole_size//2 and
            y - mole_size//2 <= event.y <= y + mole_size//2):

            score += 1
            hit_sound.play()
            update_score_display()

            # バッテン目に変更
            canvas.itemconfig(mole_id, image=mole_dead_photo)

            # 少し待ってから下げる
            root.after(300, lambda m=mole_id: go_down_mole(m))

canvas.bind("<Button-1>", whack)

def open_result_window():
    global score, answered
    result_window = tk.Toplevel(root)

    if score >= 15:
        level = "超人レベル"
    elif score >= 10:
        level = "凡人レベル"
    else:
        level = "見習いレベル"

    result_label = tk.Label(result_window, text=f"あなたのレベルは{level}です")
    result_label.pack()

    def go_next():
            result_window.destroy()
            start_game()

    result_button = tk.Button(result_window, text=f"もう一回する", command=go_next)
    result_button.pack()

def countdown():
    global left_time
    if left_time > 0:
        left_time -= 1
        update_time_display()
        root.after(1000, countdown)
    else:
        canvas.itemconfig(time_text, text="ゲーム終了")
        canvas.config(cursor="arrow")
        open_result_window()

def start_game(event=None):
    global score, left_time, active_moles

    score = 0
    left_time = 30

    update_score_display()
    update_time_display()

    active_moles.clear()

    spawn_mole()
    countdown()

button = tk.Button(control_frame, text="スタート", bg="white", font=("Helvetica", 18, "bold"), command=start_game)
button.pack()

root.mainloop()
