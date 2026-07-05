"""Extension 6: Speech-to-text Ticket Creator.

Goal: POST /triage-from-audio
    audio file -> speech-to-text -> text -> /triage flow

Integration points:
    - app/main.py: implement the /triage-from-audio endpoint:
        text = transcribe_audio(file)
        then reuse run_triage(text) -> save -> return.

Hint: use the Alem Plus Speech-to-text (incl. Kazakh) API or Whisper-style endpoint.
"""
from fastapi import UploadFile


def transcribe_audio(file: UploadFile) -> str:  # TODO(student)
    """Read an uploaded audio file and return the transcribed text."""
    raise NotImplementedError("Extension 6: Speech-to-text not implemented yet")
