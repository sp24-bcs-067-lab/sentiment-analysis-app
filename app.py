"""
Sentiment Analysis Web App - Flask Backend
Advanced sentiment analysis with transformer models
"""

from flask import Flask, render_template, request, jsonify
from transformers import pipeline
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Initialize the sentiment analysis pipeline
try:
    # Using DistilBERT for faster inference
    sentiment_pipeline = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
        device=-1  # Use CPU (-1) or GPU (0) as needed
    )
    logger.info("Sentiment analysis model loaded successfully")
except Exception as e:
    logger.error(f"Error loading sentiment model: {str(e)}")
    sentiment_pipeline = None


class SentimentAnalyzer:
    """
    Handles sentiment analysis with additional features
    """
    
    @staticmethod
    def analyze_text(text):
        """
        Analyze sentiment of input text
        
        Args:
            text (str): Input text to analyze
            
        Returns:
            dict: Analysis results with confidence
        """
        if not text or not isinstance(text, str):
            return {
                'error': 'Invalid input. Please provide valid text.',
                'success': False
            }
        
        # Clean and validate input
        text = text.strip()
        if len(text) == 0:
            return {
                'error': 'Text cannot be empty.',
                'success': False
            }
        
        if len(text) > 5000:
            return {
                'error': 'Text exceeds maximum length of 5000 characters.',
                'success': False
            }
        
        try:
            if sentiment_pipeline is None:
                return {
                    'error': 'Sentiment analysis model is not available.',
                    'success': False
                }
            
            # Perform sentiment analysis
            result = sentiment_pipeline(text[:512])[0]  # Transformer max length
            
            # Extract results
            sentiment = result['label'].upper()
            confidence = round(result['score'] * 100, 2)
            
            # Determine sentiment emoji and color
            sentiment_map = {
                'POSITIVE': {'emoji': '😊', 'color': '#4CAF50'},
                'NEGATIVE': {'emoji': '😞', 'color': '#f44336'},
                'NEUTRAL': {'emoji': '😐', 'color': '#2196F3'}
            }
            
            sentiment_info = sentiment_map.get(sentiment, {'emoji': '❓', 'color': '#9C27B0'})
            
            return {
                'success': True,
                'text': text[:100] + '...' if len(text) > 100 else text,
                'sentiment': sentiment,
                'confidence': confidence,
                'emoji': sentiment_info['emoji'],
                'color': sentiment_info['color'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'text_length': len(text),
                'word_count': len(text.split())
            }
        
        except Exception as e:
            logger.error(f"Error during sentiment analysis: {str(e)}")
            return {
                'error': f'Error analyzing sentiment: {str(e)}',
                'success': False
            }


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
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided',
                'success': False
            }), 400
        
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({
                'error': 'Text field is required',
                'success': False
            }), 400
        
        # Analyze sentiment
        result = SentimentAnalyzer.analyze_text(text)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"Error in /api/analyze endpoint: {str(e)}")
        return jsonify({
            'error': f'Server error: {str(e)}',
            'success': False
        }), 500


@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze():
    """API endpoint for batch sentiment analysis"""
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({
                'error': 'texts array is required',
                'success': False
            }), 400
        
        texts = data.get('texts', [])
        
        if not isinstance(texts, list):
            return jsonify({
                'error': 'texts must be an array',
                'success': False
            }), 400
        
        if len(texts) > 100:
            return jsonify({
                'error': 'Maximum 100 texts allowed for batch analysis',
                'success': False
            }), 400
        
        results = []
        for text in texts:
            result = SentimentAnalyzer.analyze_text(text)
            results.append(result)
        
        return jsonify({
            'success': True,
            'count': len(results),
            'results': results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in batch analysis: {str(e)}")
        return jsonify({
            'error': f'Server error: {str(e)}',
            'success': False
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_available': sentiment_pipeline is not None,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found',
        'success': False
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal server error',
        'success': False
    }), 500


if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', True)
    
    logger.info(f"Starting Sentiment Analysis Web App on port {port}")
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        use_reloader=True
    )
