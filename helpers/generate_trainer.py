import random

from .generate_pokemon import generate_pokemon, Pokemon, D4, D6, D8, D10, D12

DEFAULT_IMAGE = 'anon.png'

class Trainer:
    def __init__(self, name: str, image: str|None, slots: List[Pokemon],
                 heart: int, fitness: int, research: int, tactics: int,
                 items: List[str] | None, pokedollars: int,
                 calling: str | None = None, hinderences: List[str] | None = None,
                 edges: List[str] | None = None):
        self.name = name
        self.image = image
        self._heart = heart
        self._fitness = fitness
        self._research = research
        self._tactics = tactics
        self.items = items if items else []
        self.pokedollars = pokedollars
        self.hinderences = hinderences if hinderences else []
        self.edges = edges if edges else []
        self.slots = slots
        self.calling = calling if calling else "None"

    def dice_from_exp(self, exp):
        dice = D4
        for i in range(exp - 1):
            if not dice.next_dice:
                break
            dice = dice.next_dice
        return dice

    @property
    def heart(self):
        return self.dice_from_exp(self._heart)

    @property
    def fitness(self):
        return self.dice_from_exp(self._fitness)

    @property
    def tactics(self):
        return self.dice_from_exp(self._tactics)

    @property
    def research(self):
        return self.dice_from_exp(self._research)

    @classmethod
    def generate(cls, heart, fitness, research, tatics, slots, items=None, pokedollars=0, **kwargs):
        if not isinstance(heart, int):
            assert len(heart) == 2
            heart = random.randint(*heart)
        if not isinstance(tatics, int):
            assert len(tatics) == 2
            tatics = random.randint(*tatics)
        if not isinstance(research, int):
            assert len(research) == 2
            research = random.randint(*research)
        if not isinstance(fitness, int):
            assert len(fitness) == 2
            fitness = random.randint(*fitness)
        new_slots = []
        for slot in slots:
            new_slots.append(generate_pokemon(slot))
        if 'image' not in kwargs:
            kwargs['image'] = DEFAULT_IMAGE
        new_items = []
        if items:
            for item in items:
                thing, count = item
                if isinstance(count, list):
                    assert len(count) == 2
                    count = random.randint(*count)
                new_items.append([thing, count])
        if isinstance(pokedollars, list):
            assert len(pokedollars) == 2
            pokedollars = random.randint(*pokedollars)
        return cls(**{**kwargs,
                          'heart': heart,
                          'fitness': fitness,
                          'tactics': tatics,
                          'research': research,
                          'slots': new_slots,
                          'items': new_items,
                          'pokedollars': pokedollars})

def generate_trainer(details):
    return Trainer.generate(**details)
