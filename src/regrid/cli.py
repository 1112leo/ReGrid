"""Read a single local QR image. Decoded content is never opened."""
import argparse
from dataclasses import asdict
import json

import cv2

from .core import PROFILES, restore


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--decoder", choices=("opencv", "zxing"), default="opencv")
    parser.add_argument("--profile", choices=PROFILES, default="wiener")
    args = parser.parse_args(argv)
    image = cv2.imread(args.image, cv2.IMREAD_GRAYSCALE)
    if image is None:
        parser.error("Could not read input image")
    try:
        result = restore(image, args.decoder, profile=args.profile)
    except ModuleNotFoundError as exc:
        if exc.name != "zxingcpp":
            raise
        parser.error("Install the zxing extra first")
    except (cv2.error, UnicodeDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(asdict(result)))
    return int(result.payload is None)


if __name__ == "__main__":
    raise SystemExit(main())
