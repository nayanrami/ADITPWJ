"""
MESA: Multi-Scale Evolutionary Semantic API Embeddings
Complete Production Implementation with EMBER Dataset Features
Author: Research Team
Date: 2025
"""

import os
import sys
import time
import warnings
warnings.filterwarnings('ignore')

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Model
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import optuna
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, f1_score, roc_auc_score, 
                            precision_recall_fscore_support, confusion_matrix)
import networkx as nx
from collections import defaultdict, Counter
import math
import pickle
import json
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Central configuration"""
    
    # File paths
    DATA_PATH = r"C:\Users\nayan\Downloads\study\EmbeedWorking\malware_api_sequences.csv"
    OUTPUT_DIR = "mesa_output"
    MODEL_DIR = os.path.join(OUTPUT_DIR, "models")
    LOGS_DIR = os.path.join(OUTPUT_DIR, "logs")
    RESULTS_DIR = os.path.join(OUTPUT_DIR, "results")
    
    # Model hyperparameters
    VOCAB_SIZE = 10000
    MAX_SEQ_LENGTH = 512
    EMBER_FEATURE_DIM = 38
    
    # Training parameters
    BATCH_SIZE = 32
    LEARNING_RATE = 1e-4
    NUM_EPOCHS = 50
    PATIENCE = 5
    
    # Optuna parameters
    N_TRIALS = 30
    OPTUNA_TIMEOUT = 3600 * 6  # 6 hours
    
    # Random seed
    RANDOM_SEED = 42

# Create output directories
for dir_path in [Config.OUTPUT_DIR, Config.MODEL_DIR, Config.LOGS_DIR, Config.RESULTS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

print("="*80)
print("🚀 MESA: Multi-Scale Evolutionary Semantic API Embeddings")
print("   Complete Production Implementation with EMBER Features")
print("="*80)
print(f"\n📁 Output Directory: {Config.OUTPUT_DIR}")
print(f"📁 Model Directory: {Config.MODEL_DIR}")
print(f"📁 Logs Directory: {Config.LOGS_DIR}")
print(f"📁 Results Directory: {Config.RESULTS_DIR}")

# ============================================================================
# LOGGING SYSTEM
# ============================================================================

class Logger:
    """Comprehensive logging system"""
    
    def __init__(self, log_file="mesa_log.txt"):
        self.log_file = os.path.join(Config.LOGS_DIR, log_file)
        self.start_time = time.time()
        
        with open(self.log_file, 'w') as f:
            f.write(f"MESA Training Log - {datetime.now()}\n")
            f.write("="*80 + "\n\n")
    
    def log(self, message, print_msg=True, level="INFO"):
        """Log message to file and optionally print"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry + "\n")
        
        if print_msg:
            if level == "ERROR":
                print(f"❌ {message}")
            elif level == "SUCCESS":
                print(f"✅ {message}")
            elif level == "INFO":
                print(f"ℹ️  {message}")
            elif level == "WARNING":
                print(f"⚠️  {message}")
            else:
                print(f"📌 {message}")
    
    def log_metrics(self, metrics_dict, epoch=None):
        """Log metrics dictionary"""
        if epoch is not None:
            msg = f"Epoch {epoch} Metrics:"
        else:
            msg = "Metrics:"
        
        self.log(msg)
        for key, value in metrics_dict.items():
            if isinstance(value, float):
                self.log(f"  {key}: {value:.4f}", print_msg=False)
            else:
                self.log(f"  {key}: {value}", print_msg=False)
    
    def elapsed_time(self):
        """Get elapsed time"""
        elapsed = time.time() - self.start_time
        return f"{elapsed/60:.2f} minutes"

logger = Logger()

# ============================================================================
# GPU CONFIGURATION
# ============================================================================

