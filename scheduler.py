import time
import logging
import os
import json # Standard library module for JSON parsing
import urllib.request # Standard library module for making HTTP requests
import urllib.error # Standard library module for catching URL errors
from datetime import datetime

# --- Configuration for Scheduler (can be moved to a global config or passed as args) ---
DEFAULT_CONFIG_FILE = 'config.json'
DEFAULT_STATE_FILE = 'state.json'
LOG_FILE = 'webwatch_digest.log'

# Setup basic logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler(LOG_FILE),
                        logging.StreamHandler()
                    ])
logger = logging.getLogger(__name__)

# --- Embedded config_state_manager functionality ---
# These functions replace config_state_manager.load_config, load_state, save_state
def _load_json_file(filepath: str) -> dict:
    """Loads JSON data from a specified file path."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def _save_json_file(data: dict, filepath: str):
    """Saves dictionary data as JSON to a specified file path."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def _load_config(config_path: str) -> dict:
    """Loads the application configuration from a JSON file."""
    return _load_json_file(config_path)

def _load_state(state_path: str) -> dict:
    """Loads the application state from a JSON file."""
    return _load_json_file(state_path)

def _save_state(data: dict, state_path: str):
    """Saves the application state to a JSON file."""
    _save_json_file(data, state_path)

# --- Embedded web_monitor functionality ---
# This function replaces web_monitor.check_for_changes
def _check_for_changes_internal(monitor_item: dict, last_known_content: str = None, 
                                user_agent: str = None, request_timeout: int = 10) -> tuple:
    """
    Internal replacement for web_monitor.check_for_changes.
    Fetches the web page and returns its full content.

    LIMITATION: Without external HTML parsing libraries (like BeautifulSoup, lxml),
    actual CSS or XPath selectors cannot be properly implemented. This function
    will fetch the *entire page content* and return it as the 'new_content'.
    The comparison for changes will be based on the full page content.
    The selector details are kept for logging and state key generation but not for content extraction.
    """
    url = monitor_item['url']
    selector_type = 'css' if 'css_selector' in monitor_item else 'xpath'
    selector_value = monitor_item.get('css_selector') or monitor_item.get('xpath_selector')
    item_name = monitor_item.get('name', url) # For logging and change summaries

    logger.debug(f"  Fetching URL for '{item_name}': {url}")

    # Prepare request with a user-agent to avoid being blocked by some sites
    headers = {'User-Agent': user_agent or 'Mozilla/5.0 (compatible; WebWatchDigest/1.0)'}
    req = urllib.request.Request(url, headers=headers)
    
    new_raw_content = ""
    try:
        with urllib.request.urlopen(req, timeout=request_timeout) as response:
            # Attempt to decode content, fall back to 'ignore' errors
            new_raw_content = response.read().decode('utf-8', errors='ignore')
            # For this simplified version, the 'new_content' is the entire page
            new_content = new_raw_content
    except urllib.error.HTTPError as e:
        logger.error(f"  HTTP Error accessing '{item_name}' ({url}): {e.code} - {e.reason}")
        return [], last_known_content # Return no changes, keep old content in state
    except urllib.error.URLError as e:
        logger.error(f"  URL Error accessing '{item_name}' ({url}): {e.reason}")
        return [], last_known_content
    except Exception as e:
        logger.error(f"  General Error accessing '{item_name}' ({url}): {e}")
        return [], last_known_content

    detected_changes = []
    if last_known_content is not None and new_content != last_known_content:
        logger.info(f"  Content change detected for '{item_name}'.")
        # Generate a simplified summary for the change
        summary = f"Content changed for '{item_name}'. "
        if len(new_content) != len(last_known_content):
            summary += f"Size changed from {len(last_known_content)} to {len(new_content)} characters."
        else:
            summary += "Content differs (same length)."

        detected_changes.append({
            'name': monitor_item.get('name', url),
            'url': url,
            'selector_type': selector_type,
            'selector': selector_value,
            'timestamp': datetime.now().isoformat(),
            'summary': summary,
            'old_content': last_known_content,
            'new_content': new_content,
        })
    elif last_known_content is None:
        logger.info(f"  First fetch for '{item_name}'. Content recorded.")
    else:
        logger.debug(f"  No change detected for '{item_name}'.")

    return detected_changes, new_content

def _generate_monitor_key(monitor_item: dict) -> str:
    """Generates a unique key for a monitor item for state tracking."""
    # Using a combination of URL, selector type, and selector itself provides reasonable uniqueness
    # A more robust key might include a user-defined ID if available in the config
    selector_type = 'css' if 'css_selector' in monitor_item else 'xpath'
    selector_value = monitor_item.get('css_selector') or monitor_item.get('xpath_selector')
    return f"{monitor_item['url']}|{selector_type}|{selector_value}"

