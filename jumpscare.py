import time
import subprocess
import random
from Xlib import display, X, error

VIDEOS = ["67", "tim"]
MIN_TIME = 30  # minimum seconds to wait
MAX_TIME = 150  # maximum seconds to wait

video_process = None
countdown_timer = None
post_video_timer = None
time_limit = random.uniform(MIN_TIME, MAX_TIME)  # initial random time

ALLOWED_WINDOWS = ["Visual Studio Code", "Lms42", "YouTube"]  # allowed apps/sites

def get_active_window_name():
    try:
        d = display.Display()
        root = d.screen().root
        window_id_prop = root.get_full_property(
            d.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType
        )
        if not window_id_prop:
            return ""
        window_id = window_id_prop.value[0]
        window = d.create_resource_object('window', window_id)
        name_prop = window.get_full_property(
            d.intern_atom('_NET_WM_NAME'), X.AnyPropertyType
        )
        if name_prop:
            return name_prop.value.decode()
    except (error.BadWindow, IndexError, AttributeError):
        return ""
    return ""

while True:
    active_window = get_active_window_name()
    
    # Check if the active window is allowed
    if any(keyword in active_window for keyword in ALLOWED_WINDOWS):
        countdown_timer = None  # reset timer if on allowed window
    else:
        # Start countdown if no timer running and video is not playing
        if countdown_timer is None and (video_process is None or video_process.poll() is not None):
            countdown_timer = time.time()
        # If timer passed, play video
        if countdown_timer and time.time() - countdown_timer >= time_limit:
            if video_process is None or video_process.poll() is not None:
                video = random.choice(VIDEOS)
                print(video)
                video_path = f"./{video}.mp4"
                video_process = subprocess.Popen([
                    "cvlc",
                    "--fullscreen",
                    "--play-and-exit",
                    "--vout=x11",
                    "--no-osd",
                    "--no-video-title-show",
                    "--gain=3.5",
                    video_path
                ])
                post_video_timer = time.time()
                countdown_timer = None
                # generate a new random time for the next countdown
                time_limit = random.uniform(MIN_TIME, MAX_TIME)

    # After video finishes, start new countdown if still tabbed out
    if post_video_timer and video_process and video_process.poll() is not None:
        countdown_timer = time.time()
        post_video_timer = None

    time.sleep(0.5)