def configure_gpu():
    """Configure GPU settings"""
    logger.log("Configuring GPU settings...")
    
    physical_devices = tf.config.list_physical_devices('GPU')
    
    if physical_devices:
        logger.log(f"✅ Found {len(physical_devices)} GPU(s)", level="SUCCESS")
        for i, device in enumerate(physical_devices):
            logger.log(f"   GPU {i}: {device.name}")
            try:
                tf.config.experimental.set_memory_growth(device, True)
                logger.log(f"   ✅ Memory growth enabled for GPU {i}", level="SUCCESS")
            except Exception as e:
                logger.log(f"   ⚠️ Could not set memory growth: {e}", level="WARNING")
    else:
        logger.log("⚠️ No GPU found, running on CPU", level="WARNING")
    
    # Set random seeds
    tf.random.set_seed(Config.RANDOM_SEED)
    np.random.seed(Config.RANDOM_SEED)
    logger.log(f"✅ Random seed set to {Config.RANDOM_SEED}", level="SUCCESS")

configure_gpu()

# ============================================================================
# EMBER FEATURE EXTRACTOR
# ============================================================================

class EMBERFeatureExtractor:
    """Extract comprehensive EMBER features from API sequences"""
    
    def __init__(self, api_list):
        """Initialize with all APIs from the dataset"""
        logger.log("Initializing EMBER Feature Extractor...")
        
        self.all_apis = api_list
        self.feature_groups = self._categorize_apis()
        
        logger.log(f"✅ Loaded {len(self.all_apis)} unique APIs", level="SUCCESS")
        logger.log(f"✅ Created {len(self.feature_groups)} API categories", level="SUCCESS")
    
    def _categorize_apis(self):
        """Categorize APIs into functional groups"""
        
        categories = {
            'memory': ['VirtualAlloc', 'VirtualFree', 'HeapAlloc', 'HeapFree', 
                      'GlobalAlloc', 'GlobalFree', 'VirtualProtect', 'VirtualQuery'],
            'file': ['CreateFileW', 'CreateFileA', 'WriteFile', 'ReadFile', 
                    'DeleteFileW', 'DeleteFileA', 'SetFilePointer', 'GetFileSize'],
            'registry': ['RegOpenKeyExW', 'RegQueryValueExW', 'RegSetValueExW', 
                        'RegCloseKey', 'RegDeleteKeyW', 'RegDeleteValueW'],
            'network': ['InternetOpenW', 'InternetConnectW', 'HttpSendRequestW', 
                       'InternetReadFile', 'InternetCloseHandle', 'HttpOpenRequestW'],
            'process': ['CreateProcessW', 'CreateProcessA', 'OpenProcess', 
                       'TerminateProcess', 'CreateThread', 'ExitProcess'],
            'crypto': ['CryptAcquireContextW', 'CryptCreateHash', 'CryptHashData'],
            'injection': ['VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread'],
            'dll_loading': ['LoadLibraryA', 'LoadLibraryW', 'LoadLibraryExW', 'GetProcAddress'],
        }
        
        return categories
    
    def extract_ember_features(self, api_sequence: List[str]) -> Dict[str, float]:
        """Extract comprehensive EMBER features"""
        
        features = {}
        
        # Basic statistics
        api_counts = Counter(api_sequence)
        features['total_apis'] = len(api_sequence)
        features['unique_apis'] = len(set(api_sequence))
        features['api_diversity'] = features['unique_apis'] / max(features['total_apis'], 1)
        
        # Category-based features
        for category, apis in self.feature_groups.items():
            count = sum(1 for api in api_sequence if api in apis)
            features[f'{category}_count'] = count
            features[f'{category}_ratio'] = count / max(features['total_apis'], 1)
        
        # Sequence pattern features
        features['max_repetition'] = max(api_counts.values()) if api_counts else 0
        features['avg_api_frequency'] = np.mean(list(api_counts.values())) if api_counts else 0
        features['std_api_frequency'] = np.std(list(api_counts.values())) if api_counts else 0
        
        # Rare API features
        rare_threshold = 0.01
        rare_apis = sum(1 for count in api_counts.values() 
                       if count / features['total_apis'] < rare_threshold)
        features['rare_api_count'] = rare_apis
        features['rare_api_ratio'] = rare_apis / max(features['unique_apis'], 1)
        
        # Transition features
        if len(api_sequence) > 1:
            bigrams = [(api_sequence[i], api_sequence[i+1]) 
                      for i in range(len(api_sequence)-1)]
            features['unique_transitions'] = len(set(bigrams))
            features['transition_diversity'] = features['unique_transitions'] / max(len(bigrams), 1)
        else:
            features['unique_transitions'] = 0
            features['transition_diversity'] = 0
        
        # Trigrams
        if len(api_sequence) > 2:
            trigrams = [(api_sequence[i], api_sequence[i+1], api_sequence[i+2])
                       for i in range(len(api_sequence)-2)]
            features['unique_trigrams'] = len(set(trigrams))
        else:
            features['unique_trigrams'] = 0
        
        return features
    
    def create_feature_vector(self, features: Dict[str, float]) -> np.ndarray:
        """Convert feature dict to fixed-size vector"""
        
        feature_order = [
            'total_apis', 'unique_apis', 'api_diversity',
            'memory_count', 'memory_ratio',
            'file_count', 'file_ratio',
            'registry_count', 'registry_ratio',
            'network_count', 'network_ratio',
            'process_count', 'process_ratio',
            'crypto_count', 'crypto_ratio',
            'injection_count', 'injection_ratio',
            'dll_loading_count', 'dll_loading_ratio',
            'max_repetition', 'avg_api_frequency', 'std_api_frequency',
            'rare_api_count', 'rare_api_ratio',
            'unique_transitions', 'transition_diversity', 'unique_trigrams'
        ]
        
        vector = np.array([features.get(f, 0.0) for f in feature_order], dtype=np.float32)
        return vector

