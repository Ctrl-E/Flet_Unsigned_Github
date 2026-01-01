"""
QR Code generator for unsigned transactions
"""

import qrcode
from io import BytesIO
from PIL import Image
import base64


class QRGenerator:
    """Generate QR codes from transaction data"""
    
    @staticmethod
    def generate_qr_code(data: str, box_size: int = 10, border: int = 2) -> Image.Image:
        """
        Generate a QR code image from data string
        
        Args:
            data: String data to encode (JSON transaction)
            box_size: Size of each box in pixels
            border: Border size in boxes
            
        Returns:
            PIL Image object
        """
        qr = qrcode.QRCode(
            version=None,  # Auto-detect size
            error_correction=qrcode.constants.ERROR_CORRECT_H,  # High error correction
            box_size=box_size,
            border=border,
        )
        
        qr.add_data(data)
        qr.make(fit=True)
        
        # Create image with white background and black fill
        img = qr.make_image(fill_color="black", back_color="white")
        
        return img
    
    @staticmethod
    def qr_to_base64(img: Image.Image) -> str:
        """
        Convert PIL Image to base64 string for display in Flet
        
        Args:
            img: PIL Image object
            
        Returns:
            Base64 encoded string
        """
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    
    @staticmethod
    def generate_qr_base64(data: str) -> str:
        """
        Generate QR code and return as base64 string
        
        Args:
            data: String data to encode
            
        Returns:
            Base64 encoded QR code image
        """
        img = QRGenerator.generate_qr_code(data)
        return QRGenerator.qr_to_base64(img)
    
    @staticmethod
    def save_qr_code(data: str, filename: str) -> None:
        """
        Generate and save QR code to file
        
        Args:
            data: String data to encode
            filename: Output filename (e.g., 'transaction.png')
        """
        img = QRGenerator.generate_qr_code(data)
        img.save(filename)
