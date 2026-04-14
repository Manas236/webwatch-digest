import json
import os
from typing import Dict, Any, Optional

class ConfigStateManager:
    """
    Manages the application's configuration and state, including monitoring
    settings and previously recorded content for web pages.
    """

    def __init__(self, config_path: str = "config.json", state_path: str = "state.json"):
        """
        Initializes the ConfigStateManager.

        Args:
            config_path: Path to the JSON configuration file.
            state_path: Path to the JSON state file.
        """
        self.config_path = config_path
        self.state_path = state_path
        self.config: Dict[str, Any] = {}
        self.state: Dict[str, Dict[str, Any]] = {}
        self._load_config()
        self._load_state()

    def _load_config(self) -> None:
        """Loads the application configuration from the specified JSON file."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load config file '{self.config_path}'. Reason: {e}")
                self.config = {}
        else:
            print(f"Warning: Config file '{self.config_path}' not found. Using empty configuration.")
            self.config = {}

    def _save_config(self) -> None:
        """Saves the current configuration to the specified JSON file."""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
        except IOError as e:
            print(f"Error: Could not save config file '{self.config_path}'. Reason: {e}")

    def _load_state(self) -> None:
        """Loads the application state (previously recorded content) from the specified JSON file."""
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, 'r', encoding='utf-8') as f:
                    self.state = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load state file '{self.state_path}'. Reason: {e}")
                self.state = {}
        else:
            print(f"Warning: State file '{self.state_path}' not found. Starting with empty state.")
            self.state = {}

    def _save_state(self) -> None:
        """Saves the current state (previously recorded content) to the specified JSON file."""
        try:
            with open(self.state_path, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=4)
        except IOError as e:
            print(f"Error: Could not save state file '{self.state_path}'. Reason: {e}")

    def get_monitored_items(self) -> list:
        """
        Retrieves the list of monitored items from the configuration.

        Each item is expected to be a dictionary with at least 'url' and 'selector'.
        Example:
        [
            {"url": "http://example.com", "selector": "#content-id", "name": "Example Content"},
            {"url": "http://another.com/page", "selector": "//h1[@class='title']", "name": "Page Title"}
        ]

        Returns:
            A list of dictionaries, where each dictionary represents a monitored item.
            Returns an empty list if the 'monitored_items' key is not found or is invalid.
        """
        return self.config.get("monitored_items", [])

    def set_monitored_items(self, items: list) -> None:
        """
        Sets the list of monitored items in the configuration and saves it.

        Args:
            items: A list of dictionaries, each representing a monitored item.
        """
        self.config["monitored_items"] = items
        self._save_config()

    def get_previous_content(self, url: str, selector: str) -> Optional[str]:
        """
        Retrieves the previously recorded content for a specific URL and selector.

        Args:
            url: The URL of the web page.
            selector: The CSS selector or XPath expression used to extract content.

        Returns:
            The previously recorded content as a string, or None if not found.
        """
        url_state = self.state.get(url)
        if url_state:
            return url_state.get(selector)
        return None

    def set_previous_content(self, url: str, selector: str, content: str) -> None:
        """
        Records or updates the content for a specific URL and selector in the state.

        Args:
            url: The URL of the web page.
            selector: The CSS selector or XPath expression used to extract content.
            content: The content to record.
        """
        if url not in self.state:
            self.state[url] = {}
        self.state[url][selector] = content
        self._save_state()

    def clear_state_for_url(self, url: str) -> None:
        """
        Clears all recorded state for a given URL.

        Args:
            url: The URL for which to clear the state.
        """
        if url in self.state:
            del self.state[url]
            self._save_state()

    def get_all_state(self) -> Dict[str, Dict[str, Any]]:
        """
        Returns the entire current state.

        Returns:
            A dictionary representing the entire state.
        """
        return self.state

    def update_config_value(self, key: str, value: Any) -> None:
        """
        Updates a specific configuration value and saves the configuration.

        Args:
            key: The key of the configuration value to update.
            value: The new value for the configuration key.
        """
        self.config[key] = value
        self._save_config()

    def get_config_value(self, key: str, default: Any = None) -> Any:
        """
        Retrieves a specific configuration value.

        Args:
            key: The key of the configuration value to retrieve.
            default: The default value to return if the key is not found.

        Returns:
            The configuration value or the default value.
        """
        return self.config.get(key, default)

    def create_default_config(self) -> None:
        """
        Creates a default configuration file if it does not exist.
        """
        if not os.path.exists(self.config_path):
            default_config = {
                "monitored_items": [
                    {
                        "name": "Example Page Title",
                        "url": "https://example.com",
                        "selector": "title",
                        "type": "css"
                    }
                ],
                "reporting": {
                    "frequency": "daily",  # "daily" or "weekly"
                    "output": "console",   # "console", "file", or "email"
                    "output_file": "webwatch_digest.log",
                    "email": {
                        "sender_email": "your_email@example.com",
                        "sender_password": "your_app_password",
                        "smtp_server": "smtp.example.com",
                        "smtp_port": 587,
                        "recipient_emails": ["recipient1@example.com", "recipient2@example.com"]
                    }
                },
                "schedule": {
                    "check_interval_minutes": 60
                }
            }
            self._save_config()
            print(f"Default config file created at '{self.config_path}'. Please review and update it.")

    def create_default_state(self) -> None:
        """
        Creates a default state file if it does not exist.
        """
        if not os.path.exists(self.state_path):
            self.state = {}
            self._save_state()
            print(f"Default state file created at '{self.state_path}'.")

    def initialize(self) -> None:
        """
        Ensures that both config and state files exist, creating defaults if necessary.
        """
        self.create_default_config()
        self.create_default_state()
        self._load_config()  # Reload after potential creation
        self._load_state()   # Reload after potential creation