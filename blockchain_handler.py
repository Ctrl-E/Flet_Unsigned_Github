"""
Blockchain interaction handler for BSC transactions
"""

from web3 import Web3
from typing import Dict, Optional, Tuple
import json
from config import NETWORKS, DEFAULT_GAS_LIMIT, GAS_PRICE_BUFFER


class BlockchainHandler:
    def __init__(self, network_name: str = "BSC Mainnet"):
        """Initialize blockchain handler with specified network"""
        self.network_config = NETWORKS.get(network_name)
        if not self.network_config:
            raise ValueError(f"Network {network_name} not found in configuration")
        
        self.network_name = network_name
        self.w3 = Web3(Web3.HTTPProvider(self.network_config["rpc_url"]))
        
        # Verify connection
        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to {network_name}")
    
    def validate_address(self, address: str) -> Tuple[bool, str]:
        """
        Validate Ethereum/BSC address format
        Returns: (is_valid, error_message)
        """
        if not address:
            return False, "Address cannot be empty"
        
        if not address.startswith("0x"):
            return False, "Address must start with 0x"
        
        if len(address) != 42:
            return False, "Address must be 42 characters long"
        
        if not self.w3.is_address(address):
            return False, "Invalid address format"
        
        return True, ""
    
    def validate_amount(self, amount_str: str) -> Tuple[bool, str, float]:
        """
        Validate amount input
        Returns: (is_valid, error_message, amount_float)
        """
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, "Amount must be greater than 0", 0.0
            return True, "", amount
        except ValueError:
            return False, "Invalid amount format", 0.0
    
    def get_nonce(self, address: str) -> int:
        """Get the transaction nonce for an address"""
        checksum_address = self.w3.to_checksum_address(address)
        return self.w3.eth.get_transaction_count(checksum_address)
    
    def estimate_gas_price(self) -> Dict[str, int]:
        """
        Estimate gas price for the transaction
        Returns dict with gasPrice or maxFeePerGas/maxPriorityFeePerGas for EIP-1559
        """
        try:
            # Try to get EIP-1559 gas price (BSC supports it now)
            latest_block = self.w3.eth.get_block('latest')
            
            if 'baseFeePerGas' in latest_block:
                # EIP-1559 supported
                base_fee = latest_block['baseFeePerGas']
                max_priority_fee = self.w3.eth.max_priority_fee
                max_fee = int((base_fee * 2) + max_priority_fee)
                
                return {
                    "maxFeePerGas": max_fee,
                    "maxPriorityFeePerGas": max_priority_fee,
                    "estimatedGasPrice": max_fee  # For display
                }
            else:
                # Legacy gas price
                gas_price = self.w3.eth.gas_price
                buffered_price = int(gas_price * GAS_PRICE_BUFFER)
                
                return {
                    "gasPrice": buffered_price,
                    "estimatedGasPrice": buffered_price
                }
        except Exception as e:
            # Fallback to legacy gas price
            gas_price = self.w3.eth.gas_price
            buffered_price = int(gas_price * GAS_PRICE_BUFFER)
            
            return {
                "gasPrice": buffered_price,
                "estimatedGasPrice": buffered_price
            }
    
    def estimate_total_fee(self, gas_price_data: Dict[str, int], gas_limit: int = DEFAULT_GAS_LIMIT) -> Tuple[int, float]:
        """
        Calculate total gas fee in wei and BNB
        Returns: (fee_wei, fee_bnb)
        """
        gas_price = gas_price_data.get("estimatedGasPrice", gas_price_data.get("gasPrice", 0))
        fee_wei = gas_price * gas_limit
        fee_bnb = self.w3.from_wei(fee_wei, 'ether')
        return fee_wei, float(fee_bnb)
    
    def create_unsigned_transaction(
        self,
        from_address: str,
        to_address: str,
        amount_bnb: float,
        gas_limit: int = DEFAULT_GAS_LIMIT
    ) -> Dict:
        """
        Create an unsigned transaction object
        Returns: Transaction dictionary ready to be signed
        """
        # Convert addresses to checksum format
        from_checksum = self.w3.to_checksum_address(from_address)
        to_checksum = self.w3.to_checksum_address(to_address)
        
        # Convert BNB to wei
        value_wei = self.w3.to_wei(amount_bnb, 'ether')
        
        # Get nonce
        nonce = self.get_nonce(from_checksum)
        
        # Get gas price
        gas_price_data = self.estimate_gas_price()
        
        # Build transaction
        transaction = {
            "nonce": nonce,
            "to": to_checksum,
            "value": value_wei,
            "gas": gas_limit,
            "chainId": self.network_config["chain_id"],
        }
        
        # Add gas price fields
        if "maxFeePerGas" in gas_price_data:
            transaction["maxFeePerGas"] = gas_price_data["maxFeePerGas"]
            transaction["maxPriorityFeePerGas"] = gas_price_data["maxPriorityFeePerGas"]
        else:
            transaction["gasPrice"] = gas_price_data["gasPrice"]
        
        return transaction
    
    def serialize_transaction(self, transaction: Dict) -> str:
        """
        Serialize transaction to JSON string for QR code
        """
        # Convert transaction for JSON serialization
        serializable_tx = {
            "network": self.network_name,
            "chainId": transaction["chainId"],
            "from": transaction.get("from", ""),
            "to": transaction["to"],
            "value": str(transaction["value"]),
            "nonce": transaction["nonce"],
            "gas": transaction["gas"],
        }
        
        if "gasPrice" in transaction:
            serializable_tx["gasPrice"] = str(transaction["gasPrice"])
        
        if "maxFeePerGas" in transaction:
            serializable_tx["maxFeePerGas"] = str(transaction["maxFeePerGas"])
            serializable_tx["maxPriorityFeePerGas"] = str(transaction["maxPriorityFeePerGas"])
        
        return json.dumps(serializable_tx, indent=2)
    
    def get_balance(self, address: str) -> float:
        """Get BNB balance for an address"""
        try:
            checksum_address = self.w3.to_checksum_address(address)
            balance_wei = self.w3.eth.get_balance(checksum_address)
            return float(self.w3.from_wei(balance_wei, 'ether'))
        except Exception:
            return 0.0
