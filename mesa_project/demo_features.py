"""
MESA Feature Extraction Demo - No TensorFlow Required
Demonstrates EMBER feature extraction and analysis
"""

import numpy as np
from collections import Counter
from typing import List, Dict

# ============================================================================
# EMBER FEATURE EXTRACTOR (Simplified)
# ============================================================================

class EMBERFeatureExtractor:
    """Extract comprehensive EMBER features from API sequences"""

    def __init__(self, api_list):
        """Initialize with all APIs from the dataset"""
        print("Initializing EMBER Feature Extractor...")

        self.all_apis = api_list
        self.feature_groups = self._categorize_apis()

        print(f"✅ Loaded {len(self.all_apis)} unique APIs")
        print(f"✅ Created {len(self.feature_groups)} API categories")

    def _categorize_apis(self):
        """Categorize APIs into functional groups"""

        categories = {
            'memory': ['VirtualAlloc', 'VirtualFree', 'HeapAlloc', 'HeapFree',
                      'GlobalAlloc', 'GlobalFree', 'VirtualProtect', 'VirtualQuery',
                      'HeapReAlloc', 'LocalAlloc', 'LocalFree', 'HeapCreate',
                      'HeapDestroy', 'HeapSize', 'VirtualAllocEx', 'VirtualProtectEx',
                      'VirtualQueryEx', 'GlobalReAlloc', 'GlobalLock', 'GlobalUnlock'],

            'file': ['CreateFileW', 'CreateFileA', 'WriteFile', 'ReadFile',
                    'DeleteFileW', 'DeleteFileA', 'SetFilePointer', 'GetFileSize',
                    'CloseHandle', 'GetFileType', 'SetEndOfFile', 'SetFilePointerEx',
                    'FlushFileBuffers', 'GetFileAttributesW', 'GetFileAttributesA',
                    'SetFileAttributesW', 'SetFileAttributesA', 'CopyFileA', 'CopyFileW',
                    'MoveFileW', 'MoveFileA', 'MoveFileExW', 'FindFirstFileA',
                    'FindFirstFileW', 'FindFirstFileExW', 'FindNextFileW', 'FindClose',
                    'GetFileTime', 'SetFileTime', 'GetFileInformationByHandle'],

            'registry': ['RegOpenKeyExW', 'RegQueryValueExW', 'RegSetValueExW',
                        'RegCloseKey', 'RegDeleteKeyW', 'RegDeleteValueW',
                        'RegCreateKeyExW', 'RegEnumKeyExW', 'RegQueryInfoKeyW',
                        'RegOpenKeyExA', 'RegQueryValueExA', 'RegSetValueExA',
                        'RegDeleteKeyA', 'RegDeleteValueA', 'RegCreateKeyExA',
                        'RegEnumKeyW', 'RegEnumKeyA', 'RegEnumValueW', 'RegEnumValueA',
                        'RegFlushKey', 'RegSaveKeyW', 'RegLoadKeyW', 'RegUnLoadKeyW',
                        'RegRestoreKeyW', 'RegReplaceKeyW', 'RegConnectRegistryW',
                        'RegOpenKeyW'],

            'network': ['InternetOpenW', 'InternetConnectW', 'HttpSendRequestW',
                       'InternetReadFile', 'InternetCloseHandle', 'HttpOpenRequestW',
                       'InternetCrackUrlW', 'WSAStartup', 'WSACleanup', 'socket',
                       'connect', 'send', 'recv', 'closesocket', 'bind', 'listen',
                       'gethostbyname', 'gethostname', 'inet_addr', 'htons', 'ntohs',
                       'select', 'setsockopt', 'ioctlsocket', 'WSAGetLastError',
                       'WinHttpOpen'],

            'process': ['CreateProcessW', 'CreateProcessA', 'OpenProcess',
                       'TerminateProcess', 'CreateThread', 'ExitProcess',
                       'GetCurrentProcess', 'GetCurrentProcessId', 'GetCurrentThread',
                       'GetCurrentThreadId', 'SuspendThread', 'ResumeThread',
                       'GetExitCodeProcess', 'GetExitCodeThread', 'ExitThread',
                       'OpenProcessToken', 'CreateRemoteThread', 'GetThreadContext',
                       'SetThreadContext', 'CreateProcessAsUserW', 'GetProcessId',
                       'CreateToolhelp32Snapshot', 'Process32FirstW', 'Process32NextW',
                       'TerminateThread', 'GetThreadPriority', 'SetThreadPriority'],

            'crypto': ['CryptAcquireContextW', 'CryptCreateHash', 'CryptHashData',
                      'CryptReleaseContext', 'CryptDestroyHash', 'CryptGetHashParam'],

            'injection': ['VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread',
                         'NtUnmapViewOfSection', 'SetThreadContext', 'GetThreadContext',
                         'VirtualProtectEx', 'ReadProcessMemory'],

            'dll_loading': ['LoadLibraryA', 'LoadLibraryW', 'LoadLibraryExW',
                           'LoadLibraryExA', 'FreeLibrary', 'GetModuleHandleW',
                           'GetModuleHandleA', 'GetModuleHandleExW', 'GetProcAddress',
                           'GetModuleFileNameW', 'GetModuleFileNameA', 'LoadResource',
                           'LockResource', 'SizeofResource', 'FindResourceW',
                           'FindResourceA', 'FindResourceExW', 'FreeResource'],

            'debug': ['IsDebuggerPresent', 'OutputDebugStringW', 'DebugBreak'],

            'service': ['OpenSCManagerW', 'CloseServiceHandle', 'OpenPrinterW',
                       'OpenPrinterA', 'ClosePrinter'],

            'window': ['CreateWindowExW', 'CreateWindowExA', 'DestroyWindow',
                      'ShowWindow', 'GetWindowRect', 'SetWindowPos', 'GetClientRect',
                      'IsWindow', 'GetParent', 'SetFocus', 'GetFocus',
                      'GetDesktopWindow', 'GetDlgItem', 'UpdateWindow',
                      'InvalidateRect', 'SetTimer', 'KillTimer', 'IsWindowVisible',
                      'GetWindow', 'RedrawWindow', 'EnableWindow', 'GetForegroundWindow',
                      'SetForegroundWindow', 'GetActiveWindow', 'SetActiveWindow',
                      'GetTopWindow', 'GetCapture', 'SetCapture', 'ReleaseCapture',
                      'GetWindowDC', 'ReleaseDC', 'GetDC'],

            'mutex': ['CreateMutexW', 'CreateMutexA', 'ReleaseMutex'],

            'event': ['CreateEventW', 'CreateEventA', 'SetEvent', 'ResetEvent',
                     'WaitForSingleObject', 'WaitForSingleObjectEx',
                     'WaitForMultipleObjects', 'WaitForMultipleObjectsEx',
                     'SignalObjectAndWait'],

            'security': ['AdjustTokenPrivileges', 'LookupPrivilegeValueW',
                        'LookupPrivilegeValueA', 'OpenProcessToken', 'DuplicateToken',
                        'DuplicateTokenEx', 'GetTokenInformation',
                        'InitializeSecurityDescriptor', 'SetSecurityDescriptorDacl',
                        'AddAccessAllowedAce', 'AddAccessAllowedAceEx',
                        'AddAccessAllowedObjectAce', 'AddAccessDeniedAceEx',
                        'AddAccessDeniedObjectAce', 'AddAce', 'GetAce',
                        'GetAclInformation', 'InitializeAcl', 'IsValidAcl',
                        'AllocateAndInitializeSid', 'FreeSid', 'CopySid', 'EqualSid',
                        'GetLengthSid', 'GetSecurityDescriptorDacl',
                        'SetFileSecurityA', 'ImpersonateLoggedOnUser'],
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

        # Transition features (n-grams)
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
            'debug_count', 'debug_ratio',
            'service_count', 'service_ratio',
            'window_count', 'window_ratio',
            'mutex_count', 'mutex_ratio',
            'event_count', 'event_ratio',
            'security_count', 'security_ratio',
            'max_repetition', 'avg_api_frequency', 'std_api_frequency',
            'rare_api_count', 'rare_api_ratio',
            'unique_transitions', 'transition_diversity', 'unique_trigrams'
        ]

        vector = np.array([features.get(f, 0.0) for f in feature_order], dtype=np.float32)
        return vector


