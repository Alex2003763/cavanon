class Character:
    """Represents the player's character."""
    def __init__(self, name, hp, mp, strength, agility, intelligence, charisma):
        self.name = name
        self.hp = hp
        self.mp = mp
        self.strength = strength
        self.agility = agility
        self.intelligence = intelligence
        self.charisma = charisma
        self.max_hp = hp
        self.max_mp = mp

    def to_dict(self):
        """Serializes the character's stats to a dictionary."""
        return {
            "name": self.name,
            "attributes": { "Strength": self.strength, "Agility": self.agility, "Intelligence": self.intelligence, "Charisma": self.charisma },
            "status": { "HP": self.hp, "MP": self.mp }
        }

class Game:
    """Manages the overall game state and logic."""
    def __init__(self):
        self.player = Character(name="Player", hp=100, mp=50, strength=10, agility=10, intelligence=10, charisma=10)
        self._setup_world()
        self.current_room_id = 'cell'

    def _generate_map(self, width=20, height=20):
        """Generates a map grid with walls and a player in the center."""
        grid = [['floor' for _ in range(width)] for _ in range(height)]
        for y in range(height):
            for x in range(width):
                if x == 0 or x == width - 1 or y == 0 or y == height - 1:
                    grid[y][x] = 'wall'
        grid[height // 2][width // 2] = 'player'
        return grid

    def _setup_world(self):
        """Initializes the game world with rooms, descriptions, and exits."""
        cell_map = self._generate_map()
        cell_map[0][10] = 'door_n'

        guard_map = self._generate_map()
        guard_map[19][10] = 'door_s'
        guard_map[10][19] = 'door_e'

        hallway_map = self._generate_map()
        hallway_map[10][0] = 'door_w'

        self.world = {
            'cell': {
                'name': 'A Vast, Dark Cell',
                'base_description': 'You are in a vast, cold, and damp cell. The space is immense. A single heavy oak door is set in the northern wall.',
                'description': 'You are in a vast, cold, and damp cell. The space is immense. A single heavy oak door is set in the northern wall.',
                'exits': {'north': 'guard_room'},
                'map': cell_map
            },
            'guard_room': {
                'name': 'Vast Guard Room',
                'base_description': 'A massive guard room, strangely empty. The cell door is to the south, and a hallway stretches to the east.',
                'description': 'A massive guard room, strangely empty. The cell door is to the south, and a hallway stretches to the east.',
                'exits': {'south': 'cell', 'east': 'hallway'},
                'map': guard_map
            },
            'hallway': {
                'name': 'Immense Hallway',
                'base_description': 'An impossibly long and wide hallway, lit by torches that seem miles apart. The guard room is to the west.',
                'description': 'An impossibly long and wide hallway, lit by torches that seem miles apart. The guard room is to the west.',
                'exits': {'west': 'guard_room'},
                'map': hallway_map
            }
        }

    def get_state(self):
        """Returns the current game state as a dictionary."""
        current_room = self.world[self.current_room_id]
        return {
            "location": { "name": current_room['name'], "description": current_room['description'] },
            "character": self.player.to_dict(),
            "map_data": { "grid": current_room['map'] },
            "available_actions": self.get_available_actions()
        }

    def get_available_actions(self):
        """Determines available actions based on the current room."""
        actions = [
            {'id': 'look_around', 'label': 'Look Around'},
            {'id': 'interact', 'label': 'Interact (E)'},
            {'id': 'open_inventory', 'label': 'Inventory (I)'}
        ]
        current_room = self.world[self.current_room_id]
        for direction, room_id in current_room['exits'].items():
            actions.append({'id': f'go_{direction}', 'label': f'Go {direction.capitalize()}'})
        return actions

    def perform_action(self, action_id):
        """Processes a player action and updates the game state."""
        current_room = self.world[self.current_room_id]
        # Reset description to base before processing action
        current_room['description'] = current_room['base_description']

        if action_id.startswith('go_'):
            direction = action_id.split('_')[1]
            if direction in current_room['exits']:
                self.current_room_id = current_room['exits'][direction]
        elif action_id == 'interact':
            current_room['description'] += " You see nothing nearby to interact with."
        elif action_id == 'open_inventory':
            current_room['description'] += " Your inventory is empty. You have nothing."
        elif action_id == 'look_around':
            current_room['description'] += " You take a moment to survey your vast surroundings."

        return self.get_state()
