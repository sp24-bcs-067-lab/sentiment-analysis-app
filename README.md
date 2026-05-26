# Sentiment Analysis Web App

A professional, full-featured web application for real-time sentiment analysis using advanced AI and machine learning models.

## 🌟 Features

- **Advanced AI-Powered Sentiment Analysis**: Uses DistilBERT transformer model for accurate sentiment classification
- **Real-Time Processing**: Get instant sentiment analysis results
- **Beautiful UI**: Modern, responsive, and intuitive user interface
- **Confidence Scores**: See how confident the model is about its predictions
- **Batch Analysis**: Analyze up to 100 texts at once
- **Analysis History**: View and reuse your previous analyses
- **Statistics**: Track character count, word count, and analysis timestamps
- **Error Handling**: Comprehensive error handling and validation
- **Health Monitoring**: Real-time API health status monitoring
- **Mobile Responsive**: Works perfectly on all devices

## 🎯 Sentiment Categories

- **POSITIVE** 😊: The text expresses positive sentiment
- **NEGATIVE** 😞: The text expresses negative sentiment
- **NEUTRAL** 😐: The text is neutral

## 📋 Requirements

- Python 3.8 or higher
- pip package manager
- Virtual environment (recommended)

## 🚀 Installation & Setup

### 1. Clone or Download the Project

```bash
cd sentiment-analysis-app
```

### 2. Create Virtual Environment

#### On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

#### On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Flask: Web framework
- Transformers: Hugging Face NLP models
- PyTorch: Deep learning library
- NumPy: Numerical computing
- scikit-learn: Machine learning library

### 4. Run the Application

#### Method 1: Using Python directly
```bash
python run.py
```

#### Method 2: Using Flask CLI
```bash
flask run
```

#### Method 3: Using Gunicorn (Production)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 5. Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## 📖 How to Use

### Single Text Analysis

1. Enter or paste your text in the input field
2. Click the **"Analyze Sentiment"** button (or press Ctrl+Enter)
3. View the results including:
   - Sentiment classification (Positive/Negative/Neutral)
   - Confidence percentage
   - Visual confidence bar
   - Text statistics

### Batch Analysis

1. Navigate to the **"Batch Analysis"** section
2. Enter multiple texts, one per line
3. Click **"Batch Analyze"**
4. View results for all texts instantly

### View History

- Your recent analyses appear in the **"Recent Analyses"** section
- Click any history item to reload and view it again
- Clear history using the **"Clear History"** button

## 🏗️ Project Structure

```
sentiment-analysis-app/
├── app.py                      # Flask backend application
├── run.py                      # Application entry point
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── .gitignore                  # Git ignore file
├── README.md                   # This file
├── templates/
│   └── index.html             # Main HTML template
└── static/
    ├── css/
    │   └── style.css          # Styling and animations
    └── js/
        └── script.js          # Frontend JavaScript logic
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5000
```

### Model Configuration

The app uses `distilbert-base-uncased-finetuned-sst-2-english` model by default:
- **Advantages**: Fast, lightweight, accurate
- **Model Size**: ~268 MB
- **First Run**: Model downloads on first use (~2-3 minutes)
- **Caching**: Subsequent runs use cached model

## 🔌 API Endpoints

### 1. Analyze Single Text
```
POST /api/analyze
Content-Type: application/json

{
    "text": "Your text here"
}

Response:
{
    "success": true,
    "sentiment": "POSITIVE",
    "confidence": 95.50,
    "emoji": "😊",
    "color": "#4CAF50",
    "text_length": 15,
    "word_count": 3,
    "timestamp": "2024-01-01 12:00:00"
}
```

### 2. Batch Analyze Texts
```
POST /api/batch-analyze
Content-Type: application/json

{
    "texts": ["Text 1", "Text 2", "Text 3"]
}

Response:
{
    "success": true,
    "count": 3,
    "results": [...]
}
```

### 3. Health Check
```
GET /api/health

Response:
{
    "status": "healthy",
    "model_available": true,
    "timestamp": "2024-01-01T12:00:00"
}
```

## 🎨 Features Explained

### Character Counter
- Real-time character count
- Color changes as you approach the 5000-character limit
- Color coding: Green (0-3500) → Yellow (3500-4500) → Red (4500+)

### Confidence Visualization
- Visual bar showing model confidence
- Color-coded based on sentiment
- Percentage displayed prominently

