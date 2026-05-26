"""
Sentiment Analysis Web App - Demo Mode (Without ML Model)
Enhanced with File Upload, Advanced Metrics, and Database Persistence
"""

from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import logging
from datetime import datetime
import os
import random
import io
import csv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sentiment_analysis.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'csv', 'txt'}

# Initialize database
db = SQLAlchemy(app)

logger.info("Sentiment analysis demo app initialized (enhanced mode with database)")


# Database Models
class AnalysisRecord(db.Model):
    """Store analysis history"""
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    subjectivity = db.Column(db.Float, nullable=False)
    objectivity = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.now)
    text_length = db.Column(db.Integer, nullable=False)
    word_count = db.Column(db.Integer, nullable=False)
    aspects = db.Column(db.Text, nullable=True)  # JSON string of aspect sentiments
    
    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text[:100] + '...' if len(self.text) > 100 else self.text,
            'sentiment': self.sentiment,
            'confidence': self.confidence,
            'subjectivity': round(self.subjectivity, 2),
            'objectivity': round(self.objectivity, 2),
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'text_length': self.text_length,
            'word_count': self.word_count,
            'aspects': self.aspects
        }


class SentimentAnalyzerDemo:
    """
    Mock Sentiment Analyzer with Advanced Metrics
    """
    
    POSITIVE_WORDS = ['good', 'great', 'awesome', 'love', 'excellent', 'perfect', 'amazing', 
                      'wonderful', 'fantastic', 'best', 'beautiful', 'nice', 'happy', 'glad',
                      'brilliant', 'outstanding', 'superb', 'delightful', 'joyful', 'proud']
    
    NEGATIVE_WORDS = ['bad', 'terrible', 'hate', 'awful', 'horrible', 'worst', 'poor', 
                      'ugly', 'sad', 'angry', 'disappointing', 'useless', 'waste', 'disgusting',
                      'pathetic', 'dreadful', 'miserable', 'frustrated', 'annoyed', 'upset']
    
    SUBJECTIVE_WORDS = ['think', 'believe', 'feel', 'opinion', 'seems', 'perhaps', 'maybe',
                        'might', 'could', 'appears', 'suggest', 'indicate', 'assume']
    
    OBJECTIVE_WORDS = ['data', 'fact', 'study', 'research', 'result', 'evidence', 'statistic',
                       'measure', 'demonstrate', 'show', 'prove', 'conclude', 'calculate']
    
    ASPECT_KEYWORDS = {
        'camera': ['camera', 'photo', 'picture', 'lens', 'zoom', 'image', 'quality'],
        'battery': ['battery', 'charge', 'power', 'drain', 'endurance'],
        'display': ['screen', 'display', 'resolution', 'brightness', 'color'],
        'performance': ['fast', 'slow', 'speed', 'lag', 'smooth', 'processor'],
        'design': ['look', 'design', 'appearance', 'build', 'material', 'feel'],
        'price': ['expensive', 'cheap', 'value', 'cost', 'price', 'worth']
    }
    
    @staticmethod
    def analyze_text(text):
        """Complete sentiment analysis with advanced metrics"""
        if not text or not isinstance(text, str):
            return {'error': 'Invalid input', 'success': False}
        
        text = text.strip()
        if len(text) == 0:
            return {'error': 'Text cannot be empty.', 'success': False}
        if len(text) > 5000:
            return {'error': 'Text exceeds maximum length of 5000 characters.', 'success': False}
        
        try:
            lower_text = text.lower()
            
            # 1. Basic Sentiment
            positive_count = sum(1 for word in SentimentAnalyzerDemo.POSITIVE_WORDS if word in lower_text)
            negative_count = sum(1 for word in SentimentAnalyzerDemo.NEGATIVE_WORDS if word in lower_text)
            
            if positive_count > negative_count:
                sentiment = 'POSITIVE'
                confidence = min(90 + random.randint(0, 10), 99)
                emoji = '😊'
                color = '#4CAF50'
            elif negative_count > positive_count:
                sentiment = 'NEGATIVE'
                confidence = min(90 + random.randint(0, 10), 99)
                emoji = '😞'
                color = '#f44336'
            else:
                sentiment = 'NEUTRAL'
                confidence = random.randint(70, 85)
                emoji = '😐'
                color = '#2196F3'
            
            # 2. Subjectivity vs Objectivity
            subjective_count = sum(1 for word in SentimentAnalyzerDemo.SUBJECTIVE_WORDS if word in lower_text)
            objective_count = sum(1 for word in SentimentAnalyzerDemo.OBJECTIVE_WORDS if word in lower_text)
            
            total_markers = subjective_count + objective_count + 1
            subjectivity = (subjective_count / total_markers) * 100
            objectivity = (objective_count / total_markers) * 100
            
            # 3. Aspect-Based Sentiment
            aspects_sentiment = {}
            for aspect, keywords in SentimentAnalyzerDemo.ASPECT_KEYWORDS.items():
                aspect_positive = sum(1 for kw in keywords if kw in lower_text) and positive_count > 0
                aspect_negative = sum(1 for kw in keywords if kw in lower_text) and negative_count > 0
                
                if aspect_positive or aspect_negative:
                    if aspect_positive and not aspect_negative:
                        aspects_sentiment[aspect] = 'POSITIVE'
                    elif aspect_negative and not aspect_positive:
                        aspects_sentiment[aspect] = 'NEGATIVE'
                    else:
                        aspects_sentiment[aspect] = 'MIXED'
            
            # Save to database
            record = AnalysisRecord(
                text=text,
                sentiment=sentiment,
                confidence=confidence,
                subjectivity=subjectivity,
                objectivity=objectivity,
                text_length=len(text),
                word_count=len(text.split()),
                aspects=str(aspects_sentiment) if aspects_sentiment else None
            )
            db.session.add(record)
            db.session.commit()
            
            return {
                'success': True,
                'text': text[:100] + '...' if len(text) > 100 else text,
                'sentiment': sentiment,
                'confidence': confidence,
                'emoji': emoji,
                'color': color,
                'subjectivity': round(subjectivity, 1),
                'objectivity': round(objectivity, 1),
                'aspects': aspects_sentiment if aspects_sentiment else {},
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'text_length': len(text),
                'word_count': len(text.split()),
                'mode': 'DEMO (Mock Analysis with Advanced Metrics)'
            }
        
        except Exception as e:
            logger.error(f"Error during sentiment analysis: {str(e)}")
            db.session.rollback()
            return {'error': f'Error analyzing sentiment: {str(e)}', 'success': False}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Render main page"""
    try:
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error rendering index: {str(e)}")
        return f"Error: {str(e)}", 500


@app.route('/api/analyze', methods=['POST'])
def analyze_sentiment():
    """API endpoint for sentiment analysis"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided', 'success': False}), 400
        
        text = data.get('text', '').strip()
        if not text:
            return jsonify({'error': 'Text field is required', 'success': False}), 400
        
        result = SentimentAnalyzerDemo.analyze_text(text)
        return jsonify(result), (200 if result['success'] else 400)
    
    except Exception as e:
        logger.error(f"Error in /api/analyze endpoint: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}', 'success': False}), 500


@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze():
    """API endpoint for batch sentiment analysis"""
    try:
        data = request.get_json()
        if not data or 'texts' not in data:
            return jsonify({'error': 'texts array is required', 'success': False}), 400
        
        texts = data.get('texts', [])
        if not isinstance(texts, list):
            return jsonify({'error': 'texts must be an array', 'success': False}), 400
        if len(texts) > 100:
            return jsonify({'error': 'Maximum 100 texts allowed', 'success': False}), 400
        
        results = [SentimentAnalyzerDemo.analyze_text(text) for text in texts]
        
        # Calculate statistics
        sentiments = [r['sentiment'] for r in results if r.get('success')]
        stats = {
            'positive': sentiments.count('POSITIVE'),
            'negative': sentiments.count('NEGATIVE'),
            'neutral': sentiments.count('NEUTRAL'),
            'average_confidence': round(sum(r['confidence'] for r in results if r.get('success')) / len(results), 1) if results else 0
        }
        
        return jsonify({
            'success': True,
            'count': len(results),
            'results': results,
            'statistics': stats,
            'mode': 'DEMO'
        }), 200
    
    except Exception as e:
        logger.error(f"Error in batch analysis: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}', 'success': False}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """API endpoint for file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided', 'success': False}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected', 'success': False}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only CSV and TXT files allowed', 'success': False}), 400
        
        filename = secure_filename(file.filename)
        
        # Process file content
        content = file.read().decode('utf-8')
        lines = content.strip().split('\n')
        
        # Skip empty lines
        texts = [line.strip() for line in lines if line.strip()]
        
        if len(texts) > 100:
            return jsonify({'error': 'Maximum 100 rows/lines allowed', 'success': False}), 400
        
        # Analyze all texts
        results = [SentimentAnalyzerDemo.analyze_text(text) for text in texts]
        successful = [r for r in results if r.get('success')]
        
        # Statistics
        sentiments = [r['sentiment'] for r in successful]
        stats = {
            'total': len(results),
            'successful': len(successful),
            'failed': len(results) - len(successful),
            'positive': sentiments.count('POSITIVE'),
            'negative': sentiments.count('NEGATIVE'),
            'neutral': sentiments.count('NEUTRAL'),
            'average_confidence': round(sum(r['confidence'] for r in successful) / len(successful), 1) if successful else 0
        }
        
        return jsonify({
            'success': True,
            'filename': filename,
            'file_size': len(content),
            'results': results,
            'statistics': stats
        }), 200
    
    except Exception as e:
        logger.error(f"Error in file upload: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}', 'success': False}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """API endpoint to fetch analysis history"""
    try:
        limit = request.args.get('limit', 10, type=int)
        records = AnalysisRecord.query.order_by(AnalysisRecord.timestamp.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'count': len(records),
            'history': [record.to_dict() for record in records]
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching history: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}', 'success': False}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """API endpoint for database statistics"""
    try:
        total = AnalysisRecord.query.count()
        
        if total == 0:
            return jsonify({
                'success': True,
                'total_analyses': 0,
                'sentiment_breakdown': {'POSITIVE': 0, 'NEGATIVE': 0, 'NEUTRAL': 0},
                'average_confidence': 0,
                'average_subjectivity': 0,
                'average_objectivity': 0
            }), 200
        
        positive = AnalysisRecord.query.filter_by(sentiment='POSITIVE').count()
        negative = AnalysisRecord.query.filter_by(sentiment='NEGATIVE').count()
        neutral = AnalysisRecord.query.filter_by(sentiment='NEUTRAL').count()
        
        avg_confidence = round(db.session.query(db.func.avg(AnalysisRecord.confidence)).scalar() or 0, 1)
        avg_subjectivity = round(db.session.query(db.func.avg(AnalysisRecord.subjectivity)).scalar() or 0, 1)
        avg_objectivity = round(db.session.query(db.func.avg(AnalysisRecord.objectivity)).scalar() or 0, 1)
        
        return jsonify({
            'success': True,
            'total_analyses': total,
            'sentiment_breakdown': {
                'POSITIVE': positive,
                'NEGATIVE': negative,
                'NEUTRAL': neutral
            },
            'average_confidence': avg_confidence,
            'average_subjectivity': avg_subjectivity,
            'average_objectivity': avg_objectivity
        }), 200
    
    except Exception as e:
        logger.error(f"Error fetching statistics: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}', 'success': False}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'mode': 'DEMO (Enhanced with Advanced Metrics)',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found', 'success': False}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error', 'success': False}), 500


if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
        logger.info("Database tables created/verified")
    
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', True)
    
    logger.info(f"Starting Enhanced Sentiment Analysis Demo App on port {port}")
    print("\n" + "="*60)
    print("🚀 SENTIMENT ANALYSIS WEB APP - ENHANCED DEMO MODE")
    print("="*60)
    print(f"📍 Running at: http://localhost:{port}")
    print(f"🔧 Features:")
    print(f"   ✅ File Upload (CSV/TXT)")
    print(f"   ✅ Subjectivity/Objectivity Analysis")
    print(f"   ✅ Aspect-Based Sentiment")
    print(f"   ✅ Database Persistence")
    print(f"   ✅ History & Statistics")
    print("="*60 + "\n")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        use_reloader=False
    )

