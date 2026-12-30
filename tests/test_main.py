
from decimal import Decimal
from src import main
from types import SimpleNamespace
from pathlib import Path


def test_display_menu(capsys):
    main.display_menu()
    output = capsys.readouterr().out

    assert "WELCOME TO SMARTBANK ASSIST" in output
    assert "Customer Details" in output
    assert "Deposit Money" in output
    assert "13. Exit" in output


def test_read_amount_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "100.50")

    result = main.read_amount()

    assert result == Decimal("100.50")


def test_read_amount_zero(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "0")

    result = main.read_amount()

    assert result is None
    assert "valid positive amount" in capsys.readouterr().out


def test_read_amount_negative(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "-50")

    result = main.read_amount()

    assert result is None
    assert "valid positive amount" in capsys.readouterr().out


def test_read_amount_invalid(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "abc")

    result = main.read_amount()

    assert result is None
    assert "Invalid amount" in capsys.readouterr().out


def test_continue_or_exit_return_to_menu(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "1")

    assert main.continue_or_exit() is True


def test_continue_or_exit_exit(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "2")

    assert main.continue_or_exit() is False
    assert "Thank you for using SmartBank Assist!" in capsys.readouterr().out


def test_check_balance_success(monkeypatch, capsys):
    inputs = iter(["ACC001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    monkeypatch.setattr(
        main, "get_account_balance", lambda account_id: Decimal("1500.00")
    )

    main.check_balance()

    output = capsys.readouterr().out
    assert "Available Balance: $1,500.00" in output


def test_check_balance_error(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "INVALID001")

    def mock_balance(account_id):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "get_account_balance", mock_balance)

    main.check_balance()

    assert "Account not found" in capsys.readouterr().out


def test_main_exit(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "13")

    main.main()

    output = capsys.readouterr().out
    assert "Thank you for using SmartBank Assist!" in output
    assert "Have a great day!" in output




