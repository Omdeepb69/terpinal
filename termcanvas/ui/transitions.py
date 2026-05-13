import numpy as np
from typing import Callable

class Transition:
    @staticmethod
    def fade(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        return (buf_from * (1 - t) + buf_to * t).astype(np.uint8)

    @staticmethod
    def slide_left(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        h, w, c = buf_from.shape
        offset = int(w * t)
        res = np.zeros_like(buf_from)
        res[:, :w-offset] = buf_from[:, offset:]
        res[:, w-offset:] = buf_to[:, :offset]
        return res

    @staticmethod
    def wipe_right(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        h, w, c = buf_from.shape
        threshold = int(w * t)
        res = buf_from.copy()
        res[:, :threshold] = buf_to[:, :threshold]
        return res

    @staticmethod
    def dissolve(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        h, w, c = buf_from.shape
        # Use a random mask based on t
        mask = np.random.random((h, w)) < t
        res = buf_from.copy()
        res[mask] = buf_to[mask]
        return res

    @staticmethod
    def glitch(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        h, w, c = buf_from.shape
        if t < 0.2: return buf_from
        if t > 0.8: return buf_to
        
        # Random slices
        res = buf_from.copy()
        for _ in range(5):
            y = np.random.randint(0, h)
            sh = np.random.randint(-10, 10)
            res[y] = np.roll(res[y], sh, axis=0)
            
        # Mix with to_buf
        mask = np.random.random((h, w)) < t
        res[mask] = buf_to[mask]
        return res

    @staticmethod
    def pixel_explode(buf_from: np.ndarray, buf_to: np.ndarray, t: float) -> np.ndarray:
        # Complex to do properly without physics, but can simulate with scattering
        h, w, c = buf_from.shape
        res = np.zeros_like(buf_from)
        
        # Disperse from_buf pixels
        y_coords, x_coords = np.indices((h, w))
        # Add random displacement based on t
        dy = (np.random.random((h, w)) - 0.5) * 100 * t
        dx = (np.random.random((h, w)) - 0.5) * 100 * t
        
        new_y = np.clip(y_coords + dy, 0, h-1).astype(int)
        new_x = np.clip(x_coords + dx, 0, w-1).astype(int)
        
        # This is a bit slow in pure numpy but works for the effect
        res[new_y, new_x] = buf_from[y_coords, x_coords]
        
        # Fade in to_buf
        return Transition.fade(res, buf_to, t)
