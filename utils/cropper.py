from PIL import Image


def crop_bbox(
    image_path,
    bbox,
    output_path,
    padding=25
):

    image = Image.open(
        image_path
    )

    x1, y1, x2, y2 = bbox

    x1 = max(
        0,
        x1 - padding
    )

    y1 = max(
        0,
        y1 - padding
    )

    x2 = min(
        image.width,
        x2 + padding
    )

    y2 = min(
        image.height,
        y2 + padding
    )

    crop = image.crop(
        (
            x1,
            y1,
            x2,
            y2
        )
    )

    crop.save(
        output_path
    )

    return output_path