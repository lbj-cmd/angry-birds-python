from characters import Pig
from polygon import Polygon
import json
import os


class Level():
    def __init__(self, pigs, columns, beams, space):
        self.pigs = pigs
        self.columns = columns
        self.beams = beams
        self.space = space
        self.number = 0
        self.number_of_birds = 4
        # lower limit
        self.one_star = 30000
        self.two_star = 40000
        self.three_star = 60000
        self.bool_space = False

    def load_level(self):
        level_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "levels", f"level_{self.number}.json")
        
        # Check if level file exists, if not fall back to level_0.json
        if not os.path.exists(level_file):
            level_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "levels", "level_0.json")
            self.number = 0  # Reset to level 0
        
        with open(level_file, 'r') as f:
            level_data = json.load(f)
        
        # Load pigs
        for pig_data in level_data.get('pigs', []):
            pig = Pig(pig_data['x'], pig_data['y'], self.space)
            if 'life' in pig_data:
                pig.life = pig_data['life']
            self.pigs.append(pig)
        
        # Load columns
        for column_data in level_data.get('columns', []):
            p = (column_data['x'], column_data['y'])
            self.columns.append(Polygon(p, column_data['width'], column_data['height'], self.space))
        
        # Load beams
        for beam_data in level_data.get('beams', []):
            p = (beam_data['x'], beam_data['y'])
            self.beams.append(Polygon(p, beam_data['width'], beam_data['height'], self.space))
        
        # Load level properties
        self.number_of_birds = level_data.get('number_of_birds', 4)
        self.one_star = level_data.get('one_star', 30000)
        self.two_star = level_data.get('two_star', 40000)
        self.three_star = level_data.get('three_star', 60000)
        
        if self.bool_space:
            self.number_of_birds = 8
