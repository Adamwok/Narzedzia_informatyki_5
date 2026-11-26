import pytest
from src.manager import Manager
from src.models import Apartment, Parameters, Tenant

@pytest.fixture
def manager():
    params = Parameters(
        apartments_json_path="data/apartments.json",
        tenants_json_path="data/tenants.json",
        transfers_json_path="data/transfers.json",
        bills_json_path="data/bills.json",
    )
    return Manager(params)


def test_state_consistency(manager):
    assert "apart-polanka" in manager.apartments
    apartment = manager.apartments["apart-polanka"]
    rooms_area = sum(room.area_m2 for room in apartment.rooms.values())
    assert rooms_area <= apartment.area_m2
    assert manager.check_tenants_apartment_keys() is True


def test_get_apartment_costs_basic_and_edge_cases(manager):
    assert manager.get_apartment_costs("apart-polanka", 2024, 3) > 0.0
    assert manager.get_apartment_costs("apart-polanka", 2024, 12) == 0.0
    assert manager.get_apartment_costs("apart-polanka", 2020, 3) == 0.0
    with pytest.raises(KeyError):
        manager.get_apartment_costs("apart-nieistniejace", 2024, 3)


def test_get_apartment_costs_flexible_params_and_invalid_month(manager):
    yearly_cost = manager.get_apartment_costs("apart-polanka", 2024)
    assert yearly_cost >= manager.get_apartment_costs("apart-polanka", 2024, 3)

    total_cost = manager.get_apartment_costs("apart-polanka")
    assert total_cost >= yearly_cost

    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, 13)

    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, 0)

    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2024, -1)


def test_create_apartment_settlement(manager):
    expected_costs = manager.get_apartment_costs("apart-polanka", 2024, 3)

    s_with_bills = manager.create_apartment_settlement("apart-polanka", 2024, 3)
    assert s_with_bills is not None
    assert s_with_bills.apartment == "apart-polanka"
    assert s_with_bills.year == 2024
    assert s_with_bills.month == 3
    assert s_with_bills.costs == expected_costs
    assert s_with_bills.transfers == 0.0
    assert s_with_bills.balance == round(-expected_costs, 2)

    s_empty = manager.create_apartment_settlement("apart-polanka", 2024, 12)
    assert s_empty is not None
    assert s_empty.apartment == "apart-polanka"
    assert s_empty.costs == 0.0
    assert s_empty.transfers == 0.0
    assert s_empty.balance == 0.0

    with pytest.raises(KeyError):
        manager.create_apartment_settlement("apart-nieistniejace", 2024, 3)

    with pytest.raises(ValueError):
        manager.create_apartment_settlement("apart-polanka", 2024, 13)


def test_create_tenant_settlements(manager):
    apt_settlement = manager.create_apartment_settlement("apart-polanka", 2024, 3)

    ts_multi = manager.create_tenant_settlements(apt_settlement)
    assert len(ts_multi) >= 2
    expected_share = round(apt_settlement.costs / len(ts_multi), 2)
    assert ts_multi[0].costs == expected_share
    assert ts_multi[1].costs == expected_share
    assert ts_multi[0].balance == round(-expected_share, 2)
    assert ts_multi[0].apartment == "apart-polanka"
    assert ts_multi[0].year == 2024
    assert ts_multi[0].month == 3

    first_tenant_key = next(iter(manager.tenants))
    manager.tenants = {first_tenant_key: manager.tenants[first_tenant_key]}
    ts_single = manager.create_tenant_settlements(apt_settlement)
    assert len(ts_single) == 1
    assert ts_single[0].costs == apt_settlement.costs
    assert ts_single[0].balance == round(-apt_settlement.costs, 2)

    manager.tenants = {}
    ts_none = manager.create_tenant_settlements(apt_settlement)
    assert isinstance(ts_none, list)
    assert len(ts_none) == 0