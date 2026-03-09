"""
Utility functions for consistent preprocessing and configuration across all scripts.
This ensures that training, evaluation, and inference all use the same settings.
"""

import tensorflow as tf
import numpy as np
from PIL import Image
import os

# Global Configuration
IMG_SIZE = (300, 300)  # Increased from 224x224 for better medical image detail
# TEMPORARY: Using checkpoint while training completes
MODEL_PATH = r'c:\Users\DELL\OneDrive\Music\Documents\New_model\dataset\best_model_checkpoint.h5'
# MODEL_PATH = r'c:\Users\DELL\OneDrive\Music\Documents\New_model\dataset\simple_model.h5'
DATASET_DIR = r'c:\Users\DELL\OneDrive\Music\Documents\New_model\dataset'
IMAGES_DIR = os.path.join(DATASET_DIR, 'images')
LABELS_FILE = os.path.join(DATASET_DIR, 'labels.csv')

# Class mapping - only 3 classes exist in the dataset
CLASS_NAMES = {
    0: "Normal",
    1: "Cataract",
    2: "Glaucoma"
}

NUM_CLASSES = len(CLASS_NAMES)


def preprocess_image(img_array):
    """
    Preprocess image array for EfficientNet models.
    This function should be used consistently across training and inference.
    
    Args:
        img_array: numpy array of shape (height, width, 3) with values in [0, 255]
    
    Returns:
        Preprocessed numpy array ready for EfficientNet input
    """
    return tf.keras.applications.efficientnet.preprocess_input(img_array)


def load_and_preprocess_image(image_path, target_size=None):
    """
    Load an image from path and preprocess it for the model.
    
    Args:
        image_path: Path to the image file
        target_size: Tuple of (height, width). If None, uses IMG_SIZE
    
    Returns:
        Preprocessed image array with batch dimension
    """
    if target_size is None:
        target_size = IMG_SIZE
    
    # Load and convert to RGB
    img = Image.open(image_path).convert("RGB")
    img = img.resize(target_size)
    
    # Convert to array
    img_array = np.array(img, dtype=np.float32)
    
    # Apply EfficientNet preprocessing
    img_array = preprocess_image(img_array)
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array


def load_and_preprocess_from_bytes(image_bytes, target_size=None):
    """
    Load an image from bytes (e.g., from Flask upload) and preprocess it.
    
    Args:
        image_bytes: BytesIO object or bytes
        target_size: Tuple of (height, width). If None, uses IMG_SIZE
    
    Returns:
        Preprocessed image array with batch dimension
    """
    if target_size is None:
        target_size = IMG_SIZE
    
    # Load and convert to RGB
    img = Image.open(image_bytes).convert("RGB")
    img = img.resize(target_size)
    
    # Convert to array
    img_array = np.array(img, dtype=np.float32)
    
    # Apply EfficientNet preprocessing
    img_array = preprocess_image(img_array)
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array


def get_class_names():
    """Return the class name dictionary."""
    return CLASS_NAMES.copy()


def get_class_name(class_id):
    """
    Get class name from class ID.
    
    Args:
        class_id: Integer class ID
    
    Returns:
        String class name or "Unknown" if invalid
    """
    return CLASS_NAMES.get(class_id, f"Unknown (Class {class_id})")


def validate_preprocessing():
    """
    Validate that preprocessing is working correctly.
    Returns True if validation passes, False otherwise.
    """
    print("=== Preprocessing Validation ===")
    print(f"Image Size: {IMG_SIZE}")
    print(f"Number of Classes: {NUM_CLASSES}")
    print(f"Classes: {CLASS_NAMES}")
    print(f"Model Path: {MODEL_PATH}")
    
    # Create a dummy image and test preprocessing
    dummy_img = np.random.randint(0, 255, size=(IMG_SIZE[0], IMG_SIZE[1], 3), dtype=np.uint8)
    preprocessed = preprocess_image(dummy_img.astype(np.float32))
    
    print(f"\nPreprocessing test:")
    print(f"  Input shape: {dummy_img.shape}, dtype: {dummy_img.dtype}")
    print(f"  Output shape: {preprocessed.shape}, dtype: {preprocessed.dtype}")
    print(f"  Output range: [{preprocessed.min():.2f}, {preprocessed.max():.2f}]")
    
    # EfficientNet preprocessing should scale to approximately [-1, 1]
    if preprocessed.min() >= -2 and preprocessed.max() <= 2:
        print("✓ Preprocessing validation PASSED")
        return True
    else:
        print("✗ Preprocessing validation FAILED")
        return False
