import os
import pytesseract
from PIL import Image as PilImage, ImageOps, ImageFilter
from django.conf import settings
from .models import Image, ProcessedImage, RecognizedText, RecognitionResult, Report
from .repositories import ImageRepository, ResultRepository


class ImageStorageSubsystem:
    def __init__(self):
        self.imageRepository = ImageRepository()

    def storeImage(self, image_obj):
        self.imageRepository.save(image_obj)
        return image_obj.id

    def retrieveImage(self, imageId):
        return self.imageRepository.findById(imageId)


class PreprocessingSubsystem:

    def preprocessImage(self, image_obj):

        full_path = image_obj.image_file.path

        with PilImage.open(full_path) as img:
            processing_steps = []

            img = ImageOps.grayscale(img)
            processing_steps.append("Grayscale conversion")

            img = img.filter(ImageFilter.MedianFilter(size=3))
            processing_steps.append("Noise removal (Median Filter)")

            fn = lambda x: 0 if x < 128 else 255
            img = img.convert('L').point(fn, mode='1')
            processing_steps.append("Binarization")

            processed_filename = f"processed_{os.path.basename(full_path)}"
            processed_path = os.path.join(settings.MEDIA_ROOT, 'processed', processed_filename)

            os.makedirs(os.path.dirname(processed_path), exist_ok=True)
            img.save(processed_path)
            processed_img_obj = ProcessedImage.objects.create(
                originalImage=image_obj,
                processed_file=f"processed/{processed_filename}",
                processingSteps=processing_steps,
                quality=0.95
            )

            return processed_img_obj



class OCREngine:

    def __init__(self):
        self.engineId = "Tesseract-v5"

    def recognize(self, image_path):
        try:
            text = pytesseract.image_to_string(PilImage.open(image_path), lang='rus+eng')
            return text
        except Exception as e:
            print(f"OCR Error: {e}")
            return ""

    def getConfidence(self):
        return 0.88


class OCRSubsystem:
    def __init__(self):
        self.engine = OCREngine()
        self.resultRepository = ResultRepository()

    def recognizeText(self, processed_image_obj):

        import time
        start_time = time.time()

        full_path = processed_image_obj.processed_file.path
        text_content = self.engine.recognize(full_path)

        end_time = time.time()
        duration = end_time - start_time

        rec_text = RecognizedText.objects.create(
            content=text_content if text_content else "[Текст не распознан]",
            confidence=self.engine.getConfidence(),
            language='rus+eng'
        )

        result = RecognitionResult.objects.create(
            image=processed_image_obj.originalImage,
            recognizedText=rec_text,
            processingTime=round(duration, 3),
            status='Success' if text_content else 'Failed'
        )

        image_main = processed_image_obj.originalImage
        image_main.status = 'completed'
        image_main.save()

        return result


class AnalyticsSubsystem:

    def getStatistics(self):
        total_images = Image.objects.count()
        results = RecognitionResult.objects.all()
        processed_count = results.count()

        avg_confidence = 0.0
        if processed_count > 0:
            total_conf = sum([res.recognizedText.confidence for res in results])
            avg_confidence = round(total_conf / processed_count, 2)

        return {
            "total_images": total_images,
            "processed_images": processed_count,
            "average_confidence": avg_confidence
        }

    def generateReport(self, user, params=None):
        stats = self.getStatistics()

        report_content = (
            f"Генеральный отчет системы OCR.\n"
            f"Дата формирования: {import_datetime().now()}\n"
            f"---------------------------\n"
            f"Всего загружено изображений: {stats['total_images']}\n"
            f"Успешно распознано: {stats['processed_images']}\n"
            f"Средняя точность распознавания (Confidence): {stats['average_confidence'] * 100}%\n"
        )

        report = Report.objects.create(
            title=f"Отчет производительности #{Report.objects.count() + 1}",
            author=user,
            content=report_content
        )

        return report


def import_datetime():
    from datetime import datetime
    return datetime