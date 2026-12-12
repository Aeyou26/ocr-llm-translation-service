import yaml
import os

files = [
    r'inference/ch_PP-OCRv4_det_infer/inference.yml',
    r'inference/ch_PP-OCRv4_rec_infer/inference.yml',
    r'inference/ch_ppocr_mobile_v2.0_cls_infer/inference.yml'
]

for f in files:
    if os.path.exists(f):
        try:
            with open(f, 'r', encoding='utf-8') as file:
                data = yaml.safe_load(file)
                print(f"{f}: {data.get('Global', {}).get('model_name')}")
        except Exception as e:
            print(f"Error reading {f}: {e}")
    else:
        print(f"File not found: {f}")
