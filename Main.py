import json
import os
import subprocess
import speech_recognition as sr
from google import genai
from gtts import gTTS

# ==========================================
# ১. কনফিগারেশন ও সিকিউরিটি সেটআপ
# ==========================================
# Google AI Studio (aistudio.google.com) থেকে আপনার Gemini API Key এখানে বসাবেন
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"

# সিকিউরিটি ট্রিগার: এই সিক্রেট নাম না বললে এআই নির্দেশ মানবে না
SECRET_TRIGGER = "মায়া"

client = genai.Client(api_key=GEMINI_API_KEY)


# ==========================================
# ২. ভয়েস আউটপুট (মেয়ের কণ্ঠে কথা বলা)
# ==========================================
def speak(text, lang="bn"):
    print(f"\nAI (মায়া): {text}")
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save("response.mp3")
        os.system("mpv --really-quiet response.mp3")
    except Exception as e:
        print(f"[এরর] ভয়েস প্লে সমস্যা: {e}")


# ==========================================
# ৩. ভয়েস ইনপুট (বাংলা ও ইংরেজি কথা শোনা)
# ==========================================
def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n[শুনছি...] বলুন:")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
        except sr.WaitTimeoutError:
            return ""

    try:
        text = recognizer.recognize_google(audio, language="bn-BD")
        print(f"আপনি: {text}")
        return text
    except Exception:
        try:
            text = recognizer.recognize_google(audio, language="en-US")
            print(f"You: {text}")
            return text
        except Exception:
            return ""


# ==========================================
# ৪. ফোন অ্যাক্সেস ও হার্ডওয়্যার কন্ট্রোল (Termux API)
# ==========================================
def control_phone(command):
    cmd = command.lower()

    if "টর্চ অন" in cmd or "torch on" in cmd or "লাইট জ্বালাও" in cmd:
        os.system("termux-torch on")
        return "টর্চ জ্বালিয়ে দেওয়া হয়েছে, বস।"

    elif "টর্চ অফ" in cmd or "torch off" in cmd or "লাইট বন্ধ" in cmd:
        os.system("termux-torch off")
        return "টর্চ বন্ধ করা হয়েছে।"

    elif "ব্যাটারি" in cmd or "battery" in cmd:
        try:
            output = subprocess.check_output(["termux-battery-status"]).decode(
                "utf-8"
            )
            data = json.loads(output)
            percentage = data.get("percentage", 0)
            return f"আপনার ফোনের ব্যাটারি বর্তমানে {percentage}% আছে।"
        except Exception:
            return "ব্যাটারির তথ্য সংগ্রহ করা যায়নি।"

    elif "ভাইব্রেট" in cmd or "vibrate" in cmd:
        os.system("termux-vibrate -d 1000")
        return "ফোন ভাইব্রেট করা হয়েছে।"

    elif "ছবি তোলো" in cmd or "take photo" in cmd:
        os.system("termux-camera-photo -c 0 my_photo.jpg")
        return "ক্যামেরা দিয়ে ছবি তোলা হয়েছে।"

    return None


# ==========================================
# ৫. স্মার্ট এআই ব্রেন (Gemini 2.5 Flash)
# ==========================================
def get_ai_response(user_text):
    system_prompt = (
        "You are 'Maya', a highly smart, friendly, warm, and charming female AI assistant. "
        "You are deeply loyal only to your owner. "
        "You speak fluently in both Bengali and English. "
        "Keep your responses natural, intelligent, charming, and concise."
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_text,
            config={"system_instruction": system_prompt},
        )
        return response.text
    except Exception as e:
        print(f"[এরর] Gemini API: {e}")
        return "দুঃখিত বস, আমার এআই ব্রেনে সংযোগ করতে সমস্যা হচ্ছে।"


# ==========================================
# ৬. মূল প্রোগ্রাম
# ==========================================
def main():
    speak("হ্যালো বস! আমি মায়া, আপনার এআই অ্যাসিস্ট্যান্ট।")

    while True:
        user_input = listen()

        if not user_input:
            continue

        # শুধু পাসকোড ('মায়া') বললে কমান্ড নেবে
        if SECRET_TRIGGER.lower() not in user_input.lower():
            print(
                f"[SECURITY] 'সিক্রেট ট্রিগার ({SECRET_TRIGGER})' ছাড়া কোনো কমান্ড নেওয়া হবে না।"
            )
            continue

        if "বন্ধ হও" in user_input or "exit" in user_input or "stop" in user_input:
            speak("ঠিক আছে বস, আমি অফ হচ্ছি। ভালো থাকবেন!")
            break

        phone_reply = control_phone(user_input)

        if phone_reply:
            speak(phone_reply)
        else:
            ai_reply = get_ai_response(user_input)
            lang_code = (
                "en"
                if any(
                    char.isalpha() and char.isascii()
                    for char in ai_reply[:15]
                )
                else "bn"
            )
            speak(ai_reply, lang=lang_code)


if __name__ == "__main__":
    main()
