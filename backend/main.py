import os
import pickle
import torch
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import torchvision.transforms as transforms
from model import EncoderCNN, DecoderLSTM
import io
import uvicorn


# Initialize FastAPI app
app = FastAPI(title="Image Caption Generator API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Model configuration
EMBED_SIZE = 256
HIDDEN_SIZE = 512
NUM_LAYERS = 1

# Device configuration
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Global variables for models and vocabulary
encoder = None
decoder = None
vocab_idx_to_word = None
vocab_word_to_idx = None


def load_vocabulary():
    global vocab_idx_to_word, vocab_word_to_idx
    
    vocab_path = "vocabulary.pkl"
    
    try:
        with open(vocab_path, 'rb') as f:
            vocab_data = pickle.load(f)
        
        # Handle different vocabulary formats
        if isinstance(vocab_data, dict):
            if 'idx_to_word' in vocab_data:
                vocab_idx_to_word = vocab_data['idx_to_word']
                vocab_word_to_idx = vocab_data['word_to_idx']
            elif 'word_to_idx' in vocab_data:
                vocab_word_to_idx = vocab_data['word_to_idx']
                vocab_idx_to_word = {idx: word for word, idx in vocab_word_to_idx.items()}
            else:
                # Assume it's word_to_idx dictionary
                vocab_word_to_idx = vocab_data
                vocab_idx_to_word = {idx: word for word, idx in vocab_word_to_idx.items()}
        else:
            raise ValueError("Unexpected vocabulary format")
        
        vocab_size = len(vocab_word_to_idx)
        print(f"✓ Vocabulary loaded successfully")
        print(f"  Vocabulary size: {vocab_size}")
        return vocab_size
        
    except FileNotFoundError:
        raise Exception(f"Vocabulary file not found: {vocab_path}")
    except Exception as e:
        raise Exception(f"Error loading vocabulary: {str(e)}")


def load_models():
    global encoder, decoder
    
    try:
        # Load vocabulary first to get vocab size
        vocab_size = load_vocabulary()
        
        # Initialize models
        encoder = EncoderCNN(EMBED_SIZE).to(device)
        decoder = DecoderLSTM(EMBED_SIZE, HIDDEN_SIZE, vocab_size, NUM_LAYERS).to(device)
        
        # Load model weights
        model_path = "model_cnn_lstm.pth"
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        checkpoint = torch.load(model_path, map_location=device)
        
        # Load state dictionaries
        if isinstance(checkpoint, dict):
            if 'encoder_state_dict' in checkpoint:
                encoder.load_state_dict(checkpoint['encoder_state_dict'])
                decoder.load_state_dict(checkpoint['decoder_state_dict'])
            elif 'encoder' in checkpoint:
                encoder.load_state_dict(checkpoint['encoder'])
                decoder.load_state_dict(checkpoint['decoder'])
            else:
                # Try to load directly
                encoder.load_state_dict(checkpoint)
        
        # Set to evaluation mode
        encoder.eval()
        decoder.eval()
        
        print(f"  Models loaded successfully")
        print(f"  Device: {device}")
        print(f"  Encoder: ResNet-50 based CNN")
        print(f"  Decoder: LSTM with {NUM_LAYERS} layer(s)")
        
    except Exception as e:
        raise Exception(f"Error loading models: {str(e)}")


def preprocess_image(image_bytes):
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    # Open image
    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    
    # Apply transformations
    image = transform(image).unsqueeze(0)
    
    return image.to(device)


def generate_caption(image_tensor, max_len=30):
    encoder.eval()
    decoder.eval()
    
    with torch.no_grad():
        features = encoder(image_tensor)
        
        # Initialize with start token
        caption_idx = [vocab_word_to_idx["<start>"]]
        
        for _ in range(max_len - 1):
            cap_tensor = torch.tensor(caption_idx).unsqueeze(0).to(device)
            
            embeddings = decoder.embed(cap_tensor)
            
            # Concatenate features with all embeddings
            lstm_input = torch.cat((features.unsqueeze(1), embeddings), dim=1)
            
            hiddens, _ = decoder.lstm(lstm_input)
            
            last_hidden = hiddens[:, -1, :]
            
            # Get output predictions
            output = decoder.linear(last_hidden)
            next_word_idx = output.argmax(dim=1).item()
            
            caption_idx.append(next_word_idx)
            
            # Stop if we predict <end>
            if next_word_idx == vocab_word_to_idx["<end>"]:
                break
        
        # Convert indices to words (skip start, end, pad)
        caption_words = [
            vocab_idx_to_word[idx] for idx in caption_idx[1:]
            if idx not in [vocab_word_to_idx["<end>"], vocab_word_to_idx["<pad>"]]
        ]
        
        # Join words into sentence
        caption = ' '.join(caption_words)
        
        return caption


@app.on_event("startup")
async def startup_event():
    try:
        load_models()
        print("\n" + "-"*50)
        print("Image Caption Generator API is ready!")
        print("-"*50 + "\n")
    except Exception as e:
        print(f"Error during startup: {str(e)}")
        raise


@app.get("/")
async def root():
    return {
        "message": "Image Caption Generator API",
        "status": "running",
        "version": "1.0",
        "endpoints": {
            "predict": "POST /predict - Upload image to get caption"
        }
    }


@app.post("/predict")
async def predict_caption(file: UploadFile = File(...)):
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image bytes
        image_bytes = await file.read()
        
        # Preprocess image
        image_tensor = preprocess_image(image_bytes)
        
        # Generate caption
        caption = generate_caption(image_tensor)
        
        print(f"✓ Generated caption: {caption}")
        
        return {
            "success": True,
            "caption": caption,
            "filename": file.filename
        }
        
    except Exception as e:
        print(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating caption: {str(e)}")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "models_loaded": encoder is not None and decoder is not None,
        "device": str(device)
    }


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
