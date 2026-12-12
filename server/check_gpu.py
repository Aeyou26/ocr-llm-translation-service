import paddle
import sys

print(f"Python version: {sys.version}")
print(f"PaddlePaddle version: {paddle.__version__}")
print(f"Compiled with CUDA: {paddle.is_compiled_with_cuda()}")

try:
    print(f"Available devices: {paddle.device.get_available_device()}")
    print(f"Current device: {paddle.device.get_device()}")
except Exception as e:
    print(f"Error getting device info: {e}")

try:
    import paddle.base.core as core
    print(f"CUDAPlace(0) available: {core.is_compiled_with_cuda()}")
except Exception as e:
    print(f"Error checking core cuda: {e}")
