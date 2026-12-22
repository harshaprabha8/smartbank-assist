# SmartBank Assist

## 1. Project Overview

SmartBank Assist is a Python-based banking application designed to manage customer information, bank accounts, transactions, and card details.

The application supports essential banking operations such as deposits, withdrawals, and fund transfers. It uses CSV files for data storage and modular Python components for business logic.

The project demonstrates Python programming, data handling, banking business rules, transaction validation, automated testing, and version control.

## 2. Project Objectives

- Develop an interactive command-line banking application.
- Manage customer, account, transaction, and card information.
- Implement banking operations with appropriate validations.
- Apply banking business rules.
- Build and execute automated test cases using pytest.
- Maintain and manage source code using Git and GitHub.

## 3. Features

- Customer information management
- Account information management
- Account balance enquiry
- Deposit money
- Withdraw money
- Transfer money between accounts
- Transaction history
- Debit and credit card details
- Transaction validation
- Account status validation
- Insufficient balance validation
- ATM withdrawal limit validation
- Overdraft fee calculation
- Large transaction review
- Monthly statement generation
- Interactive command-line interface

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| CSV | Data storage |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Source code repository |
| VS Code | Development environment |

## 5. Project Structure

```text
smartbank-assist/
│
├── src/
│   ├── customers/
│   │   └── customer.py
│   ├── accounts/
│   │   └── account.py
│   ├── transactions/
│   │   └── transaction.py
│   ├── cards/
│   │   └── card.py
│   ├── utils/
│   │   ├── banking_service.py
│   │   └── data_loader.py
│   └── main.py
│
├── data/
│   ├── customers.csv
│   ├── accounts.csv
│   ├── transactions.csv
│   └── cards.csv
│
├── tests/
│   ├── test_data/
│   ├── test_accounts.py
│   ├── test_banking_operations.py
│   ├── test_banking_service.py
│   ├── test_business_rules.py
│   ├── test_cards.py
│   ├── test_customers.py
│   ├── test_data_loader.py
│   └── test_transactions.py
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

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/harshaprabha8/smartbank-assist.git
cd smartbank-assist
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

## 7. Running the Application

Start the interactive banking application using:

```bash
python -m src.main
```

Follow the displayed command-line menu to access the available banking operations.

## 8. Running Automated Tests

Run all test cases using:

```bash
python -m pytest -v
```

**Current test result: 30 passed.**

The test suite validates application functionality, transaction operations, data handling, and banking business rules.

## 9. Data Storage

The application uses CSV files to store banking information.

| File | Purpose |
|---|---|
| customers.csv | Customer information |
| accounts.csv | Account details and balances |
| transactions.csv | Transaction records |
| cards.csv | Debit and credit card information |

Python's CSV module is used to read and update the data. The Decimal data type is used for financial calculations to maintain monetary precision.

## 10. Banking Operations

### Deposit

Adds money to an active bank account after validating the account and transaction amount.

### Withdrawal

Withdraws money from an active account after checking the available balance, card validity for ATM withdrawals, and applicable ATM limits.

### Fund Transfer

Transfers money between two different accounts after validating the accounts and available balance.

### Transaction History

Retrieves transaction records associated with an account.

### Transaction Review

Identifies large transactions that exceed the configured review threshold.

### Overdraft Fee Calculation

Calculates overdraft fees for eligible checking accounts.

## 11. Banking Business Rules

- Transaction amounts must be positive.
- Only active accounts can perform deposits and withdrawals.
- Withdrawals cannot exceed the available balance.
- ATM withdrawals require valid card details.
- ATM withdrawal limits are validated.
- Fund transfers require valid source and destination accounts.
- Transfers are rejected when the source account has insufficient funds.
- Invalid account details are rejected.

## 12. Testing

Pytest is used to validate the application through automated test cases.

Testing includes:

- Customer and account retrieval
- Account balance verification
- Deposit operations
- Withdrawal operations
- Insufficient balance handling
- Invalid account handling
- Negative transaction validation
- Account status validation
- Fund transfers
- Card validation
- Banking business rule validation
- CSV data loading

Separate CSV test data is maintained under `tests/test_data/`. Tests use temporary copies of these files to avoid modifying the application's actual banking data.

## 13. Version Control

Git is used for source code version control, and GitHub is used to host the project repository.

**GitHub Repository:**

https://github.com/harshaprabha8/smartbank-assist

## 14. Project Status

Week 1 development includes:

- Python environment setup
- Project structure creation
- CSV data preparation
- Banking modules development
- Banking business logic implementation
- Transaction and account validations
- Automated unit testing
- Interactive application verification
- Git and GitHub integration
- README documentation

## 15. Future Enhancements

- Database integration
- User authentication and authorization
- Improved graphical user interface
- REST API integration
- Advanced banking analytics
- AI-powered banking assistance

## 16. Author

SmartBank Assist – Week 1 Project