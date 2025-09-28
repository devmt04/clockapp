import os
import time
import threading
from threading import Lock
from PIL import Image
import pytesseract
import mss
import mss.tools
from pynput import keyboard
from google import genai
import config

client = genai.Client(api_key=config.KEY)

ans_lock = Lock()
ans = "no answer"
count = 1
pressed_keys = set()


def take_screenshot():
    global count
    os.makedirs("ss", exist_ok=True)
    filepath = f"ss/{count}.png"
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # Fullscreen
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=filepath)
    return filepath


def split_image(image_path):
    try:
        img = Image.open(image_path)
        width, height = img.size

        # Define crop margins
        top_crop = 60       
        bottom_crop = 150

        question_img = img.crop((
            0,
            top_crop,
            width / 2.5,
            height - bottom_crop
        ))
        # Optional upscale
        question_img = question_img.resize((question_img.width * 2, question_img.height * 2), Image.LANCZOS)

        os.makedirs("ss/questions", exist_ok=True)
        question_img.save(f"ss/questions/{count}.png", dpi=(300, 300))

        answer_img = img.crop((
            width / 3,
            top_crop,
            width - width / 3.8,
            height - bottom_crop
        ))
        answer_img = answer_img.resize((answer_img.width * 2, answer_img.height * 2), Image.LANCZOS)

        os.makedirs("ss/answers", exist_ok=True)
        answer_img.save(f"ss/answers/{count}.png", dpi=(300, 300))

        return (f"ss/questions/{count}.png", f"ss/answers/{count}.png")
    except OSError as e:
        print(f"Error processing image {image_path}: {e}")


def extract_text_from_question(image_path):
    original_img = Image.open(image_path)
    custom_config = r'--psm 6'
    extracted_text = pytesseract.image_to_string(original_img, config=custom_config)
    return extracted_text

def extract_text_from_option(image_path):
    original_img = Image.open(image_path)
    custom_config = r'--psm 4'
    extracted_text = pytesseract.image_to_string(original_img, config=custom_config)
    return extracted_text

def ask_gemini(question, options=""):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents = [
    "The following text was extracted from an image and contains a obejective type questions or subjective question (if options are empty). Your task is to compute or infer the correct answer. Always return the final answer in the following format:\n\nAnswer: <your final answer><a new line><a short explanation>.\n\nalways give final answer first, then it's short explanation.\n\nIf answer choices are missing or unclear, make your best inference.\n\nQuestion: " + question + "\nOptions are:" + options
]
        )
        return response.text.strip()
    except Exception as e:
        return f"Error calling API: {e}"


def broadcast():
    with ans_lock:
        return ans

prev = ""
import re

def extract_final_answer(text):
    lines = text.strip().splitlines()
    if lines:
        return lines[-1].strip()
    return "Answer: Not found"



loop_running = False
prev_question = ""

def begin():
    global ans, count, prev, loop_running
    if loop_running:
        print("Loop already running. Ignoring duplicate trigger.")
        return
    loop_running = True
    try:
        while True:
            time.sleep(10)
            path = take_screenshot()

            print(f"\n\n---------------{count} - START------------------\n\n")
            question_path, options_path  = split_image(path)

            question_text = extract_text_from_question(question_path).strip()
            options_text = extract_text_from_option(options_path).strip()
            if question_text == prev:
                print("Duplicate question detected. Skipping...")
                continue

            prev = question_text
            print("--> Extracted question:\n", question_text)
            print("--> Extracted options:\n", options_text)

            answer = ask_gemini(question_text, options_text)
            # final = extract_final_answer(answer)

            print("----------> Answer:\n", answer)
            print(f"\n\n---------------{count} - END------------------\n\n")

            with ans_lock:
                ans = str(count)+") "+answer
                count += 1
    finally:
        loop_running = False  # Reset on unexpected exit



def on_press(key):
    try:
        if key == keyboard.Key.ctrl_l:
            pressed_keys.add("ctrl")
        elif hasattr(key, "char") and key.char == "m":
            if "ctrl" in pressed_keys:
                print("Ctrl+M detected. Starting capture loop...")
                global ans
                ans = "Starting..."
                begin()
    except Exception as e:
        print(f"Error: {e}")


def on_release(key):
    if key == keyboard.Key.ctrl_l:
        pressed_keys.discard("ctrl")


def start():
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        print("Listening for Ctrl+M...")
        listener.join()


def execute():
    thread = threading.Thread(target=start)
    thread.daemon = True
    thread.start()
