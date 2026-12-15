from __future__ import annotations

from io import BytesIO
from typing import Any
import base64
import binascii
import os
import uuid

from flask import Flask, abort, jsonify, make_response, redirect, render_template, request, send_file, url_for
from PIL import Image, ImageOps, UnidentifiedImageError
import qrcode

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB per upload
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key-before-production")

LANGUAGES = {"ru", "en"}

TOOLS: list[dict[str, Any]] = [
    {"slug": "word-counter", "icon": "Aa", "category": "text", "title_ru": "Счётчик слов", "title_en": "Word Counter", "desc_ru": "Считайте слова, символы, предложения и абзацы.", "desc_en": "Count words, characters, sentences and paragraphs.", "detail_ru": "Вставьте текст — статистика обновится автоматически. Подсчёт выполняется в вашем браузере.", "detail_en": "Paste your text and the statistics update automatically. Text is processed in your browser."},
    {"slug": "text-case", "icon": "Tt", "category": "text", "title_ru": "Изменение регистра", "title_en": "Text Case Converter", "desc_ru": "Преобразуйте текст в верхний или нижний регистр.", "desc_en": "Convert text to uppercase, lowercase and title case.", "detail_ru": "Выберите нужный формат и скопируйте готовый текст.", "detail_en": "Choose a text format and copy the result."},
    {"slug": "json-formatter", "icon": "{}", "category": "developer", "title_ru": "Форматировщик JSON", "title_en": "JSON Formatter", "desc_ru": "Форматируйте, сжимайте и проверяйте JSON.", "desc_en": "Format, minify and validate JSON data.", "detail_ru": "Вставьте JSON, чтобы красиво отформатировать его или проверить синтаксис.", "detail_en": "Paste JSON to prettify it or validate its syntax."},
    {"slug": "url-encoder", "icon": "%", "category": "developer", "title_ru": "URL-кодировщик", "title_en": "URL Encoder / Decoder", "desc_ru": "Кодируйте и декодируйте URL и специальные символы.", "desc_en": "Encode and decode URLs and special characters.", "detail_ru": "Кодирование выполняется по стандартным правилам JavaScript URI component.", "detail_en": "Encoding uses the standard JavaScript URI component functions."},
    {"slug": "base64", "icon": "B64", "category": "developer", "title_ru": "Base64 конвертер", "title_en": "Base64 Encoder / Decoder", "desc_ru": "Преобразуйте текст в Base64 и обратно.", "desc_en": "Encode text to Base64 and decode it back.", "detail_ru": "Поддерживается Unicode, включая кириллицу и эмодзи.", "detail_en": "Unicode is supported, including Cyrillic characters and emoji."},
    {"slug": "password-generator", "icon": "***", "category": "security", "title_ru": "Генератор паролей", "title_en": "Password Generator", "desc_ru": "Создавайте случайные надёжные пароли.", "desc_en": "Create random strong passwords.", "detail_ru": "Пароли генерируются криптографическим генератором случайных чисел в вашем браузере.", "detail_en": "Passwords are generated locally with your browser's cryptographic random number generator."},
    {"slug": "qr-generator", "icon": "▦", "category": "image", "title_ru": "Генератор QR-кодов", "title_en": "QR Code Generator", "desc_ru": "Создавайте QR-коды для ссылок и текста.", "desc_en": "Create QR codes for links and text.", "detail_ru": "Введите ссылку или текст и скачайте QR-код в PNG. Введённые данные обрабатываются сервером только для создания изображения и не сохраняются.", "detail_en": "Enter a link or text and download a PNG QR code. Your input is processed only to create the image and is not stored."},
    {"slug": "image-compressor", "icon": "IMG", "category": "image", "title_ru": "Сжатие изображений", "title_en": "Image Compressor", "desc_ru": "Уменьшайте размер изображений в JPG, PNG или WebP.", "desc_en": "Reduce image size as JPG, PNG or WebP.", "detail_ru": "Загрузите изображение до 10 МБ. Файл обрабатывается в памяти сервера и не сохраняется на диск.", "detail_en": "Upload an image up to 10 MB. The file is processed in server memory and is not saved to disk."},
    {"slug": "color-converter", "icon": "◉", "category": "design", "title_ru": "Конвертер цветов", "title_en": "Color Converter", "desc_ru": "Преобразуйте цвета между HEX, RGB и HSL.", "desc_en": "Convert colors between HEX, RGB and HSL.", "detail_ru": "Введите HEX-код или RGB-значения, чтобы получить другие цветовые форматы.", "detail_en": "Enter a HEX code or RGB values to get other color formats."},
    {"slug": "uuid-generator", "icon": "ID", "category": "developer", "title_ru": "Генератор UUID", "title_en": "UUID Generator", "desc_ru": "Создавайте уникальные идентификаторы UUID v4.", "desc_en": "Generate unique UUID v4 identifiers.", "detail_ru": "Создавайте один или сразу несколько UUID v4 в браузере.", "detail_en": "Generate one or several UUID v4 values in your browser."},
]
TOOL_BY_SLUG = {tool["slug"]: tool for tool in TOOLS}

