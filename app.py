from flask import Flask, render_template, jsonify, request
from src.game import Game

app = Flask(__name__)

# Create a single, global instance of our game.
# In a real, multi-user application, you would manage sessions differently.
game = Game()

@app.route('/')
def index():
    """Serves the main HTML file for our game UI."""
    return render_template('index.html')

@app.route('/api/game_state', methods=['GET'])
def get_game_state():
    """API endpoint to get the current game state by calling the game object."""
    return jsonify(game.get_state())

@app.route('/api/perform_action', methods=['POST'])
def perform_action():
    """
    API endpoint to handle player actions.
    It passes the action to the game object and returns the updated state.
    """
    action_data = request.json
    action_id = action_data.get('action_id')

    if not action_id:
        return jsonify({"error": "No action_id provided"}), 400

    # The game logic is now handled by the Game class
    new_state = game.perform_action(action_id)

    return jsonify(new_state)

if __name__ == '__main__':
    # Running on port 8080
    app.run(debug=True, port=8080)
