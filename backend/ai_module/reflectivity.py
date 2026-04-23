import cv2
import numpy as np

def calculate_reflectivity(roi_image_path):
    """
    Evaluates reflectivity by isolating Red, White, and Yellow pixels
    (standard road sign colors) and calculating their intensity,
    ignoring background elements like trees or skies.
    """
    img = cv2.imread(roi_image_path)
    if img is None:
        return 0, 'Unknown'
        
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # 1. Mask White
    lower_white = np.array([0, 0, 160])
    upper_white = np.array([180, 50, 255])
    mask_white = cv2.inRange(hsv, lower_white, upper_white)
    
    # 2. Mask Yellow
    lower_yellow = np.array([15, 100, 100])
    upper_yellow = np.array([35, 255, 255])
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
    
    # 3. Mask Red (Red wraps around the HSV spectrum)
    lower_red1 = np.array([0, 70, 50])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 70, 50])
    upper_red2 = np.array([180, 255, 255])
    mask_red = cv2.bitwise_or(cv2.inRange(hsv, lower_red1, upper_red1), 
                              cv2.inRange(hsv, lower_red2, upper_red2))
                              
    # Combine masks
    combined_mask = cv2.bitwise_or(mask_white, mask_yellow)
    combined_mask = cv2.bitwise_or(combined_mask, mask_red)
    
    # Extract only the sign pixels
    sign_pixels = cv2.bitwise_and(img, img, mask=combined_mask)
    
    # Convert extracted pixels to grayscale to score intensity
    gray = cv2.cvtColor(sign_pixels, cv2.COLOR_BGR2GRAY)
    
    # Only calculate mean brightness for non-zero (masked) pixels
    non_zero_pixels = gray[gray > 0]
    
    if len(non_zero_pixels) == 0:
        return 0, 'Poor' # No sign colors detected
        
    mean_brightness = np.mean(non_zero_pixels)
    score = min((mean_brightness / 255.0) * 100 * 1.2, 100.0) # 1.2x boost since signs aren't pure white
    
    if score > 70:
        classification = 'Good'
    elif score > 40:
        classification = 'Moderate'
    else:
        classification = 'Poor'
        
    return round(score, 2), classification
