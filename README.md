# Trading Signal Analyzer

## Overview
**Trading Signal Analyzer** is a Python-powered analytics tool designed to extract, parse, and analyze trading signals from Telegram chat exports. It processes over 3,400 signals to identify patterns, optimal timing windows, and probability distributions for high-probability trading opportunities.

## Features
- **Automated Extraction**: Parses thousands of messages from Telegram HTML exports to identify valid trading signals.
- **Pattern Recognition**: Analyzes signal frequency by:
  - Hour of the day (e.g., identifying the "Prime Time" 9-10 AM window).
  - Day of the week.
  - Specific time slots.
- **Interactive Dashboard**: Generates a local HTML dashboard (`signal_dashboard.html`) with charts and graphs for visual data exploration.
- **Detailed Reporting**: Produces a comprehensive markdown report (`ANALYSIS_REPORT.md`) and raw JSON data for further analysis.

## Project Structure
- `signal_analyzer.py`: The core Python script that parses the data and performs the statistical analysis.
- `signal_dashboard.html`: An interactive dashboard to view the analysis results.
- `ANALYSIS_REPORT.md`: A static, detailed report of the findings.
- `start.bat`: A detailed batch script to run the analysis and launch the dashboard.
- `Messages/`: Directory containing the raw Telegram export data.

## Prerequisites
- Python 3.x installed and added to system PATH.
- (Optional) Google Chrome for the best dashboard viewing experience.

## Usage

### One-Click Run (Windows)
Simply double-click the **`start.bat`** file. 
This script will automatically:
1. Execute the Python analysis script.
2. Generate the reports and dashboard.
3. Open the dashboard in your default browser.

### Manual Run
If you prefer running via command line:
```bash
python signal_analyzer.py
# After analysis completes, open signal_dashboard.html in your browser
```

## Insights
The tool successfully identified that **79.5% of all trading signals occur between 9:00 AM and 12:00 PM**, providing a clear strategic advantage for traders monitoring this specific window.

## License
[MIT License](LICENSE)
