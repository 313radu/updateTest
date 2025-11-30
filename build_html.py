import json
from pathlib import Path
from html import escape

INPUT_JSON = Path("recipes.json")
OUTPUT_HTML = Path("index.html")


def load_recipes() -> list[dict]:
    if not INPUT_JSON.exists():
        raise FileNotFoundError(f"{INPUT_JSON} not found. Run scrape_recipe.py first.")
    with INPUT_JSON.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_html(recipes: list[dict]) -> str:
    recipes_sorted = sorted(recipes, key=lambda r: (r.get("title") or "").lower())
    cards = []

    for recipe in recipes_sorted:
        title = escape(recipe.get("title") or "Untitled recipe")
        url = escape(recipe.get("url") or "#")
        image_url = recipe.get("image_url") or ""
        ingredients = recipe.get("ingredients") or []
        instructions = recipe.get("instructions") or []

        ingredients_html = "".join(f"<li>{escape(item)}</li>" for item in ingredients)
        instructions_html = "".join(f"<li>{escape(step)}</li>" for step in instructions)

        image_block = ""
        if image_url:
            image_block = f"""
            <div class="recipe-image">
              <a href="{url}" target="_blank" rel="noopener noreferrer">
                <img src="{escape(image_url)}" alt="{title}">
              </a>
            </div>
            """

        card_html = f"""
        <article class="recipe">
          <header>
            <h2>
              <a href="{url}" target="_blank" rel="noopener noreferrer">
                {title}
              </a>
            </h2>
            <div class="meta">
              <span class="badge">Grilling</span>
              &nbsp;•&nbsp;
              <a href="{url}" target="_blank" rel="noopener noreferrer">
                View original on RecipeTin Eats
              </a>
            </div>
          </header>

          {image_block}

          <section class="ingredients">
            <strong>Ingredients</strong>
            <ul>
              {ingredients_html}
            </ul>
          </section>

          <section class="instructions">
            <strong>Instructions</strong>
            <ol>
              {instructions_html}
            </ol>
          </section>
        </article>
        """
        cards.append(card_html)

    cards_combined = "\n".join(cards)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Grilling Recipe Collection</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="page">
    <header class="page-header">
      <h1 class="page-title">Grilling Recipe Collection</h1>
      <p class="page-subtitle">
        A clean index of grilling recipes in a modern grid. Click any card to open the full recipe on RecipeTin Eats.
      </p>
    </header>

    <main class="recipes-grid">
      {cards_combined}
    </main>
  </div>
</body>
</html>
"""
    return html


def main():
    recipes = load_recipes()
    html = build_html(recipes)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUTPUT_HTML} with {len(recipes)} recipes.")


if __name__ == "__main__":
    main()
