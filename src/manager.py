from src.models import Apartment, ApartmentSettlement, Bill, Parameters, Tenant, TenantSettlement, Transfer



class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []

        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True

    def get_apartment_costs(self, apartment_key: str, year: int | None = None, month: int | None = None) -> float | None:
        if apartment_key not in self.apartments:
            return None

        if month is not None and not (1 <= month <= 12):
            raise ValueError(f"Invalid month: {month}. Expected 1-12.")

        total = 0.0
        for bill in self.bills:
            if bill.apartment != apartment_key:
                continue
            if year is not None and bill.settlement_year != year:
                continue
            if month is not None and bill.settlement_month != month:
                continue
            total += float(bill.amount_pln)

        return round(total, 2)

    def create_apartment_settlement(self, apartment_key: str, year: int, month: int) -> ApartmentSettlement | None:
        total_bills = self.get_apartment_costs(apartment_key, year, month)
        if total_bills is None:
            return None

        transfers = 0.0
        balance = round(transfers - total_bills, 2)

        return ApartmentSettlement(
            apartment=apartment_key,
            month=month,
            year=year,
            total_rent_pln=0.0,
            total_bills_pln=total_bills,
            total_due_pln=balance,
        )

    def create_tenant_settlements(self, apartment_settlement: ApartmentSettlement) -> list[TenantSettlement]:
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

        bills_share = round(
            apartment_settlement.total_bills_pln / len(active_tenants), 2
        )
        rent = 0.0
        total_due = round(rent + bills_share, 2)
        balance = round(0.0 - total_due, 2)
        settlement_id = (
            f"{apartment_key}_{apartment_settlement.year}_{apartment_settlement.month:02d}"
        )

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