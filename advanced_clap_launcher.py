import pyaudio
import numpy as np
import time
import subprocess
import threading
import tkinter as tk

CHUNK = 1024
RATE = 44100
THRESHOLD = 0.0003

running = False


def rms(data):
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
    return np.sqrt(np.mean(samples**2)) / 32768


def open_apps(claps):
    if claps == 2:
        status_label.config(text="Opening VS Code...")
        subprocess.Popen(r"C:\Users\anish\AppData\Local\Programs\Microsoft VS Code\Code.exe")

    elif claps == 3:
        status_label.config(text="Opening Spotify...")
        subprocess.Popen(r"C:\Users\anish\AppData\Roaming\Spotify\Spotify.exe")

    elif claps == 4:
        status_label.config(text="Opening Chrome...")
        subprocess.Popen(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def listen():
    global running

    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    clap_count = 0
    last_clap_time = 0
    last_trigger_time = 0

    while running:
        data = stream.read(CHUNK, exception_on_overflow=False)
        volume = rms(data)
        now = time.time()

        if now - last_trigger_time < 3:
            continue

        if volume > THRESHOLD:
            if now - last_clap_time < 0.4:
                continue

            clap_count += 1
            last_clap_time = now

            status_label.config(text=f"Claps: {clap_count}")

        if clap_count > 0 and (now - last_clap_time > 1.5):
            open_apps(clap_count)
            clap_count = 0
            last_trigger_time = now

    stream.stop_stream()
    stream.close()
    p.terminate()


def start_listening():
    global running
    running = True
    status_label.config(text="Listening...")
    threading.Thread(target=listen).start()


def stop_listening():
    global running
    running = False
    status_label.config(text="Stopped")


# GUI
app = tk.Tk()
app.title("Clap App Launcher")
app.geometry("300x200")

title = tk.Label(app, text="👏 Clap Controller", font=("Arial", 16))
title.pack(pady=10)

status_label = tk.Label(app, text="Stopped", font=("Arial", 12))
status_label.pack(pady=10)

start_btn = tk.Button(app, text="Start", command=start_listening)
start_btn.pack(pady=5)

stop_btn = tk.Button(app, text="Stop", command=stop_listening)
stop_btn.pack(pady=5)

app.mainloop()