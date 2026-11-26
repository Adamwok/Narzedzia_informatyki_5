from pydantic import BaseModel
from typing import Dict, List

import json


class Parameters(BaseModel):
    apartments_json_path: str = 'data/apartments.json'
    tenants_json_path: str = 'data/tenants.json'
    transfers_json_path: str = 'data/transfers.json'
    bills_json_path: str = 'data/bills.json'


class Room(BaseModel):
    name: str
    area_m2: float


class Apartment(BaseModel):
    key: str
    name: str
    location: str
    area_m2: float
    rooms: Dict[str, Room]

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str,'Apartment']:
        data = None
        with open(file_path, 'r') as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of apartments"
        return {key: Apartment(**apartment) for key, apartment in data.items()}

    
class Tenant(BaseModel):
    name: str
    apartment: str
    room: str
    rent_pln: float
    deposit_pln: float
    date_agreement_from: str
    date_agreement_to: str

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str,'Tenant']:
        data = None
        with open(file_path, 'r') as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of tenants"
        return {key: Tenant(**tenant) for key, tenant in data.items()}
    

class Transfer(BaseModel):
    amount_pln: float
    date: str
    settlement_year: int | None
    settlement_month: int | None
    tenant: str

    @staticmethod
    def from_json_file(file_path: str) -> List['Transfer']:
        data = None
        with open(file_path, 'r') as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of transfers"
        return [Transfer(**transfer) for transfer in data]


class Bill(BaseModel):
    amount_pln: float
    date_due: str
    apartment: str
    settlement_year: int
    settlement_month: int
    type: str

    @staticmethod
    def from_json_file(file_path: str) -> List['Bill']:
        data = None
        with open(file_path, 'r') as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of bills"
        return [Bill(**bill) for bill in data]


class ApartmentSettlement(BaseModel):
    apartment: str
    month: int
    year: int
    total_rent_pln: float
    total_bills_pln: float
    total_due_pln: float


class TenantSettlement(BaseModel):
    tenant: str
    apartment_settlement: str
    month: int
    year: int
    rent_pln: float
    bills_pln: float
    total_due_pln: float
    balance_pln: float

def create_apartment_settlement(self, apartment_key: str, year: int, month: int) -> ApartmentSettlement | None:
        total_bills = self.get_apartment_costs(apartment_key, year, month)
        if total_bills is None:
            return None

        total_rent = 0.0
        total_due = round(total_rent + total_bills, 2)

        return ApartmentSettlement(
            apartment=apartment_key,
            month=month,
            year=year,
            total_rent_pln=total_rent,
            total_bills_pln=total_bills,
            total_due_pln=total_due,
        )

def create_tenant_settlements(self, apartment_settlement: ApartmentSettlement,) -> list[TenantSettlement]:
    apartment_key = apartment_settlement.apartment
    if apartment_key not in self.apartments:
        return []

    active_tenants = [
        tenant_key
        for tenant_key, tenant in self.tenants.items()
        if tenant.apartment == apartment_key
    ]

    if not active_tenants:
        return []

    bills_share = round(apartment_settlement.total_bills_pln / len(active_tenants), 2)
    rent = 0.0
    total_due = round(rent + bills_share, 2)
    balance = round(0.0 - total_due, 2)
    settlement_id = f"{apartment_key}_{apartment_settlement.year}_{apartment_settlement.month:02d}"

    return [
        TenantSettlement(
            tenant=tenant_key,
            apartment_settlement=settlement_id,
            month=apartment_settlement.month,
            year=apartment_settlement.year,
            rent_pln=rent,
            bills_pln=bills_share,
            total_due_pln=total_due,
            balance_pln=balance,
        )
        for tenant_key in active_tenants
    ]