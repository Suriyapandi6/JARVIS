from kokoro import KPipeline
import sounddevice as sd
import numpy as np


class JarvisVoice:

    def __init__(self):

        print("Initializing JARVIS voice...")

        self.pipeline = KPipeline(
            lang_code="a"
        )

        self.voice = "am_adam"
        self.speed = 1.08
        self.sample_rate = 24000

        print("JARVIS voice ready.")


    def speak(self, text):

        if not text or not text.strip():
            return

        text = text.strip()

        try:

            # Generate Kokoro speech
            generator = self.pipeline(
                text,
                voice=self.voice,
                speed=self.speed
            )

            # -------------------------------------------------
            # CONTINUOUS AUDIO STREAM
            # -------------------------------------------------

            with sd.OutputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32"
            ) as stream:

                for gs, ps, audio in generator:

                    if audio is None:
                        continue

                    audio = np.asarray(
                        audio,
                        dtype=np.float32
                    )

                    if audio.size == 0:
                        continue

                    # Make sure audio is mono
                    if audio.ndim > 1:
                        audio = audio.flatten()

                    # Send audio directly to the
                    # continuously running speaker stream
                    stream.write(audio)


        except Exception as e:

            print(
                "Kokoro TTS error:",
                e
            )

            try:
                sd.stop()
            except:
                pass