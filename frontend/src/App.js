import React, { useState } from 'react';
import './App.css';

function App() {
  // State management
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [caption, setCaption] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Handle image selection
  const handleImageSelect = (event) => {
    const file = event.target.files[0];
    
    if (file) {
      // Validate file type
      if (!file.type.startsWith('image/')) {
        setError('Please select a valid image file');
        return;
      }

      // Validate file size (max 5MB)
      if (file.size > 5 * 1024 * 1024) {
        setError('Image size should be less than 5MB');
        return;
      }

      setSelectedImage(file);
      setCaption('');
      setError('');

      // Create image preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  // Generate caption by calling backend API
  const generateCaption = async () => {
    if (!selectedImage) {
      setError('Please select an image first');
      return;
    }

    setLoading(true);
    setError('');
    setCaption('');

    try {
      // Prepare form data
      const formData = new FormData();
      formData.append('file', selectedImage);

      // Call backend API
      const response = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Failed to generate caption');
      }

      const data = await response.json();
      
      if (data.success && data.caption) {
        setCaption(data.caption);
      } else {
        throw new Error('Invalid response from server');
      }

    } catch (err) {
      console.error('Error:', err);
      setError('Failed to generate caption. Make sure the backend server is running on http://localhost:8000');
    } finally {
      setLoading(false);
    }
  };

  // Reset everything
  const handleReset = () => {
    setSelectedImage(null);
    setImagePreview(null);
    setCaption('');
    setError('');
    document.getElementById('image-input').value = '';
  };

  return (
    <div className="App">
      <div className="container">
        {/* Header */}
        <header className="header">
          <h1 className="title">
            Action Recognition
          </h1>
          <p className="subtitle">
            Upload an image and it will recognize the action in it.
          </p>
        </header>

        {/* Main Content */}
        <div className="content">
          
          {/* Image Upload Section */}
          <div className="upload-section">
            <div className="upload-box">
              {!imagePreview ? (
                <label htmlFor="image-input" className="upload-label">
                  <div className="upload-content">
                    <span className="upload-text">Click to upload an image</span>
                    <span className="upload-hint">PNG, JPG, JPEG (Max 5MB)</span>
                  </div>
                </label>
              ) : (
                <div className="image-preview-container">
                  <img 
                    src={imagePreview} 
                    alt="Selected" 
                    className="image-preview"
                  />
                  <button 
                    onClick={handleReset} 
                    className="remove-image-btn"
                    title="Remove image"
                  >
                    ✕
                  </button>
                </div>
              )}
              
              <input
                id="image-input"
                type="file"
                accept="image/*"
                onChange={handleImageSelect}
                className="file-input"
              />
            </div>

            {/* Action Buttons */}
            {selectedImage && (
              <div className="button-group">
                <button
                  onClick={generateCaption}
                  disabled={loading}
                  className="generate-btn"
                >
                  {loading ? (
                    <>
                      <span className="spinner"></span>
                      Generating...
                    </>
                  ) : (
                    <>
                      Generate Caption
                    </>
                  )}
                </button>
              </div>
            )}
          </div>

          {/* Results Section */}
          {(caption || error) && (
            <div className="results-section">
              {error && (
                <div className="error-message">
                  <span>{error}</span>
                </div>
              )}

              {caption && (
                <div className="caption-card">
                  <div className="caption-header">
                    <span className="caption-title">Generated Caption</span>
                  </div>
                  <p className="caption-text">{caption}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
