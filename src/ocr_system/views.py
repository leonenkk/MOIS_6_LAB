from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Image, RecognitionResult
from .forms import ImageUploadForm
from .actors import OperatorActor, AnalystActor


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'ocr_system/welcome.html')

    if request.user.role == 'analyst':
        return redirect('analyst_dashboard')
    else:
        return redirect('operator_dashboard')



@login_required
def operator_dashboard(request):
    operator = OperatorActor(request.user)

    images = operator.viewResults()

    return render(request, 'ocr_system/operator_dashboard.html', {'images': images})

@login_required
def upload_image(request):
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image_obj = form.save(commit=False)
            image_obj.owner = request.user

            operator = OperatorActor(request.user)
            operator.uploadImage(image_obj)

            operator.processImage(image_obj.id)

            return redirect('operator_dashboard')
    else:
        form = ImageUploadForm()

    return render(request, 'ocr_system/upload.html', {'form': form})

@login_required
def result_detail(request, result_id):
    operator = OperatorActor(request.user)
    result = operator.viewResults(resultId=result_id)

    return render(request, 'ocr_system/result_detail.html', {'result': result})


@login_required
def analyst_dashboard(request):
    if request.user.role != 'analyst' and not request.user.is_superuser:
        return redirect('home')

    actor = AnalystActor(request.user)
    report_data = actor.generateReport()

    return render(request, 'ocr_system/analyst_dashboard.html', {'report': report_data})