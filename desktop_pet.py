import tkinter as tk
import random
from datetime import datetime

# MY LITTLE DESKTOP PET

WIDTH = 150
HEIGHT = 185

BG = "#FF00FF"  # Transparent colour on Windows

ICE = "#B8F0FA"
ICE_LIGHT = "#DDF9FF"
ICE_MID = "#82DFF3"
BLUE = "#35BDF0"
BLUE_DARK = "#1599D1"
NAVY = "#142642"
NAVY_LIGHT = "#203958"
CYAN = "#45D8FF"
WHITE = "#FFFFFF"
SHADOW = "#C8EAF2"

MOODS = [
    "happy", "excited", "sleepy",
    "angry", "surprised", "hungry"
]

root = tk.Tk()
root.title("My Little Robot")
root.geometry(f"{WIDTH}x{HEIGHT}+180+180")
root.overrideredirect(True)
root.configure(bg=BG)

# Transparent background on Windows.
root.wm_attributes("-transparentcolor", BG)

# IMPORTANT: do not keep the pet above other applications.
root.attributes("-topmost", False)

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG,
    highlightthickness=0,
    cursor="hand2"
)
canvas.pack()

mood = "happy"
bob = 0
bob_direction = 1
sparkle_phase = 0

pos_x = 180
pos_y = 180
vx = 0
vy = 0

dragging = False
drag_dx = 0
drag_dy = 0

sleeping = False
paused = False
next_decision = 0
wake_until = 0


def rounded_rectangle(x1, y1, x2, y2, radius, **kwargs):
    radius = min(radius, (x2-x1)/2, (y2-y1)/2)

    points = [
        x1+radius, y1,
        x2-radius, y1,
        x2, y1,
        x2, y1+radius,
        x2, y2-radius,
        x2, y2,
        x2-radius, y2,
        x1+radius, y2,
        x1, y2,
        x1, y2-radius,
        x1, y1+radius,
        x1, y1
    ]

    return canvas.create_polygon(
        points, smooth=True, splinesteps=20, **kwargs
    )


def sparkle(x, y, size, color):
    points = [
        x, y-size,
        x+size*.25, y-size*.25,
        x+size, y,
        x+size*.25, y+size*.25,
        x, y+size,
        x-size*.25, y+size*.25,
        x-size, y,
        x-size*.25, y-size*.25
    ]
    canvas.create_polygon(points, fill=color, outline="")


def draw_eye(x, y, eye_mood, left):
    if eye_mood == "sleepy":
        # Closed eyes
        canvas.create_line(
            x-8, y, x+8, y,
            fill=CYAN, width=3, capstyle=tk.ROUND
        )

    elif eye_mood == "angry":
        if left:
            coords = (x-9, y-5, x+8, y+1)
        else:
            coords = (x-8, y+1, x+9, y-5)

        canvas.create_line(
            *coords, fill=CYAN, width=3, capstyle=tk.ROUND
        )

    elif eye_mood == "excited":
        sparkle(x, y, 8, CYAN)

    elif eye_mood == "surprised":
        canvas.create_oval(
            x-5, y-7, x+5, y+7,
            fill=CYAN, outline=""
        )
        canvas.create_oval(
            x-2, y-4, x+1, y-1,
            fill=WHITE, outline=""
        )

    elif eye_mood == "hungry":
        canvas.create_oval(
            x-6, y-5, x+6, y+5,
            fill=CYAN, outline=""
        )
        canvas.create_oval(
            x-2, y-2, x+2, y+2,
            fill=NAVY, outline=""
        )

    else:
        canvas.create_oval(
            x-7, y-5, x+7, y+5,
            fill=CYAN, outline=""
        )
        canvas.create_oval(
            x-3, y-4, x, y-1,
            fill=WHITE, outline=""
        )


def draw_mouth(current_mood, x, y):
    if current_mood == "sleepy":
        canvas.create_line(
            x-5, y, x+5, y,
            fill=CYAN, width=2, capstyle=tk.ROUND
        )

    elif current_mood == "happy":
        canvas.create_arc(
            x-8, y-4, x+8, y+7,
            start=200, extent=140,
            style=tk.ARC, outline=CYAN, width=2
        )

    elif current_mood == "excited":
        canvas.create_oval(
            x-4, y-2, x+4, y+5,
            fill=CYAN, outline=""
        )

    elif current_mood == "angry":
        canvas.create_line(
            x-5, y+2, x+5, y-1,
            fill=CYAN, width=2
        )

    elif current_mood == "surprised":
        canvas.create_oval(
            x-3, y-2, x+3, y+5,
            outline=CYAN, width=2
        )

    elif current_mood == "hungry":
        canvas.create_arc(
            x-6, y-3, x+6, y+6,
            start=200, extent=140,
            style=tk.ARC, outline=CYAN, width=2
        )


