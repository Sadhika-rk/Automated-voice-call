"""
One-time setup script: download required ML models.

Run this ONCE after installing requirements:
    python setup_models.py

What it does:
1. Downloads the spaCy English model (en_core_web_sm).
2. Verifies that openai-whisper can be imported and that the configured
   model weights can be downloaded.

This can take several minutes depending on your connection speed.
"""

import sys


def download_spacy_model():
    print("⬇️  Downloading spaCy model (en_core_web_sm) …")
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
        check=False,
    )
    if result.returncode == 0:
        print("✅ spaCy model downloaded successfully.")
    else:
        print("❌ Failed to download spaCy model. Try manually:")
        print("   python -m spacy download en_core_web_sm")


def verify_whisper():
    print("\n⬇️  Verifying Whisper installation …")
    try:
        import whisper
        from app.config.settings import settings

        print(f"   Loading model '{settings.WHISPER_MODEL}' — this may download model weights …")
        model = whisper.load_model(settings.WHISPER_MODEL, device=settings.WHISPER_DEVICE)
        print(f"✅ Whisper '{settings.WHISPER_MODEL}' model loaded successfully.")
        del model
    except ImportError:
        print("❌ openai-whisper is not installed. Run:  pip install openai-whisper")
    except Exception as e:
        print(f"❌ Whisper verification failed: {e}")


if __name__ == "__main__":
    import os, sys
    # Make sure the speech_nlp package root is on sys.path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    download_spacy_model()
    verify_whisper()
    print("\n🎉 Setup complete. Run the service with:  python main.py")
