import os
import whisper
import tempfile
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import logging

app = Flask(__name__)
CORS(app)

# Configure logging with fallback
log_handlers = [logging.StreamHandler()]

# Try to add file handler, fallback to console only if it fails
try:
    import os
    os.makedirs('/app/logs', exist_ok=True)
    log_handlers.append(logging.FileHandler('/app/logs/whisper.log'))
except (PermissionError, OSError):
    # If we can't write to logs directory, just use console logging
    pass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=log_handlers
)
logger = logging.getLogger(__name__)

# Load Whisper model from environment variable
model_name = os.getenv('WHISPER_MODEL', 'base')
logger.info(f"Loading Whisper model: {model_name}")
model = whisper.load_model(model_name)
logger.info("Model loaded successfully")

ALLOWED_EXTENSIONS = {'wav', 'mp3', 'mp4', 'm4a', 'flac', 'ogg', 'webm'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'model': model_name,
        'timestamp': int(time.time()),
        'version': '1.0.0'
    })

@app.route('/transcribe', methods=['POST'])
def transcribe_audio():
    start_time = time.time()
    temp_file_path = None

    try:
        # Validate request
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        file = request.files['audio']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not allowed. Supported formats: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400

        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning

        if file_size > MAX_FILE_SIZE:
            return jsonify({'error': f'File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB'}), 400

        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.rsplit('.', 1)[1].lower()}") as temp_file:
            temp_file_path = temp_file.name
            filename = secure_filename(file.filename)
            file.save(temp_file_path)

            logger.info(f"Processing file: {filename} ({file_size} bytes)")

            # Transcribe audio with options
            transcribe_start = time.time()
            result = model.transcribe(
                temp_file_path,
                language=request.form.get('language'),  # Optional language hint
                task='transcribe',
                fp16=False  # Disable fp16 for better compatibility
            )
            transcribe_time = time.time() - transcribe_start

            logger.info(f"Transcription completed in {transcribe_time:.2f}s for {filename}")

            # Process segments for better formatting
            segments = []
            for segment in result.get('segments', []):
                segments.append({
                    'start': round(segment['start'], 2),
                    'end': round(segment['end'], 2),
                    'text': segment['text'].strip()
                })

            total_time = time.time() - start_time

            return jsonify({
                'text': result['text'].strip(),
                'language': result.get('language', 'unknown'),
                'segments': segments,
                'duration': round(result.get('duration', 0), 2),
                'processing_time': round(total_time, 2),
                'confidence': round(sum(seg.get('confidence', 0) for seg in result.get('segments', [])) / len(result.get('segments', [1])), 2)
            })

    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        return jsonify({
            'error': 'Transcription failed',
            'details': str(e) if app.debug else 'Internal server error'
        }), 500

    finally:
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file: {e}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)