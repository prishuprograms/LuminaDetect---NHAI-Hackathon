import cv2
import numpy as np

def simulate_night(image):
    """Reduces brightness and adds a slight blue tint for low-light simulation."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hsv = np.array(hsv, dtype=np.float64)
    hsv[:,:,2] = hsv[:,:,2] * 0.35 # Reduce Value (brightness)
    hsv[:,:,1] = hsv[:,:,1] * 0.8  # Desaturate slightly
    hsv = np.array(hsv, dtype=np.uint8)
    res = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    # Add blue tint
    b, g, r = cv2.split(res)
    b = cv2.add(b, 20)
    return cv2.merge((b,g,r))

def simulate_fog(image):
    """Blurs the image and overlays a white hazy mask to simulate thick fog."""
    blur = cv2.GaussianBlur(image, (15, 15), 0)
    white_mask = np.ones_like(image, dtype=np.uint8) * 220
    return cv2.addWeighted(blur, 0.6, white_mask, 0.4, 0)

def simulate_rain(image):
    """Adds a dark overlay and fast-moving white streaks to simulate heavy rain."""
    res = image.copy()
    
    # Darken environment due to storm
    hsv = cv2.cvtColor(res, cv2.COLOR_BGR2HSV)
    hsv = np.array(hsv, dtype=np.float64)
    hsv[:,:,2] = hsv[:,:,2] * 0.7
    hsv = np.array(hsv, dtype=np.uint8)
    res = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    # Generate synthetic rain streaks
    drop_length = 15
    drop_width = 1
    
    # Random drop locations
    num_drops = int((res.shape[0] * res.shape[1]) * 0.015) # 1.5% density
    for _ in range(num_drops):
        x = np.random.randint(0, res.shape[1] - drop_width)
        y = np.random.randint(0, res.shape[0] - drop_length)
        # Slanted line
        cv2.line(res, (x, y), (x + 2, y + drop_length), (200, 200, 200), drop_width)
        
    # Slight blur to motion
    res = cv2.GaussianBlur(res, (3, 3), 0)
    return res
