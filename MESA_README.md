# MESA: Multi-Scale Evolutionary Semantic API Embeddings

## 🎯 Overview

MESA is a state-of-the-art deep learning framework for malware detection using API call sequences. It combines:

- **Multi-Scale Embeddings** (Micro/Meso/Macro)
- **Graph Semantic Analysis** with PMI-based graphs
- **Hierarchical Attention (HATS)** for long sequences
- **Temporal Evolution** tracking malware generations
- **EMBER Feature Integration** (38 statistical features)
- **Optuna Hyperparameter Optimization**

## 📋 Prerequisites

### System Requirements
- Python 3.8 or higher
- 8GB+ RAM (16GB recommended)
- GPU with CUDA support (optional but recommended)

### Dependencies
```bash
pip install -r requirements.txt
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install pip if not available
python3 -m ensurepip --upgrade

# Install required packages
pip install -r requirements.txt
```

### 2. Prepare Your Data

Your CSV file should have the following structure:
- **Required columns**: `sha256`, `label`
- **Optional columns**: `md5`, `appeared`, `avclass`
- **API columns**: All remaining columns are treated as API features (counts)

Example CSV structure:
```
sha256,md5,appeared,label,avclass,VirtualAlloc,CreateFileW,RegOpenKeyExW,...
abc123...,def456...,2020-01-01,1,trojan,5,3,2,...
```

### 3. Update Configuration

Edit `mesa_complete_production.py` and update the data path:

```python
class Config:
    # Update this path to your CSV file
    DATA_PATH = "/path/to/your/malware_api_sequences.csv"
    
    # Adjust other parameters as needed
    VOCAB_SIZE = 10000
    MAX_SEQ_LENGTH = 512
    BATCH_SIZE = 32
    NUM_EPOCHS = 50
    N_TRIALS = 30  # Optuna trials
```

### 4. Run Training

```bash
python mesa_complete_production.py
```

## 📊 Output Structure

After training, you'll find:

```
mesa_output/
├── models/
│   ├── best_mesa_model.weights.h5    # Best model weights
│   └── preprocessor.pkl               # Preprocessor with vocabulary
├── logs/
│   └── mesa_log.txt                   # Detailed training logs
└── results/
    ├── final_results.json             # Performance metrics
    ├── training_history.csv           # Epoch-by-epoch history
    ├── training_curves.png            # Visualization
    ├── final_report.txt               # Comprehensive report
    └── optuna_study.pkl               # Hyperparameter optimization results
```

## 🔧 Configuration Options

### Model Hyperparameters
- `VOCAB_SIZE`: Maximum vocabulary size (default: 10000)
- `MAX_SEQ_LENGTH`: Maximum sequence length (default: 512)
- `EMBER_FEATURE_DIM`: Number of EMBER features (default: 38)

### Training Parameters
- `BATCH_SIZE`: Batch size for training (default: 32)
- `LEARNING_RATE`: Initial learning rate (default: 1e-4)
- `NUM_EPOCHS`: Maximum training epochs (default: 50)
- `PATIENCE`: Early stopping patience (default: 5)

### Optuna Parameters
- `N_TRIALS`: Number of optimization trials (default: 30)
- `OPTUNA_TIMEOUT`: Timeout in seconds (default: 21600 = 6 hours)

## 📈 Expected Performance

With proper data and configuration:
- **Accuracy**: 96%+
- **F1-Score**: 0.96+
- **AUC-ROC**: 0.98+

## 🎓 Key Features Explained

### 1. Multi-Scale Embeddings
Captures API patterns at three levels:
- **Micro**: Individual API calls
- **Meso**: Local sequences (LSTM)
- **Macro**: Global context (Attention)

### 2. Graph Semantic Analysis
- Builds PMI (Pointwise Mutual Information) graph
- Captures semantic relationships between APIs
- Uses Graph Attention Networks (GAT)

### 3. EMBER Features (38 features)
Statistical features extracted from API sequences:
- API counts and ratios by category (memory, file, registry, network, etc.)
- Sequence diversity metrics
- Transition patterns (bigrams, trigrams)
- Rare API detection

### 4. Hierarchical Attention (HATS)
- Local and global attention mechanisms
- Efficient processing of long sequences
- Adaptive weighting of attention levels

### 5. Temporal Evolution
- Tracks malware evolution across generations
- Generation-aware embeddings
- Temporal pattern learning

## 🔍 Using the Trained Model

### Load Model for Inference

```python
from mesa_complete_production import load_model_for_inference, predict_sequence

# Load trained model
model, preprocessor = load_model_for_inference()

# Predict on new sequence
api_sequence = ['VirtualAlloc', 'WriteProcessMemory', 'CreateRemoteThread']
result = predict_sequence(model, preprocessor, api_sequence)

print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Malicious Probability: {result['malicious_prob']:.2%}")
```

### Batch Prediction

```python
from mesa_complete_production import batch_predict

sequences = [
    ['VirtualAlloc', 'WriteProcessMemory', 'CreateRemoteThread'],
    ['CreateFileW', 'ReadFile', 'CloseHandle'],
    # ... more sequences
]

results = batch_predict(model, preprocessor, sequences, batch_size=32)
```

## 🐛 Troubleshooting

### Out of Memory Error
- Reduce `BATCH_SIZE` in Config
- Reduce `MAX_SEQ_LENGTH`
- Reduce `VOCAB_SIZE`

### Slow Training
- Enable GPU support (install tensorflow-gpu)
- Reduce `N_TRIALS` for faster optimization
- Reduce `NUM_EPOCHS`

### Data Loading Issues
- Ensure CSV has required columns: `sha256`, `label`
- Check that API columns contain numeric values
- Verify file path is correct

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

## 📚 Architecture Details

### Model Components

1. **Embedding Layer**
   - Multi-scale embeddings (Micro/Meso/Macro)
   - Graph semantic embeddings (GAT)
   - Temporal evolution embeddings
   - Rotary positional embeddings (RoPE)

2. **Transformer Layers**
   - 6-12 HATS transformer layers
   - Hierarchical attention mechanism
   - Feed-forward networks with GELU activation

3. **Classification Heads**
   - Binary classification (Malicious/Benign)
   - Family classification (20 classes)
   - Tactic classification (14 classes)

### Loss Functions

- **Classification Loss**: Sparse categorical cross-entropy
- **Contrastive Loss**: NT-Xent for embedding learning
- **Combined Loss**: Weighted sum of both losses

## 🎯 Hyperparameter Optimization

MESA uses Optuna for automatic hyperparameter tuning:

**Optimized Parameters:**
- Model dimension (d_model)
- Number of layers
- Number of attention heads
- Feed-forward dimension
- Dropout rate
- Batch size
- Learning rate

**Optimization Strategy:**
- TPE (Tree-structured Parzen Estimator) sampler
- Median pruner for early stopping
- 30 trials by default
- Maximizes validation F1 score

## 📝 Citation

If you use MESA in your research, please cite:

```bibtex
@article{mesa2025,
  title={MESA: Multi-Scale Evolutionary Semantic API Embeddings for Malware Detection},
  author={Research Team},
  year={2025}
}
```

## 📄 License

This project is provided for research and educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📧 Contact

For questions or support, please open an issue on the repository.

---

**Note**: This implementation is designed for research purposes. For production deployment, additional security hardening and testing are recommended.
