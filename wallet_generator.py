#!/usr/bin/env python3
"""
Bitcoin Wallet Generator - Infinite Mode
Generates Bitcoin wallets continuously until manually stopped.
Saves wallets periodically to JSON files.

!!! SECURITY WARNING !!!
- This script generates REAL Bitcoin wallets with REAL private keys
- Anyone with access to the output files can steal your Bitcoin
- Store output files securely and never share them
- Delete files after transferring keys to secure storage
"""

import os
import sys
import json
import time
import signal
import warnings
from datetime import datetime
from multiprocessing import Pool, cpu_count
from bitcoinlib.mnemonic import Mnemonic
from bitcoinlib.keys import HDKey

# Suppress deprecation warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

# Configuration
NUM_PROCESSES = min(cpu_count(), 12)  # Use up to 12 CPU cores
BATCH_SIZE = 100  # Generate this many wallets per batch
SAVE_INTERVAL = 100  # Save to file every N wallets
OUTPUT_DIR = "wallets"  # Directory to save wallet files

# Global flag for graceful shutdown
shutdown_requested = False


def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully."""
    global shutdown_requested
    print("\n\n[!] Shutdown requested. Finishing current batch...")
    shutdown_requested = True


def generate_single_wallet(_):
    """Generate a single Bitcoin wallet."""
    words = Mnemonic().generate()
    seed_bytes = Mnemonic().to_seed(words)
    hdkey = HDKey.from_seed(seed_bytes)
    wif = hdkey.wif_key()
    
    # Legacy address (P2PKH)
    key_legacy = hdkey.key_for_path("m/44'/0'/0'/0/0")
    legacy_hdkey = HDKey(key=key_legacy.private_byte, 
                         chain=key_legacy.chain,
                         network=key_legacy.network.name,
                         witness_type='legacy')
    legacy_address = legacy_hdkey.address()
    
    # SegWit address (P2SH-P2WPKH)
    key_segwit = hdkey.key_for_path("m/49'/0'/0'/0/0")
    segwit_hdkey = HDKey(key=key_segwit.private_byte,
                         chain=key_segwit.chain,
                         network=key_segwit.network.name,
                         witness_type='p2sh-segwit')
    segwit_address = segwit_hdkey.address()
    
    # Native SegWit address (Bech32)
    key_bech32 = hdkey.key_for_path("m/84'/0'/0'/0/0")
    bech32_hdkey = HDKey(key=key_bech32.private_byte,
                         chain=key_bech32.chain,
                         network=key_bech32.network.name,
                         witness_type='segwit')
    bech32_address = bech32_hdkey.address()
    
    return {
        'mnemonic': words,
        'private_key_wif': wif,
        'legacy_address': legacy_address,
        'segwit_address': segwit_address,
        'bech32_address': bech32_address
    }


def save_wallets_to_json(wallets, filename):
    """Append wallets to JSON file."""
    # Load existing data if file exists
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            data = json.load(f)
    else:
        data = {
            'generated_at': datetime.now().isoformat(),
            'total_wallets': 0,
            'wallets': []
        }
    
    # Append new wallets
    data['wallets'].extend(wallets)
    data['total_wallets'] = len(data['wallets'])
    data['last_updated'] = datetime.now().isoformat()
    
    # Save back
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)


def generate_batch_pool(batch_size):
    """Generate a batch of wallets using multiprocessing."""
    with Pool(processes=NUM_PROCESSES) as pool:
        wallets = pool.map(generate_single_wallet, range(batch_size))
    return wallets


def main():
    global shutdown_requested
    
    # Setup signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    print("=" * 70)
    print("       BITCOIN WALLET GENERATOR - INFINITE MODE")
    print("=" * 70)
    print()
    print("!!! IMPORTANT SECURITY WARNINGS !!!")
    print("   - This generates REAL Bitcoin wallets with REAL private keys")
    print("   - Anyone with access to output files can steal your Bitcoin")
    print("   - Store files securely and never share them")
    print()
    print("Configuration:")
    print(f"   CPU Cores: {NUM_PROCESSES}")
    print(f"   Batch Size: {BATCH_SIZE} wallets per batch")
    print(f"   Save Interval: Every {SAVE_INTERVAL} wallets")
    print(f"   Output Directory: {os.path.abspath(OUTPUT_DIR)}")
    print()
    print("Press Ctrl+C to stop generation gracefully")
    print("=" * 70)
    print()
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Generate timestamped filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(OUTPUT_DIR, f"bitcoin_wallets_{timestamp}.json")
    
    total_generated = 0
    batch_count = 0
    start_time = time.time()
    last_save_time = start_time
    accumulated_wallets = []
    
    print(f"[START] Generating wallets infinitely...")
    print(f"[INFO] Saving to: {output_file}\n")
    
    try:
        while not shutdown_requested:
            batch_count += 1
            batch_start = time.time()
            
            # Generate batch
            batch_wallets = generate_batch_pool(BATCH_SIZE)
            accumulated_wallets.extend(batch_wallets)
            total_generated += len(batch_wallets)
            
            # Save when we reach save interval
            if len(accumulated_wallets) >= SAVE_INTERVAL:
                save_wallets_to_json(accumulated_wallets, output_file)
                accumulated_wallets = []  # Clear after saving
                last_save_time = time.time()
            
            # Calculate stats
            elapsed = time.time() - start_time
            speed = total_generated / elapsed if elapsed > 0 else 0
            batch_time = time.time() - batch_start
            batch_speed = BATCH_SIZE / batch_time if batch_time > 0 else 0
            
            # Progress output
            print(f"[BATCH {batch_count}] Generated: {total_generated:,} wallets | "
                  f"Speed: {batch_speed:.1f} wallets/sec | "
                  f"Total: {speed:.1f} avg wallets/sec | "
                  f"Elapsed: {elapsed:.0f}s", end='\r')
            
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted by user")
    except Exception as e:
        print(f"\n\n[ERROR] {e}")
    finally:
        # Save any remaining wallets
        print("\n[SAVING] Saving final batch...")
        if accumulated_wallets:
            save_wallets_to_json(accumulated_wallets, output_file)
        
        # Final stats
        elapsed = time.time() - start_time
        speed = total_generated / elapsed if elapsed > 0 else 0
        
        print("\n" + "=" * 70)
        print("GENERATION COMPLETE")
        print("=" * 70)
        print(f"Total Wallets Generated: {total_generated:,}")
        print(f"Total Time: {elapsed:.2f} seconds")
        print(f"Average Speed: {speed:.1f} wallets/sec")
        print(f"Output File: {os.path.abspath(output_file)}")
        print()
        print("!!! CRITICAL SECURITY WARNING !!!")
        print("   - This file contains REAL PRIVATE KEYS")
        print("   - Anyone with access can steal your Bitcoin")
        print("   - Store in encrypted, secure storage immediately")
        print("   - DELETE after importing to your wallet")
        print("=" * 70)


if __name__ == "__main__":
    # Required for Windows multiprocessing
    if sys.platform == 'win32':
        import multiprocessing
        multiprocessing.freeze_support()
    
    main()
