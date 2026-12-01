import os, asyncio
from config import AI_MODEL
async def ask_ai(prompt):
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY belum diatur")
    from openai import OpenAI
    def run():
        client = OpenAI()
        response = client.responses.create(model=AI_MODEL, input=[
            {"role":"system","content":"Anda adalah asisten NBV. Jawab dalam bahasa Indonesia yang jelas, aman, dan jujur tentang keterbatasan."},
            {"role":"user","content":prompt}
        ])
        return response.output_text
    return await asyncio.to_thread(run)

async def edit_image(image_bytes, instruction):
    raise NotImplementedError("Integrasi edit gambar belum disertakan; endpoint/model gambar dan biaya API perlu dipilih.")

async def summarize_video(video_bytes, instruction):
    raise NotImplementedError("Analisis video memerlukan layanan video/transkripsi tambahan.")
