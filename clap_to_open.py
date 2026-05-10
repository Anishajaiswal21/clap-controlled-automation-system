import pyaudio
import numpy as np
import time
import subprocess

CHUNK = 1024
RATE = 44100

THRESHOLD = 0.0008
CLAP_GAP = 0.2
CLAP_WINDOW = 1.5
COOLDOWN = 5


def rms(data):
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
    return np.sqrt(np.mean(samples**2)) / 32768


def trigger():
    print("🔥 Double clap detected! Opening apps...")

    try:
        subprocess.Popen("code")   # VS Code
    except:
        print("VS Code not found")

    try:
        subprocess.Popen("spotify")   # Spotify
    except:
        subprocess.Popen(r"C:\Users\anish\AppData\Roaming\Spotify\Spotify.exe")


def listen():
    p = pyaudio.PyAudio()

    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    print("🎤 Listening for double clap... (Ctrl+C to exit)")

    clap_count = 0
    last_clap_time = 0
    last_trigger_time = 0

    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)
        volume = rms(data)
        now = time.time()

        print(volume)

        # ⛔ Cooldown after trigger
        if now - last_trigger_time < 5:
            continue

        if volume > THRESHOLD:
            # Ignore repeated noise from same clap
            if now - last_clap_time < 0.5:
                continue

            clap_count += 1
            last_clap_time = now

            print(f"👏 Clap {clap_count}")

            # Double clap detected
            if clap_count == 2:
                trigger()
                last_trigger_time = now
                clap_count = 0

        # Reset if too slow
        if clap_count > 0 and (now - last_clap_time > 1.5):
            clap_count = 0


if __name__ == "__main__":
    listen()