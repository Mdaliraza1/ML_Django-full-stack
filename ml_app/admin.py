from django.contrib import admin
from .models import Dataset, MLModel, Prediction


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ['name', 'uploaded_at', 'description']
    list_filter = ['uploaded_at']
    search_fields = ['name', 'description']
    readonly_fields = ['uploaded_at']


@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_type', 'algorithm', 'dataset', 'accuracy', 'created_at']
    list_filter = ['model_type', 'algorithm', 'created_at']
    search_fields = ['name', 'dataset__name']
    readonly_fields = ['created_at', 'accuracy']


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ['model', 'created_at']
    list_filter = ['created_at', 'model__model_type']
    search_fields = ['model__name']
    readonly_fields = ['created_at']