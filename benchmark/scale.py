"""Independent scale check. Run after installing ReGrid with the zxing extra."""
import random

import cv2
import numpy as np
import qrcode

from regrid.core import decode, restore


def main():
    rng = random.Random(271828)
    print("pixels,sigma,total,raw,wiener,wrong")
    for pixels in (3, 5, 8):
        for ratio in (0.5, 0.7, 0.9):
            raw = restored = wrong = 0
            for i in range(40):
                expected = f"TEST-{rng.getrandbits(96):024x}"
                qr = qrcode.QRCode(version=(4, 7)[i // 20], box_size=pixels,
                                   error_correction=getattr(qrcode.constants, "ERROR_CORRECT_" + "LMQH"[i % 4]))
                qr.add_data(expected)
                qr.make(fit=False)
                image = np.asarray(qr.make_image().convert("L"))
                image = cv2.GaussianBlur(image, (0, 0), pixels * ratio)
                raw += decode(image, "zxing") == expected
                result = restore(image, "zxing").payload
                restored += result == expected
                wrong += result is not None and result != expected
            print(f"{pixels},{pixels * ratio:.1f},40,{raw},{restored},{wrong}")


if __name__ == "__main__":
    main()