def test_deposit_money_success(monkeypatch, capsys):
    inputs = iter(["ACC001", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "deposit",
        lambda account_id, amount: SimpleNamespace(
            status="SUCCESS",
            balance=Decimal("1600.00")
        )
    )

    main.deposit_money()

    output = capsys.readouterr().out
    assert "Deposit successful!" in output
    assert "Deposit Amount: $100.00" in output
    assert "Updated Balance: $1,600.00" in output


def test_deposit_money_declined(monkeypatch, capsys):
    inputs = iter(["ACC001", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "deposit",
        lambda account_id, amount: SimpleNamespace(
            status="DECLINED",
            message="Account inactive",
            balance=Decimal("1500.00")
        )
    )

    main.deposit_money()

    assert "Deposit declined: Account inactive" in capsys.readouterr().out


def test_deposit_money_error(monkeypatch, capsys):
    inputs = iter(["INVALID001", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_deposit(account_id, amount):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "deposit", mock_deposit)

    main.deposit_money()

    assert "Transaction failed: Account not found" in capsys.readouterr().out


def test_deposit_money_invalid_amount(monkeypatch, capsys):
    inputs = iter(["ACC001", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main.deposit_money()

    assert "valid positive amount" in capsys.readouterr().out

def test_withdraw_money_success_online(monkeypatch, capsys):
    inputs = iter(["ACC001", "2", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "withdraw",
        lambda account_id, amount, channel, card_id: SimpleNamespace(
            status="SUCCESS",
            balance=Decimal("1400.00")
        )
    )

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "Withdrawal successful!" in output
    assert "Channel: ONLINE" in output
    assert "Updated Balance: $1,400.00" in output


def test_withdraw_money_declined(monkeypatch, capsys):
    inputs = iter(["ACC001", "3", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "withdraw",
        lambda account_id, amount, channel, card_id: SimpleNamespace(
            status="DECLINED",
            message="Insufficient balance",
            balance=Decimal("50.00")
        )
    )

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "Withdrawal DECLINED!" in output
    assert "Insufficient balance" in output


def test_withdraw_money_invalid_channel(monkeypatch, capsys):
    inputs = iter(["ACC001", "9"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main.withdraw_money()

    assert "Invalid withdrawal channel." in capsys.readouterr().out


def test_withdraw_money_invalid_amount(monkeypatch, capsys):
    inputs = iter(["ACC001", "2", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main.withdraw_money()

    assert "valid positive amount" in capsys.readouterr().out


def test_withdraw_money_service_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "4", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_withdraw(account_id, amount, channel, card_id):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "withdraw", mock_withdraw)

    main.withdraw_money()

    assert "Withdrawal failed: Account not found" in capsys.readouterr().out

def test_withdraw_money_atm_card_validation_success(monkeypatch, capsys):
    inputs = iter(["ACC001", "1", "CARD001", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )

    monkeypatch.setattr(main, "validate_card", lambda *args: None)

    monkeypatch.setattr(
        main,
        "withdraw",
        lambda *args, **kwargs: SimpleNamespace(
            status="SUCCESS",
            balance=Decimal("1300.00")
        )
    )

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "Card validation successful." in output
    assert "Withdrawal successful!" in output


def test_withdraw_money_atm_card_not_found(monkeypatch, capsys):
    inputs = iter(["ACC001", "1", "INVALID"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_card(card_id):
        raise ValueError("Card not found")

    monkeypatch.setattr(main, "get_card_details", mock_card)

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "ATM withdrawal denied:" in output
    assert "Card not found" in output


def test_withdraw_money_atm_card_validation_failed(monkeypatch, capsys):
    inputs = iter(["ACC001", "1", "CARD001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )

    def mock_validate(*args):
        raise ValueError("Card does not belong to this account")

    monkeypatch.setattr(main, "validate_card", mock_validate)

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "ATM withdrawal denied:" in output
    assert "Card does not belong to this account" in output


def test_withdraw_money_atm_card_key_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "1", "CARD999"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_card(card_id):
        raise KeyError("Card ID missing")

    monkeypatch.setattr(main, "get_card_details", mock_card)

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "ATM withdrawal denied:" in output
    assert "Card ID missing" in output


def test_withdraw_money_atm_invalid_amount(monkeypatch, capsys):
    inputs = iter(["ACC001", "1", "CARD001", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )

    monkeypatch.setattr(main, "validate_card", lambda *args: None)

    main.withdraw_money()

    output = capsys.readouterr().out
    assert "Card validation successful." in output
    assert "valid positive amount" in output

def test_transfer_money_success(monkeypatch, capsys):
    inputs = iter(["ACC001", "ACC002", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "transfer",
        lambda source, target, amount: SimpleNamespace(
            status="SUCCESS",
            source_balance=Decimal("900.00"),
            target_balance=Decimal("1100.00")
        )
    )

    main.transfer_money()

    output = capsys.readouterr().out
    assert "Transfer successful!" in output
    assert "Source Account: ACC001" in output
    assert "Target Account: ACC002" in output
    assert "Transfer Amount: $100.00" in output
    assert "Source Balance: $900.00" in output
    assert "Target Balance: $1,100.00" in output


def test_transfer_money_declined(monkeypatch, capsys):
    inputs = iter(["ACC001", "ACC002", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "transfer",
        lambda *args: SimpleNamespace(
            status="DECLINED",
            message="Insufficient balance",
            source_balance=Decimal("50.00"),
            target_balance=Decimal("1000.00")
        )
    )

    main.transfer_money()

    output = capsys.readouterr().out
    assert "Transfer DECLINED!" in output
    assert "Insufficient balance" in output


def test_transfer_money_invalid_amount(monkeypatch, capsys):
    inputs = iter(["ACC001", "ACC002", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main.transfer_money()

    output = capsys.readouterr().out
    assert "valid positive amount" in output


def test_transfer_money_service_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "ACC002", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_transfer(*args):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "transfer", mock_transfer)

    main.transfer_money()

    output = capsys.readouterr().out
    assert "Transfer failed: Account not found" in output


def test_transfer_money_key_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "ACC002", "100"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_transfer(*args):
        raise KeyError("Invalid account ID")

    monkeypatch.setattr(main, "transfer", mock_transfer)

    main.transfer_money()

    output = capsys.readouterr().out
    assert "Transfer failed:" in output
    assert "Invalid account ID" in output

def test_transaction_history_success(monkeypatch, capsys):
    inputs = iter(["ACC001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    transactions = [
        {
            "transaction_id": "TXN001",
            "transaction_type": "DEPOSIT",
            "amount": "500.00",
            "channel": "BRANCH",
            "status": "SUCCESS",
            "transaction_timestamp": "2026-12-29 10:00:00"
        },
        {
            "transaction_id": "TXN002",
            "transaction_type": "WITHDRAWAL",
            "amount": "100.00",
            "channel": "ATM",
            "status": "SUCCESS",
            "transaction_timestamp": "2026-12-29 11:00:00"
        }
    ]

    monkeypatch.setattr(
        main, "get_transactions", lambda account_id: transactions
    )

    main.transaction_history()

    output = capsys.readouterr().out
    assert "TXN001" in output
    assert "TXN002" in output
    assert "DEPOSIT" in output
    assert "WITHDRAWAL" in output
    assert "Amount: $500.00" in output
    assert "Amount: $100.00" in output


def test_transaction_history_no_transactions(monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input", lambda _: "ACC001"
    )
    monkeypatch.setattr(
        main, "get_transactions", lambda account_id: []
    )

    main.transaction_history()

    assert "No transactions found." in capsys.readouterr().out


def test_transaction_history_service_error(monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input", lambda _: "ACC001"
    )

    def mock_transactions(account_id):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "get_transactions", mock_transactions)

    main.transaction_history()

    assert "Error: Account not found" in capsys.readouterr().out


def test_transaction_history_key_error(monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input", lambda _: "ACC001"
    )

    def mock_transactions(account_id):
        raise KeyError("Invalid account ID")

    monkeypatch.setattr(main, "get_transactions", mock_transactions)

    main.transaction_history()

    output = capsys.readouterr().out
    assert "Error:" in output
    assert "Invalid account ID" in output

def test_generate_monthly_statement_success(monkeypatch, capsys):
    inputs = iter(["ACC001", "2026", "12"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    statement = {
        "account_id": "ACC001",
        "year": 2026,
        "month": 12
    }

    monkeypatch.setattr(main, "monthly_statement", lambda *args: statement)
    monkeypatch.setattr(
        main,
        "export_statement_pdf",
        lambda statement: Path("reports/ACC001_December_2026.pdf")
    )

    main.generate_monthly_statement()

    output = capsys.readouterr().out
    assert "STATEMENT GENERATED SUCCESSFULLY" in output
    assert "Account ID       : ACC001" in output
    assert "December 2026" in output
    assert "Format           : PDF" in output
    assert "Your monthly statement is ready." in output


def test_generate_monthly_statement_invalid_year(monkeypatch, capsys):
    inputs = iter(["ACC001", "invalid"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main.generate_monthly_statement()

    assert "Statement generation failed:" in capsys.readouterr().out


def test_generate_monthly_statement_service_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "2026", "12"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_statement(*args):
        raise ValueError("Account not found")

    monkeypatch.setattr(main, "monthly_statement", mock_statement)

    main.generate_monthly_statement()

    assert "Statement generation failed: Account not found" in capsys.readouterr().out


def test_generate_monthly_statement_file_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "2026", "12"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "monthly_statement",
        lambda *args: {
            "account_id": "ACC001",
            "year": 2026,
            "month": 12
        }
    )

    def mock_export(statement):
        raise OSError("Permission denied")

    monkeypatch.setattr(main, "export_statement_pdf", mock_export)

    main.generate_monthly_statement()

    assert "Unable to save the statement: Permission denied" in capsys.readouterr().out


def test_generate_monthly_statement_unexpected_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "2026", "12"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_statement(*args):
        raise RuntimeError("Unexpected database issue")

    monkeypatch.setattr(main, "monthly_statement", mock_statement)

    main.generate_monthly_statement()

    assert "Unexpected error while generating statement:" in capsys.readouterr().out

def test_check_daily_withdrawal_limit_success(monkeypatch, capsys):
    inputs = iter(["ACC001", "CARD001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )
    monkeypatch.setattr(main, "validate_card", lambda *args: None)
    monkeypatch.setattr(
        main,
        "get_daily_withdrawal_limit",
        lambda account_id: {
            "daily_limit": Decimal("2500.00"),
            "used_limit": Decimal("500.00"),
            "remaining_limit": Decimal("2000.00")
        }
    )

    main.check_daily_withdrawal_limit()

    output = capsys.readouterr().out
    assert "ATM WITHDRAWAL SUMMARY" in output
    assert "Daily ATM Withdrawal Limit:" in output
    assert "$2,500.00" in output
    assert "$500.00" in output
    assert "$2,000.00" in output


def test_check_daily_withdrawal_limit_invalid_card(monkeypatch, capsys):
    inputs = iter(["ACC001", "CARD999"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_card(card_id):
        raise ValueError("Card not found")

    monkeypatch.setattr(main, "get_card_details", mock_card)

    main.check_daily_withdrawal_limit()

    output = capsys.readouterr().out
    assert "Unable to retrieve ATM limit:" in output
    assert "Card not found" in output


def test_check_daily_withdrawal_limit_validation_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "CARD001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )

    def mock_validate(*args):
        raise ValueError("Card does not belong to this account")

    monkeypatch.setattr(main, "validate_card", mock_validate)

    main.check_daily_withdrawal_limit()

    output = capsys.readouterr().out
    assert "Unable to retrieve ATM limit:" in output
    assert "Card does not belong to this account" in output


def test_check_daily_withdrawal_limit_service_error(monkeypatch, capsys):
    inputs = iter(["ACC001", "CARD001"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    monkeypatch.setattr(
        main,
        "get_card_details",
        lambda card_id: SimpleNamespace(customer_id="CUST001")
    )
    monkeypatch.setattr(main, "validate_card", lambda *args: None)

    def mock_limit(account_id):
        raise KeyError("Account not found")

    monkeypatch.setattr(main, "get_daily_withdrawal_limit", mock_limit)

    main.check_daily_withdrawal_limit()

    output = capsys.readouterr().out
    assert "Unable to retrieve ATM limit:" in output
    assert "Account not found" in output

def test_view_transaction_status_success(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "TXN001")

    transactions = [
        {
            "transaction_id": "TXN001",
            "account_id": "ACC001",
            "transaction_type": "DEPOSIT",
            "amount": "500.00",
            "channel": "BRANCH",
            "transaction_timestamp": "2026-12-29 10:00:00",
            "status": "SUCCESS"
        }
    ]

    monkeypatch.setattr(main, "load_transactions", lambda: transactions)

    main.view_transaction_status()

    output = capsys.readouterr().out
    assert "TRANSACTION DETAILS" in output
    assert "TXN001" in output
    assert "ACC001" in output
    assert "DEPOSIT" in output
    assert "Amount         : $500.00" in output
    assert "BRANCH" in output
    assert "SUCCESS" in output


def test_view_transaction_status_not_found(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "TXN999")
    monkeypatch.setattr(main, "load_transactions", lambda: [])

    main.view_transaction_status()

    output = capsys.readouterr().out
    assert "Transaction not found." in output


def test_view_transaction_status_case_insensitive(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "txn001")

    transactions = [
        {
            "transaction_id": "TXN001",
            "account_id": "ACC001",
            "transaction_type": "WITHDRAWAL",
            "amount": "100.00",
            "channel": "ATM",
            "transaction_timestamp": "2026-12-29 11:00:00",
            "status": "SUCCESS"
        }
    ]

    monkeypatch.setattr(main, "load_transactions", lambda: transactions)

    main.view_transaction_status()

    output = capsys.readouterr().out
    assert "TRANSACTION DETAILS" in output
    assert "TXN001" in output
    assert "WITHDRAWAL" in output

def test_flag_transaction_for_review_required(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "TXN001")

    transactions = [{
        "transaction_id": "TXN001",
        "account_id": "ACC001",
        "amount": "15000.00"
    }]

    monkeypatch.setattr(main, "load_transactions", lambda: transactions)

    main.flag_transaction_for_review()

    output = capsys.readouterr().out
    assert "TRANSACTION REVIEW" in output
    assert "REVIEW REQUIRED" in output
    assert "Transaction amount exceeds $10,000." in output


def test_flag_transaction_no_review_required(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "TXN002")

    transactions = [{
        "transaction_id": "TXN002",
        "account_id": "ACC001",
        "amount": "5000.00"
    }]

    monkeypatch.setattr(main, "load_transactions", lambda: transactions)

    main.flag_transaction_for_review()

    output = capsys.readouterr().out
    assert "NO REVIEW REQUIRED" in output
    assert "Transaction amount is within the threshold." in output


def test_flag_transaction_not_found(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "TXN999")
    monkeypatch.setattr(main, "load_transactions", lambda: [])

    main.flag_transaction_for_review()

    output = capsys.readouterr().out
    assert "Transaction not found." in output


def test_flag_transaction_case_insensitive(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "txn001")

    transactions = [{
        "transaction_id": "TXN001",
        "account_id": "ACC001",
        "amount": "15000.00"
    }]

    monkeypatch.setattr(main, "load_transactions", lambda: transactions)

    main.flag_transaction_for_review()

    output = capsys.readouterr().out
    assert "TXN001" in output
    assert "REVIEW REQUIRED" in output


def test_display_customer(capsys):
    customer = {
        "customer_id": "CUST001",
        "first_name": "John",
        "last_name": "David",
        "state": "Tamil Nadu",
        "risk_category": "LOW"
    }

    main._display_customer(customer)

    output = capsys.readouterr().out
    assert "CUSTOMER DETAILS" in output
    assert "Customer Id" in output
    assert "John" in output
    assert "Tamil Nadu" in output
    assert "LOW" in output


def test_view_all_customers(monkeypatch, capsys):
    customers = [
        {
            "customer_id": "CUST001",
            "first_name": "John",
            "last_name": "David",
            "state": "Tamil Nadu",
            "risk_category": "LOW"
        },
        {
            "customer_id": "CUST002",
            "first_name": "Sam",
            "last_name": "Kumar",
            "state": "Karnataka",
            "risk_category": "MEDIUM"
        }
    ]

    monkeypatch.setattr(main, "load_customers", lambda: customers)

    main._view_all_customers()

    output = capsys.readouterr().out
    assert "ALL CUSTOMERS" in output
    assert "Total Customers: 2" in output
    assert "CUST001" in output
    assert "John David" in output
    assert "CUST002" in output
    assert "Sam Kumar" in output
    assert "Displaying 2 of 2 customers." in output


def test_customer_details_search_success(monkeypatch, capsys):
    inputs = iter(["a", "CUST001", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    customer = {
        "customer_id": "CUST001",
        "first_name": "John",
        "last_name": "David"
    }

    monkeypatch.setattr(main, "get_customer", lambda customer_id: customer)

    main.customer_details()

    output = capsys.readouterr().out
    assert "CUSTOMER SERVICES" in output
    assert "CUSTOMER DETAILS" in output
    assert "CUST001" in output
    assert "John" in output


def test_customer_details_not_found_and_invalid_choice(monkeypatch, capsys):
    inputs = iter(["x", "a", "INVALID", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    monkeypatch.setattr(main, "get_customer", lambda customer_id: None)

    main.customer_details()

    output = capsys.readouterr().out
    assert "Invalid choice" in output
    assert "Customer not found" in output


def test_display_account(capsys):
    account = {
        "account_id": "ACC001",
        "customer_id": "CUST001",
        "account_type": "SAVINGS",
        "balance": "1500.50",
        "status": "ACTIVE"
    }

    main._display_account(account)

    output = capsys.readouterr().out
    assert "ACCOUNT DETAILS" in output
    assert "ACC001" in output
    assert "CUST001" in output
    assert "SAVINGS" in output
    assert "$1,500.50" in output
    assert "ACTIVE" in output


def test_display_account_invalid_balance(capsys):
    account = {
        "account_id": "ACC001",
        "balance": "INVALID"
    }

    main._display_account(account)

    output = capsys.readouterr().out
    assert "ACCOUNT DETAILS" in output
    assert "INVALID" in output


def test_view_all_accounts(monkeypatch, capsys):
    accounts = [
        {
            "account_id": "ACC001",
            "customer_id": "CUST001",
            "account_type": "SAVINGS",
            "balance": "1500.00",
            "status": "ACTIVE"
        },
        {
            "account_id": "ACC002",
            "customer_id": "CUST002",
            "account_type": "CURRENT",
            "balance": "2500.00",
            "status": "ACTIVE"
        }
    ]

    monkeypatch.setattr(main, "load_accounts", lambda: accounts)

    main._view_all_accounts()

    output = capsys.readouterr().out
    assert "ALL ACCOUNTS" in output
    assert "Total Accounts: 2" in output
    assert "ACC001" in output
    assert "ACC002" in output
    assert "$1,500.00" in output
    assert "$2,500.00" in output
    assert "Displaying 2 of 2 accounts." in output


def test_customer_account_details(monkeypatch, capsys):
    inputs = iter(["a", "ACC001", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    accounts = [
        {
            "account_id": "ACC001",
            "customer_id": "CUST001",
            "account_type": "SAVINGS",
            "balance": "1500.00",
            "status": "ACTIVE"
        }
    ]

    monkeypatch.setattr(main, "load_accounts", lambda: accounts)

    main.customer_account_details()

    output = capsys.readouterr().out
    assert "ACCOUNT SERVICES" in output
    assert "ACCOUNT DETAILS" in output
    assert "ACC001" in output
    assert "$1,500.00" in output


def test_display_card_active(capsys):
    card = SimpleNamespace(
        card_id="CARD001",
        customer_id="CUST001",
        account_id="ACC001",
        card_type="DEBIT",
        card_network="VISA",
        issue_date="2026-01-01",
        expiry_date="2029-01-01",
        status="ACTIVE",
        credit_limit=Decimal("5000.00"),
        is_expired=lambda: False
    )

    main._display_card(card)

    output = capsys.readouterr().out
    assert "CARD DETAILS" in output
    assert "CARD001" in output
    assert "VISA" in output
    assert "Card is active and valid." in output


def test_display_card_blocked(capsys):
    card = SimpleNamespace(
        card_id="CARD002",
        customer_id="CUST002",
        account_id="ACC002",
        card_type="CREDIT",
        card_network="MASTERCARD",
        issue_date="2025-01-01",
        expiry_date="2029-01-01",
        status="BLOCKED",
        credit_limit=Decimal("10000.00"),
        is_expired=lambda: False
    )

    main._display_card(card)

    output = capsys.readouterr().out
    assert "Card is blocked." in output


def test_display_card_expired(capsys):
    card = SimpleNamespace(
        card_id="CARD003",
        customer_id="CUST003",
        account_id="ACC003",
        card_type="DEBIT",
        card_network="VISA",
        issue_date="2020-01-01",
        expiry_date="2022-01-01",
        status="ACTIVE",
        credit_limit=Decimal("0.00"),
        is_expired=lambda: True
    )

    main._display_card(card)

    output = capsys.readouterr().out
    assert "Card has expired." in output


def test_display_card_inactive(capsys):
    card = SimpleNamespace(
        card_id="CARD004",
        customer_id="CUST004",
        account_id="ACC004",
        card_type="DEBIT",
        card_network="RUPAY",
        issue_date="2025-01-01",
        expiry_date="2029-01-01",
        status="INACTIVE",
        credit_limit=Decimal("0.00"),
        is_expired=lambda: False
    )

    main._display_card(card)

    output = capsys.readouterr().out
    assert "Card is inactive." in output


def test_display_card_unavailable(capsys):
    card = SimpleNamespace(
        card_id="CARD005",
        customer_id="CUST005",
        account_id="ACC005",
        card_type="DEBIT",
        card_network="VISA",
        issue_date="2025-01-01",
        expiry_date="2029-01-01",
        status="UNKNOWN",
        credit_limit=Decimal("0.00"),
        is_expired=lambda: False
    )

    main._display_card(card)

    output = capsys.readouterr().out
    assert "Card is unavailable." in output


def test_view_all_cards(monkeypatch, capsys):
    cards = [
        SimpleNamespace(
            card_id="CARD001",
            customer_id="CUST001",
            account_id="ACC001",
            card_type="DEBIT",
            card_network="VISA",
            status="ACTIVE"
        ),
        SimpleNamespace(
            card_id="CARD002",
            customer_id="CUST002",
            account_id="ACC002",
            card_type="CREDIT",
            card_network="MASTERCARD",
            status="BLOCKED"
        )
    ]

    monkeypatch.setattr(main, "load_cards", lambda: cards)

    main._view_all_cards()

    output = capsys.readouterr().out
    assert "ALL CARDS" in output
    assert "Total Cards: 2" in output
    assert "CARD001" in output
    assert "CARD002" in output
    assert "VISA" in output
    assert "MASTERCARD" in output
    assert "Displaying 2 of 2 cards." in output


def test_view_all_cards_empty(monkeypatch, capsys):
    monkeypatch.setattr(main, "load_cards", lambda: [])

    main._view_all_cards()

    output = capsys.readouterr().out
    assert "ALL CARDS" in output
    assert "Total Cards: 0" in output
    assert "Displaying 0 of 0 cards." in output


def test_check_card_details_success(monkeypatch, capsys):
    inputs = iter(["a", "CARD001", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    card = SimpleNamespace(
        card_id="CARD001",
        customer_id="CUST001",
        account_id="ACC001",
        card_type="DEBIT",
        card_network="VISA",
        issue_date="2026-01-01",
        expiry_date="2029-01-01",
        status="ACTIVE",
        credit_limit=Decimal("5000.00"),
        is_expired=lambda: False
    )

    monkeypatch.setattr(main, "get_card_details", lambda card_id: card)

    main.check_card_details()

    output = capsys.readouterr().out
    assert "CARD SERVICES" in output
    assert "CARD DETAILS" in output
    assert "CARD001" in output
    assert "Card is active and valid." in output


def test_check_card_details_not_found(monkeypatch, capsys):
    inputs = iter(["a", "CARD999", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_get_card(card_id):
        raise ValueError("Card not found")

    monkeypatch.setattr(main, "get_card_details", mock_get_card)

    main.check_card_details()

    output = capsys.readouterr().out
    assert "Card not found" in output
