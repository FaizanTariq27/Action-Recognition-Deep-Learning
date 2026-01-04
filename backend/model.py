import torch
import torch.nn as nn
from torchvision.models import resnet50, ResNet50_Weights


class EncoderCNN(nn.Module):
    def __init__(self, embed_size):
        super(EncoderCNN, self).__init__()
        
        # Load pre-trained ResNet-50 (same as training)
        resnet = resnet50(weights=ResNet50_Weights.IMAGENET1K_V1)
        
        # Remove the last fully connected layer
        self.features = nn.Sequential(*list(resnet.children())[:-1])
        
        # Add linear layer and batch norm (2048 is ResNet-50 output size)
        self.linear = nn.Linear(2048, embed_size)
        self.bn = nn.BatchNorm1d(embed_size, momentum=0.01)
        
        # Freeze ResNet features (same as training)
        for p in self.features.parameters():
            p.requires_grad = False
        
    def forward(self, images):
        with torch.no_grad():
            x = self.features(images)
            x = torch.flatten(x, 1)
        
        # Apply linear and batch norm
        x = self.linear(x)
        x = self.bn(x)
        return x


class DecoderLSTM(nn.Module):
    def __init__(self, embed_size, hidden_size, vocab_size, num_layers=1):
        super(DecoderLSTM, self).__init__()
        
        # Word embedding layer
        self.embed = nn.Embedding(vocab_size, embed_size)
        
        # LSTM layer
        self.lstm = nn.LSTM(embed_size, hidden_size, num_layers, batch_first=True)
        
        # Fully connected layer to map hidden state to vocabulary
        self.linear = nn.Linear(hidden_size, vocab_size)
        
    def forward(self, features, captions):
        # Embed captions (exclude last token)
        embeddings = self.embed(captions[:, :-1])
        
        # Concatenate image features with caption embeddings
        inputs = torch.cat((features.unsqueeze(1), embeddings), dim=1)
        
        # Pass through LSTM
        hiddens, _ = self.lstm(inputs)
        
        # Get predictions
        outputs = self.linear(hiddens)
        return outputs
    
    def generate_caption(self, features, max_length=20, vocab=None):
        result = []
        states = None
        
        # Start with image features as first input
        inputs = features.unsqueeze(1)
        
        for _ in range(max_length):
            # Forward pass through LSTM
            hiddens, states = self.lstm(inputs, states)
            
            # Get word predictions from the last hidden state
            outputs = self.linear(hiddens.squeeze(1))
            
            predicted = outputs.argmax(1)
            
            # Convert to word index
            word_idx = predicted.item()
            
            # Stop if we predict <end> token
            if vocab and vocab.get(word_idx) == '<end>':
                break
            
            # Add to result
            result.append(word_idx)
            inputs = self.embed(predicted).unsqueeze(1)
        
        return result
