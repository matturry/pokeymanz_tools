#!/usr/bin/env python3
import argparse
import random
import pathlib

from flask import Flask, render_template

from helpers.generate_pokemon import process_pokemon, generate_pokemon

app = Flask(__name__)

@app.route("/")
def main():
    return render_template("index.html", paths=app.config.pokemon_details.keys())

@app.route("/pokemon/<path:subpath>")
def catch_all(subpath):
    pokemon = generate_pokemon(app.config.pokemon_details[subpath])
    return render_template(
            "pokemon.html",
            name=pokemon.species.name,
    description=random.choice(pokemon.species.descriptions),
            moves=pokemon.moves,
            sprite_url=f"static/{pokemon.species.sprite}",
            details={
                "Types": ", ".join(pokemon.species.types),
                "XP": pokemon.exp,
                "Toughness": f"{pokemon.toughness} ({pokemon.toughness_exp} XP)" ,
                "Weak": ", ".join(pokemon.species.weak) if pokemon.species.weak else "-",
                "Strong": ", ".join(pokemon.species.strong) if pokemon.species.strong else "-",
                "Immune": ", ".join(pokemon.species.immune) if pokemon.species.immune else "-",
    })

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('pokemon', help='A pokemon generation file', nargs='+')
    return parser.parse_args()

if __name__ == '__main__':
    args = parse_args()
    app.config.pokemon_details = {}
    for p in args.pokemon:
        path = pathlib.Path(p)
        if path.is_file():
            print(f"Found {path}")
            app.config.pokemon_details[str(path)] = process_pokemon(path)
        else:
            assert path.is_dir()
            print(f"Searching {path}")
            for f in path.glob('**/*.yaml'):
                print(f"Found {f}")
                app.config.pokemon_details[str(f)] = process_pokemon(f)
            for f in path.glob('**/*.yml'):
                print(f"Found {f}")
                app.config.pokemon_details[str(f)] = process_pokemon(f)
    app.run()
