from PIL import Image
import pytesseract
from google import genai
import config 
import os
import time
import cv2
import numpy as np
from matplotlib import pyplot as plt


count=1


def split_image(image_path):
    try:
        img = Image.open(image_path)
        width, height = img.size

        # Define crop margins
        top_crop = 40       # Less aggressive
        bottom_crop = 100

        question_img = img.crop((
            0,
            top_crop,
            width / 2.5,
            height - bottom_crop
        ))
        # Optional upscale
        question_img = question_img.resize((question_img.width * 2, question_img.height * 2), Image.LANCZOS)

        os.makedirs("ss/questions", exist_ok=True)
        question_img.save("ss/questions/1.png", dpi=(300, 300))

        # answer_img = img.crop((
        #     width / 3,
        #     top_crop,
        #     width - width / 3.8,
        #     height - bottom_crop
        # ))
        # answer_img = answer_img.resize((answer_img.width * 2, answer_img.height * 2), Image.LANCZOS)

        # os.makedirs("ss/answers", exist_ok=True)
        # answer_img.save("ss/answers/1.png", dpi=(300, 300))

        return ("ss/questions/1.png")
    except OSError as e:
        print(f"Error processing image {image_path}: {e}")


client = genai.Client(api_key=config.KEY)

def ask_openai_question(question, options = ""):
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents = [question]
        )
        return response.text.strip()
    except Exception as e:
        return f"Error calling API: {e}"


def extract_text_from_question(image_path):
    original_img = Image.open(image_path)
    custom_config = r'--psm 6'
    extracted_text = pytesseract.image_to_string(original_img, config=custom_config)
    return extracted_text

# def extract_text_from_option(image_path):
#     original_img = Image.open(image_path)
#     custom_config = r'--psm 4'
#     extracted_text = pytesseract.image_to_string(original_img, config=custom_config)
#     return extracted_text
    


split_image("testing/113.png")
# print("extracted question: ")
# q = extract_text_from_question("ss/questions/1.png")
# print(q)


# print("extracted options: ")
# o = extract_text_from_option("ss/answers/1.png")
# print(o)

def extract_final_answer(text):
    lines = text.strip().splitlines()
    if lines:
        return lines[-1].strip()
    return "Answer: Not found"

print("gemini answer: ")
ans = ask_openai_question("Optimization problem tries to find")
final = extract_final_answer(ans)
print(final + " " + ans)







