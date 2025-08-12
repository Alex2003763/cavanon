document.addEventListener('DOMContentLoaded', () => {
    // DOM elements
    const locationName = document.getElementById('location-name');
    const locationDescription = document.getElementById('location-description');
    const charName = document.getElementById('char-name');
    const charAttributes = document.getElementById('char-attributes');
    const charStatus = document.getElementById('char-status');
    const mapGrid = document.getElementById('map-grid');
    const actionButtons = document.getElementById('action-buttons');

    /**
     * Updates the entire UI based on the provided game state object.
     * @param {object} gameState - The state object from the backend.
     */
    function updateUI(gameState) {
        // Update location info
        locationName.textContent = gameState.location.name;
        locationDescription.textContent = gameState.location.description;

        // Update character info
        const char = gameState.character;
        charName.textContent = char.name;

        charAttributes.innerHTML = '<h4>屬性</h4>';
        for (const [key, value] of Object.entries(char.attributes)) {
            const p = document.createElement('p');
            p.innerHTML = `<strong>${key}:</strong> ${value}`;
            charAttributes.appendChild(p);
        }

        charStatus.innerHTML = '<h4>狀態</h4>';
        for (const [key, value] of Object.entries(char.status)) {
            const p = document.createElement('p');
            p.innerHTML = `<strong>${key}:</strong> ${value}`;
            charStatus.appendChild(p);
        }

        // Update map grid
        mapGrid.innerHTML = '';
        const gridData = gameState.map_data.grid;
        if (gridData && gridData.length > 0) {
            mapGrid.style.gridTemplateColumns = `repeat(${gridData[0].length}, 1fr)`;
            gridData.forEach(row => {
                row.forEach(cellType => {
                    const cell = document.createElement('div');
                    cell.className = `map-cell cell-${cellType}`;
                    mapGrid.appendChild(cell);
                });
            });
        }

        // Update action buttons
        actionButtons.innerHTML = '<h3>可用動作</h3>';
        gameState.available_actions.forEach(action => {
            const button = document.createElement('button');
            button.dataset.actionId = action.id;
            button.textContent = action.label;
            button.addEventListener('click', handleActionClick);
            actionButtons.appendChild(button);
        });
    }

    /**
     * Handles clicks on action buttons, sending the action to the backend.
     * @param {Event} event - The click event from the button.
     */
    async function handleActionClick(event) {
        const actionId = event.target.dataset.actionId;
        try {
            const response = await fetch('/api/perform_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action_id: actionId }),
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const newState = await response.json();
            updateUI(newState);
        } catch (error) {
            console.error("Error performing action:", error);
            locationDescription.textContent = "An error occurred. Please check the console.";
        }
    }

    /**
     * Fetches the initial game state from the backend to populate the UI.
     */
    async function initializeGame() {
        try {
            const response = await fetch('/api/game_state');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const initialState = await response.json();
            updateUI(initialState);
        } catch (error) {
            console.error("Error initializing game:", error);
            locationDescription.textContent = "Failed to load game data. Please try refreshing the page.";
        }
    }

    // Start the game
    initializeGame();

    /**
     * Handles keyboard input for game controls.
     */
    document.addEventListener('keydown', (event) => {
        let actionId = null;
        switch (event.key.toLowerCase()) {
            case 'w': actionId = 'go_north'; break;
            case 's': actionId = 'go_south'; break;
            case 'a': actionId = 'go_west'; break;
            case 'd': actionId = 'go_east'; break;
            case 'e': actionId = 'interact'; break;
            case 'i': actionId = 'open_inventory'; break;
            default: return; // Not a game control key
        }

        const actionButton = document.querySelector(`#action-buttons button[data-action-id='${actionId}']`);
        if (actionButton) {
            event.preventDefault(); // Prevent default browser behavior (e.g., scrolling)
            actionButton.click();
        }
    });
});
