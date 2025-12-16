from .models import User
from .subsystems import ImageStorageSubsystem, PreprocessingSubsystem, OCRSubsystem, AnalyticsSubsystem


class OperatorActor:
    def __init__(self, user: User):
        self.user = user
        self.storage = ImageStorageSubsystem()
        self.preprocessor = PreprocessingSubsystem()
        self.ocr = OCRSubsystem()
        self.repository = self.storage.imageRepository

    def uploadImage(self, image_obj):

        return self.storage.storeImage(image_obj)

    def processImage(self, imageId):

        image_obj = self.storage.retrieveImage(imageId)
        if not image_obj:
            return None
        image_obj.status = 'processing'
        image_obj.save()
        processed_img = self.preprocessor.preprocessImage(image_obj)

        result = self.ocr.recognizeText(processed_img)

        return result

    def viewResults(self, resultId=None):
        if resultId:
            return self.ocr.resultRepository.findById(resultId)
        else:
            return self.user.images.all().order_by('-uploadDate')


class AnalystActor:
    def __init__(self, user: User):
        self.user = user
        self.analytics_subsystem = AnalyticsSubsystem()

    def analyzeContent(self, textId):
        pass

    def generateReport(self, params=None):
        from .models import RecognitionResult
        results = RecognitionResult.objects.all()

        stats = {
            "total_processed": results.count(),
            "average_confidence": 0.0,
            "details": results
        }

        if stats["total_processed"] > 0:
            total_conf = sum([r.recognizedText.confidence for r in results])
            stats["average_confidence"] = round(total_conf / stats["total_processed"], 2)

        return stats