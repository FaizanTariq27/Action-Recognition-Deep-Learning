# Action Recognition using CNN + LSTM

A full-stack web application that generates captions for images using CNN and LSTM deep learning models. This project demonstrates action recognition and image annotation capabilities through a modern web interface.

## 🎯 Project Overview

This application applies CNN and LSTM models to recognize actions and annotate images. The system processes uploaded images through a trained deep learning model and generates descriptive captions via a REST API architecture.

## ✨ Features

- Upload images (PNG, JPG, JPEG up to 5MB)
- AI-powered caption generation using CNN-LSTM architecture
- Real-time predictions through REST API
- Fully responsive design for all devices

## 🛠️ Tech Stack

**Backend:**
- FastAPI - Modern Python web framework for REST API
- PyTorch - Deep learning framework
- ResNet-50 - CNN encoder (pretrained on ImageNet)
- LSTM - Sequence decoder for caption generation

**Frontend:**
- React - JavaScript UI library
- Modern CSS3 - Professional styling
- Fetch API - Backend communication

## 🚀 Quick Start

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
✅ Server runs at: http://localhost:8000

### 2. Frontend Setup
```bash
cd frontend
npm install
npm start
```
✅ App opens at: http://localhost:3000

## 📦 Download Model Files (Required!)

⚠️ **Important:** The model files are too large for the repository. Download them separately:

### Option 1: Download from Releases (Recommended)
1. Go to [Releases](https://github.com/FaizanTariq27/Action-Recognition-Deep-Learning/releases/tag/v1.0)
2. Download these files:
   - `model_cnn_lstm.pth` (121 MB)
   - `vocabulary.pkl`
3. Place both files in the `backend/` folder

### Option 2: Direct Download Links
- [Download model_cnn_lstm.pth](https://github.com/FaizanTariq27/Action-Recognition-Deep-Learning/releases/download/v1.0/model_cnn_lstm.pth)
- [Download vocabulary.pkl](https://github.com/FaizanTariq27/Action-Recognition-Deep-Learning/releases/download/v1.0/vocabulary.pkl)

**Your backend folder should have:**
```
backend/
├── main.py
├── model.py
├── model_cnn_lstm.pth    ← Download this
├── vocabulary.pkl         ← Download this
└── requirements.txt
```

## 📋 Requirements

- Python 3.8 or higher
- Node.js 14 or higher

## 📁 Project Structure

```
Action_Recognition_Assignment3/
├── backend/
│   ├── main.py              # FastAPI server & API endpoints
│   ├── model.py             # CNN-LSTM model architecture
│   ├── model_cnn_lstm.pth   # Trained model weights
│   ├── vocabulary.pkl       # Word mappings (7,958 words)
│   └── requirements.txt     # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.js          # Main React component
│   │   └── App.css         # UI styling
│   ├── package.json        # Node dependencies
│   └── README.md
│
└── README.md
```

## 🧠 Model Architecture

**CNN Encoder: ResNet-50**
- Pretrained on ImageNet dataset
- Extracts visual features from images
- Output: 2048-dimensional feature vector
- Frozen weights for stable feature extraction

**LSTM Decoder**
- Embedding size: 256
- Hidden size: 512
- Single-layer LSTM
- Generates captions word-by-word sequentially
  
**Vocabulary:** 7,958 unique words  
**Max Caption Length:** 30 tokens  
**Special Tokens:** `<pad>`, `<start>`, `<end>`, `<unk>`

## 📚 Model Training

The complete model training process is documented in a Jupyter Notebook which includes:
- Dataset preparation and preprocessing
- CNN-LSTM architecture implementation
- Model training loops and optimization
- Generation of `model_cnn_lstm.pth` (trained weights)
- Creation of `vocabulary.pkl` (word mappings)
- Sample predictions

## 🔌 REST API Integration

The backend exposes REST API endpoints for communication:

**Health Check:**
```
GET http://localhost:8000/
```

**Generate Caption:**
```
POST http://localhost:8000/predict
Content-Type: multipart/form-data
Body: file=<image_file>
```

**Response Format:**
```json
{
  "success": true,
  "caption": "a man riding a motorcycle on a road",
  "filename": "image.jpg"
}
```

## 📷 Test Images & Results

Below are sample images tested with the system and their generated captions:

### Test Image 1: Motorcycle Racing
**Generated Caption:** "man a on motorcycle a in middle a"

### Test Image 2: Animals
**Generated Caption:** "motorcycles on road a with and parked"


The model can recognize and describe various actions including:
- People riding motorcycles/bicycles
- Animals in different poses
- Objects and their interactions
- Scene descriptions


## 💡 How It Works

1. **Image Upload:** User uploads an image through the React frontend
2. **API Request:** Frontend sends image to backend via REST API
3. **Feature Extraction:** ResNet-50 CNN extracts visual features
4. **Caption Generation:** LSTM decoder generates caption word-by-word
5. **Response:** Generated caption is returned and displayed to user


## 📝 License

Free to use for educational purposes.

---
