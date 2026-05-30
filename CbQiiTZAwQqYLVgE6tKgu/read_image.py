import os
from PIL import Image
image_path = r"C:\Users\31391\aipywork\CbQiiTZAwQqYLVgE6tKgu\pasted_image_1779781701183_h0cn6t.png"
if os.path.exists(image_path):
    img = Image.open(image_path)
    print(f"图片信息：")
    print(f"  尺寸: {img.width} × {img.height}")
    print(f"  格式: {img.format}")
    print(f"  大小: {os.path.getsize(image_path)} 字节")
    utils.set_state(success=True, image_exists=True)
else:
    print(f"图片不存在: {image_path}")
    utils.set_state(success=False, image_exists=False)