I18N = {
    "ru": {
        "site_tagline": "Бесплатные онлайн-инструменты", "nav_tools": "Инструменты", "nav_about": "О проекте",
        "hero_kicker": "Просто. Быстро. Бесплатно.", "hero_title": "Полезные инструменты — в одном месте", "hero_text": "Бесплатные онлайн-инструменты для текста, разработки, изображений и повседневных задач. Без установки программ.",
        "search_placeholder": "Найти инструмент...", "search_button": "Найти", "all_tools": "Все инструменты", "popular": "Популярные инструменты", "no_results": "Ничего не найдено. Попробуйте другой запрос.",
        "category_text": "Текст", "category_developer": "Для разработчиков", "category_security": "Безопасность", "category_image": "Изображения", "category_design": "Дизайн",
        "use_tool": "Открыть инструмент", "how_it_works": "Как пользоваться", "related_tools": "Другие инструменты", "home": "Главная", "back_home": "На главную",
        "input": "Ввод", "output": "Результат", "copy": "Копировать", "copied": "Скопировано", "clear": "Очистить", "download": "Скачать", "process": "Обработать", "placeholder_text": "Введите или вставьте текст здесь...",
        "about_title": "О проекте", "about_text": "ToolBox — набор бесплатных онлайн-инструментов для повседневных задач. Мы стремимся делать простые инструменты, которые работают быстро и не требуют регистрации.",
        "privacy_title": "Политика конфиденциальности", "privacy_text": "Большинство инструментов обрабатывают данные непосредственно в браузере. Для генерации QR-кода и сжатия изображений данные временно передаются серверу для обработки и не сохраняются. Не загружайте конфиденциальные файлы. На сайте пока не подключены рекламные или аналитические сервисы.",
        "footer_note": "Бесплатные инструменты для повседневных задач.", "not_found": "Страница не найдена", "word_count": "Слова", "characters": "Символы", "characters_no_spaces": "Без пробелов", "sentences": "Предложения", "paragraphs": "Абзацы",
        "uppercase": "ВЕРХНИЙ РЕГИСТР", "lowercase": "нижний регистр", "titlecase": "Каждое Слово С Заглавной", "sentencecase": "Начало предложения", "format": "Форматировать", "minify": "Сжать", "validate": "Проверить", "valid_json": "JSON корректен", "invalid_json": "Ошибка JSON", "encode": "Кодировать", "decode": "Декодировать", "length": "Длина пароля", "include_upper": "Заглавные буквы", "include_lower": "Строчные буквы", "include_numbers": "Цифры", "include_symbols": "Символы", "generate": "Сгенерировать", "quantity": "Количество", "text_or_url": "Текст или ссылка", "qr_hint": "Например, https://example.com", "upload_image": "Выберите изображение", "quality": "Качество", "format_label": "Формат", "format_jpg": "JPG", "format_png": "PNG", "format_webp": "WebP", "original_size": "Исходный размер", "result_size": "Размер результата", "choose_image": "Сначала выберите изображение.", "hex_color": "Цвет HEX", "rgb_color": "Цвет RGB", "invalid_color": "Введите корректный HEX-код, например #4F46E5.", "copied_error": "Не удалось скопировать автоматически.", "tool_tip": "Обработка выполняется автоматически после ввода или нажатия кнопки.", "notice": "Примечание: не загружайте конфиденциальную информацию. Инструменты предоставляются бесплатно и без гарантии пригодности для конкретной цели.",
    },
    "en": {
        "site_tagline": "Free online tools", "nav_tools": "Tools", "nav_about": "About",
        "hero_kicker": "Simple. Fast. Free.", "hero_title": "Useful tools, all in one place", "hero_text": "Free online tools for text, development, images and everyday tasks. No software installation required.",
        "search_placeholder": "Find a tool...", "search_button": "Search", "all_tools": "All tools", "popular": "Popular tools", "no_results": "No tools found. Try another search.",
        "category_text": "Text", "category_developer": "Developer", "category_security": "Security", "category_image": "Images", "category_design": "Design",
        "use_tool": "Open tool", "how_it_works": "How to use", "related_tools": "More tools", "home": "Home", "back_home": "Back home",
        "input": "Input", "output": "Result", "copy": "Copy", "copied": "Copied", "clear": "Clear", "download": "Download", "process": "Process", "placeholder_text": "Type or paste your text here...",
        "about_title": "About", "about_text": "ToolBox is a collection of free online tools for everyday tasks. We aim to provide simple tools that work quickly and do not require registration.",
        "privacy_title": "Privacy policy", "privacy_text": "Most tools process data directly in your browser. To generate QR codes and compress images, data is temporarily sent to the server for processing and is not stored. Do not upload confidential files. Advertising and analytics services are not connected yet.",
        "footer_note": "Free tools for everyday tasks.", "not_found": "Page not found", "word_count": "Words", "characters": "Characters", "characters_no_spaces": "No spaces", "sentences": "Sentences", "paragraphs": "Paragraphs",
        "uppercase": "UPPERCASE", "lowercase": "lowercase", "titlecase": "Title Case", "sentencecase": "Sentence case", "format": "Format", "minify": "Minify", "validate": "Validate", "valid_json": "Valid JSON", "invalid_json": "Invalid JSON", "encode": "Encode", "decode": "Decode", "length": "Password length", "include_upper": "Uppercase letters", "include_lower": "Lowercase letters", "include_numbers": "Numbers", "include_symbols": "Symbols", "generate": "Generate", "quantity": "Quantity", "text_or_url": "Text or URL", "qr_hint": "For example, https://example.com", "upload_image": "Choose an image", "quality": "Quality", "format_label": "Format", "format_jpg": "JPG", "format_png": "PNG", "format_webp": "WebP", "original_size": "Original size", "result_size": "Result size", "choose_image": "Choose an image first.", "hex_color": "HEX color", "rgb_color": "RGB color", "invalid_color": "Enter a valid HEX color, for example #4F46E5.", "copied_error": "Could not copy automatically.", "tool_tip": "Processing starts automatically as you type or when you click a button.", "notice": "Note: do not upload confidential information. Tools are provided free of charge without a warranty of fitness for a particular purpose.",
    },
}


