import requests
from bs4 import BeautifulSoup

def parse_page(url, selector):
    """
    Fetches a web page and extracts content using a CSS selector.

    Args:
        url (str): The URL of the web page to parse.
        selector (str): The CSS selector to find the desired content.

    Returns:
        str or None: The extracted content as a string, or None if an error
                     occurs or the selector doesn't match anything.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes
        soup = BeautifulSoup(response.content, 'html.parser')
        element = soup.select_one(selector)
        if element:
            return element.get_text(strip=True)
        else:
            print(f"Warning: Selector '{selector}' did not match any element on {url}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching or parsing {url}: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while processing {url}: {e}")
        return None

def parse_page_xpath(url, xpath):
    """
    Fetches a web page and extracts content using an XPath expression.

    Note: This function requires the 'lxml' library to be installed.
          If not installed, consider adding it to your project's dependencies.

    Args:
        url (str): The URL of the web page to parse.
        xpath (str): The XPath expression to find the desired content.

    Returns:
        str or None: The extracted content as a string, or None if an error
                     occurs or the xpath doesn't match anything.
    """
    try:
        from lxml import html
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes
        tree = html.fromstring(response.content)
        elements = tree.xpath(xpath)
        if elements:
            # Assuming we want the text content of the first matching element
            return elements[0].text_content().strip()
        else:
            print(f"Warning: XPath '{xpath}' did not match any element on {url}")
            return None
    except ImportError:
        print("Error: The 'lxml' library is required for XPath parsing. Please install it: pip install lxml")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching or parsing {url}: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while processing {url}: {e}")
        return None

if __name__ == '__main__':
    # Example Usage
    print("--- Testing page_parser module ---")

    # Example using CSS selector
    example_url_css = "https://example.com"
    example_selector_css = "h1"
    print(f"\nParsing '{example_url_css}' with selector '{example_selector_css}'...")
    content_css = parse_page(example_url_css, example_selector_css)
    if content_css:
        print(f"Extracted Content (CSS): '{content_css}'")
    else:
        print("Failed to extract content (CSS).")

    # Example using XPath (requires lxml)
    example_url_xpath = "https://example.com"
    example_xpath_xpath = "//h1/text()"
    print(f"\nParsing '{example_url_xpath}' with XPath '{example_xpath_xpath}'...")
    content_xpath = parse_page_xpath(example_url_xpath, example_xpath_xpath)
    if content_xpath:
        print(f"Extracted Content (XPath): '{content_xpath}'")
    else:
        print("Failed to extract content (XPath).")

    # Example with a non-existent URL
    print("\nTesting with a non-existent URL...")
    non_existent_url = "http://this.url.does.not.exist.example.com"
    content_non_existent = parse_page(non_existent_url, "body")
    if content_non_existent is None:
        print("Correctly handled non-existent URL.")

    # Example with a selector that won't match
    print("\nTesting with a non-matching selector...")
    non_matching_selector = "#this-id-does-not-exist"
    content_non_matching = parse_page(example_url_css, non_matching_selector)
    if content_non_matching is None:
        print("Correctly handled non-matching selector.")