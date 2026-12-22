
# SmartBank Assist

## Project Overview

SmartBank Assist is a Python-based banking application designed to manage customer information, bank accounts, transactions, and card details.

The application supports basic banking operations such as deposits, withdrawals, and fund transfers. It uses CSV files for data storage and Python modules for business logic.

## Features

- Customer management
- Account management
- Account balance enquiry
- Deposit money
- Withdraw money
- Transfer money between accounts
- Transaction history
- Debit and credit card details
- Transaction validation
- Overdraft fee calculation
- Large transaction review
- Interactive command-line interface

## Technologies Used

- Python
- CSV
- Pytest
- Git (planned)

## Project Structure

```text
smartbank-assist/
│
├── src/
│   ├── customers/
│   ├── accounts/
│   ├── transactions/
│   ├── cards/
│   └── utils/
│
├── data/
│   ├── customers.csv
│   ├── accounts.csv
│   ├── transactions.csv
│   └── cards.csv
│
├── tests/
│
├── notebooks/
├── docs/
│   └── architecture/
│
├── config/
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd smartbank-assist
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

Start the interactive banking application:

```bash
python -m src.main
```

Follow the displayed menu to access the available banking operations.

## Running Tests

Run all unit tests:

```bash
python -m pytest -v
```

The simplified test suite currently contains 28 test cases.

## Data Storage

The application uses CSV files:

| File | Purpose |
|---|---|
| customers.csv | Customer information |
| accounts.csv | Account details and balances |
| transactions.csv | Transaction records |
| cards.csv | Card information |

## Banking Operations

### Deposit
Add money to an active bank account.

### Withdrawal
Withdraw money from an active account with balance and ATM limit validation.

### Fund Transfer
Transfer money between two different accounts.

### Transaction Review
Identify transactions that exceed the configured review threshold.

### Overdraft
Calculate overdraft fees for eligible checking accounts.

## Testing

Pytest is used to verify application functionality, including:

- Customer and account operations
- Transaction handling
- Card functionality
- Banking operations
- Business rule validation
- CSV data loading

## Project Status

Week 1 development includes:

- Python environment setup
- Project structure
- CSV data preparation
- Banking modules
- Business logic and validations
- Unit testing
- Interactive application verification
- README documentation

## Future Enhancements

- Git version control
- Improved user interface
- Database integration
- Advanced banking features
- AI-powered banking assistance

## Author

SmartBank Assist – Week 1 Project
