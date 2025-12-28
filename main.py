import os
from PIL import Image, ImageEnhance


def generate_cross(size):
    template = [[0 for _ in range(size)] for _ in range(size)]
    center = size // 2
    for i in range(size):
        template[center][i] = 1
        template[i][center] = 1
    return template


def generate_t(size):
    template = [[0 for _ in range(size)] for _ in range(size)]
    center = size // 2
    for i in range(size):
        template[0][i] = 1
        template[i][center] = 1
    return template


ALL_TEMPLATES = {
    "Big Cross 14": (generate_cross(14), 14, 14, 5),
    "Big T 14": (generate_t(14), 14, 14, 5),

    "Cross 5": (generate_cross(5), 5, 5, 3),
    "T-Shape 5": (generate_t(5), 5, 5, 3),

    "Mini Cross 3": (generate_cross(3), 3, 3, 1),
    "Mini T 3": (generate_t(3), 3, 3, 1)
}


def preprocess_image(image_path):
    try:
        img = Image.open(image_path)
    except FileNotFoundError:
        print(" Файл не найден.")
        return None
    img = img.convert('L')
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(3.0)
    return img


def process_image(image_path, output_path="fixed_image.png"):
    if os.path.exists(output_path):
        os.remove(output_path)

    img = preprocess_image(image_path)
    if img is None: return

    width, height = img.size
    pixels = img.load()
    candidates = []


    for y in range(height):
        for x in range(width):
            for name, (template, t_w, t_h, max_allowed_errors) in ALL_TEMPLATES.items():

                if x + t_w > width or y + t_h > height: continue

                mismatches = 0
                possible = True

                for tr in range(t_h):
                    for tc in range(t_w):
                        pixel_val = pixels[x + tc, y + tr]
                        pixel_bin = 1 if pixel_val > 128 else 0
                        template_pixel = template[tr][tc]

                        if pixel_bin != template_pixel:
                            mismatches += 1

                        if mismatches > max_allowed_errors:
                            possible = False
                            break
                    if not possible: break

                if possible:
                    candidates.append((t_w * t_h, mismatches, x, y, name, template, t_w, t_h))

    candidates.sort(key=lambda x: (-x[0], x[1]))


    fixed_img = img.copy()
    fixed_pixels = fixed_img.load()
    used_pixels = [[False for _ in range(height)] for _ in range(width)]
    found_stats = {}

    for area, errors, x, y, name, template, t_w, t_h in candidates:
        is_area_free = True
        for tr in range(t_h):
            for tc in range(t_w):
                if used_pixels[x + tc][y + tr]:
                    is_area_free = False
                    break
            if not is_area_free: break

        if is_area_free:
            print(f" Нашел {name} в точке ({x},{y}). Ошибок: {errors}/{max_allowed_errors}")
            found_stats[name] = found_stats.get(name, 0) + 1
            for tr in range(t_h):
                for tc in range(t_w):
                    target_val = 255 if template[tr][tc] == 1 else 0
                    fixed_pixels[x + tc, y + tr] = target_val
                    used_pixels[x + tc][y + tr] = True

    fixed_img.save(output_path)
    print(f"\n Сохранено в '{output_path}'")
    print("=" * 30)
    for name, count in found_stats.items():
        print(f"{name}: {count}")
    print("=" * 30)


if __name__ == "__main__":
    user_input = input("Введите имя файла: ")
    if user_input:
        process_image(user_input)