### Analysis History
- Automatically saves up to 50 recent analyses
- Stored in browser's localStorage
- Persists across sessions
- Click to reload any previous analysis

### Batch Processing
- Process multiple texts efficiently
- Maximum 100 texts per batch
- Results displayed in scrollable list
- Emoji indicators for quick visual reference

## ⚡ Performance

- **Single Analysis**: ~500ms - 2 seconds
- **Batch Analysis**: ~50ms - 200ms per text
- **Model Loading**: ~2-3 minutes (first run)
- **Inference Time**: Optimized with DistilBERT

## 🔒 Error Handling

The app includes comprehensive error handling:
- Input validation (empty text, length limits)
- API error responses
- Network error handling
- Model loading errors
- Try-catch blocks for all async operations

## 🐛 Troubleshooting

### Issue: "Model not found"
**Solution**: 
- Ensure you have internet connection for first run
- Models are downloaded from Hugging Face
- Allow 2-3 minutes for initial download

### Issue: Port already in use
**Solution**:
```bash
# Use different port
flask run --port 8000

# Or kill process using port 5000
# Windows: netstat -ano | findstr :5000
# macOS/Linux: lsof -i :5000
```

### Issue: Slow responses
**Solution**:
- Use GPU if available (modify app.py device setting)
- Model caches after first use
- First analysis is always slower due to model loading

### Issue: Out of memory
**Solution**:
- Reduce batch size
- Use GPU-enabled machine
- Restart application to clear cache

## 📊 Model Details

**Model**: distilbert-base-uncased-finetuned-sst-2-english
- **Creator**: Hugging Face / Distilbert team
- **Base Model**: DistilBERT
- **Fine-tuned on**: SST-2 (Stanford Sentiment Treebank)
- **Accuracy**: ~91% on test set
- **Language**: English
- **Framework**: PyTorch via Transformers

## 🚀 Deployment

### Heroku Deployment

1. Install Heroku CLI
2. Create Procfile:
```
web: gunicorn app:app
```

3. Deploy:
```bash
heroku create your-app-name
git push heroku main
heroku open
```

### Docker Deployment

Create Dockerfile:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

Build and run:
```bash
docker build -t sentiment-app .
docker run -p 5000:5000 sentiment-app
```

## 📚 Dependencies Explanation

- **Flask**: Web framework for Python
- **Transformers**: Hugging Face NLP library with pre-trained models
- **PyTorch**: Deep learning framework
- **NumPy**: Numerical computing library
- **scikit-learn**: Machine learning utilities
- **python-dotenv**: Environment variable management
- **Gunicorn**: Production WSGI server

## 🔄 Updates & Maintenance

To update dependencies:
```bash
pip install --upgrade -r requirements.txt
```

To freeze current environment:
```bash
pip freeze > requirements.txt
```

## 📝 License

This project is provided as-is for educational and commercial use.

## 💡 Tips & Tricks

1. **Keyboard Shortcuts**: Press Ctrl+Enter to quickly analyze
2. **Batch Import**: Use Ctrl+V to paste multiple lines
3. **History Search**: Use browser Ctrl+F to search your history
4. **Export Results**: Screenshot results or use browser print (Ctrl+P)
5. **Clear Cache**: Use browser DevTools → Application → Clear Storage

## 🤝 Contributing

Suggestions and improvements welcome! Feel free to:
- Report bugs
- Suggest new features
- Improve documentation
- Optimize code

## 🎓 Learning Resources

- [Hugging Face Documentation](https://huggingface.co/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [Transformers Guide](https://huggingface.co/course)

## ⚙️ Advanced Configuration

### Using GPU (CUDA)

Modify app.py:
```python
device = 0  # GPU device ID
# instead of device = -1 (CPU)
```

### Using Different Models

Replace model in app.py:
```python
model="facebook/bart-large-mnli"  # Multi-class
# or
model="distilbert-base-uncased"  # General-purpose
```

## 📞 Support

For issues and questions:
1. Check troubleshooting section
2. Review Hugging Face documentation
3. Check Flask documentation
4. Consult error messages carefully

## 🎉 Acknowledgments

- Hugging Face for Transformers library
- Pallets team for Flask
- PyTorch team for deep learning framework
- Stanford for SST-2 dataset

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**Status**: Production Ready ✅

Enjoy analyzing sentiments! 🚀
