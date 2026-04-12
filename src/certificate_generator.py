"""Certificate Generator Module

Generates personalized certificates by overlaying recipient names on a template image.
Supports Arabic text with RTL (right-to-left) rendering using either:
  1. RAQM layout engine (preferred, native support)
  2. arabic-reshaper + python-bidi (fallback)

The generator:
  - Loads a certificate template PNG
  - Processes recipient names (extracts first + last name)
  - Renders text with custom font, size, color, and positioning
  - Saves high-quality PNG certificates to the Certificates/ directory
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Try importing Arabic text processing libraries (optional)
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    ARABIC_SUPPORT = True
except ImportError:
    ARABIC_SUPPORT = False
    logging.warning("Arabic reshaper/bidi not installed. Will rely on RAQM if available.")

class CertificateGenerator:
    """Handles certificate generation from templates.
    
    Attributes:
        base_dir: Project root directory
        template_path: Path to certificate background PNG template
        font_path: Path to TrueType font file for rendering names
        output_dir: Directory where generated certificates are saved
        use_raqm: Boolean indicating if RAQM layout engine is available
        language: Language for certificate generation ('en' or 'ar')
    """
    
    def __init__(self, language='ar'):
        """Initialize the generator and validate required files exist.
        
        Args:
            language: 'en' for English or 'ar' for Arabic (default: 'ar')
        """
        # Set up directory paths relative to project root
        self.base_dir = Path(__file__).parent.parent
        self.template_path = self.base_dir / 'templates' / 'certificate_template.png'
        self.font_path = self.base_dir / 'templates' / 'font.ttf'
        self.output_dir = self.base_dir / 'Certificates'
        self.language = language
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
        
        if not self.template_path.exists():
            raise FileNotFoundError(f"Certificate template not found at {self.template_path}")
        if not self.font_path.exists():
            raise FileNotFoundError(f"Font file not found at {self.font_path}")
        
        logging.info(f"Using font: {self.font_path}")
        logging.info(f"Certificate language: {'English' if language == 'en' else 'Arabic'}")
        
        # Check if RAQM is available
        self.use_raqm = self._check_raqm()

    def _check_raqm(self):
        """Check if RAQM layout engine is available.
        
        RAQM provides native Arabic/RTL text support in PIL.
        If unavailable, falls back to arabic-reshaper + python-bidi.
        
        Returns:
            bool: True if RAQM is available, False otherwise
        """
        try:
            test_font = ImageFont.truetype(str(self.font_path), 20, layout_engine=ImageFont.Layout.RAQM)
            logging.info("RAQM layout engine is available - will use native Arabic support")
            return True
        except:
            logging.info("RAQM not available - will use arabic_reshaper/bidi")
            return False

    def process_name(self, full_name):
        """Return the full name exactly as provided in the CSV.
        
        No processing or simplification - uses the complete name.
        Example: "Ali Al ismail" stays "Ali Al ismail"
        
        Args:
            full_name: Full name string from CSV
            
        Returns:
            str: The full name with trimmed whitespace
        """
        return str(full_name).strip()

    def format_arabic_text(self, text):
        """Format Arabic text for proper RTL (right-to-left) rendering.
        
        If RAQM is available, returns text unchanged (RAQM handles it natively).
        Otherwise, uses arabic-reshaper and python-bidi to reshape characters
        and reorder text for proper display.
        
        Args:
            text: Input text (may contain Arabic characters)
            
        Returns:
            str: Formatted text ready for rendering
        """
        # For English, no special formatting needed
        if self.language == 'en':
            return text
            
        if self.use_raqm:
            # RAQM handles Arabic natively, return text as-is
            return text
        
        if not ARABIC_SUPPORT:
            logging.warning("No Arabic support available")
            return text
        
        try:
            # Only reshape if RAQM is not available
            reshaped = arabic_reshaper.reshape(text)
            bidi_text = get_display(reshaped)
            return bidi_text
        except Exception as e:
            logging.error(f"Error formatting Arabic text '{text}': {e}")
            return text

    def generate_certificate(self, name):
        """Generate a personalized certificate for a recipient.
        
        Process:
          1. Open certificate template image
          2. Use the recipient's full name from CSV (no processing)
          3. Format Arabic text if needed
          4. Calculate text positioning (centered horizontally)
          5. Render text with specified font, size, and color
          6. Save as PNG in Certificates/ directory
        
        Args:
            name: Recipient's full name
            
        Returns:
            Path: Path to the generated certificate file
            
        Raises:
            FileNotFoundError: If template or font files are missing
            Exception: For image processing or file saving errors
        """
        try:
            # Open the certificate template
            img = Image.open(self.template_path)
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Create drawing context
            draw = ImageDraw.Draw(img)
            
            # Process and format the name
            processed_name = self.process_name(name)
            display_text = self.format_arabic_text(processed_name)
            
            # Load font with appropriate size and layout engine
            font_size = 78
            if self.use_raqm and self.language == 'ar':
                font = ImageFont.truetype(str(self.font_path), font_size, layout_engine=ImageFont.Layout.RAQM)
            else:
                font = ImageFont.truetype(str(self.font_path), font_size)
            
            # Calculate text dimensions for positioning
            bbox = draw.textbbox((0, 0), display_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Position text: centered horizontally, positioned at 2.8 ratio vertically
            x = img.width // 2
            y = int(img.height / 2.9)
            
            # Draw text on the certificate
            # Use RTL direction only for Arabic with RAQM
            direction = 'rtl' if (self.use_raqm and self.language == 'ar') else None
            
            draw.text(
                (x, y),
                display_text,
                fill='#61d3eb',  # Custom cyan color
                font=font,
                anchor='mm',  # Middle-middle anchor for centered text
                direction=direction
            )
            
            # Convert RGBA to RGB (remove alpha channel for PNG compatibility)
            if img.mode == 'RGBA':
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])  # Use alpha as mask
                img = background

            # Create safe filename (replace spaces with underscores)
            safe_filename = processed_name.replace(' ', '_')
            output_path = self.output_dir / f"{safe_filename}.png"
            
            # Save certificate as high-quality PNG
            img.save(str(output_path), "PNG", quality=100, optimize=False)
            
            logging.info(f"Certificate saved: {output_path}")
            return output_path
            
        except Exception as e:
            logging.error(f"Failed to generate certificate for {name}: {str(e)}")
            raise