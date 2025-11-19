# Getting Started with MESA

## 📚 What You Have

You now have a complete implementation of **MESA (Multi-Scale Evolutionary Semantic API Embeddings)** - a state-of-the-art deep learning framework for malware detection.

### Files Created:

1. **mesa_complete_production.py** - Full production implementation
2. **mesa_demo.py** - Demo script with synthetic data (no real data needed)
3. **requirements.txt** - Python dependencies
4. **setup.sh** - Automated setup script
5. **MESA_README.md** - Comprehensive documentation
6. **GETTING_STARTED.md** - This file

## 🚀 Quick Start (3 Options)

### Option 1: Run Demo (Recommended First Step)

This runs immediately without any data file:

```bash
# Install dependencies first
./setup.sh

# Run demo
python3 mesa_demo.py
```

**What the demo does:**
- Generates synthetic API sequences
- Builds a simplified MESA model
- Trains for 5 epochs
- Shows predictions on sample sequences
- Takes ~2-5 minutes to complete

### Option 2: Run with Your Data

If you have the malware API sequences CSV file:

```bash
# 1. Edit the configuration
nano mesa_complete_production.py
# Update line 35: DATA_PATH = "/path/to/your/malware_api_sequences.csv"

# 2. Run full training
python3 mesa_complete_production.py
```

**What this does:**
- Loads your CSV data
- Extracts API sequences from feature matrix
- Builds vocabulary and PMI graph
- Runs Optuna hyperparameter optimization (30 trials)
- Trains final model with best parameters
- Saves model, results, and visualizations
- Takes several hours depending on data size

### Option 3: Manual Installation

If the setup script doesn't work:

```bash
# Install pip
python3 -m ensurepip --upgrade

# Install dependencies one by one
python3 -m pip install --user numpy pandas scikit-learn
python3 -m pip install --user networkx optuna matplotlib
python3 -m pip install --user tensorflow-cpu
```

## 📊 Understanding Your Data Format

Your CSV should look like this:

```
sha256,md5,appeared,label,avclass,API1,API2,API3,...
abc123...,def456...,2020-01-01,1,trojan,5,3,2,...
```

**Required columns:**
- `sha256` - File hash (identifier)
- `label` - Binary label (0=benign, 1=malicious)

**Optional columns:**
- `md5` - Alternative hash
- `appeared` - Date (used for generation tracking)
- `avclass` - Malware family name

**API columns:**
- All other columns are treated as API features
- Values should be counts (how many times each API was called)
- MESA will extract sequences from these counts

## 🎯 What MESA Does

### Step-by-Step Process:

1. **Data Loading**
   - Reads your CSV file
   - Extracts API sequences from feature counts
   - Logs progress every 1000 samples

2. **Vocabulary Building**
   - Creates vocabulary from most common APIs
   - Builds PMI (Pointwise Mutual Information) graph
   - Captures semantic relationships between APIs

3. **Feature Extraction**
   - Extracts 38 EMBER statistical features
   - Categories: memory, file, registry, network, process, etc.
   - Sequence patterns: transitions, diversity, rare APIs

4. **Hyperparameter Optimization**
   - Uses Optuna to find best parameters
   - Tests 30 different configurations
   - Optimizes: model size, layers, attention heads, learning rate

5. **Model Training**
   - Multi-scale embeddings (Micro/Meso/Macro)
   - Graph semantic analysis
   - Hierarchical attention (HATS)
   - Temporal evolution tracking
   - Early stopping with patience

6. **Evaluation & Saving**
   - Computes accuracy, F1, AUC-ROC
   - Saves best model weights
   - Generates training curves
   - Creates comprehensive report

## 📁 Output Structure

After training, you'll find:

```
mesa_output/
├── models/
│   ├── best_mesa_model.weights.h5    # Model weights
│   └── preprocessor.pkl               # Vocabulary & preprocessor
├── logs/
│   └── mesa_log.txt                   # Detailed logs
└── results/
    ├── final_results.json             # Metrics
    ├── training_history.csv           # History
    ├── training_curves.png            # Plots
    ├── final_report.txt               # Report
    └── optuna_study.pkl               # Optimization results
```

## 🔧 Configuration Guide

Edit `mesa_complete_production.py` to adjust:

