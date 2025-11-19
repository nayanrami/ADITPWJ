"""
MESA Demo Script - Demonstrates the architecture without requiring actual data
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings

import numpy as np
import tensorflow as tf
from collections import Counter

print("="*80)
print("🔒 MESA Architecture Demo 🛡️")
print("="*80)
print("\nThis demo shows the MESA architecture without requiring the full dataset.")
print("It creates synthetic data to demonstrate the model structure.\n")

# ============================================================================
# SYNTHETIC DATA GENERATION
# ============================================================================

def generate_synthetic_data(num_samples=1000):
    """Generate synthetic API sequences for demonstration"""
    
    print("📊 Generating synthetic data...")
    
    # Common API calls
    benign_apis = [
        'CreateFileW', 'ReadFile', 'WriteFile', 'CloseHandle',
        'GetFileSize', 'SetFilePointer', 'GetModuleHandleW',
        'LoadLibraryW', 'GetProcAddress', 'VirtualAlloc'
    ]
    
    malicious_apis = [
        'VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread',
        'NtUnmapViewOfSection', 'SetThreadContext', 'GetThreadContext',
        'VirtualProtectEx', 'ReadProcessMemory', 'OpenProcess',
        'TerminateProcess', 'CreateProcessW', 'LoadLibraryA'
    ]
    
    sequences = []
    labels = []
    
    # Generate benign samples
    for _ in range(num_samples // 2):
        seq_len = np.random.randint(10, 50)
        seq = np.random.choice(benign_apis, size=seq_len, replace=True).tolist()
        sequences.append(seq)
        labels.append(0)  # Benign
    
    # Generate malicious samples
    for _ in range(num_samples // 2):
        seq_len = np.random.randint(20, 100)
        seq = np.random.choice(malicious_apis, size=seq_len, replace=True).tolist()
        sequences.append(seq)
        labels.append(1)  # Malicious
    
    generations = np.random.randint(0, 5, size=num_samples)
    
    print(f"✅ Generated {num_samples} synthetic samples")
    print(f"   - Benign: {sum(1 for l in labels if l == 0)}")
    print(f"   - Malicious: {sum(1 for l in labels if l == 1)}")
    print(f"   - Unique APIs: {len(set([api for seq in sequences for api in seq]))}")
    
    return sequences, labels, generations

# ============================================================================
# SIMPLE PREPROCESSOR
# ============================================================================

class SimplePreprocessor:
    """Simplified preprocessor for demo"""
    
    def __init__(self, vocab_size=100):
        self.vocab_size = vocab_size
        self.api_to_idx = {'<PAD>': 0, '<UNK>': 1}
        
    def build_vocabulary(self, sequences):
        """Build vocabulary from sequences"""
        all_apis = [api for seq in sequences for api in seq]
        api_counts = Counter(all_apis)
        
        for idx, (api, _) in enumerate(api_counts.most_common(self.vocab_size - 2), start=2):
            self.api_to_idx[api] = idx
        
        print(f"✅ Built vocabulary with {len(self.api_to_idx)} tokens")
    
    def encode_sequence(self, sequence, max_length=128):
        """Encode sequence to indices"""
        encoded = [self.api_to_idx.get(api, 1) for api in sequence[:max_length]]
        if len(encoded) < max_length:
            encoded += [0] * (max_length - len(encoded))
        return np.array(encoded, dtype=np.int32)
    
    def extract_ember_features(self, sequence):
        """Extract simple features"""
        features = [
            len(sequence),  # total APIs
            len(set(sequence)),  # unique APIs
            len(set(sequence)) / max(len(sequence), 1),  # diversity
        ]
        # Pad to 38 features
        features += [0.0] * (38 - len(features))
        return np.array(features, dtype=np.float32)

# ============================================================================
# SIMPLIFIED MESA MODEL
# ============================================================================

def build_simple_mesa_model(vocab_size, d_model=128):
    """Build a simplified MESA model for demonstration"""
    
    print("\n🏗️  Building MESA Model Architecture...")
    
    # Inputs
    input_ids = tf.keras.Input(shape=(128,), dtype=tf.int32, name='input_ids')
    generations = tf.keras.Input(shape=(), dtype=tf.int32, name='generations')
    ember_features = tf.keras.Input(shape=(38,), dtype=tf.float32, name='ember_features')
    
    # Embedding layer
    x = tf.keras.layers.Embedding(vocab_size, d_model, mask_zero=True)(input_ids)
    
    # Multi-scale processing
    # Micro: Direct embeddings
    micro = x
    
    # Meso: LSTM
    meso = tf.keras.layers.Bidirectional(
        tf.keras.layers.LSTM(d_model // 2, return_sequences=True)
    )(x)
    
    # Macro: Attention
    macro = tf.keras.layers.MultiHeadAttention(
        num_heads=4, key_dim=d_model // 4
    )(x, x)
    
    # Combine scales
    x = tf.keras.layers.Add()([micro, meso, macro])
    
    # Temporal evolution
    gen_emb = tf.keras.layers.Embedding(20, d_model)(generations)
    gen_emb = tf.keras.layers.Lambda(lambda x: tf.expand_dims(x, 1))(gen_emb)
    gen_emb = tf.keras.layers.Lambda(lambda x: tf.tile(x, [1, 128, 1]))(gen_emb)
    x = tf.keras.layers.Add()([x, gen_emb])
    
    # EMBER features integration
    ember_proj = tf.keras.layers.Dense(d_model, activation='relu')(ember_features)
    ember_proj = tf.keras.layers.Lambda(lambda x: tf.expand_dims(x, 1))(ember_proj)
    x = tf.keras.layers.Add()([x, ember_proj])
    
    # Transformer layers
    for i in range(3):
        # Multi-head attention
        attn_out = tf.keras.layers.MultiHeadAttention(
            num_heads=4, key_dim=d_model // 4
        )(x, x)
        x = tf.keras.layers.Add()([x, attn_out])
        x = tf.keras.layers.LayerNormalization()(x)
        
        # Feed-forward
        ff = tf.keras.layers.Dense(d_model * 2, activation='gelu')(x)
        ff = tf.keras.layers.Dense(d_model)(ff)
        x = tf.keras.layers.Add()([x, ff])
        x = tf.keras.layers.LayerNormalization()(x)
    
    # Pooling
    pooled = tf.keras.layers.Lambda(lambda x: x[:, 0, :])(x)
    
    # Classification
    logits = tf.keras.layers.Dense(128, activation='relu')(pooled)
    logits = tf.keras.layers.Dropout(0.1)(logits)
    logits = tf.keras.layers.Dense(2, name='logits')(logits)
    
    # Build model
    model = tf.keras.Model(
        inputs={'input_ids': input_ids, 'generations': generations, 'ember_features': ember_features},
        outputs=logits
    )
    
    print("✅ Model built successfully!")
    print(f"\n📊 Model Summary:")
    print(f"   - Total parameters: {model.count_params():,}")
    print(f"   - Embedding dimension: {d_model}")
    print(f"   - Transformer layers: 3")
    print(f"   - Attention heads: 4")
    
    return model

# ============================================================================
# DEMO TRAINING
# ============================================================================

def demo_training():
    """Demonstrate model training on synthetic data"""
    
    print("\n" + "="*80)
    print("🚀 Starting MESA Demo Training")
    print("="*80 + "\n")
    
    # Generate data
    sequences, labels, generations = generate_synthetic_data(num_samples=1000)
    
    # Build preprocessor
    print("\n🔧 Building preprocessor...")
    preprocessor = SimplePreprocessor(vocab_size=100)
    preprocessor.build_vocabulary(sequences)
    
    # Encode data
    print("\n📝 Encoding sequences...")
    encoded_sequences = np.array([preprocessor.encode_sequence(seq) for seq in sequences])
    ember_features = np.array([preprocessor.extract_ember_features(seq) for seq in sequences])
    labels_array = np.array(labels)
    generations_array = np.array(generations)
    
    print(f"✅ Encoded {len(sequences)} sequences")
    print(f"   - Sequence shape: {encoded_sequences.shape}")
    print(f"   - EMBER features shape: {ember_features.shape}")
    
    # Split data
    split_idx = int(0.8 * len(sequences))
    train_data = {
        'input_ids': encoded_sequences[:split_idx],
        'generations': generations_array[:split_idx],
        'ember_features': ember_features[:split_idx]
    }
    train_labels = labels_array[:split_idx]
    
    val_data = {
        'input_ids': encoded_sequences[split_idx:],
        'generations': generations_array[split_idx:],
        'ember_features': ember_features[split_idx:]
    }
    val_labels = labels_array[split_idx:]
    
    print(f"\n📊 Data split:")
    print(f"   - Training samples: {len(train_labels)}")
    print(f"   - Validation samples: {len(val_labels)}")
    
    # Build model
    model = build_simple_mesa_model(vocab_size=100, d_model=128)
    
    # Compile model
    print("\n⚙️  Compiling model...")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=['accuracy']
    )
    print("✅ Model compiled!")
    
    # Train model
    print("\n🏋️  Training model (5 epochs for demo)...")
    print("-" * 80)
    
    history = model.fit(
        train_data,
        train_labels,
        validation_data=(val_data, val_labels),
        epochs=5,
        batch_size=32,
        verbose=1
    )
    
    # Evaluate
    print("\n" + "="*80)
    print("📊 Final Evaluation")
    print("="*80)
    
    train_loss, train_acc = model.evaluate(train_data, train_labels, verbose=0)
    val_loss, val_acc = model.evaluate(val_data, val_labels, verbose=0)
    
    print(f"\n✅ Training Results:")
    print(f"   - Train Loss: {train_loss:.4f}")
    print(f"   - Train Accuracy: {train_acc:.4f}")
    print(f"   - Val Loss: {val_loss:.4f}")
    print(f"   - Val Accuracy: {val_acc:.4f}")
    
    # Demo prediction
    print("\n" + "="*80)
    print("🔮 Demo Predictions")
    print("="*80)
    
    test_sequences = [
        ['VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread'],
        ['CreateFileW', 'ReadFile', 'CloseHandle']
    ]
    
    for i, seq in enumerate(test_sequences):
        encoded = preprocessor.encode_sequence(seq)
        ember = preprocessor.extract_ember_features(seq)
        
        pred_input = {
            'input_ids': np.expand_dims(encoded, 0),
            'generations': np.array([0]),
            'ember_features': np.expand_dims(ember, 0)
        }
        
        logits = model.predict(pred_input, verbose=0)
        probs = tf.nn.softmax(logits, axis=1).numpy()[0]
        pred_class = np.argmax(probs)
        
        print(f"\nSequence {i+1}: {seq}")
        print(f"   Prediction: {'Malicious' if pred_class == 1 else 'Benign'}")
        print(f"   Confidence: {probs[pred_class]:.2%}")
        print(f"   Benign prob: {probs[0]:.2%}")
        print(f"   Malicious prob: {probs[1]:.2%}")
    
    print("\n" + "="*80)
    print("✅ Demo completed successfully!")
    print("="*80)
    print("\nThis was a simplified demonstration using synthetic data.")
    print("For full functionality, use mesa_complete_production.py with real data.")
    print("\n")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    try:
        demo_training()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
