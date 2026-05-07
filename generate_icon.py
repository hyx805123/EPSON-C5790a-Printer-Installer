from PIL import Image, ImageDraw

# 创建一个 32x32 的透明图像
img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# 绘制抽象刘海柱特征：
# 1. 蓝色毡帽 (柱子哥经典)
draw.rectangle([4, 4, 28, 12], fill=(50, 80, 150)) # 帽顶
draw.rectangle([2, 12, 30, 15], fill=(40, 70, 130)) # 帽檐

# 2. 脸部
draw.rectangle([6, 15, 26, 28], fill=(255, 220, 180)) # 脸

# 3. 标志性小胡子
draw.rectangle([10, 24, 22, 25], fill=(0, 0, 0)) # 胡子
draw.point([(10, 23), (22, 23)], fill=(0, 0, 0)) # 胡子两侧上翘

# 4. 眼睛
draw.point([(10, 19), (22, 19)], fill=(0, 0, 0))

# 保存为 PNG 和 ICO (用于打包)
img.save('icon.png')
img.save('icon.ico', format='ICO')
print("Icon generated successfully.")
