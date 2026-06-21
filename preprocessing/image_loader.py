import cv2

def load_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        raise Exception(f"Unable to load image: {image_path}")
    
    return image