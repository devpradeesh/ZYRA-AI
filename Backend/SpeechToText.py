import sounddevice as sd
import numpy as np
import threading

# Use Google Speech Recognition API
try:
    import speech_recognition as sr

    USE_GOOGLE_STT = True
except ImportError:
    USE_GOOGLE_STT = False

model_lock = threading.Lock()


def SpeechRecognition():
    samplerate = 16000
    duration = 5

    try:
        # Record audio
        recording = sd.rec(
            int(duration * samplerate),
            samplerate=samplerate,
            channels=1,
            dtype="float32",
        )
        sd.wait()

        if USE_GOOGLE_STT:
            # Use Google Speech Recognition
            r = sr.Recognizer()
            audio_data = sr.AudioData(
                (recording * 32767).astype(np.int16).tobytes(), samplerate, 2
            )
            try:
                text = r.recognize_google(audio_data)
                return text.strip()
            except sr.UnknownValueError:
                return ""
            except sr.RequestError:
                return ""
        else:
            # Basic audio detection
            audio_level = np.mean(np.abs(recording))
            return "" if audio_level > 0.01 else ""

    except Exception:
        return ""


if __name__ == "__main__":
    while True:
        SpeechRecognition()
