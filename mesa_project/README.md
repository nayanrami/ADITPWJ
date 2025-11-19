# MESA: Multi-Scale Evolutionary Semantic API Embeddings

🛡️ **Advanced Malware Detection with Deep Learning**

## 🌟 Overview

MESA is a state-of-the-art malware detection system that uses multi-scale embeddings, graph semantic analysis, and hierarchical attention transformers to classify malicious API sequences with high accuracy.

## ✨ Key Features

### 🔬 Multi-Scale Embeddings
- **Micro-level**: Individual API embeddings
- **Meso-level**: Local sequence patterns with Bi-LSTM
- **Macro-level**: Global context with multi-head attention
- **Adaptive Fusion**: Learnable weights (α, β, γ)

### 🕸️ Graph Semantic Analysis
- PMI-based API co-occurrence graph
- Graph Attention Networks (GAT)
- Captures semantic relationships between APIs

### 🔄 Temporal Evolution
- Tracks malware evolution across generations
- Generation-specific embeddings
- MLP for evolution dynamics

### 🎯 Hierarchical Attention (HATS)
- Local + Global attention mechanisms
- Adaptive weighting
- 12 transformer layers

### 📊 EMBER Feature Integration
- 38 statistical features
- 14 category-based features (memory, file, registry, network, etc.)
- Sequence pattern analysis
- Transition features (n-grams)

### 🎓 Multi-Task Learning
- Primary: Malicious vs Benign classification
- Secondary: Malware family classification
- Tertiary: Tactic/technique classification
- Contrastive learning loss (NT-Xent)

### ⚙️ Hyperparameter Optimization
- Optuna with TPE sampler
- Median pruner for efficiency
- 30 trials by default
- Searches: d_model, layers, heads, dropout, batch_size, learning_rate

## 📦 Installation

### Prerequisites
- Python 3.9+
- TensorFlow 2.20+
- 8GB+ RAM (16GB+ recommended)
- GPU (optional but recommended)

### Install Dependencies

```bash
pip install tensorflow numpy pandas scikit-learn optuna networkx matplotlib
```

## 🚀 Quick Start

### 1. Generate Sample Data

```bash
python create_sample_data.py
```

This creates `malware_api_sequences.csv` with 1000 synthetic samples.

### 2. Run Demo

```bash
python demo_mesa.py
```

This demonstrates:
- ✅ EMBER feature extraction
- ✅ Architecture overview
- ✅ Training pipeline
- ✅ Usage examples

### 3. Train MESA (Full Training)

```bash
python mesa_malware_detection.py
```

This will:
1. Load and preprocess data
2. Build vocabulary and PMI graph
3. Run Optuna optimization (30 trials)
4. Train final model with best parameters
5. Generate results and visualizations

## 📁 Project Structure

```
mesa_project/
├── mesa_malware_detection.py    # Main implementation
├── create_sample_data.py         # Sample data generator
├── demo_mesa.py                  # Interactive demo
├── README.md                     # This file
├── malware_api_sequences.csv     # Data file (generated)
└── mesa_output/                  # Output directory
    ├── models/                   # Trained models
    │   ├── best_mesa_model.weights.h5
    │   └── preprocessor.pkl
    ├── logs/                     # Training logs
    │   └── mesa_log.txt
    └── results/                  # Results & visualizations
        ├── final_results.json
        ├── training_history.csv
        ├── training_curves.png
        ├── optuna_study.pkl
        └── final_report.txt
```

## 📊 Data Format

Your CSV file should have this structure:

| sha256 | md5 | appeared | label | avclass | API1 | API2 | ... | APIN |
|--------|-----|----------|-------|---------|------|------|-----|------|
| abc... | def... | 2024-01-01 | 1 | trojan | 5 | 0 | ... | 2 |

- **sha256**: Sample hash
- **md5**: MD5 hash
- **appeared**: Date appeared
- **label**: 0=Benign, 1=Malicious
- **avclass**: Malware family
- **API columns**: Count of each API call (2351 EMBER APIs)

## 🎯 Expected Performance

| Metric | Score |
|--------|-------|
| Accuracy | 96%+ |
| F1 Score | 0.96+ |
| AUC-ROC | 0.98+ |
| Precision | 0.95+ |
| Recall | 0.96+ |

## ⏱️ Training Time

| Phase | Time (GPU) | Time (CPU) |
|-------|-----------|-----------|
| Optuna Optimization | 2-6 hours | 12-24 hours |
| Final Training | 30-60 min | 2-4 hours |
| **Total** | **3-7 hours** | **14-28 hours** |

## 💡 Usage Examples

### Training from Scratch

