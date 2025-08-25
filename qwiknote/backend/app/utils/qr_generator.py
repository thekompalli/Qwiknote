# backend/app/utils/qr_generator.py
import qrcode
from qrcode.image.pure import PyPNGImage
import io
import base64
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class QRGenerator:
    @staticmethod
    def generate_qr_base64(data: str, box_size: int = 10, border: int = 2) -> Optional[str]:
        """Generate QR code and return as base64 string"""
        try:
            # Create QR code instance
            qr = qrcode.QRCode(
                version=None,  # Auto-determine version
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=box_size,
                border=border,
            )
            
            # Add data and optimize
            qr.add_data(data)
            qr.make(fit=True)
            
            # Create image
            img = qr.make_image(fill_color="black", back_color="white", image_factory=PyPNGImage)
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            base64_string = base64.b64encode(buffer.getvalue()).decode()
            return f"data:image/png;base64,{base64_string}"
            
        except Exception as e:
            logger.error(f"Error generating QR code: {e}")
            return None
    
    @staticmethod
    def generate_qr_svg(data: str, box_size: int = 10, border: int = 2) -> Optional[str]:
        """Generate QR code as SVG string"""
        try:
            import qrcode.image.svg
            
            qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=box_size,
                border=border,
                image_factory=qrcode.image.svg.SvgPathImage
            )
            
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffer = io.BytesIO()
            img.save(buffer)
            buffer.seek(0)
            
            return buffer.getvalue().decode()
            
        except Exception as e:
            logger.error(f"Error generating SVG QR code: {e}")
            return None

# Global instance
qr_generator = QRGenerator()