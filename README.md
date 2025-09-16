# Django ML Project

A complete Django-based machine learning platform with Bootstrap frontend that allows users to upload CSV files, train machine learning models, and make predictions.

## Features

- **CSV File Upload**: Upload and manage CSV datasets
- **Data Visualization**: Automatic data analysis with correlation heatmaps, distributions, and statistical plots
- **Multiple ML Algorithms**: Support for classification, regression, and clustering algorithms
- **Model Training**: Train models with various algorithms (Random Forest, SVM, Linear/Logistic Regression, K-Means)
- **Predictions**: Make predictions using trained models
- **Bootstrap UI**: Modern, responsive user interface
- **Data Management**: View dataset statistics, missing values, and column information

## Supported Algorithms

### Classification
- Random Forest Classifier
- Logistic Regression
- Support Vector Machine (SVM)

### Regression
- Random Forest Regressor
- Linear Regression
- Support Vector Regression (SVR)

### Clustering
- K-Means Clustering

## Installation

1. **Clone or download the project**
   ```bash
   cd django_ml_project
   ```

2. **Configure database settings**
   - Edit `settings.ini` with your database credentials
   - For PostgreSQL: Update database section with your credentials
   - For SQLite (development): Use the SQLite configuration in `settings.ini`
   - See `DATABASE_SETUP.md` for detailed instructions

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`

## Usage

### 1. Upload a Dataset
- Click "Upload Dataset" on the home page
- Provide a name and description for your dataset
- Upload a CSV file (max 10MB)
- The system will automatically analyze the data

### 2. View Dataset Details
- Click on any dataset to view detailed information
- See data statistics, column information, and missing values
- Use the "Visualize" button to see data analysis charts

### 3. Create a Model
- From the dataset detail page, click "Create Model"
- Choose the model type (Classification, Regression, or Clustering)
- Select an algorithm
- Choose the target column (what you want to predict)
- Click "Train Model" to start training

### 4. Make Predictions
- Once your model is trained, click "Make Prediction"
- Enter values for all required features
- Get instant predictions from your trained model

## Sample Data

The project includes two sample CSV files:
- `sample_data.csv`: Loan approval dataset (classification)
- `sample_house_prices.csv`: House prices dataset (regression)

## Project Structure

```
django_ml_project/
├── django_ml_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── ml_app/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── templates/
│       └── ml_app/
│           ├── base.html
│           ├── home.html
│           ├── upload_dataset.html
│           ├── dataset_detail.html
│           ├── create_model.html
│           ├── model_detail.html
│           ├── make_prediction.html
│           └── visualize_data.html
├── manage.py
├── requirements.txt
├── sample_data.csv
├── sample_house_prices.csv
└── README.md
```

## Technical Details

- **Backend**: Django 5.0.7
- **Frontend**: Bootstrap 5.3.0
- **ML Libraries**: scikit-learn, pandas, numpy
- **Visualization**: matplotlib, seaborn
- **Database**: SQLite (default)

## Requirements

- Python 3.8+
- Django 5.0.7
- pandas 2.1.4
- numpy 1.24.3
- scikit-learn 1.3.2
- matplotlib 3.7.2
- seaborn 0.12.2

## Troubleshooting

1. **Import Error**: Make sure all dependencies are installed
2. **File Upload Issues**: Check file size (max 10MB) and format (CSV only)
3. **Model Training Errors**: Ensure your target column has appropriate data types
4. **Visualization Issues**: Some datasets may not generate charts if they lack numeric columns

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.
