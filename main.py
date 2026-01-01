"""
Flet GUI for creating unsigned BSC transactions
"""

import flet as ft
from blockchain_handler import BlockchainHandler
from qr_generator import QRGenerator
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, PRIMARY_COLOR,
    ERROR_COLOR, SUCCESS_COLOR, DEFAULT_NETWORK, DEFAULT_GAS_LIMIT
)


class UnsignedTransactionApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.blockchain = None
        self.current_transaction = None
        self.gas_price_data = None
        
        # Initialize UI
        self.setup_page()
        self.create_ui()
    
    def setup_page(self):
        """Configure page settings"""
        self.page.title = "BSC Unsigned Transaction Builder"
        self.page.window_width = WINDOW_WIDTH
        self.page.window_height = WINDOW_HEIGHT
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.padding = 20
        self.page.scroll = "auto"
    
    def create_ui(self):
        """Create the main UI layout"""
        
        # Title
        title = ft.Text(
            "Create Unsigned Transaction",
            size=28,
            weight=ft.FontWeight.BOLD,
            color=PRIMARY_COLOR,
        )
        
        # Network info
        self.network_text = ft.Text(
            f"Network: {DEFAULT_NETWORK}",
            size=14,
            color=ft.Colors.GREY_700,
        )
        
        # Status banner
        self.status_banner = ft.Container(
            content=ft.Text("", size=14),
            bgcolor=ft.Colors.TRANSPARENT,
            padding=10,
            border_radius=5,
            visible=False,
        )
        
        # Input fields
        self.sender_input = ft.TextField(
            label="Sender Address (Public Key)",
            hint_text="0x...",
            width=540,
            max_length=42,
            prefix_icon=ft.Icons.ACCOUNT_BALANCE_WALLET,
        )
        
        self.receiver_input = ft.TextField(
            label="Receiver Address",
            hint_text="0x...",
            width=540,
            max_length=42,
            prefix_icon=ft.Icons.PERSON,
        )
        
        self.amount_input = ft.TextField(
            label="Amount (BNB)",
            hint_text="0.0",
            width=540,
            keyboard_type=ft.KeyboardType.NUMBER,
            prefix_icon=ft.Icons.ATTACH_MONEY,
        )
        
        # Gas estimation section
        self.gas_price_text = ft.Text("", size=14, color=ft.Colors.GREY_700)
        self.gas_fee_text = ft.Text("", size=16, weight=ft.FontWeight.BOLD)
        
        self.estimate_gas_btn = ft.ElevatedButton(
            "Estimate Gas Fee",
            icon=ft.Icons.LOCAL_GAS_STATION,
            bgcolor=PRIMARY_COLOR,
            color=ft.Colors.WHITE,
            on_click=self.estimate_gas_clicked,
        )
        
        gas_section = ft.Container(
            content=ft.Column([
                ft.Divider(height=20),
                ft.Text("Gas Estimation", size=18, weight=ft.FontWeight.BOLD),
                self.estimate_gas_btn,
                self.gas_price_text,
                self.gas_fee_text,
            ]),
            padding=10,
        )
        
        # Create transaction button
        self.create_tx_btn = ft.ElevatedButton(
            "Create Unsigned Transaction",
            icon=ft.Icons.RECEIPT_LONG,
            bgcolor=SUCCESS_COLOR,
            color=ft.Colors.WHITE,
            width=300,
            height=50,
            on_click=self.create_transaction_clicked,
            disabled=True,
        )
        
        # Transaction preview
        self.tx_preview = ft.Container(
            content=ft.Column([
                ft.Text("Transaction Preview", size=18, weight=ft.FontWeight.BOLD),
                ft.Text("", size=12, selectable=True),
            ]),
            padding=10,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=5,
            visible=False,
        )
        
        # QR Code display
        self.qr_image = ft.Image(
            width=300,
            height=300,
            fit=ft.ImageFit.CONTAIN,
        )
        
        self.qr_container = ft.Container(
            content=ft.Column([
                ft.Divider(height=20),
                ft.Text("Unsigned Transaction QR Code", size=18, weight=ft.FontWeight.BOLD),
                ft.Text("Scan this QR code with your airgap device to sign", size=12, color=ft.Colors.GREY_600),
                self.qr_image,
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=10,
            visible=False,
        )
        
        # Main layout
        main_column = ft.Column([
            title,
            self.network_text,
            ft.Divider(height=10),
            self.status_banner,
            self.sender_input,
            self.receiver_input,
            self.amount_input,
            gas_section,
            ft.Container(height=10),
            self.create_tx_btn,
            ft.Container(height=10),
            self.tx_preview,
            self.qr_container,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, scroll=ft.ScrollMode.AUTO)
        
        self.page.add(main_column)
    
    def show_status(self, message: str, is_error: bool = False):
        """Display status message to user"""
        self.status_banner.content.value = message
        self.status_banner.bgcolor = ERROR_COLOR if is_error else SUCCESS_COLOR
        self.status_banner.visible = True
        self.page.update()
    
    def hide_status(self):
        """Hide status banner"""
        self.status_banner.visible = False
        self.page.update()
    
    def estimate_gas_clicked(self, e):
        """Handle gas estimation button click"""
        try:
            self.hide_status()
            
            # Initialize blockchain if needed
            if not self.blockchain:
                self.blockchain = BlockchainHandler(DEFAULT_NETWORK)
            
            # Get gas estimation
            self.gas_price_data = self.blockchain.estimate_gas_price()
            fee_wei, fee_bnb = self.blockchain.estimate_total_fee(self.gas_price_data)
            
            # Display gas info
            gas_price_gwei = fee_wei / DEFAULT_GAS_LIMIT / 1e9
            self.gas_price_text.value = f"Gas Price: {gas_price_gwei:.2f} Gwei"
            self.gas_fee_text.value = f"Estimated Gas Fee: {fee_bnb:.6f} BNB"
            self.gas_fee_text.color = PRIMARY_COLOR
            
            # Enable transaction creation
            self.create_tx_btn.disabled = False
            
            self.show_status("✓ Gas estimation successful", is_error=False)
            self.page.update()
            
        except Exception as ex:
            self.show_status(f"Error estimating gas: {str(ex)}", is_error=True)
            self.create_tx_btn.disabled = True
            self.page.update()
    
    def create_transaction_clicked(self, e):
        """Handle create transaction button click"""
        try:
            self.hide_status()
            
            # Validate inputs
            sender = self.sender_input.value
            receiver = self.receiver_input.value
            amount_str = self.amount_input.value
            
            # Validate sender address
            is_valid, error_msg = self.blockchain.validate_address(sender)
            if not is_valid:
                self.show_status(f"Invalid sender address: {error_msg}", is_error=True)
                return
            
            # Validate receiver address
            is_valid, error_msg = self.blockchain.validate_address(receiver)
            if not is_valid:
                self.show_status(f"Invalid receiver address: {error_msg}", is_error=True)
                return
            
            # Validate amount
            is_valid, error_msg, amount = self.blockchain.validate_amount(amount_str)
            if not is_valid:
                self.show_status(f"Invalid amount: {error_msg}", is_error=True)
                return
            
            # Check if gas was estimated
            if not self.gas_price_data:
                self.show_status("Please estimate gas fee first", is_error=True)
                return
            
            # Create unsigned transaction
            self.current_transaction = self.blockchain.create_unsigned_transaction(
                sender, receiver, amount, DEFAULT_GAS_LIMIT
            )
            
            # Add sender to transaction for display
            self.current_transaction["from"] = self.blockchain.w3.to_checksum_address(sender)
            
            # Serialize transaction
            tx_json = self.blockchain.serialize_transaction(self.current_transaction)
            
            # Update transaction preview
            preview_column = self.tx_preview.content
            preview_text = preview_column.controls[1]
            preview_text.value = tx_json
            self.tx_preview.visible = True
            
            # Generate QR code
            qr_base64 = QRGenerator.generate_qr_base64(tx_json)
            self.qr_image.src_base64 = qr_base64.split(",")[1]  # Remove data:image/png;base64, prefix
            self.qr_container.visible = True
            
            self.show_status("✓ Unsigned transaction created successfully!", is_error=False)
            self.page.update()
            
        except Exception as ex:
            self.show_status(f"Error creating transaction: {str(ex)}", is_error=True)
            self.page.update()


def main(page: ft.Page):
    """Main entry point for Flet app"""
    UnsignedTransactionApp(page)


if __name__ == "__main__":
    ft.app(target=main)