def localized(tool: dict[str, Any], field: str, lang: str) -> str:
    return tool.get(f"{field}_{lang}", tool.get(f"{field}_en", ""))


def render_page(template: str, lang: str, **kwargs: Any):
    lang = lang if lang in LANGUAGES else "ru"
    return render_template(template, lang=lang, t=I18N[lang], tools=TOOLS, localized=localized, **kwargs)


@app.get("/")
def root():
    return redirect(url_for("home", lang="ru"))


@app.get("/<lang>/")
def home(lang: str):
    if lang not in LANGUAGES:
        abort(404)
    return render_page("index.html", lang, page_title=I18N[lang]["hero_title"], page_description=I18N[lang]["hero_text"])


@app.get("/<lang>/tools/<slug>/")
def tool_page(lang: str, slug: str):
    if lang not in LANGUAGES or slug not in TOOL_BY_SLUG:
        abort(404)
    tool = TOOL_BY_SLUG[slug]
    return render_page(
        "tool.html", lang, tool=tool,
        page_title=f"{localized(tool, 'title', lang)} | ToolBox",
        page_description=localized(tool, "desc", lang),
        related_tools=[item for item in TOOLS if item["slug"] != slug][:3],
    )


@app.get("/<lang>/about/")
def about(lang: str):
    if lang not in LANGUAGES:
        abort(404)
    return render_page("info.html", lang, info_title=I18N[lang]["about_title"], info_text=I18N[lang]["about_text"], page_title=I18N[lang]["about_title"])


