from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_dataset, name='upload_dataset'),
    path('dataset/<int:dataset_id>/', views.dataset_detail, name='dataset_detail'),
    path('dataset/<int:dataset_id>/visualize/', views.visualize_data, name='visualize_data'),
    path('dataset/<int:dataset_id>/create-model/', views.create_model, name='create_model'),
    path('model/<int:model_id>/', views.model_detail, name='model_detail'),
    path('model/<int:model_id>/predict/', views.make_prediction, name='make_prediction'),
]
