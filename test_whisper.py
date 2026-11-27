from faster_whisper import WhisperModel
import speech_recognition as sr

print("Loading Whisper...")

model = WhisperModel(
    "base.en",
    device="cuda",
    compute_type="float16"
)

print("Whisper loaded.")

recognizer = sr.Recognizer()

with sr.Microphone() as source:

    print("Speak something...")

    recognizer.adjust_for_ambient_noise(
        source,
        duration=0.5
    )

    audio = recognizer.listen(source)

print("Processing...")

# Convert microphone audio to raw WAV data
wav_data = audio.get_wav_data()

segments, info = model.transcribe(
    wav_data,
    beam_size=5
)

text = ""

for segment in segments:
    text += segment.text

print("\nYou said:")
print(text)