from PIL import Image
from io import BytesIO
from typing import Optional


class ThumbnailService:
    def __init__(self):
        self.thumbnail_size = (300, 300)
    
    async def create_thumbnail(
        self, 
        image_content: bytes, 
        mime_type: str
    ) -> Optional[bytes]:
        """Create thumbnail for image"""
        try:
            # Check if it's an image
            if not mime_type.startswith('image/'):
                return None
            
            # Open image
            image = Image.open(BytesIO(image_content))
            
            # Convert RGBA to RGB if necessary
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            
            # Create thumbnail
            image.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
            
            # Save to bytes
            output = BytesIO()
            image.save(output, format='JPEG', quality=85)
            output.seek(0)
            
            return output.read()
        
        except Exception as e:
            print(f"Failed to create thumbnail: {str(e)}")
            return None


# Singleton instance
thumbnail_service = ThumbnailService()