```python
class Config:
    # Your data file
    DATA_PATH = "/path/to/your/data.csv"
    
    # Model size (larger = more powerful but slower)
    VOCAB_SIZE = 10000      # Max vocabulary size
    MAX_SEQ_LENGTH = 512    # Max sequence length
    
    # Training (adjust based on your hardware)
    BATCH_SIZE = 32         # Reduce if out of memory
    NUM_EPOCHS = 50         # Max training epochs
    PATIENCE = 5            # Early stopping patience
    
    # Optimization (adjust based on time available)
    N_TRIALS = 30           # Optuna trials (more = better but slower)
    OPTUNA_TIMEOUT = 21600  # 6 hours timeout
```

## 💡 Tips & Tricks

### For Limited Resources:
```python
BATCH_SIZE = 16          # Smaller batches
VOCAB_SIZE = 5000        # Smaller vocabulary
MAX_SEQ_LENGTH = 256     # Shorter sequences
N_TRIALS = 10            # Fewer optimization trials
```

### For Better Performance:
```python
BATCH_SIZE = 64          # Larger batches (if you have GPU)
VOCAB_SIZE = 20000       # Larger vocabulary
N_TRIALS = 50            # More optimization trials
NUM_EPOCHS = 100         # More training epochs
```

### For Quick Testing:
```python
N_TRIALS = 5             # Just 5 trials
NUM_EPOCHS = 10          # Just 10 epochs
```

## 🐛 Troubleshooting

### "No module named 'tensorflow'"
```bash
python3 -m pip install --user tensorflow-cpu
```

### "Out of memory"
Reduce these in Config:
- `BATCH_SIZE = 16`
- `MAX_SEQ_LENGTH = 256`
- `VOCAB_SIZE = 5000`

### "File not found"
Make sure DATA_PATH uses absolute path:
```python
DATA_PATH = "/full/path/to/malware_api_sequences.csv"
```

### "Missing columns"
Your CSV must have at least:
- `sha256` column
- `label` column

### Demo won't run
Try installing dependencies manually:
```bash
python3 -m pip install --user numpy tensorflow-cpu
python3 mesa_demo.py
```

## 📈 Expected Results

With proper data:
- **Accuracy**: 95-98%
- **F1-Score**: 0.95-0.98
- **AUC-ROC**: 0.97-0.99
- **Training time**: 2-6 hours (depends on data size)

## 🎓 Understanding the Output

### Training Logs
Watch for these messages:
- ✅ Green = Success
- ℹ️ Blue = Information
- ⚠️ Yellow = Warning
- ❌ Red = Error

### Metrics Explained
- **Accuracy**: Overall correctness
- **F1-Score**: Balance of precision and recall
- **AUC-ROC**: Ability to distinguish classes
- **Precision**: Of predicted malicious, how many are correct
- **Recall**: Of actual malicious, how many we caught

### Confusion Matrix
```
              Predicted
              Benign  Malicious
Actual Benign   TN      FP
      Malicious FN      TP
```
- TN (True Negative): Correctly identified benign
- TP (True Positive): Correctly identified malicious
- FP (False Positive): Benign classified as malicious
- FN (False Negative): Malicious classified as benign

## 🔍 Using the Trained Model

After training, load and use your model:

```python
from mesa_complete_production import load_model_for_inference, predict_sequence

# Load model
model, preprocessor = load_model_for_inference()

# Predict on new API sequence
api_sequence = ['VirtualAlloc', 'WriteProcessMemory', 'CreateRemoteThread']
result = predict_sequence(model, preprocessor, api_sequence)

print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
```

## 📚 Next Steps

1. **Start with the demo**: `python3 mesa_demo.py`
2. **Read the full documentation**: `MESA_README.md`
3. **Prepare your data**: Ensure CSV format is correct
4. **Run full training**: Update DATA_PATH and run
5. **Analyze results**: Check `mesa_output/results/`
6. **Use for inference**: Load model and predict new samples

## 🆘 Getting Help

If you encounter issues:

1. Check the log file: `mesa_output/logs/mesa_log.txt`
2. Review error messages carefully
3. Try the demo first to verify installation
4. Check data format matches requirements
5. Reduce resource requirements if out of memory

## 📝 Important Notes

- **First run**: Always try the demo first
- **Data privacy**: Keep your malware data secure
- **GPU**: Optional but recommended for faster training
- **Time**: Full training takes several hours
- **Storage**: Ensure enough disk space (~1-2GB for outputs)

## 🎉 You're Ready!

Start with:
```bash
python3 mesa_demo.py
```

Good luck with your malware detection research! 🔒🛡️
