import os
import asyncio
from config import AI_MODEL

async def ask_ai(prompt):
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("API key belum diatur")

    from openai import OpenAI

    def run():
        client = OpenAI()
        response = client.responses.create(
            model=AI_MODEL,
            input=[
                {
                    "role": "system",
                    "content": "Kamu adalah asisten NBV. Jawab dalam bahasa Indonesia."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        return response.output_text

    return await asyncio.to_thread(run)

async def edit_image(image_bytes, instruction):
    raise NotImplementedError("API edit gambar belum diaktifkan.")

async def summarize_video(video_bytes, instruction):
    raise NotImplementedError("API analisis video belum diaktifkan.")