def main():
    """Main demo function"""

    print("\n" + "="*80)
    print("🎯 MESA: Multi-Scale Evolutionary Semantic API Embeddings")
    print("   EMBER Feature Extraction Demo")
    print("="*80)

    # Sample API sequences
    malicious_sequence = [
        'VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread',
        'LoadLibraryA', 'GetProcAddress', 'VirtualProtect',
        'CreateProcessW', 'OpenProcess', 'RegSetValueExW',
        'InternetOpenW', 'HttpSendRequestW', 'CreateFileW',
        'WriteFile', 'CryptCreateHash', 'IsDebuggerPresent',
        'VirtualAllocEx', 'WriteProcessMemory', 'CreateRemoteThread'  # Repeated pattern
    ]

    benign_sequence = [
        'CreateFileW', 'ReadFile', 'CloseHandle', 'GetFileSize',
        'CreateWindowExW', 'ShowWindow', 'GetMessageW',
        'GetDC', 'ReleaseDC', 'CreateFontW', 'TextOutW',
        'GetSystemMetrics', 'GetClientRect', 'SetTimer',
        'ReadFile', 'CloseHandle'  # Normal file operations
    ]

    print("\n📊 Sample API Sequences:")
    print(f"\n🔴 Malicious Sequence ({len(malicious_sequence)} APIs):")
    print(f"   {malicious_sequence[:5]}...")
    print(f"\n🟢 Benign Sequence ({len(benign_sequence)} APIs):")
    print(f"   {benign_sequence[:5]}...")

    # Initialize extractor
    all_apis = list(set(malicious_sequence + benign_sequence))
    extractor = EMBERFeatureExtractor(all_apis)

    print("\n" + "="*80)
    print("🔬 FEATURE EXTRACTION RESULTS")
    print("="*80)

    # Extract features for malicious sequence
    print("\n🔴 MALICIOUS SEQUENCE FEATURES:")
    print("-" * 80)

    mal_features = extractor.extract_ember_features(malicious_sequence)
    mal_vector = extractor.create_feature_vector(mal_features)

    print(f"\n   Basic Statistics:")
    print(f"   • Total APIs: {mal_features['total_apis']}")
    print(f"   • Unique APIs: {mal_features['unique_apis']}")
    print(f"   • API Diversity: {mal_features['api_diversity']:.3f}")
    print(f"   • Max Repetition: {mal_features['max_repetition']}")

    print(f"\n   Category Counts:")
    print(f"   • Memory Operations: {mal_features['memory_count']}")
    print(f"   • Process Operations: {mal_features['process_count']}")
    print(f"   • Network Operations: {mal_features['network_count']}")
    print(f"   • Registry Operations: {mal_features['registry_count']}")
    print(f"   • Injection Operations: {mal_features['injection_count']}")
    print(f"   • Crypto Operations: {mal_features['crypto_count']}")
    print(f"   • Debug Operations: {mal_features['debug_count']}")

    print(f"\n   Pattern Features:")
    print(f"   • Unique Transitions: {mal_features['unique_transitions']}")
    print(f"   • Transition Diversity: {mal_features['transition_diversity']:.3f}")
    print(f"   • Unique Trigrams: {mal_features['unique_trigrams']}")

    print(f"\n   Feature Vector Shape: {mal_vector.shape}")

    # Extract features for benign sequence
    print("\n🟢 BENIGN SEQUENCE FEATURES:")
    print("-" * 80)

    ben_features = extractor.extract_ember_features(benign_sequence)
    ben_vector = extractor.create_feature_vector(ben_features)

    print(f"\n   Basic Statistics:")
    print(f"   • Total APIs: {ben_features['total_apis']}")
    print(f"   • Unique APIs: {ben_features['unique_apis']}")
    print(f"   • API Diversity: {ben_features['api_diversity']:.3f}")
    print(f"   • Max Repetition: {ben_features['max_repetition']}")

    print(f"\n   Category Counts:")
    print(f"   • File Operations: {ben_features['file_count']}")
    print(f"   • Window Operations: {ben_features['window_count']}")
    print(f"   • Memory Operations: {ben_features['memory_count']}")
    print(f"   • Process Operations: {ben_features['process_count']}")
    print(f"   • Network Operations: {ben_features['network_count']}")
    print(f"   • Injection Operations: {ben_features['injection_count']}")

    print(f"\n   Pattern Features:")
    print(f"   • Unique Transitions: {ben_features['unique_transitions']}")
    print(f"   • Transition Diversity: {ben_features['transition_diversity']:.3f}")
    print(f"   • Unique Trigrams: {ben_features['unique_trigrams']}")

    print(f"\n   Feature Vector Shape: {ben_vector.shape}")

    # Comparison
    print("\n" + "="*80)
    print("📈 COMPARATIVE ANALYSIS")
    print("="*80)

    print(f"\n   {'Feature':<30} {'Malicious':<15} {'Benign':<15} {'Diff':<15}")
    print(f"   {'-'*75}")

    comparison_features = [
        'injection_count', 'memory_count', 'process_count',
        'network_count', 'registry_count', 'window_count',
        'crypto_count', 'debug_count', 'api_diversity',
        'unique_transitions', 'transition_diversity'
    ]

    for feature in comparison_features:
        mal_val = mal_features.get(feature, 0)
        ben_val = ben_features.get(feature, 0)
        diff = mal_val - ben_val
        print(f"   {feature:<30} {mal_val:<15.3f} {ben_val:<15.3f} {diff:<+15.3f}")

    print("\n" + "="*80)
    print("🎯 KEY INSIGHTS")
    print("="*80)

    print("\n   ✅ Malicious sequences show:")
    print("      • Higher injection operation counts")
    print("      • More process manipulation")
    print("      • Network communication patterns")
    print("      • Registry modifications")
    print("      • Debug detection attempts")

    print("\n   ✅ Benign sequences show:")
    print("      • Normal file operations")
    print("      • UI/Window management")
    print("      • Lower diversity in suspicious APIs")
    print("      • More predictable patterns")

    print("\n   ✅ Feature vectors ready for:")
    print("      • Deep learning models (MESA)")
    print("      • Traditional ML classifiers")
    print("      • Similarity analysis")
    print("      • Clustering algorithms")

    print("\n" + "="*80)
    print("✅ DEMO COMPLETED SUCCESSFULLY!")
    print("="*80)

    print("\n📚 Next Steps:")
    print("   1. Generate sample data: python3 create_sample_data.py")
    print("   2. View full implementation: cat mesa_malware_detection.py")
    print("   3. Read documentation: cat README.md")

    print("\n🎉 MESA - Making malware detection smarter!\n")


if __name__ == '__main__':
    main()
