from kokoro import KPipeline
import soundfile as sf
import numpy as np

pipeline = KPipeline(lang_code="a")

text = """
Good evening, sir.

All systems are online and functioning normally.

How may I assist you?
"""

generator = pipeline(
    text,
    voice="am_adam",
    speed=1.08
)

# Collect all generated audio chunks
audio_chunks = []

for gs, ps, audio in generator:
    audio_chunks.append(audio)

# Combine all chunks into one audio file
full_audio = np.concatenate(audio_chunks)

sf.write("jarvis_test.wav", full_audio, 24000)

print("Voice generated successfully.")
print("Saved as jarvis_test.wav")