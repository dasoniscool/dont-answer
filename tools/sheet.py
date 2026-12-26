import sys; from PIL import Image, ImageDraw
pre, cols, n = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; w, h = 1920 // cols, int(1920 // cols * .6); im = Image.new('RGB', (w * cols, h * ((len(n) + cols - 1) // cols))); d = ImageDraw.Draw(im)
for i, q in enumerate(n): im.paste(Image.open(pre + q + '.jpg').resize((w, h)), ((i % cols) * w, (i // cols) * h)); d.text(((i % cols) * w + 8, (i // cols) * h + 6), q, fill='white')
im.save(pre + 'sheet.jpg', quality=84)
