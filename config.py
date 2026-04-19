SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.heic', '.bmp', '.gif', '.webp']

REFERENCE_SCREEN_SIZE = (1920, 1080)

DEFAULT_CONFIG = {
    'scale': 1.0,
    'quality': 85,
    'output_format': 'original',
    'watermark': {
        'text': '',
        'position': 'bottom-right',
        'opacity': 0.3,
        'font_size': 0.05,
        'color': (255, 255, 255)
    },
    'rename': {
        'mode': 'original',
        'prefix': 'image_',
        'start_index': 1
    }
}

WATERMARK_POSITIONS = {
    'top-left': (10, 10),
    'top-center': (0.5, 0.1),
    'top-right': (-10, 10),
    'center-left': (10, 0.5),
    'center': (0.5, 0.5),
    'center-right': (-10, 0.5),
    'bottom-left': (10, -10),
    'bottom-center': (0.5, -10),
    'bottom-right': (-10, -10)
}
