"""Build the skills on fundamentals.html and the games list on games.html
from fundamentals.yaml.

Run from this folder:  python3 build_fundamentals.py
"""

import html
import re
from pathlib import Path

import yaml

HERE = Path(__file__).parent
YAML_PATH = HERE / "fundamentals.yaml"
FUNDAMENTALS_PATH = HERE / "fundamentals.html"
GAMES_PATH = HERE / "games.html"


def esc(text):
    return html.escape(str(text), quote=False)


def list_items(items):
    return "\n".join(f"              <li>{esc(item)}</li>" for item in items)


def render_game(game, indent):
    pad = " " * indent
    return f"""{pad}<li>
{pad}  <details>
{pad}    <summary>
{pad}      <span class="game-name">{esc(game["name"])}</span>
{pad}      <span class="group-size">Group size: {esc(game["group_size"])}</span>
{pad}    </summary>
{pad}    <p>{esc(game["description"])}</p>
{pad}  </details>
{pad}</li>"""


def render_skill(skill, games_for_skill):
    games = "\n".join(render_game(game, 18) for game in games_for_skill)
    return f"""          <li class="skill">
            <details>
              <summary>
                <span class="skill-name">{esc(skill["name"])}</span>
              </summary>
              <div class="skill-body">
                <p>{esc(skill["description"])}</p>
                <h3>Do</h3>
                <ul class="do">
{list_items(skill["dos"])}
                </ul>
                <h3>Don't</h3>
                <ul class="dont">
{list_items(skill["donts"])}
                </ul>
                <h3>Games</h3>
                <ul class="games">
{games}
                </ul>
              </div>
            </details>
          </li>"""


def build_skills_block(data):
    skill_names = {skill["name"] for skill in data["skills"]}
    for game in data["games"]:
        unknown = set(game["skills"]) - skill_names
        if unknown:
            raise SystemExit(f"Game {game['name']!r} lists unknown skill(s): {sorted(unknown)}")
    skills = "\n".join(
        render_skill(
            skill,
            [game for game in data["games"] if skill["name"] in game["skills"]],
        )
        for skill in data["skills"]
    )
    return f"""<!-- FUNDAMENTALS:START -->
        <ol class="skills">
{skills}
        </ol>
        <!-- FUNDAMENTALS:END -->"""


def build_games_block(data):
    all_games = sorted(data["games"], key=lambda game: game["name"].lower())
    games = "\n".join(render_game(game, 10) for game in all_games)
    return f"""<!-- GAMES:START -->
        <div class="skill-body">
          <ul class="games">
{games}
          </ul>
        </div>
        <!-- GAMES:END -->"""


def inject(path, start, end, block):
    page = path.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(page):
        raise SystemExit(f"Markers {start} and {end} not found in {path.name}")
    path.write_text(pattern.sub(lambda _: block, page), encoding="utf-8")
    print(f"Updated {path.name}")


def main():
    data = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    inject(
        FUNDAMENTALS_PATH,
        "<!-- FUNDAMENTALS:START -->",
        "<!-- FUNDAMENTALS:END -->",
        build_skills_block(data),
    )
    inject(
        GAMES_PATH,
        "<!-- GAMES:START -->",
        "<!-- GAMES:END -->",
        build_games_block(data),
    )


if __name__ == "__main__":
    main()
