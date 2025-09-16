from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import pandas as pd
import numpy as np
import json
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC, SVR
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
from sklearn.preprocessing import LabelEncoder, StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

from .models import Dataset, MLModel, Prediction
from .forms import DatasetUploadForm, MLModelForm, PredictionForm


def home(request):
    datasets = Dataset.objects.all()
    models = MLModel.objects.all()
    return render(request, 'ml_app/home.html', {
        'datasets': datasets,
        'models': models
    })


def upload_dataset(request):
    if request.method == 'POST':
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save()
            messages.success(request, f'Dataset "{dataset.name}" uploaded successfully!')
            return redirect('dataset_detail', dataset_id=dataset.id)
    else:
        form = DatasetUploadForm()
    
    return render(request, 'ml_app/upload_dataset.html', {'form': form})


def dataset_detail(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    try:
        # Read and display basic info about the dataset
        df = pd.read_csv(dataset.file.path)
        
        # Data cleaning preview (same as in model training)
        id_columns = [col for col in df.columns if col.lower() in ['id', 'index', 'idx', 'key', 'pk']]
        feature_columns = [col for col in df.columns if col not in id_columns]
        
        # Show missing values before and after cleaning
        missing_before = df[feature_columns].isnull().sum().sum()
        
        # Apply same cleaning as in model training
        df_cleaned = df.copy()
        for col in feature_columns:
            if df_cleaned[col].dtype in ['int64', 'float64']:
                df_cleaned[col].fillna(df_cleaned[col].median(), inplace=True)
            else:
                df_cleaned[col].fillna(df_cleaned[col].mode()[0] if not df_cleaned[col].mode().empty else 'Unknown', inplace=True)
        
        missing_after = df_cleaned[feature_columns].isnull().sum().sum()
        
        info = {
            'shape': df.shape,
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.to_dict(),
            'head': df.head().to_html(classes='table table-striped'),
            'describe': df.describe().to_html(classes='table table-striped'),
            'missing_values': df.isnull().sum().to_dict(),
            'missing_before_cleaning': missing_before,
            'missing_after_cleaning': missing_after,
            'feature_columns': feature_columns,
            'id_columns': id_columns,
            'duplicates': df.duplicated().sum(),
        }
    except Exception as e:
        info = {'error': str(e)}
    
    return render(request, 'ml_app/dataset_detail.html', {
        'dataset': dataset,
        'info': info
    })


def create_model(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    if request.method == 'POST':
        form = MLModelForm(request.POST)
        if form.is_valid():
            model = form.save(commit=False)
            model.dataset = dataset
            
            # Train the model
            try:
                df = pd.read_csv(dataset.file.path)
                
                # Get target column from request
                target_column = request.POST.get('target_column')
                if not target_column:
                    messages.error(request, 'Please select a target column')
                    return render(request, 'ml_app/create_model.html', {
                        'form': form,
                        'dataset': dataset,
                        'columns': df.columns.tolist()
                    })
                
                # Step 1: Data Cleaning and Preprocessing
                print("Step 1: Data Cleaning...")
                
                # Remove common ID column names
                id_columns = [col for col in df.columns if col.lower() in ['id', 'index', 'idx', 'key', 'pk']]
                feature_columns = [col for col in df.columns if col != target_column and col not in id_columns]
                
                # Handle missing values
                print(f"Missing values before cleaning: {df[feature_columns + [target_column]].isnull().sum().sum()}")
                
                # For numeric columns: fill with median
                for col in feature_columns:
                    if df[col].dtype in ['int64', 'float64']:
                        df[col].fillna(df[col].median(), inplace=True)
                    else:
                        # For categorical columns: fill with mode
                        df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'Unknown', inplace=True)
                
                # Handle target column missing values
                if df[target_column].dtype in ['int64', 'float64']:
                    df[target_column].fillna(df[target_column].median(), inplace=True)
                else:
                    df[target_column].fillna(df[target_column].mode()[0] if not df[target_column].mode().empty else 'Unknown', inplace=True)
                
                print(f"Missing values after cleaning: {df[feature_columns + [target_column]].isnull().sum().sum()}")
                
                # Step 2: Feature Engineering
                print("Step 2: Feature Engineering...")
                
                # Remove duplicate rows
                initial_rows = len(df)
                df = df.drop_duplicates()
                print(f"Removed {initial_rows - len(df)} duplicate rows")
                
                # Remove rows with all NaN values
                df = df.dropna(how='all')
                
                # Handle outliers for numeric columns (using IQR method)
                for col in feature_columns:
                    if df[col].dtype in ['int64', 'float64']:
                        Q1 = df[col].quantile(0.25)
                        Q3 = df[col].quantile(0.75)
                        IQR = Q3 - Q1
                        lower_bound = Q1 - 1.5 * IQR
                        upper_bound = Q3 + 1.5 * IQR
                        
                        # Cap outliers instead of removing them
                        df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
                
                # Step 3: Prepare features and target
                print("Step 3: Preparing features and target...")
                X = df[feature_columns].copy()
                y = df[target_column].copy()
                
                print(f"Final dataset shape: {X.shape}")
                print(f"Target distribution:\n{y.value_counts()}")
                print(f"Feature columns: {feature_columns}")
                print(f"X sample values:\n{X.head()}")
                print(f"y sample values:\n{y.head()}")
                
                # Handle categorical variables
                le = LabelEncoder()
                for col in X.select_dtypes(include=['object']).columns:
                    X[col] = le.fit_transform(X[col].astype(str))
                
                print(f"After encoding - X dtypes: {X.dtypes}")
                print(f"After encoding - X sample:\n{X.head()}")
                
                # Store label encoder for target column to decode predictions later
                target_encoder = None
                if model.model_type != 'clustering':
                    target_encoder = LabelEncoder()
                    y = target_encoder.fit_transform(y.astype(str))
                    print(f"Target encoder classes: {target_encoder.classes_}")
                    print(f"Encoded y sample: {y[:10]}")
                
                # Split data
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                
                # Scale features
                scaler = StandardScaler()
                X_train_scaled = scaler.fit_transform(X_train)
                X_test_scaled = scaler.transform(X_test)
                
                # Train model based on algorithm
                if model.algorithm == 'random_forest':
                    if model.model_type == 'classification':
                        ml_model = RandomForestClassifier(n_estimators=100, random_state=42)
                    elif model.model_type == 'regression':
                        ml_model = RandomForestRegressor(n_estimators=100, random_state=42)
                elif model.algorithm == 'logistic_regression':
                    ml_model = LogisticRegression(random_state=42)
                elif model.algorithm == 'linear_regression':
                    ml_model = LinearRegression()
                elif model.algorithm == 'svm':
                    if model.model_type == 'classification':
                        ml_model = SVC(random_state=42)
                    else:
                        ml_model = SVR()
                elif model.algorithm == 'kmeans':
                    ml_model = KMeans(n_clusters=3, random_state=42)
                
                # Train the model
                if model.model_type == 'clustering':
                    ml_model.fit(X_train_scaled)
                    predictions = ml_model.predict(X_test_scaled)
                    model.accuracy = None  # Clustering doesn't have accuracy
                else:
                    ml_model.fit(X_train_scaled, y_train)
                    predictions = ml_model.predict(X_test_scaled)
                    
                    if model.model_type == 'classification':
                        model.accuracy = accuracy_score(y_test, predictions) * 100
                    else:
                        model.accuracy = (1 - (mean_squared_error(y_test, predictions) / np.var(y_test))) * 100
                
                # Save the trained model
                model_bytes = pickle.dumps(ml_model)
                model.model_file.save(f'{model.name}_model.pkl', ContentFile(model_bytes))
                
                # Save scaler and target encoder
                scaler_bytes = pickle.dumps(scaler)
                target_encoder_bytes = None
                if target_encoder:
                    target_encoder_bytes = base64.b64encode(pickle.dumps(target_encoder)).decode('utf-8')
                
                model.parameters = {
                    'target_column': target_column,
                    'scaler': base64.b64encode(scaler_bytes).decode('utf-8'),
                    'feature_columns': feature_columns,
                    'target_encoder': target_encoder_bytes
                }
                
                model.save()
                messages.success(request, f'Model "{model.name}" trained successfully!')
                return redirect('model_detail', model_id=model.id)
                
            except Exception as e:
                messages.error(request, f'Error training model: {str(e)}')
    
    else:
        form = MLModelForm()
        try:
            df = pd.read_csv(dataset.file.path)
            columns = df.columns.tolist()
        except:
            columns = []
    
    return render(request, 'ml_app/create_model.html', {
        'form': form,
        'dataset': dataset,
        'columns': columns
    })


def model_detail(request, model_id):
    model = get_object_or_404(MLModel, id=model_id)
    predictions = Prediction.objects.filter(model=model).order_by('-created_at')[:10]
    
    return render(request, 'ml_app/model_detail.html', {
        'model': model,
        'predictions': predictions
    })


def make_prediction(request, model_id):
    model = get_object_or_404(MLModel, id=model_id)
    
    if request.method == 'POST':
        try:
            # Load the trained model
            with open(model.model_file.path, 'rb') as f:
                ml_model = pickle.load(f)
            
            # Load scaler
            scaler = pickle.loads(base64.b64decode(model.parameters['scaler']))
            
            # Get input data from form
            input_data = {}
            for col in model.parameters['feature_columns']:
                value = request.POST.get(col)
                if value:
                    input_data[col] = value
            
            # Convert to DataFrame and preprocess
            df_input = pd.DataFrame([input_data])
            
            # Convert numeric columns to proper data types
            for col in df_input.columns:
                if col in model.parameters['feature_columns']:
                    # Try to convert to numeric first
                    try:
                        df_input[col] = pd.to_numeric(df_input[col])
                    except:
                        # If conversion fails, keep as string for categorical encoding
                        pass
            
            # Handle categorical variables using the same method as training
            for col in df_input.select_dtypes(include=['object']).columns:
                if col in model.parameters['feature_columns']:
                    # Use the same encoding method as in training
                    df_input[col] = pd.Categorical(df_input[col]).codes
            
            # Ensure all columns are numeric for scaling
            for col in df_input.columns:
                if col in model.parameters['feature_columns']:
                    df_input[col] = pd.to_numeric(df_input[col], errors='coerce')
            
            # Fill any NaN values that might have been created
            df_input = df_input.fillna(0)
            
            # Scale the input
            input_scaled = scaler.transform(df_input)
            
            # Debug information
            print(f"Input data: {input_data}")
            print(f"DataFrame shape: {df_input.shape}")
            print(f"DataFrame dtypes: {df_input.dtypes}")
            print(f"DataFrame values: {df_input.values}")
            print(f"Scaled input: {input_scaled}")
            
            # Make prediction
            prediction = ml_model.predict(input_scaled)
            print(f"Raw prediction: {prediction}")
            
            # Decode prediction back to original class names if target encoder exists
            prediction_result = prediction.tolist()
            if model.parameters.get('target_encoder'):
                try:
                    target_encoder = pickle.loads(base64.b64decode(model.parameters['target_encoder']))
                    prediction_result = target_encoder.inverse_transform(prediction).tolist()
                    print(f"Decoded prediction: {prediction_result}")
                except Exception as e:
                    print(f"Decoding error: {e}")
                    pass  # If decoding fails, use numeric prediction
            
            # Save prediction
            Prediction.objects.create(
                model=model,
                input_data=input_data,
                prediction={'result': prediction_result}
            )
            
            messages.success(request, f'Prediction made successfully!')
            return redirect('model_detail', model_id=model.id)
            
        except Exception as e:
            messages.error(request, f'Error making prediction: {str(e)}')
    
    # Get feature columns for the form
    feature_columns = model.parameters.get('feature_columns', [])
    
    return render(request, 'ml_app/make_prediction.html', {
        'model': model,
        'feature_columns': feature_columns
    })


def visualize_data(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    try:
        df = pd.read_csv(dataset.file.path)
        
        # Create visualizations
        plt.figure(figsize=(15, 10))
        
        # Correlation heatmap
        plt.subplot(2, 2, 1)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            sns.heatmap(df[numeric_cols].corr(), annot=True, cmap='coolwarm')
            plt.title('Correlation Heatmap')
        
        # Distribution of numeric columns
        plt.subplot(2, 2, 2)
        if len(numeric_cols) > 0:
            df[numeric_cols[0]].hist()
            plt.title(f'Distribution of {numeric_cols[0]}')
        
        # Box plot for numeric columns
        plt.subplot(2, 2, 3)
        if len(numeric_cols) > 0:
            df[numeric_cols].boxplot()
            plt.title('Box Plot of Numeric Columns')
        
        # Missing values
        plt.subplot(2, 2, 4)
        missing_data = df.isnull().sum()
        missing_data = missing_data[missing_data > 0]
        if len(missing_data) > 0:
            missing_data.plot(kind='bar')
            plt.title('Missing Values')
        else:
            plt.text(0.5, 0.5, 'No Missing Values', ha='center', va='center')
            plt.title('Missing Values')
        
        plt.tight_layout()
        
        # Save plot to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        
        graphic = base64.b64encode(image_png)
        graphic = graphic.decode('utf-8')
        
        plt.close()
        
    except Exception as e:
        graphic = None
        messages.error(request, f'Error creating visualization: {str(e)}')
    
    return render(request, 'ml_app/visualize_data.html', {
        'dataset': dataset,
        'graphic': graphic
    })