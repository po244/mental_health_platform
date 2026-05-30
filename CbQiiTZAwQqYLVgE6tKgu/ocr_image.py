import os
import subprocess
import sys
# 先安装OCR库
print("📦 正在准备OCR工具...")
utils.install_packages('pytesseract', 'Pillow')
try:
    from PIL import Image
    import pytesseract
    
    image_path = r"C:\Users\31391\aipywork\CbQiiTZAwQqYLVgE6tKgu\pasted_image_1779781701183_h0cn6t.png"
    img = Image.open(image_path)
    
    # OCR识别
    text = pytesseract.image_to_string(img, lang='chi_sim+eng')
    print("\n📝 图片中的文字内容：")
    print("=" * 60)
    print(text)
    print("=" * 60)
    
    utils.set_state(success=True, text=text)
except Exception as e:
    print(f"❌ OCR识别失败: {e}")
    print("尝试用其他方式...")
    # 可能是tesseract没安装，尝试用系统命令
    try:
        result = subprocess.run(['tesseract', image_path, 'stdout', '-l', 'chi_sim+eng'], 
                              capture_output=True, text=True)
        print(result.stdout)
        utils.set_state(success=True, text=result.stdout)
    except Exception as e2:
        print(f"❌ 也失败了: {e2}")
        utils.set_state(success=False, error=str(e))