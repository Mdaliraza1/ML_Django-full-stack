from django import forms
from .models import Dataset, MLModel


class DatasetUploadForm(forms.ModelForm):
    class Meta:
        model = Dataset
        fields = ['name', 'file', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.csv'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MLModelForm(forms.ModelForm):
    class Meta:
        model = MLModel
        fields = ['name', 'model_type', 'algorithm']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'model_type': forms.Select(attrs={'class': 'form-control'}),
            'algorithm': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial empty choices for algorithm - will be populated by JavaScript
        self.fields['algorithm'].choices = [('', 'Select algorithm...')]
        self.fields['algorithm'].widget.attrs.update({'id': 'id_algorithm'})


class PredictionForm(forms.Form):
    def __init__(self, model, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.model = model
        # This will be populated dynamically based on the model's training data