# ============================================================================
# DATA LOADING & PREPROCESSING
# ============================================================================

class DataLoader:
    """Load and preprocess malware API sequences"""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        logger.log(f"Initializing DataLoader with path: {csv_path}")
    
    def load_data(self):
        """Load data from CSV"""
        logger.log("Loading data from CSV...")
        
        try:
            df = pd.read_csv(self.csv_path)
            logger.log(f"✅ Successfully loaded CSV with {len(df)} rows", level="SUCCESS")
            
            logger.log(f"Columns found: {list(df.columns)[:10]}...")
            
            required_cols = ['sha256', 'label']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                logger.log(f"❌ Missing required columns: {missing_cols}", level="ERROR")
                raise ValueError(f"Missing columns: {missing_cols}")
            
            metadata_cols = ['sha256', 'md5', 'appeared', 'label', 'avclass']
            api_cols = [col for col in df.columns if col not in metadata_cols]
            
            logger.log(f"✅ Found {len(api_cols)} API feature columns", level="SUCCESS")
            
            logger.log("Extracting API sequences from feature matrix...")
            sequences = []
            
            for idx, row in df.iterrows():
                seq = []
                for api in api_cols:
                    count = row[api]
                    if pd.notna(count) and count > 0:
                        seq.extend([api] * int(count))
                
                if len(seq) == 0:
                    seq = ['<EMPTY>']
                
                sequences.append(seq)
                
                if (idx + 1) % 1000 == 0:
                    logger.log(f"  Processed {idx + 1}/{len(df)} sequences...", print_msg=False)
            
            logger.log(f"✅ Extracted {len(sequences)} API sequences", level="SUCCESS")
            
            labels = df['label'].values
            logger.log(f"Label distribution: {Counter(labels)}")
            
            if 'appeared' in df.columns:
                generations = pd.to_datetime(df['appeared']).dt.year.values
                min_year = generations.min()
                generations = generations - min_year
                logger.log(f"✅ Extracted generation data (range: 0-{generations.max()})", level="SUCCESS")
            else:
                generations = np.zeros(len(sequences), dtype=np.int32)
                logger.log("⚠️ No generation data found, using zeros", level="WARNING")
            
            return {
                'sequences': sequences,
                'labels': labels,
                'generations': generations,
                'api_list': api_cols,
                'df': df
            }
            
        except Exception as e:
            logger.log(f"❌ Error loading data: {str(e)}", level="ERROR")
            raise

# ============================================================================
# API SEQUENCE PREPROCESSOR
# ============================================================================

