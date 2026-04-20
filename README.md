# New York Times Automation Data Extractor

A Python-based automation project for extracting article data from the New York Times website using Selenium and RPA Framework.

## Features

- Automated web scraping of New York Times articles
- Advanced search and filtering capabilities
- Data extraction including article titles, dates, descriptions, and full content
- Excel report generation with formatted output
- Comprehensive logging and error handling
- Integration with JIRA for issue tracking
- Office 365 integration for file management
- Pre-commit hooks for code quality
- Unit and integration testing support

## Prerequisites

- Python 3.8+
- Chrome browser installed (latest version recommended)
- ChromeDriver (compatible with your Chrome version)
- Git (for version control)
- Conda or virtualenv (for environment management)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd nytautomationdataextractor
   ```

2. Set up environment (using conda - recommended):
   ```bash
   conda env create -f conda.yaml
   conda activate nytautomation
   ```

   Or using virtualenv:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development
   ```

3. Install pre-commit hooks (recommended):
   ```bash
   pre-commit install
   ```

## Configuration

Update the configuration in `libraries/config.py` with your specific settings:
- Output directory paths
- Search parameters
- Excel file settings

## Usage

Run the main automation task:
```bash
python tasks.py
```

## Project Structure

```
nytautomationdataextractor/
├── Workflow/          # Main workflow logic and process management
├── libraries/         # Shared libraries and utilities
│   ├── sites/         # Site-specific implementations
│   └── exceptions/    # Custom exceptions
├── models/            # Data models and schemas
├── services/          # Service classes for data operations
├── tests/             # Unit and integration tests
├── output/            # Generated reports and output files
├── logs/              # Application logs
├── tasks.py           # Main entry point
├── requirements.txt   # Production dependencies
├── requirements-dev.txt # Development dependencies
├── pyproject.toml     # Project metadata and build configuration
├── pytest.ini         # Pytest configuration
└── .pre-commit-config.yaml # Pre-commit hooks configuration
```

## Dependencies

### Core Dependencies
- rpaframework (>=28.6.3) - Robotic Process Automation framework
- openpyxl (>=3.1.0) - Excel file operations
- beautifulsoup4 (>=4.12.0) - HTML parsing
- selenium (>=4.15.0) - Web automation
- requests (>=2.32.2) - HTTP requests
- jira (>=3.5.0) - JIRA integration
- office365-rest-python-client (>=2.3.0) - Office 365 integration
- pillow (>=10.0.1) - Image processing

### Development Dependencies
- pytest - Testing framework
- black - Code formatting
- isort - Import sorting
- flake8 - Linting
- mypy - Static type checking

## Logging

Logs are stored in the `logs/` directory with daily rotation. The logging configuration includes:

- Console output with colored formatting
- File logging with rotation (10MB max size, 5 backup files)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Structured log format including timestamp, log level, and source file/line number

To view logs in real-time:
```bash
tail -f logs/nytautomation.log
```

## Development

### Setting Up Development Environment
1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run tests:
   ```bash
   pytest tests/ -v
   ```

3. Run with debug logging:
   ```bash
   LOG_LEVEL=DEBUG python tasks.py
   ```

### Code Style
- Follow PEP 8 guidelines
- Use type hints for all function signatures
- Keep functions small and focused
- Write docstrings for all public functions and classes

### Testing
- Write unit tests for new features
- Run tests before committing:
  ```bash
  make test
  ```
- Generate coverage report:
  ```bash
  make coverage
  ```

### Contributing
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Make your changes
4. Run tests and fix any issues
5. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
6. Push to the branch (`git push origin feature/AmazingFeature`)
7. Open a Pull Request with a clear description of changes

### Pre-commit Hooks
Pre-commit hooks are set up to ensure code quality. They will automatically run on each commit and check for:
- Code formatting (black)
- Import sorting (isort)
- Linting (flake8)
- Type checking (mypy)
- Test execution (pytest)

## Deployment

### Building
To create a deployment package:
```bash
make build
```

### Environment Variables
Configure the following environment variables:
- `NYT_API_KEY`: New York Times API key (if using API)
- `JIRA_URL`: JIRA instance URL
- `JIRA_USERNAME`: JIRA username
- `JIRA_API_TOKEN`: JIRA API token
- `OFFICE365_CLIENT_ID`: Office 365 client ID
- `OFFICE365_CLIENT_SECRET`: Office 365 client secret

### Monitoring
- Check the logs directory for any errors
- Monitor the output directory for generated files
- Set up alerts for critical errors in production

## Troubleshooting

### Common Issues
1. **ChromeDriver version mismatch**
   - Ensure ChromeDriver version matches your Chrome browser version
   - Download the correct version from: https://sites.google.com/chromium.org/driver/

2. **Authentication failures**
   - Verify API keys and tokens are correctly set in environment variables
   - Check network connectivity to external services

3. **Element not found errors**
   - The website structure might have changed
   - Check the selectors in the site implementation files

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support, please open an issue in the repository or contact the maintainers.
