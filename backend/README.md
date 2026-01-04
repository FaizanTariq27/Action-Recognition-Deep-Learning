# Backend - Image Caption Generator API

## Quick Start

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Server runs at: **http://localhost:8000**

## Required Files

- ✅ model_cnn_lstm.pth
- ✅ vocabulary.pkl
- ✅ main.py
- ✅ model.py
- ✅ requirements.txt

## Expected Output

```
✓ Vocabulary loaded successfully
  Vocabulary size: 7958
✓ Models loaded successfully
  Device: cpu
  Encoder: ResNet-50 based CNN
  Decoder: LSTM with 1 layer(s)

🚀 Image Caption Generator API is ready!
```

## API Endpoints

**Health Check:**
```bash
GET http://localhost:8000/
```

**Generate Caption:**
```bash
POST http://localhost:8000/predict
Body: multipart/form-data with file=<image>
```

Response:
```json
{
  "success": true,
  "caption": "a cat sitting on a bed",
  "filename": "example.jpg"
}
```

## Troubleshooting

**ModuleNotFoundError:**
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

**Model file not found:** Ensure `model_cnn_lstm.pth` is in backend folder

**Port 8000 in use:** Change port in `main.py` or kill existing process

## Test with Frontend

Start frontend at http://localhost:3000 or test with curl:
```bash
curl -X POST http://localhost:8000/predict -F "file=@image.jpg"
```
