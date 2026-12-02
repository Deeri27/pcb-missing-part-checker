import cv2
import numpy as np

ref = cv2.imread("testdata/reference.jpg")
h, w = ref.shape[:2]

# 1. Darker photo
dark = cv2.convertScaleAbs(ref, alpha=0.75, beta=-10)
cv2.imwrite("testdata/ok_dark.jpg", dark)

# 2. Brighter photo
bright = cv2.convertScaleAbs(ref, alpha=1.15, beta=15)
cv2.imwrite("testdata/ok_bright.jpg", bright)

# 3. Camera moved a few pixels and rotated slightly
M = cv2.getRotationMatrix2D((w / 2, h / 2), 1.0, 1.0)
M[0, 2] += 6
M[1, 2] += 4
shifted = cv2.warpAffine(ref, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite("testdata/ok_shifted.jpg", shifted)

# 4. Sensor noise
noise = np.random.normal(0, 8, ref.shape)
noisy = np.clip(ref.astype(np.float32) + noise, 0, 255).astype(np.uint8)
cv2.imwrite("testdata/ok_noisy.jpg", noisy)

print("Made 4 OK variants in testdata/")