from ._abstract import AbstractScraper
from ._grouping_utils import IngredientGroup, group_ingredients
from ._utils import get_minutes, get_yields, normalize_string


class StreetKitchen(AbstractScraper):
    @classmethod
    def host(cls):
        return "streetkitchen.hu"

    def title(self):
        return self.soup.find("meta", {"property": "og:title"})["content"]

    def total_time(self):
        items = self.soup.find("article", {"class": "recipe-preparation"}).find_all("li")
        total_time = 0
        for item in items:
            total_time += get_minutes(item.text) or 0
        return total_time or None

    def image(self):
        return (
            self.soup.find("div", {"class": "article-featured-image-bg"})
            .find("noscript")
            .find("img")["src"]
        )

    def ingredients(self):
        ingredients_raw = self.soup.select("div.container div.m-5 div.grid div.my-2 div.flex")
        ingredients = []
        for ingredient in ingredients_raw:
            text = ' '.join(s for s in ingredient.stripped_strings).replace("( ", "(").replace(" )", ")")
            ingredients.append(text)
        return ingredients

    def instructions(self):
        instructions = self.soup.find("article", {"class": "recipe-preparation"}).children

        instructions_arr = []
        for instruction in instructions:
            if instruction.name == "p":
                text = instruction.text
                instructions_arr.append(normalize_string(text))
            elif instruction.name is not None: # First non-P tag ends it
                break

        return "\n".join(instructions_arr)

    # Handled by Recipe schem
    # def yields(self):

    def category(self):
        return normalize_string(self.soup.h1.parent.div.text)

    def description(self):
        return normalize_string(self.soup.find("h2", {"class": "mb-6"}).text)

    # Handled by Recipe schem
    # def author(self):

    def ingredient_groups(self) -> list[IngredientGroup]:
        return group_ingredients(
            self.ingredients(),
            self.soup,
            "div.container div.m-5 div.grid h5",
            "div.container div.m-5 div.grid div.my-2",
        )

    def prep_time(self):
        items = self.soup.find("article", {"class": "recipe-preparation"}).find_all("li")

        for item in items:
            text = normalize_string(item.get_text())
            if "Elkészítési idő" in text:
                return get_minutes(text)

    def cook_time(self):
        items = self.soup.find("article", {"class": "recipe-preparation"}).find_all("li")

        for item in items:
            text = normalize_string(item.get_text())
            if "Sütési idő" in text:
                return get_minutes(text)

    def keywords(self):
        items = self.soup.find_all("meta", {"property": "article:tag"})
        return [item["content"] for item in items]
