import cv2

from preprocessing.image_loader import load_image
from preprocessing.image_quality import get_quality_report
from preprocessing.condition_classifier import classify_conditions
from preprocessing.image_enhancer import enhance_image


def run_preprocessing(
        image_path,
        output_path
):

    image = load_image(image_path)

    quality_report = get_quality_report(image)

    conditions = classify_conditions(image)

    enhanced_image = enhance_image(
        image,
        conditions
    )

    cv2.imwrite(
        output_path,
        enhanced_image
    )

    return {
        "quality": quality_report,
        "conditions": conditions
    }