#!/usr/bin/env python3

import argparse

from helpers.pokemon_species import PokemonSpecies

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('pokemon')
    return parser.parse_args()

def main(args):
    p = PokemonSpecies.from_db(args.pokemon)
    print(p.to_string())

if __name__ == '__main__':
    main(parse_args())
