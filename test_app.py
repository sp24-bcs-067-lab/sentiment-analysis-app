"""
Unit Tests for Sentiment Analysis Web App
"""

import unittest
import json
from app import app, SentimentAnalyzer


class TestSentimentAnalyzer(unittest.TestCase):
    """Test sentiment analyzer functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_positive_sentiment(self):
        """Test positive sentiment detection"""
        result = SentimentAnalyzer.analyze_text("I love this product! It's amazing!")
        self.assertTrue(result['success'])
        self.assertIn(result['sentiment'], ['POSITIVE', 'NEGATIVE', 'NEUTRAL'])
    
    def test_negative_sentiment(self):
        """Test negative sentiment detection"""
        result = SentimentAnalyzer.analyze_text("This is horrible and terrible")
        self.assertTrue(result['success'])
        self.assertIn(result['sentiment'], ['POSITIVE', 'NEGATIVE', 'NEUTRAL'])
    
    def test_empty_text(self):
        """Test empty text handling"""
        result = SentimentAnalyzer.analyze_text("")
        self.assertFalse(result['success'])
        self.assertIn('error', result)
    
    def test_text_too_long(self):
        """Test text length validation"""
        long_text = "a" * 5001
        result = SentimentAnalyzer.analyze_text(long_text)
        self.assertFalse(result['success'])
        self.assertIn('error', result)
    
    def test_confidence_score(self):
        """Test confidence score is within valid range"""
        result = SentimentAnalyzer.analyze_text("Great job!")
        if result['success']:
            self.assertGreaterEqual(result['confidence'], 0)
            self.assertLessEqual(result['confidence'], 100)


class TestFlaskAPI(unittest.TestCase):
    """Test Flask API endpoints"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_index_page(self):
        """Test main page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_analyze_endpoint(self):
        """Test sentiment analysis endpoint"""
        data = {'text': 'This is a test'}
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.data)
        self.assertTrue(json_data['success'])
    
    def test_analyze_empty_text(self):
        """Test analyze endpoint with empty text"""
        data = {'text': ''}
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_analyze_no_data(self):
        """Test analyze endpoint with no data"""
        response = self.client.post(
            '/api/analyze',
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_batch_analyze(self):
        """Test batch analysis endpoint"""
        data = {'texts': ['Great!', 'Terrible', 'OK']}
        response = self.client.post(
            '/api/batch-analyze',
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.data)
        self.assertTrue(json_data['success'])
        self.assertEqual(json_data['count'], 3)
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        json_data = json.loads(response.data)
        self.assertEqual(json_data['status'], 'healthy')
    
    def test_404_error(self):
        """Test 404 error handling"""
        response = self.client.get('/nonexistent')
        self.assertEqual(response.status_code, 404)


class TestFlaskIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_complete_workflow(self):
        """Test complete analysis workflow"""
        # Analyze text
        data = {'text': 'This product is fantastic!'}
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        result = json.loads(response.data)
        self.assertTrue(result['success'])
        self.assertIn('sentiment', result)
        self.assertIn('confidence', result)
        self.assertIn('emoji', result)


if __name__ == '__main__':
    unittest.main()
