import html
import json
import os
import shutil

OUTPUT_DIR = "_site"


def build_html(
    page_title,
    og_url,
    og_title,
    og_description,
    image_url,
    image_width,
    image_height,
    fallback_url,
    redirect_script,
):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(page_title)}</title>

    <!-- بيانات معاينة واتساب ومنصات التواصل -->
    <meta property="og:type" content="website">
    <meta property="og:url" content="{html.escape(og_url)}">
    <meta property="og:title" content="{html.escape(og_title)}">
    <meta property="og:description" content="{html.escape(og_description)}">
    <meta property="og:image" content="{html.escape(image_url)}">
    <meta property="og:image:type" content="image/jpeg">
    <meta property="og:image:width" content="{image_width}">
    <meta property="og:image:height" content="{image_height}">

    <script>
{redirect_script}
    </script>
  </head>
  <body>
    <p>جاري التحويل... <a href="{html.escape(fallback_url)}">اضغط هنا</a></p>
  </body>
</html>
"""


def main():
    with open("pages.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    site_url = config["site_url"].rstrip("/")
    target_app = config["target_app"].rstrip("/")
    site_title = config["site_title"]
    default_desc = config["default_description"]
    desc_suffix = config.get("description_suffix", "كلية الأعمال، جامعة الإسكندرية")
    image_file = config.get("image", "logo_unit.jpg")
    image_width = config.get("image_width", 1039)
    image_height = config.get("image_height", 1200)
    image_url = f"{site_url}/{image_file}"

    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # منع تشغيل Jekyll على ملفات GitHub Pages
    with open(os.path.join(OUTPUT_DIR, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    # نسخ صورة الشعار داخل مجلد النشر
    if os.path.exists(image_file):
        shutil.copy2(image_file, os.path.join(OUTPUT_DIR, image_file))

    # 1. إنشاء الصفحة الرئيسية index.html
    index_script = f"""      const params = new URLSearchParams(window.location.search);
      params.delete("v");
      params.set("embed", "true");
      window.location.replace("{target_app}/?" + params.toString());"""

    index_html = build_html(
        page_title=site_title,
        og_url=f"{site_url}/",
        og_title=site_title,
        og_description=default_desc,
        image_url=image_url,
        image_width=image_width,
        image_height=image_height,
        fallback_url=f"{target_app}/?embed=true",
        redirect_script=index_script,
    )
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)

    # 2. إنشاء ملف HTML مخصص لكل مهمة داخل pages.json
    pages = config.get("pages", {})
    for slug, info in pages.items():
        slug = slug.strip().strip("/")
        if not slug:
            continue

        if isinstance(info, str):
            task_name = info.strip()
            og_title = site_title
            og_desc = f"{task_name} - {desc_suffix}" if task_name else default_desc
            page_title = f"{task_name} | {site_title}" if task_name else site_title
        else:
            task_name = str(info.get("title", "")).strip()
            og_title = str(info.get("og_title", site_title)).strip() or site_title
            og_desc = str(info.get("description", "")).strip() or (
                f"{task_name} - {desc_suffix}" if task_name else default_desc
            )
            page_title = f"{task_name} | {site_title}" if task_name else site_title

        task_script = f"""      const params = new URLSearchParams(window.location.search);
      params.delete("v");
      params.set("embed", "true");
      params.set("page", {json.dumps(slug)});
      window.location.replace("{target_app}/?" + params.toString());"""

        task_html = build_html(
            page_title=page_title,
            og_url=f"{site_url}/{slug}",
            og_title=og_title,
            og_description=og_desc,
            image_url=image_url,
            image_width=image_width,
            image_height=image_height,
            fallback_url=f"{target_app}/?embed=true&page={slug}",
            redirect_script=task_script,
        )
        with open(os.path.join(OUTPUT_DIR, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(task_html)

    # 3. صفحة 404.html ذكية كخطة أمان لأي مهمة جديدة لم تُضف بعد في pages.json
    fallback_script = f"""      const pathSlug = decodeURIComponent(window.location.pathname).replace(/^\\/+|\\/+$/g, "").replace(/\\.html$/i, "");
      const params = new URLSearchParams(window.location.search);
      params.delete("v");
      params.set("embed", "true");
      if (pathSlug) {{
        params.set("page", pathSlug);
      }}
      window.location.replace("{target_app}/?" + params.toString());"""

    not_found_html = build_html(
        page_title=site_title,
        og_url=f"{site_url}/",
        og_title=site_title,
        og_description=default_desc,
        image_url=image_url,
        image_width=image_width,
        image_height=image_height,
        fallback_url=f"{target_app}/?embed=true",
        redirect_script=fallback_script,
    )
    with open(os.path.join(OUTPUT_DIR, "404.html"), "w", encoding="utf-8") as f:
        f.write(not_found_html)

    print(f"Generated {len(pages)} task pages + index.html + 404.html successfully.")


if __name__ == "__main__":
    main()