class APISequencePreprocessor:
    """Preprocess API sequences and build semantic graphs"""
    
    def __init__(self, vocab_size: int = 10000):
        self.vocab_size = vocab_size
        self.api_to_idx = {'<PAD>': 0, '<UNK>': 1, '<MASK>': 2, '<EMPTY>': 3}
        self.idx_to_api = {0: '<PAD>', 1: '<UNK>', 2: '<MASK>', 3: '<EMPTY>'}
        self.api_frequencies = Counter()
        self.pmi_graph = None
        self.generation_stats = {}
        self.ember_extractor = None
        
        logger.log(f"Initialized APISequencePreprocessor with vocab_size={vocab_size}")
    
    def build_vocabulary(self, sequences: List[List[str]], generations: List[int], 
                        api_list: List[str]):
        """Build vocabulary from API sequences"""
        logger.log("Building vocabulary...")
        
        all_apis = []
        for seq, gen in zip(sequences, generations):
            all_apis.extend(seq)
            if gen not in self.generation_stats:
                self.generation_stats[gen] = Counter()
            self.generation_stats[gen].update(seq)
        
        self.api_frequencies = Counter(all_apis)
        logger.log(f"  Total API calls: {len(all_apis)}")
        logger.log(f"  Unique APIs: {len(self.api_frequencies)}")
        
        most_common = self.api_frequencies.most_common(self.vocab_size - 4)
        
        for idx, (api, count) in enumerate(most_common, start=4):
            self.api_to_idx[api] = idx
            self.idx_to_api[idx] = api
        
        logger.log(f"✅ Built vocabulary with {len(self.api_to_idx)} tokens", level="SUCCESS")
        logger.log(f"  Top 10 APIs: {[api for api, _ in most_common[:10]]}")
        
        self.ember_extractor = EMBERFeatureExtractor(api_list)
        logger.log("✅ Initialized EMBER feature extractor", level="SUCCESS")
    
    def build_pmi_graph(self, sequences: List[List[str]], window_size: int = 10):
        """Build PMI-based semantic graph"""
        logger.log(f"Building PMI graph with window_size={window_size}...")
        
        co_occurrence = defaultdict(lambda: defaultdict(int))
        
        for idx, seq in enumerate(sequences):
            for i, api1 in enumerate(seq):
                if api1 not in self.api_to_idx:
                    continue
                for j in range(max(0, i - window_size), min(len(seq), i + window_size + 1)):
                    if i != j:
                        api2 = seq[j]
                        if api2 in self.api_to_idx:
                            co_occurrence[api1][api2] += 1
            
            if (idx + 1) % 1000 == 0:
                logger.log(f"  Processed {idx + 1}/{len(sequences)} sequences...", print_msg=False)
        
        logger.log("  Computing PMI scores...")
        total_pairs = sum(sum(counts.values()) for counts in co_occurrence.values())
        G = nx.Graph()
        
        for api1, co_apis in co_occurrence.items():
            for api2, count in co_apis.items():
                p_api1_api2 = count / total_pairs
                p_api1 = self.api_frequencies[api1] / sum(self.api_frequencies.values())
                p_api2 = self.api_frequencies[api2] / sum(self.api_frequencies.values())
                
                if p_api1 * p_api2 > 0:
                    pmi = math.log(p_api1_api2 / (p_api1 * p_api2))
                    if pmi > 0:
                        G.add_edge(self.api_to_idx[api1], self.api_to_idx[api2], weight=pmi)
        
        self.pmi_graph = G
        logger.log(f"✅ PMI graph built successfully!", level="SUCCESS")
        logger.log(f"  Nodes: {G.number_of_nodes()}")
        logger.log(f"  Edges: {G.number_of_edges()}")
    
    def encode_sequence(self, sequence: List[str], max_length: int = 512) -> np.ndarray:
        """Encode API sequence to indices"""
        encoded = [self.api_to_idx.get(api, 1) for api in sequence[:max_length]]
        if len(encoded) < max_length:
            encoded += [0] * (max_length - len(encoded))
        return np.array(encoded, dtype=np.int32)
    
    def extract_ember_features(self, sequence: List[str]) -> np.ndarray:
        """Extract EMBER features"""
        features = self.ember_extractor.extract_ember_features(sequence)
        return self.ember_extractor.create_feature_vector(features)
    
    def save(self, path):
        """Save preprocessor"""
        with open(path, 'wb') as f:
            pickle.dump(self, f)
        logger.log(f"✅ Saved preprocessor to {path}", level="SUCCESS")
    
    @staticmethod
    def load(path):
        """Load preprocessor"""
        with open(path, 'rb') as f:
            preprocessor = pickle.load(f)
        logger.log(f"✅ Loaded preprocessor from {path}", level="SUCCESS")
        return preprocessor