def run_monitoring_cycle(config_path: str = DEFAULT_CONFIG_FILE, state_path: str = DEFAULT_STATE_FILE) -> list:
    """
    Executes a single cycle of monitoring all configured web pages for changes.

    Loads configuration and state, iterates through each monitor item,
    checks for changes using web_monitor, updates the state, and saves it.

    Args:
        config_path (str): Path to the configuration JSON file.
        state_path (str): Path to the state JSON file where previous content is stored.

    Returns:
        list: A list of dictionaries, where each dictionary represents a detected change.
              Returns an empty list if no changes are found.
    """
    logger.info(f"Starting WebWatch Digest monitoring cycle...")

    try:
        config = _load_config(config_path) # Use embedded function
        logger.debug(f"Configuration loaded from {config_path}")
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}. Please create one.")
        return []
    except json.JSONDecodeError:
        logger.error(f"Error parsing configuration file {config_path}. Is it valid JSON?")
        return []
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        return []

    try:
        current_state = _load_state(state_path) # Use embedded function
        logger.debug(f"State loaded from {state_path}")
    except FileNotFoundError:
        logger.warning(f"State file not found: {state_path}. A new one will be created.")
        current_state = {}
    except json.JSONDecodeError:
        logger.error(f"Error parsing state file {state_path}. Is it valid JSON? Starting with empty state.")
        current_state = {}
    except Exception as e:
        logger.error(f"Error loading state: {e}. Starting with an empty state.")
        current_state = {}

    all_detected_changes = []
    
    # Global config settings
    global_user_agent = config.get('settings', {}).get('user_agent')
    global_request_timeout = config.get('settings', {}).get('request_timeout', 10)

    monitor_items = config.get('monitors', [])
    if not monitor_items:
        logger.warning("No monitor items found in configuration. Nothing to monitor.")
        return []

    # Filter out items without a URL early to prevent KeyError in _generate_monitor_key
    valid_monitor_items = []
    for item in monitor_items:
        if 'url' in item:
            valid_monitor_items.append(item)
        else:
            logger.warning(f"Monitor item skipped due to missing 'url' key: {item.get('name', 'Unnamed Item')}")
    
    if not valid_monitor_items:
        logger.warning("No valid monitor items (with a 'url' key) found in configuration. Nothing to monitor.")
        return []

    for i, item in enumerate(valid_monitor_items):
        item_name = item.get('name', f"Item {i+1} ({item.get('url', 'N/A')})")
        logger.info(f"Processing monitor item: {item_name}")

        # Generate a unique key for this monitor item
        monitor_key = _generate_monitor_key(item)

        # Get the last known content for this item from the state
        last_known_content = current_state.get(monitor_key, None)

        try:
            # Use embedded function for web monitoring
            detected_changes_for_item, new_content = _check_for_changes_internal(
                monitor_item=item,
                last_known_content=last_known_content,
                user_agent=global_user_agent,
                request_timeout=global_request_timeout
            )
            
            # Always update the state with the newly fetched content (or the old content if fetch failed)
            # The _check_for_changes_internal returns last_known_content on error, so this is safe.
            current_state[monitor_key] = new_content

            if detected_changes_for_item:
                all_detected_changes.extend(detected_changes_for_item)
                for change in detected_changes_for_item:
                    logger.info(f"  CHANGE DETECTED for '{item_name}': {change.get('summary', 'Details above')}")
            else:
                logger.info(f"  No changes detected for '{item_name}'.")

        except Exception as e:
            logger.error(f"Error monitoring '{item_name}' (internal processing error): {e}")
            # If an unexpected error occurs here, the state for this item won't be updated,
            # which might be desired if the processing itself failed.

    try:
        _save_state(current_state, state_path) # Use embedded function
        logger.info(f"Monitoring cycle complete. State saved to {state_path}")
    except Exception as e:
        logger.error(f"Error saving state to {state_path}: {e}")

    return all_detected_changes

def main():
    """
    Main entry point for the scheduler.
    This function can be called by the command-line utility.
    """
    logger.info("WebWatch Digest: Initiating monitoring process.")

    # You could add command-line argument parsing here
    # to allow users to specify config_file and state_file paths.
    
    changes = run_monitoring_cycle(DEFAULT_CONFIG_FILE, DEFAULT_STATE_FILE)

    if changes:
        logger.info(f"\n--- Digest of Changes ({len(changes)} total) ---")
        for change in changes:
            logger.info(f"  Name: {change.get('name', 'N/A')}")
            logger.info(f"  URL: {change.get('url', 'N/A')}")
            logger.info(f"  Selector: {change.get('selector_type', '')}: {change.get('selector', 'N/A')}")
            logger.info(f"  Timestamp: {change.get('timestamp', 'N/A')}")
            logger.info(f"  Summary: {change.get('summary', 'Content changed.')}")
            
            # Ensure slicing only happens if content is a string
            old_content_preview = change.get('old_content', '')
            new_content_preview = change.get('new_content', '')
            logger.debug(f"    Old Content (first 100 chars): {str(old_content_preview)[:100]}...")
            logger.debug(f"    New Content (first 100 chars): {str(new_content_preview)[:100]}...")
            logger.info("-" * 40)
        logger.info("--- End of Digest ---")
        
        # In a full implementation, these changes would be passed to a reporting module
        # that handles console output, file saving, and email notifications.
        # e.g., reporter.generate_report(changes, config['report_settings'])
    else:
        logger.info("No new changes detected in this monitoring cycle.")

    logger.info("WebWatch Digest: Monitoring process finished.")

if __name__ == "__main__":
    # Example of how the scheduler might be run directly.
    # For periodic execution, this script would typically be called by a system scheduler (e.g., cron).
    main()