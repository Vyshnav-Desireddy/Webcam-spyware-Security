import tkinter as tk
import subprocess
import secrets
import string
import cv2
import face_recognition
import smtplib
import ssl
from email.message import EmailMessage
from datetime import datetime
import os
import sqlite3
from PIL import ImageGrab
import time

# --------------------------- SETTINGS ---------------------------

EMAIL_SENDER = 'vyshnavdesireddy@gmail.com'
EMAIL_PASSWORD = 'diis nmox knty ilmu'
EMAIL_RECEIVER = 'vyshnavdesireddy@gmail.com'

KNOWN_IMAGE_PATH = 'known_faces/vyshnav.jpg'

# ------------------------ INIT SETUP ----------------------------

def generate_password(length=10):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for i in range(length))

PASSWORD = generate_password()
print("🔐 Your random password is:", PASSWORD)

# Load known face
known_image = face_recognition.load_image_file(KNOWN_IMAGE_PATH)
known_encoding = face_recognition.face_encodings(known_image)[0]

# Create login database table if not exists
conn = sqlite3.connect('login_logs.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS login_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        status TEXT,
        timestamp TEXT,
        facial_recognition TEXT
    )
''')
conn.commit()
conn.close()

# ------------------------ FUNCTIONS ----------------------------

def log_attempt(username, password, status, facial_passed):
    conn = sqlite3.connect('login_logs.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO login_attempts (username, password, status, timestamp, facial_recognition)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, password, status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), facial_passed))
    conn.commit()
    conn.close()

def send_intruder_email(image_path):
    msg = EmailMessage()
    msg['Subject'] = '🔒 Intruder Alert - Wrong Password Attempt'
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER
    msg.set_content(f"An intruder tried to access your webcam security app on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.")

    with open(image_path, 'rb') as img:
        msg.add_attachment(img.read(), maintype='image', subtype='jpeg', filename=os.path.basename(image_path))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as smtp:
        smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
        smtp.send_message(msg)

def record_intruder_video():
    cap = cv2.VideoCapture(0)

    # ✅ Dynamically get actual resolution
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*'XVID')

    if not os.path.exists('intruder_videos'):
        os.makedirs('intruder_videos')

    video_filename = f"intruder_videos/intruder_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.avi"
    
    # ✅ Move this line AFTER width & height are defined
    out = cv2.VideoWriter(video_filename, fourcc, 20.0, (width, height))

    start_time = time.time()
    while int(time.time() - start_time) < 10:
        ret, frame = cap.read()
        if ret:
            out.write(frame)
        else:
            print("⚠️ Frame capture failed")
            break

    cap.release()
    out.release()
    cv2.destroyAllWindows()
    print(f"🎥 Intruder video recorded: {video_filename}")


def perform_facial_recognition():
    video = cv2.VideoCapture(0)
    result = False
    for i in range(5):
        ret, frame = video.read()
        if not ret:
            continue
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_locations(rgb_frame)
        encodings = face_recognition.face_encodings(rgb_frame, faces)
        for encoding in encodings:
            matches = face_recognition.compare_faces([known_encoding], encoding)
            if True in matches:
                result = True
                break
        if result:
            break
    video.release()
    cv2.destroyAllWindows()
    return result

# ------------------------ GUI SETUP ----------------------------

root = tk.Tk()
root.title("Web Cam Security")
root.geometry("500x500")
root.configure(bg='black')

success_label = tk.Label(root, text="", bg="black", fg="green", font=("Arial", 12))
success_label.pack(pady=10)

def button1_clicked():
    info = tk.Toplevel(root)
    info.title("Project Info")
    info.geometry("300x200")
    label = tk.Label(info, text="Webcam Spyware Security App\nBy Vyshnav", font=("Arial", 12))
    label.pack(pady=50)

def button3_clicked():
    subprocess.run(["disable_cam.bat"], shell=True)
    success_label.config(text="Camera Disabled Successfully", fg="red")

def button2_clicked():
    def ok_button():
        username = username_entry.get()
        entered_password = password_entry.get()

        if entered_password == PASSWORD:
            facial_passed = perform_facial_recognition()
            if facial_passed:
                subprocess.run(["enable_cam.bat"], shell=True)
                log_attempt(username, entered_password, 'Success', 'Yes')
                success_label.config(text="Camera Enabled Successfully", fg="green")
                password_window.destroy()
            else:
                log_attempt(username, entered_password, 'Failed', 'No')
                error_label.config(text="Face Not Recognized!", fg="orange")
        else:
            # Screenshot
            image = ImageGrab.grab()
            if not os.path.exists('intruders'):
                os.makedirs('intruders')
            filename = f"intruders/intruder_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.jpg"
            image.save(filename)

            # 👇 Record intruder video
            record_intruder_video()

            send_intruder_email(filename)
            log_attempt(username, entered_password, 'Failed', 'No')
            error_label.config(text="Wrong Password!", fg="red")

    password_window = tk.Toplevel(root)
    password_window.title("Enter Password")
    password_window.geometry("300x200")

    tk.Label(password_window, text="Enter Username:").pack(pady=2)
    username_entry = tk.Entry(password_window)
    username_entry.pack(pady=2)

    tk.Label(password_window, text="Enter Password:").pack(pady=2)
    password_entry = tk.Entry(password_window, show="*")
    password_entry.pack(pady=2)

    tk.Button(password_window, text="OK", command=ok_button).pack(pady=10)
    error_label = tk.Label(password_window, text="", fg="red")
    error_label.pack()

# ------------------------ WIDGETS ----------------------------

tk.Button(root, text="Project Info", command=button1_clicked, bg="red", fg="white", font=("Arial", 12)).pack(pady=20)
tk.Label(root, text="WebCam Spyware Security", bg="black", fg="white", font=("Arial", 16)).pack(pady=10)
tk.Label(root, text="[Webcam Image]", bg="black", fg="gray", font=("Arial", 10)).pack(pady=5)
tk.Button(root, text="Disable Camera", command=button3_clicked, bg="red", fg="white", font=("Arial", 12)).pack(pady=5)
tk.Button(root, text="Enable Camera", command=button2_clicked, bg="red", fg="white", font=("Arial", 12)).pack(pady=5)

root.mainloop()
