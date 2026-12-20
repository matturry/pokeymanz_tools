#!/usr/bin/env python3
import argparse
import random
import pathlib
import yaml

from flask import Flask, render_template, request, send_file

from helpers.generate_pokemon import process_pokemon, generate_pokemon
from helpers.generate_trainer import generate_trainer

app = Flask(__name__)

@app.route("/")
def main():
    return render_template("index.html", pokemon_paths=app.config.pokemon_details.keys(), trainer_paths=app.config.trainer_details.keys())

@app.route("/pokemon/<path:subpath>")
def pokemon(subpath):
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

@app.route("/trainer/<path:subpath>")
def trainer(subpath):
    trainer = generate_trainer(app.config.trainer_details[subpath])
    return render_template(
            "trainer.html",
            details={
                'Heart': trainer.heart,
                'Fitness': trainer.fitness,
                'Tactics': trainer.tactics,
                'Research': trainer.research,
                'PokeDollars': trainer.pokedollars,
                'Hinderences': ", ".join(trainer.hinderences) if trainer.hinderences else "None",
                'Edges': ", ".join(trainer.edges) if trainer.edges else "None"
            },
            name=trainer.name,
            num_slots=len(trainer.slots),
            calling = trainer.calling,
            items=trainer.items,
            num_items=len(trainer.items),
            slots=[
                {
                    'name': p.species.name,
                    'url': f'/pokemon/{'/'.join(request.path.split('/')[2:])}/slot{i}',
                }
                for i, p in enumerate(trainer.slots)
            ],
            full_path=request.path

    )

@app.route("/trainer/<path:subpath>/image")
def trainer_image(subpath):
    image_path, mime_type = app.config.trainer_details[subpath].get('image')
    return send_file(image_path, mimetype=f'image/{mime_type}')
    

def process_trainer(path, details):
    new_slots = []
    for s in details['slots']:
        if isinstance(s, str):
            with open(path.parent / s, 'r') as pf:
                new_slots.append(process_pokemon(yaml.safe_load(pf)['pokemon']))
    details['slots'] = new_slots
    if 'image' not in details:
        details['image'] = ('static/anon.png', 'png')
    else:
        details['image'] = (path.parent / details['image'], details['image'].split('.')[-1])
    return details

def generate_from_yaml(path):
    with open(path, 'r') as f:
        yaml_contents = yaml.safe_load(f)
    if 'trainer' in yaml_contents:
        app.config.trainer_details[str(path)] = process_trainer(path, yaml_contents['trainer'])
        for slot, p in enumerate(app.config.trainer_details[str(path)]['slots']):
            app.config.pokemon_details[str(path) + f'/slot{slot}'] = p
    else:
        assert 'pokemon' in yaml_contents
        app.config.pokemon_details[str(path)] = process_pokemon(yaml_contents['pokemon'])

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('pokemon', help='A pokemon generation file', nargs='+')
    return parser.parse_args()

if __name__ == '__main__':
    args = parse_args()
    app.config.pokemon_details = {}
    app.config.trainer_details = {}
    for p in args.pokemon:
        path = pathlib.Path(p)
        if path.is_file():
            print(f"Found {path}")
            generate_from_yaml(path)
        else:
            assert path.is_dir()
            print(f"Searching {path}")
            for f in path.glob('**/*.yaml'):
                print(f"Found {f}")
                generate_from_yaml(f)
            for f in path.glob('**/*.yml'):
                print(f"Found {f}")
                generate_from_yaml(f)
    app.run()
