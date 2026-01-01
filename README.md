# BSC Unsigned Transaction Builder

A Flet-based desktop application for creating unsigned BNB transactions on Binance Smart Chain (BSC) Mainnet with gas fee estimation and QR code generation for airgap signing.

## Features

- ✅ **BSC Mainnet Support** - Native BNB transactions
- 📊 **Gas Fee Estimation** - Real-time gas price estimation like TrustWallet/MetaMask
- 🔐 **Unsigned Transaction Creation** - Generate unsigned transactions for airgap signing
- 📱 **QR Code Display** - Display transaction as QR code for scanning
- ✨ **Modern GUI** - Clean Flet-based interface

## Installation

1. **Install Python 3.8+** (if not already installed)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application:**
   ```bash
   flet run main.py
   ```
   
   Or simply:
   ```bash
   python main.py
   ```

2. **Create a transaction:**
   - Enter the **sender address** (your public key)
   - Enter the **receiver address**
   - Enter the **amount** in BNB
   - Click **"Estimate Gas Fee"** to get current gas prices
   - Click **"Create Unsigned Transaction"** to generate the transaction
   - Scan the **QR code** with your airgap device to sign

## Project Structure

```
unsigned_txn/
├── main.py                  # Flet GUI application
├── blockchain_handler.py    # Web3 blockchain interaction
├── qr_generator.py         # QR code generation
├── config.py               # Network and UI configuration
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Configuration

Edit `config.py` to customize:
- **RPC endpoints** for different networks
- **Gas limits** and buffers
- **UI colors** and dimensions

## Future Enhancements

- 🔐 **Airgap Signing** - Scan signed transaction QR code back
- 📡 **Transaction Broadcasting** - Broadcast signed transactions via RPC
- 🌐 **Multi-Chain Support** - Ethereum, Polygon, etc.
- 💎 **Token Support** - BEP20/ERC20 token transfers
- 📜 **Transaction History** - Save and view past transactions

## Technical Details

### Transaction Flow

1. User inputs sender/receiver addresses and amount
2. App connects to BSC RPC to estimate gas prices
3. Unsigned transaction is created with proper nonce and gas settings
4. Transaction is serialized to JSON
5. QR code is generated from JSON for airgap device scanning

### Gas Estimation

The app supports both legacy and EIP-1559 gas pricing:
- **EIP-1559**: `maxFeePerGas` and `maxPriorityFeePerGas`
- **Legacy**: `gasPrice` with 10% buffer

### Security

⚠️ **Important**: This app creates **unsigned** transactions only. Private keys are never handled by this application. Signing should be done on an airgap device for maximum security.

## Troubleshooting

### "Failed to connect to BSC Mainnet"
- Check your internet connection
- The public RPC might be down, try changing `rpc_url` in `config.py` to an alternative:
  - `https://bsc-dataseed2.binance.org/`
  - `https://bsc-dataseed3.binance.org/`

### QR Code not displaying
- Ensure PIL/Pillow is installed correctly
- Try reinstalling: `pip install --force-reinstall pillow qrcode[pil]`

## License

MIT License - Feel free to use and modify as needed.
