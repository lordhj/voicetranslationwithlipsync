from app.core.jobs import update_job, load_job
from app.services.asr import run_asr
from app.services.translate import run_translation
from app.services.tts import run_tts
from app.services.lipsync import run_lipsync

def run_pipeline(job_id: str, target_language: str):
    try:
        update_job(job_id, stage="asr", status="running")
        text = run_asr(job_id)

        update_job(job_id, stage="translate")
        translated = run_translation(text, target_language)

        update_job(job_id, stage="tts")
        audio_path = run_tts(job_id, translated)

        update_job(job_id, stage="lipsync")
        run_lipsync(job_id, audio_path)

        update_job(job_id, stage="completed", status="completed")

    except Exception as e:
        update_job(job_id, status="failed", error=str(e))
