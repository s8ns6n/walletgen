# Bitcoin Wallet Generator

A high-performance Python tool for generating Bitcoin wallets with multiple address formats.

## Features

- **Multi-format addresses**: Generates Legacy (P2PKH), SegWit (P2SH), and Native SegWit (Bech32) addresses from the same seed
- **Infinite generation mode**: Continuously generates wallets until manually stopped
- **Multi-core processing**: Utilizes all available CPU cores for maximum speed
- **JSON output**: Saves wallets in structured JSON format
- **Batch processing**: Efficiently handles large volumes with configurable batch sizes

## Requirements

- Python 3.8+
- bitcoinlib library

## Installation

```bash
pip install bitcoinlib
```

## Usage

### Basic Usage

Run the script:

```bash
python wallet_generator.py
```

The generator will:
1. Use all available CPU cores (up to 12)
2. Generate wallets in batches of 100
3. Save to `wallets/bitcoin_wallets_TIMESTAMP.json`
4. Continue until you press `Ctrl+C`

### Output Format

Each generated wallet includes:

```json
{
  "mnemonic": "twelve words seed phrase for wallet recovery",
  "private_key_wif": "L3eTrDp2saVMVmBV7PLghezUJCTgsY3ghdeDGLnGdAA8wUppfZrF",
  "legacy_address": "1...",
  "segwit_address": "3...",
  "bech32_address": "bc1..."
}
```

### Configuration

Edit these variables at the top of `wallet_generator.py`:

```python
NUM_PROCESSES = 12      # Number of CPU cores to use
BATCH_SIZE = 100        # Wallets per batch
SAVE_INTERVAL = 100     # Save after every N wallets
OUTPUT_DIR = "wallets"  # Output directory
```

### JSON Output Structure

```json
{
  "generated_at": "2026-02-13T23:56:13.465787",
  "last_updated": "2026-02-13T23:56:20.462541",
  "total_wallets": 200,
  "wallets": [
    {
      "mnemonic": "...",
      "private_key_wif": "...",
      "legacy_address": "...",
      "segwit_address": "...",
      "bech32_address": "..."
    }
  ]
}
```

## Technical Details

### Implementation

- Uses `bitcoinlib` for cryptographic operations
- Implements BIP32 hierarchical deterministic wallets
- Follows BIP44 (Legacy), BIP49 (SegWit), and BIP84 (Native SegWit) standards
- Multiprocessing for parallel batch generation

### Address Derivation Paths

- **Legacy (P2PKH)**: `m/44'/0'/0'/0/0`
- **SegWit (P2SH-P2WPKH)**: `m/49'/0'/0'/0/0`
- **Native SegWit (Bech32)**: `m/84'/0'/0'/0/0`

### Performance

Typical generation speed depends on CPU:
- ~10-15 wallets per second on modern multi-core processors
- Linear scaling with available CPU cores

## Stopping the Generator

Press `Ctrl+C` to gracefully stop generation. The current batch will be saved before exiting.

## License

MIT License
