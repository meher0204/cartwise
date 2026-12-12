# Cartwise

**Compare your grocery basket across quick-commerce platforms.**

Cartwise is an experimental Chrome extension and Python-based project exploring cross-platform grocery price comparison between Blinkit and Zepto.

The goal is to help shoppers compare equivalent products, identify unavailable items, and understand which platform offers the better basket price without manually rebuilding their shopping basket.

## Current Features

### Chrome Extension
- Detects whether the active browser tab is Blinkit or Zepto.
- Reads product information from a Blinkit shopping cart.
- Extracts product names, pack sizes, prices, and quantities.
- Matches products using normalized names and pack sizes.
- Compares two baskets and calculates potential savings.

### Python Comparator
- Parses shopping lists.
- Normalizes product names and pack sizes.
- Matches equivalent products.
- Compares basket prices using mock adapters.
- Includes a command-line interface and automated tests.

## Technology Stack

- JavaScript
- Chrome Extensions Manifest V3
- Python
- FastAPI
- HTML and CSS
- pytest

## Project Structure

```text
qc-compare/
├── app/
│   ├── adapters/
│   ├── normalizer.py
│   ├── matcher.py
│   └── compare.py
├── data/
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── matcher.js
│   ├── comparison.js
│   └── style.css
├── frontend/
├── tests/
├── api.py
├── cli.py
├── requirements.txt
└── README.md
```

## Installation

### Python application

```bash
pip install -r requirements.txt
```

Run the command-line comparator:

```bash
python cli.py --items "2 x Amul Taaza Milk 500ml, Tata Salt 1kg" --pincode 632001
```

Run tests:

```bash
pytest
```

### Chrome Extension

1. Open Chrome and visit `chrome://extensions`.
2. Enable Developer mode.
3. Select Load unpacked.
4. Select the project's `extension` folder.
5. Pin Cartwise to the Chrome toolbar.

## Current Limitations

- Blinkit cart reading is implemented and tested.
- Zepto cart reading is not yet implemented.
- Basket matching and comparison have been tested using sample data.
- Live cross-platform price retrieval is not yet implemented.
- Python mock adapters use placeholder prices.
- Platform data access and integration permissions are still being investigated.

**Sample prices must not be interpreted as live prices.**

## Roadmap

1. Improve product matching and pack-size normalization.
2. Build the comparison interface into the Chrome extension.
3. Investigate authorised access to Blinkit and Zepto product catalogues.
4. Implement live price and availability retrieval where permitted.
5. Support basket comparison in both directions.
6. Add price freshness indicators and delivery/handling fee comparisons.

## Privacy and Safety

Cartwise is not designed to place orders or make payments automatically.

Any future platform integrations will need to respect the platforms' terms, authentication requirements, and data-access permissions.

## Project Status

Early development. Contributions, feedback, and suggestions are welcome.