@app.get("/<lang>/privacy/")
def privacy(lang: str):
    if lang not in LANGUAGES:
        abort(404)
    return render_page("info.html", lang, info_title=I18N[lang]["privacy_title"], info_text=I18N[lang]["privacy_text"], page_title=I18N[lang]["privacy_title"])


@app.post("/api/qr")
def create_qr():
    payload = request.get_json(silent=True) or {}
    data = str(payload.get("text", "")).strip()
    if not data:
        return jsonify(error="Please enter text or a URL."), 400
    if len(data) > 2000:
        return jsonify(error="Input is too long (maximum 2,000 characters)."), 400
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return send_file(output, mimetype="image/png", as_attachment=True, download_name="toolbox-qr.png", max_age=0)


@app.post("/api/compress")
def compress_image():
    if "image" not in request.files:
        return jsonify(error="Please choose an image."), 400
    uploaded = request.files["image"]
    if not uploaded.filename:
        return jsonify(error="Please choose an image."), 400
    try:
        quality = max(10, min(95, int(request.form.get("quality", "75"))))
    except ValueError:
        quality = 75
    output_format = request.form.get("format", "webp").lower()
    format_map = {"jpg": ("JPEG", "image/jpeg", "toolbox-compressed.jpg"), "jpeg": ("JPEG", "image/jpeg", "toolbox-compressed.jpg"), "png": ("PNG", "image/png", "toolbox-compressed.png"), "webp": ("WEBP", "image/webp", "toolbox-compressed.webp")}
    if output_format not in format_map:
        return jsonify(error="Unsupported output format."), 400
    image_format, mime, filename = format_map[output_format]
    try:
        uploaded.stream.seek(0)
        image = Image.open(uploaded.stream)
        image = ImageOps.exif_transpose(image)
        image.load()
        if image.width * image.height > 40_000_000:
            return jsonify(error="Image dimensions are too large (maximum 40 megapixels)."), 413
        if image_format == "JPEG":
            if image.mode in ("RGBA", "LA", "P"):
                rgba = image.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")
            image.save(output := BytesIO(), format="JPEG", quality=quality, optimize=True, progressive=True)
        elif image_format == "WEBP":
            image.save(output := BytesIO(), format="WEBP", quality=quality, method=6)
        else:
            image.save(output := BytesIO(), format="PNG", optimize=True)
        output.seek(0)
        return send_file(output, mimetype=mime, as_attachment=True, download_name=filename, max_age=0)
    except (UnidentifiedImageError, OSError, ValueError):
        return jsonify(error="The uploaded file is not a supported image."), 400


@app.get("/robots.txt")
def robots():
    response = make_response("User-agent: *\nAllow: /\nSitemap: " + request.url_root.rstrip("/") + "/sitemap.xml\n")
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    return response


@app.get("/sitemap.xml")
def sitemap():
    base = request.url_root.rstrip("/")
    urls = []
    for lang in sorted(LANGUAGES):
        urls.append(f"<url><loc>{base}/{lang}/</loc></url>")
        urls.append(f"<url><loc>{base}/{lang}/about/</loc></url>")
        urls.append(f"<url><loc>{base}/{lang}/privacy/</loc></url>")
        for tool in TOOLS:
            urls.append(f"<url><loc>{base}/{lang}/tools/{tool['slug']}/</loc></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>' + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
    response = make_response(xml)
    response.headers["Content-Type"] = "application/xml; charset=utf-8"
    return response


@app.errorhandler(404)
def page_not_found(_error):
    lang = request.view_args.get("lang", "ru") if request.view_args else "ru"
    if lang not in LANGUAGES:
        lang = "ru"
    return render_page("404.html", lang, page_title=I18N[lang]["not_found"]), 404


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="File is too large. Maximum upload size is 10 MB."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=os.environ.get("FLASK_DEBUG") == "1")
