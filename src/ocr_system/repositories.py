from .models import Image, RecognitionResult


class ImageRepository:
    def save(self, image_obj):
        image_obj.save()

    def findById(self, imageId):
        return Image.objects.filter(pk=imageId).first()

    def findAll(self):
        return Image.objects.all()

    def update(self, image_obj):
        image_obj.save()


class ResultRepository:

    def save(self, result_obj):
        result_obj.save()

    def findById(self, resultId):
        return RecognitionResult.objects.filter(pk=resultId).first()

    def findByImageId(self, imageId):
        return RecognitionResult.objects.filter(image__id=imageId)