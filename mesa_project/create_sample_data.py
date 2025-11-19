"""
Create sample malware API sequence data for testing MESA
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import hashlib
import random

# Set random seed
np.random.seed(42)
random.seed(42)

# Define common Windows APIs
MALICIOUS_APIS = [
    'VirtualAlloc', 'VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread',
    'LoadLibraryA', 'GetProcAddress', 'VirtualProtect', 'VirtualProtectEx',
    'CreateProcessA', 'CreateProcessW', 'OpenProcess', 'TerminateProcess',
    'RegSetValueExW', 'RegCreateKeyExW', 'RegDeleteKeyW', 'RegOpenKeyExW',
    'InternetOpenW', 'InternetConnectW', 'HttpSendRequestW', 'InternetReadFile',
    'CreateFileW', 'WriteFile', 'DeleteFileW', 'SetFileAttributesW',
    'CreateMutexW', 'CreateEventW', 'SetEvent', 'WaitForSingleObject',
    'CryptAcquireContextW', 'CryptCreateHash', 'CryptHashData',
    'IsDebuggerPresent', 'OutputDebugStringW', 'DebugBreak',
    'AdjustTokenPrivileges', 'OpenProcessToken', 'LookupPrivilegeValueW',
    'CreateToolhelp32Snapshot', 'Process32FirstW', 'Process32NextW',
    'SetThreadContext', 'GetThreadContext', 'SuspendThread', 'ResumeThread',
    'GetModuleHandleA', 'GetModuleHandleW', 'FreeLibrary',
    'NtUnmapViewOfSection', 'ReadProcessMemory'
]

BENIGN_APIS = [
    'CreateFileW', 'ReadFile', 'CloseHandle', 'GetFileSize',
    'CreateWindowExW', 'ShowWindow', 'GetMessageW', 'DispatchMessageW',
    'GetDC', 'ReleaseDC', 'BeginPaint', 'EndPaint',
    'CreateFontW', 'SelectObject', 'TextOutW', 'DrawTextW',
    'CreateCompatibleDC', 'CreateCompatibleBitmap', 'BitBlt',
    'GetSystemMetrics', 'GetClientRect', 'InvalidateRect',
    'SetTimer', 'KillTimer', 'GetTickCount', 'Sleep',
    'GetModuleFileNameW', 'GetCommandLineW', 'GetEnvironmentVariableW',
    'LoadStringW', 'FindResourceW', 'LoadResource', 'LockResource',
    'CoInitialize', 'CoCreateInstance', 'CoUninitialize',
    'RegQueryValueExW', 'RegCloseKey', 'RegEnumKeyW'
]

def generate_api_sequence(is_malicious, length=50):
    """Generate a synthetic API call sequence"""
    if is_malicious:
        # Malware: mix of suspicious APIs
        base_apis = MALICIOUS_APIS
        # Add some benign APIs to make it realistic
        apis = random.choices(base_apis, k=int(length * 0.7)) + \
               random.choices(BENIGN_APIS, k=int(length * 0.3))
    else:
        # Benign: mostly normal APIs
        base_apis = BENIGN_APIS
        apis = random.choices(base_apis, k=length)

    random.shuffle(apis)
    return apis

def generate_hash(seed):
    """Generate fake SHA256 hash"""
    return hashlib.sha256(f"sample_{seed}".encode()).hexdigest()

def generate_md5(seed):
    """Generate fake MD5 hash"""
    return hashlib.md5(f"sample_{seed}".encode()).hexdigest()

# Generate sample data
print("Generating sample malware API sequence data...")

n_samples = 1000
data = []

base_date = datetime.now() - timedelta(days=365)

for i in range(n_samples):
    is_malicious = i % 2 == 0  # 50% malicious, 50% benign

    # Generate API sequence
    seq_length = random.randint(30, 100)
    api_sequence = generate_api_sequence(is_malicious, seq_length)

    # Count API occurrences
    api_counts = {}
    for api in set(MALICIOUS_APIS + BENIGN_APIS):
        api_counts[api] = api_sequence.count(api)

    # Create record
    record = {
        'sha256': generate_hash(i),
        'md5': generate_md5(i),
        'appeared': (base_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d'),
        'label': 1 if is_malicious else 0,
        'avclass': f'malware_family_{i % 10}' if is_malicious else 'benign'
    }

    # Add API counts
    record.update(api_counts)

    data.append(record)

    if (i + 1) % 100 == 0:
        print(f"  Generated {i + 1}/{n_samples} samples...")

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
output_file = "malware_api_sequences.csv"
df.to_csv(output_file, index=False)

print(f"\n✅ Sample data saved to: {output_file}")
print(f"   Total samples: {len(df)}")
print(f"   Malicious: {(df['label'] == 1).sum()}")
print(f"   Benign: {(df['label'] == 0).sum()}")
print(f"   API columns: {len([col for col in df.columns if col not in ['sha256', 'md5', 'appeared', 'label', 'avclass']])}")
print(f"\nDataset info:")
print(df.info())
print(f"\nFirst few rows:")
print(df.head())