def draw_robot():
    canvas.delete("all")

    offset = bob

    # Shadow
    canvas.create_oval(
        36, 155, 114, 166,
        fill=SHADOW, outline=""
    )

    # Sparkles disappear when asleep
    if not sleeping and mood == "excited":
        sparkle(22, 64, 5, WHITE)
        sparkle(128, 83, 4, WHITE)

    # Antenna
    canvas.create_line(
        75, 37+offset, 75, 25+offset,
        fill=BLUE_DARK, width=3, capstyle=tk.ROUND
    )
    canvas.create_oval(
        69, 15+offset, 81, 27+offset,
        fill=BLUE, outline=""
    )

    # Side sensors
    rounded_rectangle(
        22, 70+offset, 42, 108+offset,
        8, fill=BLUE, outline=""
    )
    rounded_rectangle(
        108, 70+offset, 128, 108+offset,
        8, fill=BLUE, outline=""
    )

    # Body
    rounded_rectangle(
        32, 37+offset, 118, 150+offset,
        20, fill=ICE_MID, outline=""
    )
    rounded_rectangle(
        36, 41+offset, 114, 146+offset,
        17, fill=ICE_LIGHT, outline=""
    )

    # Face screen
    rounded_rectangle(
        41, 61+offset, 109, 119+offset,
        12, fill=NAVY, outline=NAVY_LIGHT, width=1
    )

    # Eyes and mouth
    draw_eye(57, 81+offset, mood, True)
    draw_eye(93, 81+offset, mood, False)
    draw_mouth(mood, 75, 103+offset)

    # Cheek lights
    if mood in ("happy", "excited", "hungry"):
        canvas.create_oval(
            46, 96+offset, 51, 100+offset,
            fill=BLUE_DARK, outline=""
        )
        canvas.create_oval(
            99, 96+offset, 104, 100+offset,
            fill=BLUE_DARK, outline=""
        )

    # Body lights
    rounded_rectangle(
        50, 127+offset, 100, 139+offset,
        5, fill=ICE, outline=""
    )

    for x in (57, 69, 81, 93):
        canvas.create_oval(
            x, 130+offset, x+5, 135+offset,
            fill=BLUE, outline=""
        )

    # Tiny Zs when asleep
    if sleeping:
        canvas.create_text(
            116, 45+offset,
            text="z",
            fill=CYAN,
            font=("Segoe UI", 9, "bold")
        )
        canvas.create_text(
            125, 35+offset,
            text="Z",
            fill=CYAN,
            font=("Segoe UI", 12, "bold")
        )


def clock_seconds():
    return int(root.tk.call("clock", "seconds"))


def change_mood(event=None):
    global mood, sleeping, wake_until

    # Clicking wakes the pet at night.
    if sleeping:
        sleeping = False
        mood = "surprised"
        wake_until = clock_seconds() + 12
    else:
        mood = random.choice(
            ["happy", "excited", "surprised", "hungry"]
        )

    draw_robot()


def start_drag(event):
    global dragging, drag_dx, drag_dy

    dragging = True
    drag_dx = event.x
    drag_dy = event.y


def drag_robot(event):
    global pos_x, pos_y

    if dragging:
        pos_x = root.winfo_pointerx() - drag_dx
        pos_y = root.winfo_pointery() - drag_dy
        root.geometry(f"+{pos_x}+{pos_y}")


def stop_drag(event):
    global dragging

    dragging = False


def toggle_pause(event=None):
    global paused

    paused = not paused


def close_pet(event=None):
    root.destroy()


def animate():
    global bob, bob_direction, sparkle_phase
    global mood, sleeping, pos_x, pos_y
    global vx, vy, next_decision, wake_until

    now = clock_seconds()
    hour = datetime.now().hour

    # Night-time routine: asleep from 10 PM until 7 AM.
    night_time = hour >= 22 or hour < 7

    if night_time and now > wake_until:
        sleeping = True
        mood = "sleepy"
    elif sleeping and not night_time:
        sleeping = False
        mood = "happy"

    # Gentle floating
    if not sleeping:
        bob += bob_direction
        if bob >= 2:
            bob_direction = -1
        elif bob <= -1:
            bob_direction = 1

    sparkle_phase += 1

    # Choose a new activity every few seconds.
    if not sleeping and not dragging and not paused:
        if now >= next_decision:
            next_decision = now + random.randint(3, 8)

            choice = random.random()

            if choice < 0.20:
                # Stop and relax
                vx = 0
                vy = 0
            else:
                vx = random.choice([-2, -1, 1, 2])
                vy = random.choice([-1, 0, 0, 1])

            # Random daytime moods
            if choice > 0.55:
                mood = random.choice(
                    ["happy", "excited", "sleepy", "hungry"]
                )

    # Move around the screen
    if not sleeping and not dragging and not paused:
        pos_x += vx
        pos_y += vy

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()

        if pos_x < 0 or pos_x > screen_w-WIDTH:
            vx *= -1

        if pos_y < 0 or pos_y > screen_h-HEIGHT:
            vy *= -1

        pos_x = max(0, min(pos_x, screen_w-WIDTH))
        pos_y = max(0, min(pos_y, screen_h-HEIGHT))

        root.geometry(f"+{pos_x}+{pos_y}")

    draw_robot()
    root.after(150, animate)


# Click to interact or wake up.
canvas.bind("<Button-1>", change_mood)

# Drag to reposition.
canvas.bind("<ButtonPress-1>", start_drag, add="+")
canvas.bind("<B1-Motion>", drag_robot)
canvas.bind("<ButtonRelease-1>", stop_drag)

# Right-click to pause wandering.
canvas.bind("<Button-3>", toggle_pause)

# Escape closes the pet.
root.bind("<Escape>", close_pet)

next_decision = clock_seconds() + 3

draw_robot()
root.after(150, animate)
root.mainloop()
