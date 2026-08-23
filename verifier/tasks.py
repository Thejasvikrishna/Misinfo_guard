import os
import pytesseract
from celery import shared_task
from django.conf import settings
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


@shared_task
def process_claim_pipeline(claim_id):
    # --- Late imports to ensure Django ORM and .env are fully loaded ---
    from .models import Claim, Evidence, Verdict
    from .ai_engine import MisinfoEngine

    claim = Claim.objects.get(id=claim_id)
    claim.status = 'PROCESSING'
    claim.save()
    
    try:
        # Build a fresh engine per task to guarantee keys are loaded from .env
        engine = MisinfoEngine()

        # --------------------------------------------------------
        # STEP 1: OCR — extract text from image if claim is image
        # --------------------------------------------------------
        if hasattr(claim, 'image') and claim.image and not claim.claim_text:
            try:
                text_from_img = pytesseract.image_to_string(Image.open(claim.image.path))
                raw_text = text_from_img.strip()
                if raw_text:
                    # Clean the OCR text using the engine
                    cleaned_text = engine.clean_claim_text(raw_text)
                    claim.claim_text = cleaned_text
                    claim.save()
                    print(f"📷 OCR extracted and cleaned: {claim.claim_text[:80]}")
                else:
                    print("⚠️ OCR returned empty text")
            except Exception as e:
                print(f"❌ OCR ERROR: {str(e)}")

        if not claim.claim_text or not claim.claim_text.strip():
            print("❌ No claim text — aborting pipeline")
            claim.status = 'COMPLETED'
            claim.save()
            return

        # --------------------------------------------------------
        # STEP 2: Retrieve evidence (LOCAL + WEB)
        # --------------------------------------------------------
        evidence_list = engine.get_top_evidence(claim.claim_text, timeframe=claim.timeframe)
        print(f"📊 Total evidence pieces gathered: {len(evidence_list)}")

        # --------------------------------------------------------
        # STEP 3: Save evidence to DB
        # --------------------------------------------------------
        # Delete old evidence for this claim before saving fresh results
        Evidence.objects.filter(claim=claim).delete()

        for ev in evidence_list:
            text = ev.get('text', '').strip()
            source = ev.get('source', 'unknown')
            score = float(ev.get('score', 0.0))

            if not text:
                continue  # skip empty snippets

            # URLField requires a valid URL — normalise local_db source
            if not source.startswith('http'):
                source = 'https://local-knowledge-base.internal/' + source

            try:
                Evidence.objects.create(
                    claim=claim,
                    source_url=source,
                    text=text,
                    score=score,
                )
            except Exception as e:
                print(f"⚠️ Evidence save error: {e}")

        # --------------------------------------------------------
        # STEP 4: AI Judge
        # --------------------------------------------------------
        result = engine.call_ai_judge(claim.claim_text, evidence_list, timeframe=claim.timeframe)
        print(f"🧠 AI Result: {result}")

        # --------------------------------------------------------
        # STEP 5: Save Verdict
        # --------------------------------------------------------
        Verdict.objects.update_or_create(
            claim=claim,
            defaults={
                'stance': result.get('stance', 'UNVERIFIED'),
                'explanation': result.get('explanation', ''),
                'confidence': result.get('confidence', 0.0),
            }
        )

        claim.status = 'COMPLETED'
        claim.save()
        print("✅ --- Task Finished Successfully ---")

    except Exception as e:
        print(f"❌ Pipeline Error: {str(e)}")
        # Save error message to verdict details so UI handles it gracefully
        Verdict.objects.update_or_create(
            claim=claim,
            defaults={
                'stance': 'ERROR',
                'explanation': f"Pipeline failed: {str(e)}",
                'confidence': 0.0,
            }
        )
        claim.status = 'COMPLETED'
        claim.save()