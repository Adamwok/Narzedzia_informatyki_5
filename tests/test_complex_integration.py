import pytest

from src.manager import Manager
from src.models import Parameters
from src.models import Bill


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0

def test_apartment_costs_invalid_month():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2024, 13)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2024, 0)

    with pytest.raises(ValueError):
        manager.get_apartment_costs('apart-polanka', 2024, -1)

def test_apartment_costs_basic():
    manager = Manager(Parameters())

    assert manager.get_apartment_costs("apart-polanka", 2025, 1) == 910.0
    assert manager.get_apartment_costs("apart-polanka", 2024, 3) == 0.0
    assert manager.get_apartment_costs("non-existent", 2025, 1) is None


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    assert manager.get_apartment_costs('apartment-1', 2024, 1) is None
    assert manager.get_apartment_costs('apart-polanka', 2024, 3) == 0.0
    assert manager.get_apartment_costs('apart-polanka', 2024, 1) == 222.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0
    assert manager.get_apartment_costs('apart-polanka', 2024) == 1372.0
    assert manager.get_apartment_costs('apart-polanka') == 3532.0


def test_apartment_costs_invalid_month():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, 13)
    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, 0)
    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, -1)


def test_create_apartment_settlement():
    manager = Manager(Parameters())

    settlement = manager.create_apartment_settlement("apart-polanka", 2025, 1)
    assert settlement is not None
    assert settlement.apartment == "apart-polanka"
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_rent_pln == 0.0
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_due_pln == -910.0

    empty_settlement = manager.create_apartment_settlement("apart-polanka", 2024, 3)
    assert empty_settlement is not None
    assert empty_settlement.apartment == "apart-polanka"
    assert empty_settlement.year == 2024
    assert empty_settlement.month == 3
    assert empty_settlement.total_bills_pln == 0.0
    assert empty_settlement.total_due_pln == 0.0

    assert manager.create_apartment_settlement("apartment-1", 2025, 1) is None

def test_create_tenant_settlements():
    manager = Manager(Parameters())
    apt_settlement = manager.create_apartment_settlement("apart-polanka", 2025, 1)

    multi_settlements = manager.create_tenant_settlements(apt_settlement)
    assert len(multi_settlements) >= 2
    expected_share = round(apt_settlement.total_bills_pln / len(multi_settlements), 2)
    assert multi_settlements[0].apartment_settlement == "apart-polanka_2025_01"
    assert multi_settlements[0].year == 2025
    assert multi_settlements[0].month == 1
    assert multi_settlements[0].bills_pln == expected_share
    assert multi_settlements[0].total_due_pln == expected_share
    assert multi_settlements[0].balance_pln == round(-expected_share, 2)
    assert multi_settlements[1].bills_pln == expected_share
    assert multi_settlements[1].balance_pln == round(-expected_share, 2)

    first_key = next(
        k for k, t in manager.tenants.items() if t.apartment == "apart-polanka"
    )
    manager.tenants = {first_key: manager.tenants[first_key]}
    single_settlements = manager.create_tenant_settlements(apt_settlement)
    assert len(single_settlements) == 1
    assert single_settlements[0].tenant == first_key
    assert single_settlements[0].bills_pln == 910.0
    assert single_settlements[0].total_due_pln == 910.0
    assert single_settlements[0].balance_pln == -910.0

    manager.tenants = {}
    empty_settlements = manager.create_tenant_settlements(apt_settlement)
    assert isinstance(empty_settlements, list)
    assert len(empty_settlements) == 0