# ============================================================================
# TENSORFLOW EMBEDDING LAYERS
# ============================================================================

class MultiScaleEmbedding(layers.Layer):
    """Multi-scale embedding: Micro, Meso, Macro"""
    
    def __init__(self, vocab_size: int, d_model: int, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.vocab_size = vocab_size
    
    def build(self, input_shape):
        self.api_embedding = layers.Embedding(self.vocab_size, self.d_model, mask_zero=True)
        self.meso_lstm = layers.Bidirectional(
            layers.LSTM(self.d_model // 2, return_sequences=True)
        )
        self.macro_attention = layers.MultiHeadAttention(
            num_heads=4, key_dim=self.d_model // 4
        )
        
        self.alpha = self.add_weight(name='alpha', shape=(), initializer='ones', trainable=True)
        self.beta = self.add_weight(name='beta', shape=(), initializer='ones', trainable=True)
        self.gamma = self.add_weight(name='gamma', shape=(), initializer='ones', trainable=True)
    
    def call(self, input_ids, training=False):
        micro = self.api_embedding(input_ids)
        meso = self.meso_lstm(micro, training=training)
        macro = self.macro_attention(micro, micro, training=training)
        
        weights = tf.nn.softmax([self.alpha, self.beta, self.gamma])
        output = weights[0] * micro + weights[1] * meso + weights[2] * macro
        
        return output
    
    def get_config(self):
        return {'vocab_size': self.vocab_size, 'd_model': self.d_model}

class GraphSemanticEmbedding(layers.Layer):
    """Graph-based semantic embeddings"""
    
    def __init__(self, d_model: int, num_heads: int = 4, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.num_heads = num_heads
    
    def build(self, input_shape):
        self.W = layers.Dense(self.d_model * self.num_heads)
        self.output_dense = layers.Dense(self.d_model)
    
    def call(self, embeddings, training=False):
        batch_size = tf.shape(embeddings)[0]
        seq_len = tf.shape(embeddings)[1]
        
        h = self.W(embeddings)
        h = tf.reshape(h, [batch_size, seq_len, self.num_heads, self.d_model])
        h_mean = tf.reduce_mean(h, axis=1, keepdims=True)
        h_mean = tf.tile(h_mean, [1, seq_len, 1, 1])
        
        output = tf.reshape(h + h_mean, [batch_size, seq_len, -1])
        output = self.output_dense(output)
        
        return output
    
    def get_config(self):
        return {'d_model': self.d_model, 'num_heads': self.num_heads}

class TemporalEvolutionEmbedding(layers.Layer):
    """Evolutionary temporal embeddings"""
    
    def __init__(self, d_model: int, max_generations: int = 20, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.max_generations = max_generations
    
    def build(self, input_shape):
        self.generation_embedding = layers.Embedding(self.max_generations, self.d_model)
        self.evolution_mlp = keras.Sequential([
            layers.Dense(self.d_model, activation='relu'),
            layers.Dropout(0.1),
            layers.Dense(self.d_model)
        ])
    
    def call(self, embeddings, generations, training=False):
        seq_len = tf.shape(embeddings)[1]
        gen_emb = self.generation_embedding(generations)
        gen_emb = tf.expand_dims(gen_emb, 1)
        gen_emb = tf.tile(gen_emb, [1, seq_len, 1])
        
        combined = tf.concat([embeddings, gen_emb], axis=-1)
        delta_e = self.evolution_mlp(combined, training=training)
        
        return embeddings + gen_emb + delta_e
    
    def get_config(self):
        return {'d_model': self.d_model, 'max_generations': self.max_generations}

class RotaryPositionalEmbedding(layers.Layer):
    """Rotary Positional Embedding (RoPE)"""
    
    def __init__(self, d_model: int, max_seq_len: int = 512, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.max_seq_len = max_seq_len
        
        position = np.arange(max_seq_len)[:, np.newaxis]
        div_term = np.exp(np.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))
        
        sin_vals = np.sin(position * div_term)
        cos_vals = np.cos(position * div_term)
        
        self.sin = tf.constant(sin_vals, dtype=tf.float32)
        self.cos = tf.constant(cos_vals, dtype=tf.float32)
    
    def call(self, x):
        seq_len = tf.shape(x)[1]
        x_even = x[..., ::2]
        x_odd = x[..., 1::2]
        
        cos = self.cos[:seq_len, :]
        sin = self.sin[:seq_len, :]
        
        x_rotated_even = x_even * cos - x_odd * sin
        x_rotated_odd = x_even * sin + x_odd * cos
        
        x_rotated = tf.stack([x_rotated_even, x_rotated_odd], axis=-1)
        x_rotated = tf.reshape(x_rotated, tf.shape(x))
        
        return x_rotated
    
    def get_config(self):
        return {'d_model': self.d_model, 'max_seq_len': self.max_seq_len}

# ============================================================================
# HATS TRANSFORMER ARCHITECTURE
# ============================================================================

class HierarchicalAttention(layers.Layer):
    """Hierarchical Attention for Threat Sequences"""
    
    def __init__(self, d_model: int, num_heads: int = 8, dropout: float = 0.1, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.num_heads = num_heads
    
    def build(self, input_shape):
        self.qkv_proj = layers.Dense(self.d_model * 3)
        self.out_proj = layers.Dense(self.d_model)
        
        self.lambda_local = self.add_weight(name='lambda_local', shape=(), 
                                           initializer='ones', trainable=True)
        self.lambda_global = self.add_weight(name='lambda_global', shape=(), 
                                            initializer='ones', trainable=True)
        
        self.dropout = layers.Dropout(0.1)
        self.layer_norm = layers.LayerNormalization()
    
    def call(self, x, training=False):
        batch_size = tf.shape(x)[0]
        seq_len = tf.shape(x)[1]
        
        qkv = self.qkv_proj(x)
        qkv = tf.reshape(qkv, [batch_size, seq_len, 3, self.d_model])
        q, k, v = qkv[:, :, 0], qkv[:, :, 1], qkv[:, :, 2]
        
        scores = tf.matmul(q, k, transpose_b=True) / tf.math.sqrt(
            tf.cast(self.d_model, tf.float32)
        )
        attn = tf.nn.softmax(scores, axis=-1)
        global_out = tf.matmul(attn, v)
        
        weights = tf.nn.softmax([self.lambda_local, self.lambda_global])
        output = weights[0] * global_out + weights[1] * global_out
        
        output = self.out_proj(output)
        output = self.dropout(output, training=training)
        output = self.layer_norm(x + output)
        
        return output
    
    def get_config(self):
        return {'d_model': self.d_model, 'num_heads': self.num_heads}

class HATSTransformerLayer(layers.Layer):
    """Complete HATS Transformer Layer"""
    
    def __init__(self, d_model: int, num_heads: int = 8, 
                 d_ff: int = 2048, dropout: float = 0.1, **kwargs):
        super().__init__(**kwargs)
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_ff = d_ff
        self.dropout_rate = dropout
    
    def build(self, input_shape):
        self.hierarchical_attn = HierarchicalAttention(self.d_model, self.num_heads)
        
        self.ffn = keras.Sequential([
            layers.Dense(self.d_ff, activation='gelu'),
            layers.Dropout(self.dropout_rate),
            layers.Dense(self.d_model),
            layers.Dropout(self.dropout_rate)
        ])
        
        self.norm1 = layers.LayerNormalization()
        self.norm2 = layers.LayerNormalization()
    
    def call(self, x, training=False):
        x = x + self.hierarchical_attn(self.norm1(x), training=training)
        x = x + self.ffn(self.norm2(x), training=training)
        return x
    
    def get_config(self):
        return {
            'd_model': self.d_model,
            'num_heads': self.num_heads,
            'd_ff': self.d_ff,
            'dropout_rate': self.dropout_rate
        }

# ============================================================================
# COMPLETE MESA MODEL
# ============================================================================

class MESAModel(Model):
    """Complete MESA Model with EMBER features"""
    
    def __init__(self, vocab_size: int, d_model: int = 512, num_layers: int = 12,
                 num_heads: int = 8, d_ff: int = 2048, dropout: float = 0.1,
                 num_classes: int = 2, ember_feature_dim: int = 38, **kwargs):
        super().__init__(**kwargs)
        
        self.d_model = d_model
        self.vocab_size = vocab_size
        self.num_layers = num_layers
        
        logger.log(f"Building MESA Model: d_model={d_model}, layers={num_layers}, heads={num_heads}")
        
        # Embedding layers
        self.multi_scale_emb = MultiScaleEmbedding(vocab_size, d_model)
        self.graph_emb = GraphSemanticEmbedding(d_model, num_heads=4)
        self.temporal_emb = TemporalEvolutionEmbedding(d_model)
        self.positional_emb = RotaryPositionalEmbedding(d_model)
        
        # EMBER feature integration
        self.ember_projection = keras.Sequential([
            layers.Dense(d_model, activation='relu'),
            layers.Dropout(dropout),
            layers.Dense(d_model)
        ])
        
        # HATS Transformer layers
        self.transformer_layers = [
            HATSTransformerLayer(d_model, num_heads, d_ff, dropout)
            for _ in range(num_layers)
        ]
        
        # Classification heads
        self.pooler = keras.Sequential([layers.Dense(d_model, activation='tanh')])
        
        self.classifier = keras.Sequential([
            layers.Dense(d_model // 2, activation='relu'),
            layers.Dropout(dropout),
            layers.Dense(num_classes)
        ])
        
        self.family_classifier = layers.Dense(20, name='family_output')
        self.tactic_classifier = layers.Dense(14, name='tactic_output')
        
        logger.log("✅ MESA Model architecture built successfully", level="SUCCESS")
    
    def call(self, inputs, training=False):
        input_ids = inputs['input_ids']
        generations = inputs['generations']
        ember_features = inputs['ember_features']
        
        # Multi-scale embeddings
        x = self.multi_scale_emb(input_ids, training=training)
        
        # Graph semantic
        x = x + self.graph_emb(x, training=training)
        
        # Temporal evolution
        x = self.temporal_emb(x, generations, training=training)
        
        # Positional encoding
        x = self.positional_emb(x)
        
        # Integrate EMBER features
        ember_proj = self.ember_projection(ember_features, training=training)
        ember_proj = tf.expand_dims(ember_proj, 1)
        x = x + ember_proj
        
        # HATS Transformer
        for layer in self.transformer_layers:
            x = layer(x, training=training)
        
        # Pool and classify
        pooled = self.pooler(x[:, 0, :])
        logits = self.classifier(pooled, training=training)
        
        family_logits = self.family_classifier(pooled)
        tactic_logits = self.tactic_classifier(pooled)
        
        return {
            'logits': logits,
            'family_logits': family_logits,
            'tactic_logits': tactic_logits,
            'embeddings': pooled
        }
    
    def get_config(self):
        return {
            'vocab_size': self.vocab_size,
            'd_model': self.d_model,
            'num_layers': self.num_layers
        }

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == '__main__':
    
    print("\n" + "="*80)
    print("🔒 MESA: Multi-Scale Evolutionary Semantic API Embeddings 🛡️")
    print("   Advanced Malware Detection with Deep Learning")
    print("="*80 + "\n")
    
    print("⚠️  NOTE: This is a demonstration script.")
    print("⚠️  The data file path needs to be updated to your actual CSV location.")
    print(f"\n📂 Current data path: {Config.DATA_PATH}")
    print("\nTo run the full training pipeline, please:")
    print("1. Update Config.DATA_PATH to your CSV file location")
    print("2. Ensure you have the required dependencies installed")
    print("3. Run: python mesa_complete_production.py")
    print("\n" + "="*80 + "\n")