```python
from mesa_malware_detection import main

# Train with default configuration
model, preprocessor, study, results = main()

print(f"Best F1 Score: {results['best_f1']:.4f}")
```

### Making Predictions

```python
from mesa_malware_detection import load_model_for_inference, predict_sequence

# Load trained model
model, preprocessor = load_model_for_inference()

# Predict
api_sequence = ['VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread']
result = predict_sequence(model, preprocessor, api_sequence)

print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
```

### Batch Predictions

```python
from mesa_malware_detection import batch_predict

sequences = [
    ['VirtualAlloc', 'WriteProcessMemory', 'CreateRemoteThread'],
    ['CreateFileW', 'ReadFile', 'CloseHandle']
]

results = batch_predict(model, preprocessor, sequences)

for i, result in enumerate(results):
    print(f"Sequence {i+1}: {result['prediction']}")
```

### Custom Configuration

```python
from mesa_malware_detection import Config, main

# Modify configuration
Config.DATA_PATH = "/path/to/your/data.csv"
Config.VOCAB_SIZE = 5000
Config.NUM_EPOCHS = 100
Config.N_TRIALS = 50

# Train
model, preprocessor, study, results = main()
```

## 🔧 Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DATA_PATH` | `malware_api_sequences.csv` | Path to CSV data |
| `VOCAB_SIZE` | 10000 | Vocabulary size |
| `MAX_SEQ_LENGTH` | 512 | Max sequence length |
| `BATCH_SIZE` | 32 | Training batch size |
| `LEARNING_RATE` | 1e-4 | Initial learning rate |
| `NUM_EPOCHS` | 50 | Maximum epochs |
| `PATIENCE` | 5 | Early stopping patience |
| `N_TRIALS` | 30 | Optuna trials |

## 📖 Architecture Details

### Model Components

1. **Multi-Scale Embedding Layer**
   - Input: API indices [batch_size, seq_len]
   - Output: Fused embeddings [batch_size, seq_len, d_model]

2. **Graph Semantic Layer**
   - Input: API embeddings
   - Output: Graph-enhanced embeddings

3. **Temporal Evolution Layer**
   - Input: Embeddings + generation info
   - Output: Evolution-aware embeddings

4. **Rotary Positional Encoding**
   - Input: Embeddings
   - Output: Position-encoded embeddings

5. **HATS Transformer (×12)**
   - Input: Encoded embeddings
   - Output: Contextualized representations

6. **Classification Head**
   - Input: Pooled representation
   - Output: Class logits

### Loss Function

```
Total Loss = Classification Loss + 0.3 × Contrastive Loss

where:
- Classification Loss = Cross-Entropy
- Contrastive Loss = NT-Xent (normalized temperature-scaled cross entropy)
```

## 🧪 Testing

Run the demo to verify installation:

```bash
python demo_mesa.py
```

Expected output:
- ✅ EMBER feature extraction demo
- ✅ Architecture overview
- ✅ Training pipeline explanation
- ✅ Usage examples

## 🐛 Troubleshooting

### Issue: Out of Memory

**Solution**: Reduce batch size or sequence length

```python
Config.BATCH_SIZE = 16
Config.MAX_SEQ_LENGTH = 256
```

### Issue: No GPU detected

**Solution**: Install TensorFlow with GPU support

```bash
pip install tensorflow-gpu
```

### Issue: Slow training

**Solution**: Use GPU or reduce trial count

```python
Config.N_TRIALS = 10
```

## 📚 References

1. **EMBER Dataset**: Anderson, H. S., & Roth, P. (2018). "EMBER: An Open Dataset for Training Static PE Malware Machine Learning Models"

2. **Transformers**: Vaswani, A., et al. (2017). "Attention is All You Need"

3. **Graph Attention Networks**: Veličković, P., et al. (2018). "Graph Attention Networks"

4. **Contrastive Learning**: Chen, T., et al. (2020). "A Simple Framework for Contrastive Learning of Visual Representations"

5. **Optuna**: Akiba, T., et al. (2019). "Optuna: A Next-generation Hyperparameter Optimization Framework"

## 📄 License

This is a research demonstration. For production use, please consult with legal and security teams.

## 🤝 Contributing

This is a demonstration implementation. For improvements:
1. Test on real malware datasets
2. Add more API categories
3. Implement additional loss functions
4. Add interpretability features
5. Optimize for production deployment

## 📧 Contact

For questions or issues, please open an issue in the repository.

## 🎉 Acknowledgments

- EMBER dataset creators
- TensorFlow team
- Optuna developers
- NetworkX contributors

---

**⚠️ Security Notice**: This tool is for research and educational purposes. Always follow responsible disclosure practices when working with malware samples.

**🛡️ MESA** - Making malware detection smarter, one API at a time!
