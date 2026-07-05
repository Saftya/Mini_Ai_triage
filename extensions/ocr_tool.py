"""Extension 5: Deepseek OCR Incident Creator.

Goal: POST /triage-from-image
    image/document -> OCR -> extracted text -> /triage flow

Integration points:
    - app/main.py: implement the /triage-from-image endpoint:
        text = extract_text_from_image(file)
        then reuse run_triage(text) -> save -> return.
    - (Optional) save the original file to MinIO (Extension 7).

Hint: use the Alem Plus / AI Plus OCR endpoint (OpenAI-compatible) or
the Deepseek OCR API. Read the image bytes and send them as the prompt payload.
"""
from fastapi import UploadFile


def extract_text_from_image(file: UploadFile) -> str:  # TODO(student)
    """Read an uploaded image and return the recognized text."""
    raise NotImplementedError("Extension 5: OCR not implemented yet")
