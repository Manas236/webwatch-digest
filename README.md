# WebWatch Digest

WebWatch Digest is a command-line utility designed to automate the process of monitoring specific content on multiple web pages for changes and compiling these updates into a concise digest. Users configure a list of URLs and corresponding CSS selectors (or XPath expressions) in a simple JSON file. The tool periodically fetches the specified web pages, extracts the content of the monitored elements, compares the current content to its previously recorded state, and identifies any modifications. Detected changes are then logged and presented as a daily or weekly report, which can be output to the console, saved to a local file, or optionally sent via email using basic SMTP. This project offers a practical solution for individuals or small businesses needing to track specific web content such as product availability, blog updates, legislative changes on government sites, job postings, or any dynamic content without the complexity of a full-scale web analytics platform. It leverages common Python libraries like `requests` and `BeautifulSoup` for web interaction and parsing, `json` for configuration and state management, and `datetime` for timestamping changes. The focus is on simplicity, efficiency, and a clear, actionable summary of web content shifts.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd webwatch-digest
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start WebWatch Digest.

## Project Structure

```
├── cli.py
├── config_state_manager.py
├── web_monitor.py
├── digest_generator.py
├── email_sender.py
├── page_parser.py
├── scheduler.py
├── history_manager.py
├── requirements.txt
└── README.md
```

## Modules

- **cli**: Core module for cli functionality.
- **core**: Core module for core functionality.
- **web**: Core module for web functionality.
- **reporting**: Core module for reporting functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
