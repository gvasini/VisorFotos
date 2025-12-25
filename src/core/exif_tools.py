# src/core/exif_tools.py

import piexif

def actualizar_exif(path, fecha_dt):
    fecha_str = fecha_dt.strftime("%Y:%m:%d %H:%M:%S")

    try:
        exif_dict = piexif.load(path)
    except:
        return

    campos_exif = {
        "DateTimeOriginal": piexif.ExifIFD.DateTimeOriginal,
        "DateTimeDigitized": piexif.ExifIFD.DateTimeDigitized,
    }

    for _, tag in campos_exif.items():
        exif_dict["Exif"][tag] = fecha_str.encode()

    exif_dict["0th"][piexif.ImageIFD.DateTime] = fecha_str.encode()

    try:
        exif_bytes = piexif.dump(exif_dict)
        piexif.insert(exif_bytes, path)
    except:
        pass
