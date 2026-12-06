from __future__ import annotations

import re
import subprocess
import tempfile
import threading
from datetime import datetime
from pathlib import Path

import gradio as gr
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "audios_gerados"
OUTPUT_DIR.mkdir(exist_ok=True)

SAMPLE_RATE = 24000
MAX_TEXT_CHARS = 40000

VOICES = {
    "Alex (masculina)": "pm_alex",
    "Santa (masculina)": "pm_santa",
    "Dora (feminina)": "pf_dora",
}

_pipeline = None
_pipeline_lock = threading.Lock()


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        with _pipeline_lock:
            if _pipeline is None:
                _pipeline = KPipeline(lang_code="p")
    return _pipeline


def make_filename(title: str) -> str:
    cleaned = re.sub(r"[^\w -]", "", (title or "").strip(), flags=re.UNICODE)
    cleaned = re.sub(r"\s+", "-", cleaned).strip("-_")
    return (cleaned[:50] or "narracao-ambiente-feliz").lower()


def create_mp3(script: str, title: str, voice_label: str, speed: float, progress=gr.Progress()):
    script = (script or "").strip()
    if not script:
        raise gr.Error("Cole o roteiro antes de gerar.")
    if len(script) > MAX_TEXT_CHARS:
        raise gr.Error(f"O roteiro excede {MAX_TEXT_CHARS:,} caracteres. Divida em partes.")

    voice_id = VOICES.get(voice_label)
    if not voice_id:
        raise gr.Error("Escolha uma voz válida.")

    stem = f"{make_filename(title)}_{datetime.now():%Y%m%d_%H%M%S}"
    mp3_path = OUTPUT_DIR / f"{stem}.mp3"

    temp = tempfile.NamedTemporaryFile(
        prefix="ambiente_feliz_", suffix=".wav", dir=OUTPUT_DIR, delete=False
    )
    wav_path = Path(temp.name)
    temp.close()

    try:
        progress(0.05, desc="Carregando o modelo de voz...")
        pipeline = get_pipeline()

        progress(0.15, desc="Gerando a narração...")
        chunks_written = 0
        with sf.SoundFile(
            str(wav_path), mode="w", samplerate=SAMPLE_RATE,
            channels=1, subtype="PCM_16"
        ) as wav:
            for _graphemes, _phonemes, audio in pipeline(
                script, voice=voice_id, speed=float(speed), split_pattern=r"\n+"
            ):
                if audio is None:
                    continue
                if hasattr(audio, "detach"):
                    samples = audio.detach().cpu().numpy()
                else:
                    samples = np.asarray(audio)
                samples = np.asarray(samples, dtype=np.float32).reshape(-1)
                if samples.size == 0:
                    continue
                if chunks_written:
                    wav.write(np.zeros(int(SAMPLE_RATE * 0.10), dtype=np.float32))
                wav.write(samples)
                chunks_written += 1

        if chunks_written == 0:
            raise RuntimeError("O modelo não gerou áudio. Tente outro texto.")

        progress(0.88, desc="Convertendo para MP3...")
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        result = subprocess.run(
            [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(wav_path), "-codec:a", "libmp3lame",
                "-q:a", "2", str(mp3_path)
            ],
            capture_output=True, text=True, check=False
        )
        if result.returncode != 0 or not mp3_path.exists():
            raise RuntimeError((result.stderr or "Falha ao converter para MP3.")[-1000:])

        size_mb = mp3_path.stat().st_size / (1024 * 1024)
        progress(1.0, desc="Concluído!")
        message = (
            f"### MP3 pronto!\n"
            f"Arquivo: **{mp3_path.name}** · {size_mb:.2f} MB\n\n"
            f"Uma cópia também foi salva na pasta audios_gerados."
        )
        return str(mp3_path), str(mp3_path), message

    except gr.Error:
        raise
    except Exception as exc:
        details = str(exc)
        if "espeak" in details.lower() or "phonem" in details.lower():
            details += (
                "\n\nConfira se o eSpeak NG está instalado. No Windows, "
                "instale pelo link oficial indicado no README e reinicie o terminal."
            )
        raise gr.Error(f"Não foi possível gerar o áudio: {details}") from exc
    finally:
        try:
            wav_path.unlink(missing_ok=True)
        except OSError:
            pass


with gr.Blocks(title="Ambiente Feliz | Gerador de Narração") as demo:
    gr.Markdown(
        """
        # 🎙️ AMBIENTE FELIZ
        ### Gerador de narrações em português brasileiro

        Cole seu roteiro, escolha uma voz e gere o MP3 no próprio computador.
        O texto é processado localmente e não é enviado a um serviço de narração.
        """
    )

    with gr.Row():
        title = gr.Textbox(
            label="Nome do arquivo",
            placeholder="Ex.: capítulo 01",
            scale=3,
        )
        voice = gr.Dropdown(
            choices=list(VOICES.keys()),
            value="Alex (masculina)",
            label="Voz brasileira",
            scale=2,
        )

    script = gr.Textbox(
        label="Roteiro",
        placeholder="Cole aqui o texto completo da narração...",
        lines=16,
        max_lines=30,
    )
    speed = gr.Slider(
        minimum=0.85, maximum=1.15, value=1.0, step=0.05,
        label="Velocidade da fala",
    )
    button = gr.Button("GERAR MP3", variant="primary", size="lg")
    preview = gr.Audio(label="Prévia", type="filepath")
    download = gr.File(label="Baixar arquivo MP3")
    status = gr.Markdown()

    button.click(
        fn=create_mp3,
        inputs=[script, title, voice, speed],
        outputs=[preview, download, status],
        api_name="gerar_mp3",
    )

    gr.Markdown(
        """
        ---
        Vozes brasileiras: Alex, Santa e Dora (Kokoro).
        A primeira execução baixa/carrega o modelo e pode demorar mais.
        """
    )

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(
        server_name="127.0.0.1",
        server_port=7860,
        inbrowser=True,
        share=False,
        show_error=True,
    )
