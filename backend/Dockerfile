from python:3.12-slim

WORKDIR /app

# ffmpeg dibutuhkan pipeline konversi audio (services/audio.py).
# libgomp1 dibutuhkan faiss-cpu (OpenMP runtime).
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# torch/torchaudio versi CPU dulu (index resmi PyTorch) supaya image tidak
# membawa wheel CUDA; sisanya dari requirements.txt.
RUN pip install --no-cache-dir torch torchaudio --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
